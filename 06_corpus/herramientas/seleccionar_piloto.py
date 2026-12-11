"""Selecciona las 50 oraciones del piloto y genera el paquete de anotación.

Entradas:
  - piloto/candidatas.jsonl (pool de 763 oraciones de wiki, literario e histórico)
  - piloto/fuentes/sintetico_ficcion.txt (estrato S3, texto propio)

Salidas:
  - piloto/oraciones_piloto.csv / .jsonl
  - piloto/fuentes.csv
  - piloto/calibracion.csv
  - piloto/documentos/P01.txt ... P50.txt
  - piloto/fichas/P01.md ... P50.md
  - registros/seleccion_piloto.md
"""
from __future__ import annotations

import csv
import json
import re
import unicodedata
import urllib.parse
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PILOTO = BASE / "piloto"
FUENTES = PILOTO / "fuentes"
CANDIDATAS = PILOTO / "candidatas.jsonl"
REGISTROS = BASE / "registros"

# Selección fijada tras la revisión manual del pool. Los índices son
# `indice_estrato` en candidatas.jsonl (0-based).
SELECCION = {
    "wiki": [1, 3, 6, 16, 19, 20, 31, 33, 49, 102, 121, 142, 155, 206, 221],
    "literario": [3, 4, 9, 18, 30, 33, 41, 55, 56, 57, 69, 84, 86, 88, 89],
    "historico": [2, 3, 7, 8, 21, 27, 39, 83, 110, 111],
}

# AVISO (2026-12-11, rama Branch-Jean): P01-P06 (textos propios S1 quilpue_mapa_propio y
# vina_mapa_propio) y P31-P38 (textos propios S3) se reemplazaron a mano; ver
# registros/change_log.md. Este script no conoce esos reemplazos: si se ejecuta, vuelve
# a escribir P01-P06 desde wiki_biobio y wiki_geografia_chile, y P31-P38 desde
# sintetico_ficcion.txt.
# Para S3 se selecciona por prefijo textual para que la selección sea
# legible y robusta ante cambios de espaciado.
SELECCION_FICCION = [
    "El camino de Vardhal",
    "A medio camino",
    "Al otro lado del bosque",
    "Los viajeros que llegaban",
    "La ciudad de Alderán",
    "Al oeste del río",
    "Una muralla baja",
    "Cerca de la puerta norte",
    "El reino de Elyria",
    "Los contrabandistas cruzaban",
]

ESTRATOS = [
    ("S1", "wiki", "Geográfico (Wikipedia)"),
    ("S2", "literario", "Literario (Quijote)"),
    ("S3", "ficcion", "Ficción inventada (texto propio)"),
    ("S4", "historico", "Histórico (crónicas de Indias)"),
]

FUENTES_META = {
    "wiki_biobio.txt": {
        "text_id": "wiki_biobio",
        "titulo": "Río Biobío",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/R%C3%ADo_Biob%C3%ADo",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "wiki_geografia_chile.txt": {
        "text_id": "wiki_geografia_chile",
        "titulo": "Geografía de Chile",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/Geograf%C3%ADa_de_Chile",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "wiki_camino_santiago.txt": {
        "text_id": "wiki_camino_santiago",
        "titulo": "Camino de Santiago",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/Camino_de_Santiago",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "wiki_atacama.txt": {
        "text_id": "wiki_atacama",
        "titulo": "Desierto de Atacama",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/Desierto_de_Atacama",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "wiki_andes.txt": {
        "text_id": "wiki_andes",
        "titulo": "Cordillera de los Andes",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/Cordillera_de_los_Andes",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "wiki_delta_nilo.txt": {
        "text_id": "wiki_delta_nilo",
        "titulo": "Delta del Nilo",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/Delta_del_Nilo",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "wiki_amazonas.txt": {
        "text_id": "wiki_amazonas",
        "titulo": "Cuenca del Amazonas",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/Cuenca_del_Amazonas",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "wiki_magallanes.txt": {
        "text_id": "wiki_magallanes",
        "titulo": "Estrecho de Magallanes",
        "autor": "Wikipedia en español",
        "anio": None,
        "genero": "geographic",
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "https://es.wikipedia.org/wiki/Estrecho_de_Magallanes",
        "notas": "Artículo de Wikipedia en español; requiere atribución y compartir igual.",
    },
    "quijote.txt": {
        "text_id": "quijote",
        "titulo": "Don Quijote de la Mancha",
        "autor": "Miguel de Cervantes Saavedra",
        "anio": 1605,
        "genero": "literary",
        "marco_referencia": "mixed",
        "modo_espacial": "mixed",
        "licencia": "Dominio público",
        "url": "https://www.gutenberg.org/ebooks/2000",
        "notas": "Edición de Project Gutenberg; texto de dominio público.",
    },
    "bernal_diaz.txt": {
        "text_id": "bernal_diaz",
        "titulo": "Verdadera historia de los sucesos de la conquista de la Nueva-España (1 de 3)",
        "autor": "Bernal Díaz del Castillo",
        "anio": 1568,
        "genero": "historical",
        "marco_referencia": "mixed",
        "modo_espacial": "mixed",
        "licencia": "Dominio público",
        "url": "https://www.gutenberg.org/ebooks/64945",
        "notas": "Edición de Project Gutenberg; texto de dominio público.",
    },
    "cabeza_de_vaca.txt": {
        "text_id": "cabeza_de_vaca",
        "titulo": "Naufragios",
        "autor": "Alvar Núñez Cabeza de Vaca",
        "anio": 1542,
        "genero": "historical",
        "marco_referencia": "mixed",
        "modo_espacial": "mixed",
        "licencia": "Dominio público",
        "url": "https://www.gutenberg.org/ebooks/11071",
        "notas": "Edición de Project Gutenberg; texto de dominio público.",
    },
    "sintetico_ficcion.txt": {
        "text_id": "sintetico_ficcion",
        "titulo": "Pasajes de Vardhal, Alderán y Elyria",
        "autor": "Proyecto SeminarioMapaLLM",
        "anio": 2026,
        "genero": "fictional",
        "marco_referencia": "mixed",
        "modo_espacial": "mixed",
        "licencia": "CC BY 4.0",
        "url": None,
        "notas": "Texto ficticio escrito para el proyecto; no reproduce obras protegidas.",
    },
}

CALIBRACION = [
    ("C1", "El castillo estaba al norte del río.", "¿`unknown` o `fictional`?", "Clase de lugar"),
    ("C2", "La ciudad se encuentra a orillas del río Biobío.", "¿`adjacent_to` o `externally_connected`?", "Predicado topológico"),
    ("C3", "El camino sube desde el valle hasta el puerto.", "¿Ruta o conexiones?", "Frontera ruta/relación"),
    ("C4", "El protagonista cruzó el bosque.", "¿`cross` o `pass_through`?", "Acción de ruta"),
    ("C5", "No está lejos de la costa.", "¿Se infiere `near`?", "Negación"),
    ("C6", "Quizá al norte del bosque.", "¿Restricción dura o blanda?", "Modalidad"),
    ("C7", "La taberna estaba frente a la iglesia.", "¿`opposite`, `in_front_of` o `facing`?", "Predicado de orientación"),
    ("C8", "La comarca se extiende desde la costa hasta la cordillera.", "¿`between` o dos `adjacent_to`?", "Relación n-aria"),
    ("C9", "A tres días de camino de la capital.", "¿`distance_of` con `travel_time`?", "Distancia"),
    ("C10", "El sol se ponía por el oeste.", "¿Se anota algo?", "Metáfora / no espacial"),
]


def normalizar(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[^\wáéíóúüñ ]+", "", s)
    return re.sub(r"\s+", " ", s).strip()


def palabras(s: str) -> int:
    return len(re.findall(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+", s))


def dividir_oraciones(texto: str) -> list[str]:
    texto = re.sub(r"^===.*===$", "", texto, flags=re.M)
    texto = re.sub(r"^(Texto ficticio|Licencia:|Autor:|No reproduce).*$", "", texto, flags=re.M)
    texto = re.sub(r"\n{2,}", "\n", texto)
    texto = re.sub(r"(?<!\n)\n(?!\n)", " ", texto)
    bruto = re.split(r"(?<=[.!?…])\s+(?=[¿¡\"«'A-ZÁÉÍÓÚÑÜ])", texto)
    return [" ".join(p.split()) for p in bruto if p.strip()]


def cargar_candidatas() -> dict[tuple[str, int], dict]:
    filas = [
        json.loads(linea)
        for linea in CANDIDATAS.read_text(encoding="utf-8").splitlines()
        if linea.strip()
    ]
    return {(f["estrato"], f["indice_estrato"]): f for f in filas}


def construir_registros() -> list[dict]:
    candidatas = cargar_candidatas()
    registros: list[dict] = []
    contador = 0

    for codigo, estrato, nombre in ESTRATOS:
        if estrato == "ficcion":
            texto = (FUENTES / "sintetico_ficcion.txt").read_text(encoding="utf-8")
            oraciones = dividir_oraciones(texto)
            for prefijo in SELECCION_FICCION:
                coincidencias = [i for i, o in enumerate(oraciones) if o.startswith(prefijo)]
                if len(coincidencias) != 1:
                    raise SystemExit(f"prefijo S3 no único: {prefijo!r} ({len(coincidencias)} coincidencias)")
                i = coincidencias[0]
                oracion = oraciones[i]
                contador += 1
                registros.append(
                    {
                        "oracion_id": f"P{contador:02d}",
                        "doc_id": f"P{contador:02d}",
                        "estrato": codigo,
                        "estrato_nombre": nombre,
                        "fuente": "sintetico_ficcion.txt",
                        "oracion": oracion,
                        "palabras": palabras(oracion),
                        "contexto_antes": oraciones[i - 1] if i > 0 else "",
                        "contexto_despues": oraciones[i + 1] if i + 1 < len(oraciones) else "",
                    }
                )
            continue

        for indice in SELECCION[estrato]:
            fila = candidatas.get((estrato, indice))
            if fila is None:
                raise SystemExit(f"no existe la candidata {estrato}-{indice}")
            contador += 1
            registros.append(
                {
                    "oracion_id": f"P{contador:02d}",
                    "doc_id": f"P{contador:02d}",
                    "estrato": codigo,
                    "estrato_nombre": nombre,
                    "fuente": fila["fuente"],
                    "oracion": fila["oracion"],
                    "palabras": fila["palabras"],
                    "contexto_antes": fila.get("contexto_antes", ""),
                    "contexto_despues": fila.get("contexto_despues", ""),
                }
            )

    if len(registros) != 50:
        raise SystemExit(f"se esperaban 50 oraciones, hay {len(registros)}")
    return registros


def enriquecer(registros: list[dict]) -> list[dict]:
    salida = []
    for r in registros:
        meta = FUENTES_META[r["fuente"]]
        salida.append(
            {
                **r,
                "text_id": meta["text_id"],
                "titulo": meta["titulo"],
                "autor": meta["autor"],
                "anio": meta["anio"],
                "genero": meta["genero"],
                "marco_referencia": meta["marco_referencia"],
                "modo_espacial": meta["modo_espacial"],
                "licencia": meta["licencia"],
                "url": meta["url"],
            }
        )
    return salida


def escribir_csv(ruta: Path, filas: list[dict], campos: list[str]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(filas)


def escribir_documentos(registros: list[dict]) -> None:
    docs = PILOTO / "documentos"
    fichas = PILOTO / "fichas"
    docs.mkdir(exist_ok=True)
    fichas.mkdir(exist_ok=True)
    for r in registros:
        (docs / f"{r['doc_id']}.txt").write_text(r["oracion"] + "\n", encoding="utf-8")
        url = r["url"] or "—"
        ficha = f"""# {r['oracion_id']}

**Estrato:** {r['estrato']} — {r['estrato_nombre']}
**Fuente:** {r['titulo']} — {r['autor']}
**Licencia:** {r['licencia']}
**URL:** {url}
**Palabras:** {r['palabras']}

## Contexto anterior

{r['contexto_antes'] or '—'}

## Oración que se anota

> {r['oracion']}

## Contexto siguiente

{r['contexto_despues'] or '—'}

## Recordatorio

- Anotar solo lo que el texto dice, no lo que se sabe del mundo.
- Toda entidad, relación y paso de ruta necesita evidencia.
- Los offsets del JSON son code points Unicode.
- Consultar `04_diseno/Guia_Anotacion.md` y `04_diseno/Esquema_Anotacion_v0.2.md`.
"""
        (fichas / f"{r['doc_id']}.md").write_text(ficha, encoding="utf-8")


def escribir_registro(registros: list[dict]) -> None:
    REGISTROS.mkdir(exist_ok=True)
    lineas = [
        "# Selección del piloto",
        "",
        "Selección fijada a partir del pool de 763 oraciones candidatas y del texto",
        "ficticio propio. La selección es determinista: los índices se refieren a",
        "`indice_estrato` en `06_corpus/piloto/candidatas.jsonl` y, para S3, a prefijos",
        "textuales del archivo `sintetico_ficcion.txt`.",
        "",
        "| ID | Estrato | Fuente | Palabras | Oración |",
        "|---|---|---|---|---|",
    ]
    for r in registros:
        oracion = r["oracion"].replace("|", "\\|")
        lineas.append(
            f"| {r['oracion_id']} | {r['estrato']} | {r['fuente']} | {r['palabras']} | {oracion} |"
        )
    lineas += [
        "",
        "## Criterios de selección",
        "",
        "- Cobertura de fenómenos: dirección cardinal y relativa, topología,",
        "  distancia, orientación, conectividad, rutas, deixis, negación y modalidad.",
        "- Variedad de géneros: geográfico, literario, histórico y ficción inventada.",
        "- Longitud controlada: entre 15 y 80 palabras, con excepciones justificadas",
        "  por la riqueza espacial de la oración.",
        "- Evitar oraciones duplicadas o casi duplicadas.",
        "- No se seleccionan oraciones que solo contengan una mención aislada sin",
        "  relación espacial anotable, salvo que cubran un fenómeno de interés.",
        "",
        "## Distribución",
        "",
        "| Estrato | Descripción | Oraciones |",
        "|---|---|---|",
        "| S1 | Geográfico (Wikipedia) | 15 |",
        "| S2 | Literario (Quijote) | 15 |",
        "| S3 | Ficción inventada (texto propio) | 10 |",
        "| S4 | Histórico (crónicas de Indias) | 10 |",
        "| **Total** | | **50** |",
        "",
    ]
    (REGISTROS / "seleccion_piloto.md").write_text("\n".join(lineas), encoding="utf-8")


def main() -> None:
    registros = enriquecer(construir_registros())

    campos = [
        "oracion_id", "doc_id", "estrato", "estrato_nombre", "fuente", "text_id",
        "titulo", "autor", "anio", "genero", "marco_referencia", "modo_espacial",
        "licencia", "url", "texto", "contexto_antes", "contexto_despues", "palabras",
    ]
    filas = [{**r, "texto": r["oracion"]} for r in registros]
    escribir_csv(PILOTO / "oraciones_piloto.csv", filas, campos)

    with (PILOTO / "oraciones_piloto.jsonl").open("w", encoding="utf-8") as f:
        for r in registros:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    fuentes = []
    for archivo, meta in FUENTES_META.items():
        fuentes.append({**meta, "archivo": archivo})
    escribir_csv(
        PILOTO / "fuentes.csv",
        fuentes,
        ["text_id", "titulo", "autor", "anio", "genero", "marco_referencia",
         "modo_espacial", "licencia", "url", "archivo", "notas"],
    )

    escribir_csv(
        PILOTO / "calibracion.csv",
        [{"caso": c, "texto": t, "punto_decision": p, "fenomeno": f} for c, t, p, f in CALIBRACION],
        ["caso", "texto", "punto_decision", "fenomeno"],
    )

    escribir_documentos(registros)
    escribir_registro(registros)

    print(f"oraciones: {len(registros)}")
    for codigo, _, _ in ESTRATOS:
        print(f"  {codigo}: {sum(1 for r in registros if r['estrato'] == codigo)}")
    print(f"documentos: {PILOTO / 'documentos'}")
    print(f"fichas: {PILOTO / 'fichas'}")
    print(f"CSV: {PILOTO / 'oraciones_piloto.csv'}")


if __name__ == "__main__":
    main()
