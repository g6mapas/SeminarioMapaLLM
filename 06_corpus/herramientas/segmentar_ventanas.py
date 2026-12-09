"""Segmenta un texto largo en ventanas de oraciones con offsets verificables.

El pipeline de extracción trabaja con una fila por documento. Para textos
largos, una oración por fila multiplica las llamadas al modelo y rompe la
correferencia. Esta herramienta agrupa oraciones en ventanas solapadas y
conserva la trazabilidad de cada fragmento:

- `principito_canonico.txt` es el texto de referencia. Todos los offsets son
  code points Unicode sobre ese archivo, no sobre el original.
- Cada ventana guarda `base_offset`, el texto exacto y los offsets relativos de
  sus oraciones. Así se puede proyectar cualquier span del modelo al libro.
- Las ventanas nunca cruzan un bloque (capítulo). El solape se aplica dentro
  del bloque.

Uso:
  python segmentar_ventanas.py --entrada libro.txt --salida-dir ../principito
  python segmentar_ventanas.py --entrada libro.txt --salida-dir ../principito \
      --ventana 5 --solape 1 --titulo "El Principito"
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from pathlib import Path

ESPACIOS = re.compile(r"[ \t\u00a0\u2007\u202f]+")
SALTOS = re.compile(r"\n{3,}")
CAPITULO = re.compile(r"^[ \t]*([IVXLCDM]{1,7}|\d{1,3})[ \t]*$")
ROMANO = re.compile(r"^[IVXLCDM]{1,7}$")

CIERRE = "\"'»”’)]}"
APERTURA = "¡¿\"'«“‘–—(["
TERMINALES = ".!?…"

ABREVIATURAS = {
    "sr", "sra", "srta", "sres", "dr", "dra", "d", "dña", "etc", "p", "ej",
    "n", "núm", "num", "vol", "cap", "lib", "fol", "v", "vs", "aprox", "s",
    "a", "c", "ud", "uds", "vd", "vds", "ee", "uu", "gral", "cnel", "izq",
    "der", "pág", "pag", "art", "av", "tel", "mons", "excmo", "ilmo",
}

FRAGMENTO_MIN_PALABRAS = 8


def canonicalizar(texto: str) -> str:
    """Normaliza el texto sin destruir palabras ni párrafos.

    Se eliminan BOM, caracteres de ancho cero y guiones blandos; se unifican
    los saltos de línea y se colapsan los espacios. Los párrafos se conservan
    como máximo un salto doble. El resultado termina en un único `\\n`.
    """
    texto = texto.replace("\ufeff", "").replace("\u200b", "").replace("\u00ad", "")
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = texto.replace("\u00a0", " ").replace("\u202f", " ")
    texto = SALTOS.sub("\n\n", texto)
    lineas = [ESPACIOS.sub(" ", linea).strip() for linea in texto.split("\n")]
    texto = "\n".join(lineas)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip("\n") + "\n"


def _lineas_con_offsets(texto: str) -> list[tuple[int, int, str]]:
    """Devuelve (inicio, fin, contenido) de cada línea, sin el salto."""
    lineas = []
    inicio = 0
    for linea in texto.split("\n"):
        fin = inicio + len(linea)
        lineas.append((inicio, fin, linea))
        inicio = fin + 1
    return lineas


def detectar_bloques(texto: str) -> list[dict]:
    """Divide el texto en bloques por encabezados de capítulo.

    Un encabezado es una línea que solo contiene un número romano o arábigo.
    El encabezado queda fuera del bloque; el texto anterior al primer
    encabezado forma el bloque «Preliminar». Si no hay encabezados, todo el
    texto es un único bloque.
    """
    lineas = _lineas_con_offsets(texto)
    encabezados: list[tuple[int, int, str]] = []
    for indice, (inicio, fin, contenido) in enumerate(lineas):
        limpio = contenido.strip()
        if not CAPITULO.match(contenido):
            continue
        # Un número suelto puede ser un año o una cifra del relato; se exige
        # que sea romano o que esté aislado entre líneas en blanco.
        anterior = lineas[indice - 1][2].strip() if indice > 0 else ""
        siguiente = lineas[indice + 1][2].strip() if indice + 1 < len(lineas) else ""
        if not ROMANO.match(limpio) and (anterior or siguiente):
            continue
        encabezados.append((inicio, fin, limpio))

    bloques: list[dict] = []
    if not encabezados:
        return [{"nombre": "Texto", "inicio": 0, "fin": len(texto)}]

    primero = encabezados[0][0]
    if texto[:primero].strip():
        bloques.append({"nombre": "Preliminar", "inicio": 0, "fin": primero})
    for posicion, (inicio_cab, fin_cab, nombre) in enumerate(encabezados):
        inicio = fin_cab + 1
        fin = (
            encabezados[posicion + 1][0]
            if posicion + 1 < len(encabezados)
            else len(texto)
        )
        bloques.append({"nombre": nombre, "inicio": inicio, "fin": fin})
    return bloques


def _es_abreviatura(texto: str, punto: int) -> bool:
    """Indica si el punto cierra una abreviatura y no una oración."""
    if punto > 0 and texto[punto] == ".":
        if texto[punto - 1].isdigit() and punto + 1 < len(texto):
            if texto[punto + 1].isdigit():
                return True  # 1.000, 3.14
    inicio = punto
    while inicio > 0 and (texto[inicio - 1].isalpha() or texto[inicio - 1] == "."):
        inicio -= 1
    token = texto[inicio:punto].strip(".").lower()
    if not token:
        return False
    if token in ABREVIATURAS:
        return True
    sin_puntos = token.replace(".", "")
    return sin_puntos.isupper() and 1 <= len(sin_puntos) <= 3


def _es_fin_de_oracion(texto: str, punto: int, siguiente: int) -> bool:
    if siguiente >= len(texto):
        return True
    caracter = texto[siguiente]
    if caracter in "¿¡":
        # «–Pero… ¿qué haces tú aquí?» es una sola oración: los suspensivos
        # marcan una pausa, no el final. Solo se corta si el signo abre una
        # oración nueva, reconocible porque la primera letra va en mayúscula.
        ultimo = siguiente - 1
        while ultimo > 0 and (texto[ultimo].isspace() or texto[ultimo] in CIERRE):
            ultimo -= 1
        if texto[ultimo] == "…":
            letra = texto[siguiente + 1 : siguiente + 2]
            if letra.islower():
                return False
    if caracter in "–—":
        # Una raya seguida de minúscula es una acotación del hablante
        # («–me respondieron»), no un turno nuevo. Se queda con la oración
        # anterior para no partir el diálogo por la mitad.
        despues = siguiente + 1
        while despues < len(texto) and texto[despues].isspace():
            despues += 1
        if despues >= len(texto):
            return True
        if texto[despues].islower():
            return False
        return not _es_abreviatura(texto, punto)
    if caracter not in APERTURA and not caracter.isupper():
        return False
    return not _es_abreviatura(texto, punto)


def cortes_de_oracion(texto: str) -> list[int]:
    """Devuelve los índices donde termina cada oración (sin incluir espacios)."""
    cortes: list[int] = []
    indice = 0
    total = len(texto)
    while indice < total:
        if texto[indice] not in TERMINALES:
            indice += 1
            continue
        fin = indice
        while fin < total and texto[fin] in TERMINALES:
            fin += 1
        while fin < total and texto[fin] in CIERRE:
            fin += 1
        siguiente = fin
        while siguiente < total and texto[siguiente].isspace():
            siguiente += 1
        if _es_fin_de_oracion(texto, indice, siguiente):
            cortes.append(fin)
        indice = fin
    return cortes


def _limpiar_segmento(texto: str, inicio: int, fin: int) -> tuple[int, int] | None:
    while inicio < fin and texto[inicio].isspace():
        inicio += 1
    while fin > inicio and texto[fin - 1].isspace():
        fin -= 1
    if inicio >= fin:
        return None
    return inicio, fin


def _palabras(texto: str) -> int:
    return len(re.findall(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+", texto))


def dividir_oraciones(texto: str, base: int) -> list[dict]:
    """Divide un bloque en oraciones con offsets absolutos.

    Solo se conservan segmentos que terminan en puntuación de cierre. Así se
    descartan títulos, créditos y dedicatorias sueltas que el texto trae antes
    del relato y que no son unidades analizables.
    """
    cortes = cortes_de_oracion(texto)
    oraciones: list[dict] = []
    anterior = 0
    for corte in cortes + [len(texto)]:
        limpio = _limpiar_segmento(texto, anterior, corte)
        anterior = corte
        if limpio is None:
            continue
        inicio, fin = limpio
        fragmento = texto[inicio:fin]
        if not fragmento.endswith(tuple(TERMINALES + CIERRE)):
            continue
        oraciones.append(
            {"inicio": base + inicio, "fin": base + fin, "texto": fragmento}
        )
    return oraciones


def inicio_util(texto: str, bloque: dict) -> int:
    """Descarta el encabezado editorial del bloque preliminar.

    La portada, el autor, el año y la línea «A León Werth» no son prosa. Se
    busca la primera línea con al menos `FRAGMENTO_MIN_PALABRAS` palabras y se
    empieza allí. En los capítulos no se toca nada.
    """
    if bloque["nombre"] != "Preliminar":
        return bloque["inicio"]
    for inicio, _, contenido in _lineas_con_offsets(
        texto[bloque["inicio"] : bloque["fin"]]
    ):
        if _palabras(contenido) >= FRAGMENTO_MIN_PALABRAS:
            return bloque["inicio"] + inicio
    return bloque["inicio"]


def rangos_de_ventana(total: int, ventana: int, solape: int) -> list[tuple[int, int]]:
    """Calcula los rangos [inicio, fin) de oraciones de cada ventana."""
    if ventana < 1:
        raise ValueError("la ventana debe tener al menos una oración")
    if solape < 0 or solape >= ventana:
        raise ValueError("el solape debe estar entre 0 y ventana - 1")
    paso = ventana - solape
    rangos: list[tuple[int, int]] = []
    inicio = 0
    while inicio < total:
        fin = min(inicio + ventana, total)
        rangos.append((inicio, fin))
        if fin >= total:
            break
        inicio += paso
    return rangos


def _slug_bloque(nombre: str, numero_capitulo: int, indice: int) -> str:
    if nombre == "Preliminar":
        return "PRE"
    if ROMANO.match(nombre):
        return f"C{numero_capitulo:02d}"
    return f"B{indice:02d}"


def construir_ventanas(
    texto: str,
    ventana: int = 5,
    solape: int = 1,
    fuente: dict | None = None,
) -> tuple[list[dict], list[dict]]:
    """Devuelve (ventanas, bloques) a partir del texto canónico."""
    fuente = fuente or {}
    bloques = detectar_bloques(texto)
    filas: list[dict] = []
    resumen_bloques: list[dict] = []
    posicion = 0
    numero_capitulo = 0

    for indice_bloque, bloque in enumerate(bloques, start=1):
        inicio_bloque = inicio_util(texto, bloque)
        contenido = texto[inicio_bloque : bloque["fin"]]
        oraciones = dividir_oraciones(contenido, inicio_bloque)
        if not oraciones:
            continue
        if ROMANO.match(bloque["nombre"]):
            numero_capitulo += 1
        slug = _slug_bloque(bloque["nombre"], numero_capitulo, indice_bloque)
        rangos = rangos_de_ventana(len(oraciones), ventana, solape)
        anterior_fin = 0
        for indice_ventana, (inicio, fin) in enumerate(rangos, start=1):
            posicion += 1
            primera = oraciones[inicio]
            ultima = oraciones[fin - 1]
            base = primera["inicio"]
            recorte = texto[base : ultima["fin"]]
            doc_id = f"{fuente.get('prefijo', 'TXT')}-{slug}-{indice_ventana:03d}"
            relativas = [
                {
                    "inicio": oracion["inicio"] - base,
                    "fin": oracion["fin"] - base,
                    "texto": oracion["texto"],
                }
                for oracion in oraciones[inicio:fin]
            ]
            filas.append(
                {
                    "doc_id": doc_id,
                    "oracion_id": doc_id,
                    "text_id": fuente.get("text_id", "texto"),
                    "ventana_id": f"{slug}-{indice_ventana:03d}",
                    "bloque": bloque["nombre"],
                    "posicion": posicion,
                    "posicion_en_bloque": indice_ventana,
                    "posicion_oracion_inicial": inicio + 1,
                    "base_offset": base,
                    "oracion": recorte,
                    "texto": recorte,
                    "n_oraciones": fin - inicio,
                    "n_palabras": _palabras(recorte),
                    "solape_anterior": max(0, anterior_fin - inicio),
                    "oraciones": relativas,
                    "contexto_antes": (
                        oraciones[inicio - 1]["texto"] if inicio > 0 else None
                    ),
                    "contexto_despues": (
                        oraciones[fin]["texto"] if fin < len(oraciones) else None
                    ),
                    "titulo": fuente.get("titulo"),
                    "autor": fuente.get("autor"),
                    "anio": fuente.get("anio"),
                    "genero": fuente.get("genero", "literary"),
                    "marco_referencia": fuente.get("marco_referencia", "mixed"),
                    "modo_espacial": fuente.get("modo_espacial", "mixed"),
                    "licencia": fuente.get("licencia"),
                    "url": fuente.get("url"),
                    "control": None,
                }
            )
            anterior_fin = fin
        resumen_bloques.append(
            {
                "bloque": bloque["nombre"],
                "oraciones": len(oraciones),
                "ventanas": len(rangos),
                "inicio": inicio_bloque,
                "fin": bloque["fin"],
            }
        )
    return filas, resumen_bloques


def verificar(
    texto: str, filas: list[dict], ventana: int, bloques: list[dict]
) -> list[str]:
    """Comprueba offsets, tamaño de ventana y cobertura de oraciones."""
    problemas: list[str] = []
    cubiertas: set[tuple[int, int]] = set()
    for fila in filas:
        base = fila["base_offset"]
        recorte = fila["oracion"]
        if texto[base : base + len(recorte)] != recorte:
            problemas.append(f"{fila['doc_id']}: el texto no coincide con su offset")
        if not (1 <= fila["n_oraciones"] <= ventana):
            problemas.append(f"{fila['doc_id']}: {fila['n_oraciones']} oraciones")
        if len(fila["oraciones"]) != fila["n_oraciones"]:
            problemas.append(f"{fila['doc_id']}: lista de oraciones incoherente")
        for oracion in fila["oraciones"]:
            absoluta = (base + oracion["inicio"], base + oracion["fin"])
            if texto[absoluta[0] : absoluta[1]] != oracion["texto"]:
                problemas.append(f"{fila['doc_id']}: oración fuera de offset")
            cubiertas.add(absoluta)
        if fila["contexto_antes"] is not None:
            if fila["contexto_antes"] not in texto:
                problemas.append(f"{fila['doc_id']}: contexto_antes ausente")
        if fila["contexto_despues"] is not None:
            if fila["contexto_despues"] not in texto:
                problemas.append(f"{fila['doc_id']}: contexto_despues ausente")

    esperadas: set[tuple[int, int]] = set()
    for bloque in bloques:
        inicio_bloque = inicio_util(texto, bloque)
        for oracion in dividir_oraciones(
            texto[inicio_bloque : bloque["fin"]], inicio_bloque
        ):
            esperadas.add((oracion["inicio"], oracion["fin"]))
    faltantes = esperadas - cubiertas
    sobrantes = cubiertas - esperadas
    if faltantes:
        problemas.append(f"{len(faltantes)} oraciones sin ventana")
    if sobrantes:
        problemas.append(f"{len(sobrantes)} oraciones no reconocidas en el texto")
    return problemas


def _fuente_desde_args(args: argparse.Namespace) -> dict:
    return {
        "prefijo": args.prefijo,
        "text_id": args.text_id,
        "titulo": args.titulo,
        "autor": args.autor,
        "anio": args.anio,
        "genero": args.genero,
        "marco_referencia": args.marco_referencia,
        "modo_espacial": args.modo_espacial,
        "licencia": args.licencia,
        "url": args.url,
    }


def _escribir_jsonl(ruta: Path, filas: list[dict]) -> None:
    ruta.write_text(
        "\n".join(json.dumps(fila, ensure_ascii=False) for fila in filas) + "\n",
        encoding="utf-8",
    )


def _escribir_csv(ruta: Path, filas: list[dict]) -> None:
    columnas = [
        "doc_id", "text_id", "ventana_id", "bloque", "posicion",
        "posicion_en_bloque", "base_offset", "n_oraciones", "n_palabras",
        "solape_anterior", "oracion", "contexto_antes", "contexto_despues",
    ]
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(filas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Segmenta un texto en ventanas de oraciones con offsets"
    )
    parser.add_argument("--entrada", type=Path, required=True)
    parser.add_argument("--salida-dir", type=Path, required=True)
    parser.add_argument("--ventana", type=int, default=5)
    parser.add_argument("--solape", type=int, default=1)
    parser.add_argument("--prefijo", default="TXT")
    parser.add_argument("--text-id", default=None)
    parser.add_argument("--titulo", default=None)
    parser.add_argument("--autor", default=None)
    parser.add_argument("--anio", type=int, default=None)
    parser.add_argument("--genero", default="literary")
    parser.add_argument("--marco-referencia", default="mixed")
    parser.add_argument("--modo-espacial", default="mixed")
    parser.add_argument("--licencia", default=None)
    parser.add_argument("--url", default=None)
    parser.add_argument("--nombre-canonico", default=None)
    parser.add_argument(
        "--verificar",
        action="store_true",
        help="comprueba offsets y cobertura después de escribir",
    )
    args = parser.parse_args(argv)

    original = args.entrada.read_text(encoding="utf-8-sig")
    texto = canonicalizar(original)
    fuente = _fuente_desde_args(args)
    if not fuente["text_id"]:
        fuente["text_id"] = args.entrada.stem
    filas, bloques = construir_ventanas(texto, args.ventana, args.solape, fuente)

    args.salida_dir.mkdir(parents=True, exist_ok=True)
    nombre_canonico = args.nombre_canonico or f"{args.entrada.stem}_canonico.txt"
    ruta_canonico = args.salida_dir / nombre_canonico
    ruta_canonico.write_text(texto, encoding="utf-8")
    _escribir_jsonl(args.salida_dir / "ventanas.jsonl", filas)
    _escribir_csv(args.salida_dir / "ventanas.csv", filas)

    problemas = verificar(texto, filas, args.ventana, detectar_bloques(texto))
    total_oraciones = sum(bloque["oraciones"] for bloque in bloques)
    resumen = {
        "entrada": str(args.entrada),
        "canonico": str(ruta_canonico),
        "sha256_canonico": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
        "caracteres": len(texto),
        "palabras": _palabras(texto),
        "ventana": args.ventana,
        "solape": args.solape,
        "bloques": bloques,
        "oraciones": total_oraciones,
        "ventanas_total": len(filas),
        "oraciones_por_ventana_media": (
            round(total_oraciones / len(filas), 2) if filas else None
        ),
        "palabras_por_ventana_media": (
            round(sum(f["n_palabras"] for f in filas) / len(filas), 2)
            if filas
            else None
        ),
        "ventanas_cortas": sum(1 for f in filas if f["n_oraciones"] < args.ventana),
        "problemas_verificacion": problemas,
    }
    (args.salida_dir / "resumen.json").write_text(
        json.dumps(resumen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print(
        f"{len(filas)} ventanas de {total_oraciones} oraciones en "
        f"{len(bloques)} bloques; media {resumen['oraciones_por_ventana_media']} "
        f"oraciones y {resumen['palabras_por_ventana_media']} palabras"
    )
    print(f"Canónico: {ruta_canonico}")
    if problemas:
        print(f"Verificación: {len(problemas)} problemas")
        for problema in problemas[:10]:
            print(f"  - {problema}")
        return 1
    print("Verificación: 0 problemas")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
