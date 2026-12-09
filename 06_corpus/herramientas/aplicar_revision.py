"""Aplica las decisiones de la revisión humana a la selección provisional.

La revisión se hace a mano en `seleccion/revision.csv`. Este script traduce esas
decisiones a la selección, sin anotar nada y sin reasignar los `doc_id` ya
revisados:

  - `pendiente`: la oración se conserva y sigue sin revisar.
  - `anotar`: la oración se conserva y queda aceptada.
  - `excluir`: la oración se retira y no se reemplaza.
  - `sustituir`: la oración se retira y se busca un reemplazo en el pool, con el
    mismo estrato y partición, priorizando el mismo fenómeno y la misma calidad.

Los reemplazos reciben un `doc_id` nuevo al final de su partición, de modo que
los identificadores ya revisados no cambian. Las decisiones de las oraciones que
se conservan se mantienen. Si no hay reemplazo disponible, la plaza queda
vacante y se informa del déficit.

Uso:
  python aplicar_revision.py [--simular] [--max-por-texto 0.30]

El código de salida es 0 si la revisión es válida (aunque falten reemplazos) y 1
si la hoja de revisión no coincide con la selección o tiene decisiones
desconocidas.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import corpus_comun as comun
import priorizar_revision as pr
import seleccionar_corpus as sel

SALIDA = comun.AMPLIACION / "seleccion"
DECISIONES = {"pendiente", "anotar", "excluir", "sustituir"}
GRUPOS = [
    ("fuerte", "concreto"),
    ("fuerte", "sin_anclaje"),
    ("debil", "concreto"),
    ("debil", "sin_anclaje"),
]


class ErrorRevision(ValueError):
    """La hoja de revisión no se puede aplicar."""


def _validar(seleccion: list[dict], revision: list[dict]) -> None:
    ids_seleccion = [fila["doc_id"] for fila in seleccion]
    ids_revision = [fila["doc_id"] for fila in revision]
    if ids_seleccion != ids_revision:
        faltan = sorted(set(ids_seleccion) - set(ids_revision))
        sobran = sorted(set(ids_revision) - set(ids_seleccion))
        detalle = []
        if faltan:
            detalle.append(f"faltan {faltan[:5]}")
        if sobran:
            detalle.append(f"sobran {sobran[:5]}")
        if not detalle:
            detalle.append("el orden no coincide")
        raise ErrorRevision(
            "revision.csv no coincide con la selección: " + ", ".join(detalle)
        )

    por_id = {fila["doc_id"]: fila for fila in seleccion}
    for fila in revision:
        decision = fila.get("decision", "")
        if decision not in DECISIONES:
            raise ErrorRevision(
                f"{fila['doc_id']}: decisión desconocida {decision!r}; "
                f"se esperaba una de {sorted(DECISIONES)}"
            )
        esperado = por_id[fila["doc_id"]]["texto"]
        if fila.get("texto", "") != esperado:
            raise ErrorRevision(
                f"{fila['doc_id']}: el texto de revision.csv no coincide con la "
                f"selección; ¿se regeneró la selección sin conservar la revisión?"
            )


def _siguiente_id(usados: set[str], particion: str, contadores: Counter) -> str:
    """Devuelve un doc_id nuevo al final de la partición."""
    prefijo = "D" if particion == "dev" else "T"
    if prefijo not in contadores:
        numeros = [
            int(doc_id[1:])
            for doc_id in usados
            if doc_id.startswith(prefijo) and doc_id[1:].isdigit()
        ]
        contadores[prefijo] = max(numeros, default=0)
    contadores[prefijo] += 1
    return f"{prefijo}{contadores[prefijo]:03d}"


def _prioridad(fila: dict) -> str:
    """Prioridad de revisión de una candidata (alta, media o baja).

    Memoriza el resultado en la propia candidata para no repetir las reglas
    léxicas en cada ordenación.
    """
    if "_prioridad_revision" in fila:
        return fila["_prioridad_revision"]
    motivos = pr._motivos(fila.get("oracion", ""))
    if "apellido" in motivos or "lejos_de" in motivos:
        prioridad = "alta"
    elif motivos:
        prioridad = "media"
    else:
        prioridad = "baja"
    fila["_prioridad_revision"] = prioridad
    return prioridad


def _candidatos_ordenados(
    pool: list[dict],
    fenomeno: str,
    conteo_texto: Counter,
    tope: int | None,
    textos_prohibidos: set[str],
) -> list[dict]:
    """Filtra y ordena candidatos del pool para un reemplazo.

    Se descartan las candidatas de prioridad alta (apellido tras cargo o
    «lejos de» con infinitivo): sustituir una oración dudosa por otra que la
    heurística ya marca como dudosa no mejora la selección. Las de prioridad
    media se aceptan, pero después de las no marcadas.
    """
    validos = [
        fila
        for fila in pool
        if sel.clave_texto(fila) not in textos_prohibidos
        and (tope is None or conteo_texto[fila["text_id"]] < tope)
        and _prioridad(fila) != "alta"
    ]
    mismos = [f for f in validos if sel._fenomeno(f) == fenomeno]
    otros = [
        f for f in validos
        if sel._fenomeno(f) != fenomeno and sel._fenomeno(f) in sel.NOMBRADOS
    ]
    resto = [f for f in validos if sel._fenomeno(f) not in sel.NOMBRADOS]
    rango = {"baja": 0, "media": 1}

    def clave(fila: dict) -> tuple:
        return (
            rango[_prioridad(fila)],
            fila["text_id"],
            fila.get("indice_texto", 0),
            fila["oracion"],
        )

    return sorted(mismos, key=clave) + sorted(otros, key=clave) + sorted(resto, key=clave)


def _elegir_reemplazo(
    pool: list[dict],
    fenomeno: str,
    conteo_texto: Counter,
    tope: int,
    textos_prohibidos: set[str],
) -> tuple[dict | None, bool]:
    """Elige un reemplazo; devuelve la candidata y si se relajó el tope."""
    orden = _candidatos_ordenados(pool, fenomeno, conteo_texto, tope, textos_prohibidos)
    for calidad, anclaje in GRUPOS:
        for fila in orden:
            if sel._calidad(fila) == calidad and sel._anclaje(fila) == anclaje:
                return fila, False

    orden = _candidatos_ordenados(pool, fenomeno, conteo_texto, None, textos_prohibidos)
    for calidad, anclaje in GRUPOS:
        for fila in orden:
            if sel._calidad(fila) == calidad and sel._anclaje(fila) == anclaje:
                return fila, True
    return None, False


def aplicar(
    seleccion: list[dict],
    revision: list[dict],
    candidatas: list[dict],
    particiones: dict[str, str],
    fuentes: dict[str, dict],
    cuotas: dict[str, dict],
    max_por_texto: float = 0.30,
    salida: Path | None = SALIDA,
) -> tuple[list[dict], dict]:
    """Aplica la revisión y, si `salida` no es None, reescribe los artefactos."""
    _validar(seleccion, revision)

    decisiones = {fila["doc_id"]: fila for fila in revision}
    conservar = [
        fila for fila in seleccion
        if decisiones[fila["doc_id"]]["decision"] not in {"excluir", "sustituir"}
    ]
    retiradas = [
        fila for fila in seleccion
        if decisiones[fila["doc_id"]]["decision"] in {"excluir", "sustituir"}
    ]
    a_sustituir = [
        fila for fila in retiradas
        if decisiones[fila["doc_id"]]["decision"] == "sustituir"
    ]

    textos_prohibidos = {sel.clave_texto(fila) for fila in seleccion}
    conteo_texto: Counter = Counter(fila["text_id"] for fila in conservar)
    por_particion = sel.elegibles(candidatas, particiones)

    informe: dict = {
        "conservadas": len(conservar),
        "excluidas": [],
        "sustituidas": [],
        "sin_reemplazo": [],
        "tope_relajado": [],
        "avisos": defaultdict(list),
    }
    for fila in retiradas:
        if decisiones[fila["doc_id"]]["decision"] == "excluir":
            informe["excluidas"].append(fila["doc_id"])

    contadores: Counter = Counter()
    usados = {fila["doc_id"] for fila in seleccion}
    nuevas: list[dict] = []
    for fila in a_sustituir:
        estrato = fila["estrato"]
        particion = fila["particion"]
        cuota = cuotas[estrato][particion]
        tope = max(1, int(round(cuota * max_por_texto)))
        elegida, relajado = _elegir_reemplazo(
            por_particion.get((estrato, particion), []),
            fila["fenomeno"],
            conteo_texto,
            tope,
            textos_prohibidos,
        )
        if elegida is None:
            informe["sin_reemplazo"].append(fila["doc_id"])
            informe["avisos"][(estrato, particion)].append(
                f"{fila['doc_id']}: sin reemplazo disponible en {estrato}/{particion}"
            )
            continue

        doc_id = _siguiente_id(usados, particion, contadores)
        usados.add(doc_id)
        candidata = dict(elegida)
        candidata["particion"] = particion
        nueva = sel.enriquecer(candidata, fuentes[candidata["text_id"]])
        nueva["oracion_id"] = doc_id
        nueva["doc_id"] = doc_id
        nuevas.append(nueva)
        conteo_texto[candidata["text_id"]] += 1
        textos_prohibidos.add(sel.clave_texto(candidata))
        informe["sustituidas"].append((fila["doc_id"], doc_id))
        if relajado:
            informe["tope_relajado"].append(doc_id)
            informe["avisos"][(estrato, particion)].append(
                f"{doc_id}: se relajó el tope de {tope} oraciones por texto"
            )

    filas = conservar + nuevas
    filas.sort(
        key=lambda f: (
            0 if f["particion"] == "dev" else 1,
            int(f["doc_id"][1:]) if f["doc_id"][1:].isdigit() else 0,
        )
    )

    if salida is None:
        return filas, informe

    salida.mkdir(parents=True, exist_ok=True)
    comun.escribir_csv(salida / "oraciones_ampliacion.csv", filas, sel.CAMPOS_SELECCION)
    comun.escribir_jsonl(salida / "oraciones_ampliacion.jsonl", filas)
    sel.escribir_documentos(filas, salida)
    _limpiar_documentos([fila["doc_id"] for fila in retiradas], salida)

    nuevas_revision = []
    for fila in filas:
        previa = decisiones.get(fila["doc_id"])
        nuevas_revision.append(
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
                "revisado": previa["revisado"] if previa else "no",
                "decision": previa["decision"] if previa else "pendiente",
                "notas": previa["notas"] if previa else "",
            }
        )
    comun.escribir_csv(salida / "revision.csv", nuevas_revision, sel.CAMPOS_REVISION)

    avisos = {clave: lista for clave, lista in informe["avisos"].items()}
    for estrato in comun.ESTRATOS:
        for particion in ("dev", "test"):
            avisos.setdefault((estrato, particion), [])
    sel.escribir_resumen(filas, cuotas, avisos, max_por_texto, salida)
    pilotos = (
        comun.leer_csv(comun.PILOTO / "oraciones_piloto.csv")
        if (comun.PILOTO / "oraciones_piloto.csv").exists()
        else []
    )
    sel.escribir_corpus_500(filas, pilotos, salida)
    return filas, informe


def _limpiar_documentos(doc_ids: list[str], salida: Path) -> None:
    """Elimina documentos y fichas de las oraciones retiradas."""
    for doc_id in doc_ids:
        for ruta in (
            salida / "documentos" / f"{doc_id}.txt",
            salida / "fichas" / f"{doc_id}.md",
        ):
            if ruta.exists():
                ruta.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica la revisión humana")
    parser.add_argument("--seleccion", type=Path,
                        default=SALIDA / "oraciones_ampliacion.csv")
    parser.add_argument("--revision", type=Path, default=SALIDA / "revision.csv")
    parser.add_argument("--candidatas", type=Path,
                        default=comun.AMPLIACION / "candidatas.jsonl")
    parser.add_argument("--particiones", type=Path,
                        default=comun.AMPLIACION / "particiones.csv")
    parser.add_argument("--fuentes", type=Path,
                        default=comun.AMPLIACION / "fuentes.csv")
    parser.add_argument("--cuotas", type=Path, default=comun.AMPLIACION / "cuotas.csv")
    parser.add_argument("--salida", type=Path, default=SALIDA)
    parser.add_argument("--max-por-texto", type=float, default=0.30)
    parser.add_argument("--simular", action="store_true",
                        help="muestra el resultado sin escribir archivos")
    args = parser.parse_args()

    if not args.seleccion.exists():
        print(f"no existe {args.seleccion}", file=sys.stderr)
        return 1
    if not args.revision.exists():
        print(f"no existe {args.revision}", file=sys.stderr)
        return 1

    seleccion = comun.leer_csv(args.seleccion)
    revision = comun.leer_csv(args.revision)
    candidatas = comun.leer_jsonl(args.candidatas) if args.candidatas.exists() else []
    particiones = sel.cargar_particiones(args.particiones)
    fuentes = {fila["text_id"]: fila for fila in comun.leer_csv(args.fuentes)}
    cuotas = comun.leer_cuotas(args.cuotas)

    try:
        filas, informe = aplicar(
            seleccion,
            revision,
            candidatas,
            particiones,
            fuentes,
            cuotas,
            args.max_por_texto,
            None if args.simular else args.salida,
        )
    except ErrorRevision as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        return 1

    print(f"oraciones: {len(seleccion)} -> {len(filas)}")
    print(f"  conservadas: {informe['conservadas']}")
    print(f"  excluidas: {len(informe['excluidas'])}")
    print(f"  sustituidas: {len(informe['sustituidas'])}")
    if informe["sin_reemplazo"]:
        print(f"  sin reemplazo: {', '.join(informe['sin_reemplazo'])}")
    if informe["tope_relajado"]:
        print(f"  tope relajado: {', '.join(informe['tope_relajado'])}")
    if args.simular:
        print("  [simulación] no se escribieron archivos")
    else:
        print(f"  salida: {args.salida}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
