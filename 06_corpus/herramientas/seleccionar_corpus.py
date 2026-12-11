"""Selecciona provisionalmente las oraciones de desarrollo y test de la ampliación.

La selección es determinista y no anota nada: solo elige oraciones candidatas y
genera documentos, fichas y una hoja de revisión. Las fuentes del piloto no se
vuelven a muestrear; sus 50 oraciones se incorporan al listado combinado
`corpus_500.csv` como referencia.

Reglas de selección:

- Se respetan las cuotas por estrato y partición de `cuotas.csv`.
- No se repite una oración (comparación por texto normalizado).
- Se priorizan las candidatas `fuerte` (relación espacial explícita). Las
  `debil` solo se usan como relleno si las fuertes no cubren la cuota, y se
  informa cuántas entraron.
- Se reparte la selección entre fenómenos espaciales en round-robin.
- Se limita la proporción de oraciones de un mismo texto (`--max-por-texto`).
  Si el pool no alcanza, se completa la cuota sin tope y se informa.
- Si una partición no tiene candidatas suficientes, se selecciona lo disponible
  y se registra el déficit; la selección queda marcada como provisional.

Salidas en `06_corpus/ampliacion/seleccion/`:
  - `oraciones_ampliacion.csv` / `.jsonl`
  - `documentos/`, `fichas/`
  - `revision.csv` (se sobrescribe; tras revisar, usar `aplicar_revision.py`)
  - `seleccion.md`
  - `corpus_500.csv` (piloto + ampliación)

Uso:
  python seleccionar_corpus.py [--max-por-texto 0.30] [--limite N]
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import corpus_comun as comun

SALIDA = comun.AMPLIACION / "seleccion"

# AVISO (2026-12-11, rama Branch-Jean): D001-D024 (textos propios S1 quilpue_mapa_propio y
# vina_mapa_propio) y D091-D108 (textos propios S3 quilpue_propio y camaras_propio) se
# reemplazaron a mano; ver registros/change_log.md. Si este script se vuelve a ejecutar,
# esas posiciones vuelven a la selección automática.
CAMPOS_SELECCION = [
    "oracion_id", "doc_id", "origen", "particion", "estrato", "estrato_nombre",
    "fuente", "text_id", "obra_id", "grupo_fuga", "titulo", "autor", "anio",
    "genero", "marco_referencia", "modo_espacial", "licencia", "url", "texto",
    "contexto_antes", "contexto_despues", "palabras", "fenomeno", "calidad",
    "anclaje",
]
CAMPOS_REVISION = [
    "doc_id", "particion", "estrato", "text_id", "fenomeno", "calidad",
    "anclaje", "palabras", "texto", "revisado", "decision", "notas",
]

NOMBRES_ESTRATO = {
    "S1": "Geográfico (Wikipedia)",
    "S2": "Literario clásico",
    "S3": "Ficción inventada (texto propio)",
    "S4": "Histórico (crónicas y viajes)",
}
ORDEN_FENOMENOS = [
    "direccion", "distancia", "orientacion", "topologia", "ruta",
    "conectividad", "otro",
]
NOMBRADOS = [f for f in ORDEN_FENOMENOS if f != "otro"]


def clave_texto(fila: dict) -> str:
    return comun.normalizar(fila.get("oracion") or fila.get("texto") or "")


def cargar_particiones(ruta: Path) -> dict[str, str]:
    """Devuelve grupo_fuga -> particion."""
    return {fila["grupo_fuga"]: fila["particion"] for fila in comun.leer_csv(ruta)}


def elegibles(
    candidatas: list[dict], particiones: dict[str, str]
) -> dict[tuple[str, str], list[dict]]:
    """Filtra las candidatas de grupos asignados a dev o test."""
    por_particion: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for fila in candidatas:
        particion = particiones.get(fila["grupo_fuga"])
        if particion not in {"dev", "test"}:
            continue
        if not fila.get("oracion"):
            continue
        por_particion[(fila["estrato"], particion)].append(fila)
    return por_particion


def _calidad(fila: dict) -> str:
    """Devuelve `fuerte` o `debil`; tolera candidatas sin el campo."""
    if fila.get("calidad"):
        return fila["calidad"]
    return "fuerte" if comun.SPATIAL_FUERTE.search(fila["oracion"]) else "debil"


def _anclaje(fila: dict) -> str:
    """Devuelve `concreto` o `sin_anclaje`; tolera candidatas sin el campo."""
    if fila.get("anclaje"):
        return fila["anclaje"]
    return comun.anclaje(fila["oracion"])


def _fenomeno(fila: dict) -> str:
    """Devuelve el fenómeno de la candidata; lo calcula si falta."""
    return fila.get("fenomeno") or comun.fenomeno(fila.get("oracion") or fila.get("texto") or "")


def _agrupar(filas: list[dict]) -> dict[str, list[dict]]:
    por_fenomeno: dict[str, list[dict]] = defaultdict(list)
    for fila in filas:
        fenomeno = _fenomeno(fila)
        por_fenomeno[fenomeno].append(fila)
    for lista in por_fenomeno.values():
        lista.sort(key=lambda f: (f["text_id"], f.get("indice_texto", 0), f["oracion"]))
    return por_fenomeno


def _ronda(
    por_fenomeno: dict[str, list[dict]],
    seleccion: list[dict],
    usados: set[int],
    conteo_texto: Counter,
    tope: int | None,
    cuota: int,
    orden: list[str] | None = None,
) -> None:
    """Añade oraciones en round-robin por fenómeno hasta la cuota.

    Con `tope=None` no se limita el número de oraciones por texto. `orden`
    restringe y ordena los fenómenos que participan en la ronda; por defecto
    se usan todos los de `ORDEN_FENOMENOS`.
    """
    orden = orden if orden is not None else ORDEN_FENOMENOS
    punteros = {fenomeno: 0 for fenomeno in por_fenomeno}
    while len(seleccion) < cuota:
        progreso = False
        for fenomeno in orden:
            lista = por_fenomeno.get(fenomeno)
            if not lista:
                continue
            while punteros[fenomeno] < len(lista):
                fila = lista[punteros[fenomeno]]
                punteros[fenomeno] += 1
                if id(fila) in usados:
                    continue
                if tope is not None and conteo_texto[fila["text_id"]] >= tope:
                    continue
                seleccion.append(fila)
                usados.add(id(fila))
                conteo_texto[fila["text_id"]] += 1
                progreso = True
                break
            if len(seleccion) >= cuota:
                break
        if not progreso:
            break


def seleccionar(
    candidatas: list[dict],
    cuota: int,
    max_por_texto: float,
    textos_usados: set[str] | None = None,
) -> tuple[list[dict], list[str]]:
    """Selecciona hasta `cuota` oraciones con diversidad de fenómenos y textos.

    Orden de prioridad: fuerte con anclaje concreto, fuerte sin anclaje,
    débil con anclaje y débil sin anclaje. Dentro de cada grupo se agota
    primero el tope por texto y después se relaja; solo entonces se pasa al
    grupo siguiente. En cada grupo se reparte la selección entre los seis
    fenómenos nombrados y `otro` queda como último recurso.
    """
    avisos: list[str] = []
    if cuota <= 0:
        return [], avisos

    textos_usados = textos_usados if textos_usados is not None else set()
    vistos: set[str] = set()
    unicas: list[dict] = []
    for fila in candidatas:
        clave = clave_texto(fila)
        if not clave or clave in vistos or clave in textos_usados:
            continue
        vistos.add(clave)
        unicas.append(fila)

    tope = max(1, int(round(cuota * max_por_texto)))
    conteo_texto: Counter = Counter()
    seleccion: list[dict] = []
    usados: set[int] = set()
    tope_relajado = False

    grupos = [
        ("fuerte", "concreto"),
        ("fuerte", "sin_anclaje"),
        ("debil", "concreto"),
        ("debil", "sin_anclaje"),
    ]
    for calidad, anclaje in grupos:
        subconjunto = [
            f for f in unicas
            if _calidad(f) == calidad and _anclaje(f) == anclaje
        ]
        if not subconjunto:
            continue
        agrupado = _agrupar(subconjunto)
        _ronda(agrupado, seleccion, usados, conteo_texto, tope, cuota, NOMBRADOS)
        if len(seleccion) < cuota:
            antes = len(seleccion)
            _ronda(agrupado, seleccion, usados, conteo_texto, None, cuota, NOMBRADOS)
            tope_relajado = tope_relajado or len(seleccion) > antes
        if len(seleccion) < cuota:
            antes = len(seleccion)
            _ronda(agrupado, seleccion, usados, conteo_texto, tope, cuota, ["otro"])
            _ronda(agrupado, seleccion, usados, conteo_texto, None, cuota, ["otro"])
            tope_relajado = tope_relajado or len(seleccion) > antes
        if len(seleccion) >= cuota:
            break

    debiles_elegidas = sum(1 for f in seleccion if _calidad(f) != "fuerte")
    sin_anclaje_elegidas = sum(1 for f in seleccion if _anclaje(f) == "sin_anclaje")
    otro_elegidas = sum(1 for f in seleccion if _fenomeno(f) == "otro")
    if tope_relajado:
        avisos.append(
            f"se relajó el tope de {tope} oraciones por texto para completar "
            f"la cuota de {cuota}"
        )
    if debiles_elegidas:
        avisos.append(
            f"entraron {debiles_elegidas} oraciones débiles como relleno: no hay "
            f"suficientes candidatas fuertes para la cuota de {cuota}"
        )
    if sin_anclaje_elegidas:
        avisos.append(
            f"entraron {sin_anclaje_elegidas} oraciones sin anclaje léxico: no hay "
            f"suficientes candidatas con lugar o nombre propio para la cuota de {cuota}"
        )
    if otro_elegidas:
        avisos.append(
            f"entraron {otro_elegidas} oraciones sin fenómeno nombrado («otro»): "
            f"los seis fenómenos espaciales no cubren la cuota de {cuota}"
        )

    if len(seleccion) < cuota:
        avisos.append(
            f"solo hay {len(seleccion)} candidatas elegibles para una cuota de {cuota}"
        )
    if seleccion:
        proporcion_otro = otro_elegidas / len(seleccion)
        if proporcion_otro > 0.5:
            avisos.append(
                f"{proporcion_otro:.0%} de la selección queda en el fenómeno «otro»"
            )
    return seleccion, avisos


def enriquecer(fila: dict, fuente: dict) -> dict:
    return {
        "origen": "ampliacion",
        "particion": fila.get("particion") or "",
        "estrato": fila["estrato"],
        "estrato_nombre": NOMBRES_ESTRATO[fila["estrato"]],
        "fuente": Path(fuente["ruta"]).name,
        "text_id": fila["text_id"],
        "obra_id": fila.get("obra_id", fila["text_id"]),
        "grupo_fuga": fila["grupo_fuga"],
        "titulo": fuente["titulo"],
        "autor": fuente["autor"],
        "anio": fuente["anio"],
        "genero": fuente["genero"],
        "marco_referencia": fuente.get("marco_referencia", ""),
        "modo_espacial": fuente.get("modo_espacial", ""),
        "licencia": fuente["licencia"],
        "url": fuente["url"],
        "texto": fila["oracion"],
        "contexto_antes": fila.get("contexto_antes", ""),
        "contexto_despues": fila.get("contexto_despues", ""),
        "palabras": fila.get("palabras") or comun.palabras(fila["oracion"]),
        "fenomeno": _fenomeno(fila),
        "calidad": _calidad(fila),
        "anclaje": _anclaje(fila),
    }


def escribir_documentos(filas: list[dict], salida: Path = SALIDA) -> None:
    documentos = salida / "documentos"
    fichas = salida / "fichas"
    documentos.mkdir(parents=True, exist_ok=True)
    fichas.mkdir(parents=True, exist_ok=True)
    for fila in filas:
        (documentos / f"{fila['doc_id']}.txt").write_text(
            fila["texto"] + "\n", encoding="utf-8"
        )
        url = fila["url"] or "—"
        ficha = f"""# {fila['oracion_id']}

**Partición:** {fila['particion']}
**Estrato:** {fila['estrato']} — {fila['estrato_nombre']}
**Fuente:** {fila['titulo']} — {fila['autor']}
**Licencia:** {fila['licencia']}
**URL:** {url}
**Palabras:** {fila['palabras']}
**Fenómeno:** {fila['fenomeno']}
**Calidad:** {fila['calidad']}
**Anclaje:** {fila['anclaje']}

## Contexto anterior

{fila['contexto_antes'] or '—'}

## Oración que se anota

> {fila['texto']}

## Contexto siguiente

{fila['contexto_despues'] or '—'}

## Recordatorio

- Anotar solo lo que el texto dice, no lo que se sabe del mundo.
- Toda entidad, relación y paso de ruta necesita evidencia.
- Los offsets del JSON son code points Unicode.
- Consultar `04_diseno/Guia_Anotacion.md` y `04_diseno/Esquema_Anotacion_v0.2.md`.
"""
        (fichas / f"{fila['doc_id']}.md").write_text(ficha, encoding="utf-8")


def escribir_revision(filas: list[dict], salida: Path = SALIDA) -> None:
    revision = [
        {
            "doc_id": fila["doc_id"],
            "particion": fila["particion"],
            "estrato": fila["estrato"],
            "text_id": fila["text_id"],
            "fenomeno": fila["fenomeno"],
            "calidad": fila["calidad"],
            "anclaje": fila["anclaje"],
            "palabras": fila["palabras"],
            "texto": fila["texto"],
            "revisado": "no",
            "decision": "pendiente",
            "notas": "",
        }
        for fila in filas
    ]
    comun.escribir_csv(salida / "revision.csv", revision, CAMPOS_REVISION)


def escribir_resumen(
    filas: list[dict],
    cuotas: dict[str, dict],
    avisos: dict[tuple[str, str], list[str]],
    max_por_texto: float,
    salida: Path = SALIDA,
) -> None:
    lineas = [
        "# Selección provisional de la ampliación",
        "",
        "Selección determinista y **sin anotar**. Las oraciones se eligen del pool",
        "de candidatas según las particiones fijadas en `particiones.csv`. El",
        "listado combinado `corpus_500.csv` añade las 50 oraciones del piloto.",
        "",
        f"Tope por texto: {max_por_texto:.0%} de la cuota de la partición.",
        "",
        "La selección prioriza candidatas `fuerte` con `anclaje=concreto`. Las",
        "débiles o sin anclaje solo se usan como relleno y se informan en los avisos.",
        "Dentro de cada grupo, el round-robin reparte la cuota entre los seis",
        "fenómenos espaciales nombrados; `otro` queda como último recurso.",
        "",
        "| Estrato | Partición | Cuota | Seleccionadas | Fuertes | Débiles | Con anclaje | Déficit | Fenómenos | Textos |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|---:|",
    ]
    for estrato in comun.ESTRATOS:
        for particion in ("dev", "test"):
            subconjunto = [
                f for f in filas if f["estrato"] == estrato and f["particion"] == particion
            ]
            cuota = cuotas[estrato][particion]
            fuertes = sum(1 for f in subconjunto if f["calidad"] == "fuerte")
            ancladas = sum(1 for f in subconjunto if f["anclaje"] == "concreto")
            fenomenos = Counter(f["fenomeno"] for f in subconjunto)
            detalle = ", ".join(f"{k}: {v}" for k, v in sorted(fenomenos.items()))
            lineas.append(
                f"| {estrato} | {particion} | {cuota} | {len(subconjunto)} | "
                f"{fuertes} | {len(subconjunto) - fuertes} | {ancladas} | "
                f"{max(0, cuota - len(subconjunto))} | {detalle or '—'} | "
                f"{len({f['text_id'] for f in subconjunto})} |"
            )

    lineas += ["", "## Avisos", ""]
    todos = [aviso for lista in avisos.values() for aviso in lista]
    lineas += [f"- {aviso}" for aviso in todos] if todos else ["- Ninguno."]
    lineas += [
        "",
        "## Carácter provisional",
        "",
        "La selección no es el corpus definitivo. Antes de anotar hay que:",
        "",
        "1. Revisar `revision.csv`: el filtro léxico no distingue metáforas ni",
        "   apellidos de topónimos.",
        "2. Sustituir las oraciones sin contenido espacial claro.",
        "3. Congelar el corpus solo después de cerrar el piloto y su adjudicación.",
        "",
    ]
    (salida / "seleccion.md").write_text("\n".join(lineas), encoding="utf-8")


def escribir_corpus_500(
    filas: list[dict],
    pilotos: list[dict] | None = None,
    salida: Path = SALIDA,
) -> None:
    if pilotos is None:
        pilotos = comun.leer_csv(comun.PILOTO / "oraciones_piloto.csv")
    combinado = []
    for fila in pilotos:
        combinado.append(
            {
                "origen": "piloto",
                "particion": "piloto",
                "estrato": fila["estrato"],
                "doc_id": fila["doc_id"],
                "text_id": fila["text_id"],
                "texto": fila["texto"],
                "palabras": fila["palabras"],
                "fenomeno": "",
                "calidad": "",
                "anclaje": "",
            }
        )
    for fila in filas:
        combinado.append(
            {
                "origen": "ampliacion",
                "particion": fila["particion"],
                "estrato": fila["estrato"],
                "doc_id": fila["doc_id"],
                "text_id": fila["text_id"],
                "texto": fila["texto"],
                "palabras": fila["palabras"],
                "fenomeno": fila["fenomeno"],
                "calidad": fila["calidad"],
                "anclaje": fila["anclaje"],
            }
        )
    comun.escribir_csv(
        salida / "corpus_500.csv",
        combinado,
        ["origen", "particion", "estrato", "doc_id", "text_id", "texto", "palabras", "fenomeno", "calidad", "anclaje"],
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Selecciona provisionalmente dev y test")
    parser.add_argument("--fuentes", type=Path, default=comun.AMPLIACION / "fuentes.csv")
    parser.add_argument("--candidatas", type=Path, default=comun.AMPLIACION / "candidatas.jsonl")
    parser.add_argument("--particiones", type=Path, default=comun.AMPLIACION / "particiones.csv")
    parser.add_argument("--cuotas", type=Path, default=comun.AMPLIACION / "cuotas.csv")
    parser.add_argument("--salida", type=Path, default=SALIDA)
    parser.add_argument("--pilotos", type=Path, default=comun.PILOTO / "oraciones_piloto.csv")
    parser.add_argument("--max-por-texto", type=float, default=0.30)
    parser.add_argument("--limite", type=int, default=None,
                        help="máximo de oraciones por partición (pruebas)")
    args = parser.parse_args()

    fuentes = {fila["text_id"]: fila for fila in comun.leer_csv(args.fuentes)}
    candidatas = comun.leer_jsonl(args.candidatas) if args.candidatas.exists() else []
    particiones = cargar_particiones(args.particiones)
    cuotas = comun.leer_cuotas(args.cuotas)

    por_particion = elegibles(candidatas, particiones)
    seleccion: list[dict] = []
    avisos: dict[tuple[str, str], list[str]] = {}
    textos_usados: set[str] = set()

    for estrato in comun.ESTRATOS:
        for particion in ("dev", "test"):
            cuota = cuotas[estrato][particion]
            if args.limite is not None:
                cuota = min(cuota, args.limite)
            elegidas, avisos_particion = seleccionar(
                por_particion.get((estrato, particion), []),
                cuota,
                args.max_por_texto,
                textos_usados,
            )
            for fila in elegidas:
                textos_usados.add(clave_texto(fila))
                fila["particion"] = particion
            seleccion.extend(elegidas)
            avisos[(estrato, particion)] = avisos_particion

    # Orden estable por partición, estrato y texto antes de asignar IDs.
    seleccion.sort(
        key=lambda f: (f["particion"], f["estrato"], f["text_id"], f.get("indice_texto", 0))
    )
    contadores: Counter = Counter()
    filas: list[dict] = []
    for fila in seleccion:
        particion = fila["particion"]
        contadores[particion] += 1
        prefijo = "D" if particion == "dev" else "T"
        doc_id = f"{prefijo}{contadores[particion]:03d}"
        enriquecida = enriquecer(fila, fuentes[fila["text_id"]])
        enriquecida["oracion_id"] = doc_id
        enriquecida["doc_id"] = doc_id
        filas.append(enriquecida)

    args.salida.mkdir(parents=True, exist_ok=True)
    comun.escribir_csv(args.salida / "oraciones_ampliacion.csv", filas, CAMPOS_SELECCION)
    comun.escribir_jsonl(args.salida / "oraciones_ampliacion.jsonl", filas)
    escribir_documentos(filas, args.salida)
    escribir_revision(filas, args.salida)
    escribir_resumen(filas, cuotas, avisos, args.max_por_texto, args.salida)
    pilotos = comun.leer_csv(args.pilotos) if args.pilotos.exists() else []
    escribir_corpus_500(filas, pilotos, args.salida)

    print(f"seleccionadas: {len(filas)} -> {args.salida}")
    for estrato in comun.ESTRATOS:
        for particion in ("dev", "test"):
            cantidad = sum(
                1 for f in filas if f["estrato"] == estrato and f["particion"] == particion
            )
            print(
                f"  {estrato}/{particion}: {cantidad}/{cuotas[estrato][particion]}"
            )
    for clave, lista in avisos.items():
        for aviso in lista:
            print(f"  [aviso] {clave[0]}/{clave[1]}: {aviso}")

    if not filas:
        print(
            "No hay candidatas: descarga las fuentes pendientes y escribe los textos S3.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
