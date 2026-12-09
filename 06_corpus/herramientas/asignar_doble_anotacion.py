"""Asigna de forma determinista los documentos de doble anotación del piloto.

La selección es estratificada y reproducible: dentro de cada estrato se eligen
documentos equiespaciados, sin aleatoriedad. Para el piloto se seleccionan 10 de
50 documentos (20 %): 3 de S1, 3 de S2, 2 de S3 y 2 de S4.

Uso:
  python -X utf8 06_corpus/herramientas/asignar_doble_anotacion.py

Salidas:
  - 06_corpus/piloto/asignacion_doble_anotacion.csv
  - 06_corpus/piloto/asignacion_doble_anotacion.md
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PILOTO = RAIZ / "06_corpus" / "piloto"
ORACIONES = PILOTO / "oraciones_piloto.jsonl"
CSV_SALIDA = PILOTO / "asignacion_doble_anotacion.csv"
MD_SALIDA = PILOTO / "asignacion_doble_anotacion.md"

CUENTAS_POR_DEFECTO = {"S1": 3, "S2": 3, "S3": 2, "S4": 2}


def cargar_oraciones(ruta: Path) -> list[dict]:
    filas: list[dict] = []
    for numero, linea in enumerate(
        ruta.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not linea.strip():
            continue
        try:
            fila = json.loads(linea)
        except json.JSONDecodeError as error:
            raise ValueError(f"{ruta}:{numero}: JSON inválido: {error}") from error
        if not isinstance(fila, dict) or not fila.get("doc_id"):
            raise ValueError(f"{ruta}:{numero}: falta doc_id")
        filas.append(fila)
    return filas


def seleccionar_equiespaciados(filas: list[dict], cantidad: int) -> list[dict]:
    """Elige `cantidad` elementos repartidos de forma determinista."""
    if cantidad < 0:
        raise ValueError("la cantidad no puede ser negativa")
    if cantidad > len(filas):
        raise ValueError(
            f"no se pueden elegir {cantidad} de {len(filas)} documentos"
        )
    if cantidad == 0:
        return []
    ordenadas = sorted(filas, key=lambda f: str(f["doc_id"]))
    total = len(ordenadas)
    indices = [
        math.floor((i + 0.5) * total / cantidad) for i in range(cantidad)
    ]
    # Protección ante redondeos: garantiza índices únicos y dentro de rango.
    indices = sorted({min(max(indice, 0), total - 1) for indice in indices})
    if len(indices) < cantidad:
        faltantes = [i for i in range(total) if i not in indices]
        indices.extend(faltantes[: cantidad - len(indices)])
    return [ordenadas[indice] for indice in sorted(indices)[:cantidad]]


def asignar(
    filas: list[dict], cuentas: dict[str, int]
) -> tuple[list[dict], dict[str, list[dict]]]:
    por_estrato: dict[str, list[dict]] = {}
    for fila in filas:
        estrato = str(fila.get("estrato") or "")
        if not estrato:
            raise ValueError(f"{fila.get('doc_id')}: falta estrato")
        por_estrato.setdefault(estrato, []).append(fila)

    seleccionados: dict[str, list[dict]] = {}
    for estrato, cantidad in cuentas.items():
        disponibles = por_estrato.get(estrato, [])
        if not disponibles:
            raise ValueError(f"no hay documentos del estrato {estrato}")
        seleccionados[estrato] = seleccionar_equiespaciados(
            disponibles, cantidad
        )

    ids_seleccionados = {
        str(fila["doc_id"])
        for lista in seleccionados.values()
        for fila in lista
    }
    asignadas: list[dict] = []
    for fila in sorted(filas, key=lambda f: str(f["doc_id"])):
        doc_id = str(fila["doc_id"])
        asignadas.append(
            {
                "doc_id": doc_id,
                "estrato": fila.get("estrato"),
                "estrato_nombre": fila.get("estrato_nombre"),
                "texto": fila.get("texto") or fila.get("oracion") or "",
                "contexto_antes": fila.get("contexto_antes") or "",
                "contexto_despues": fila.get("contexto_despues") or "",
                "anotador_A": "A",
                "anotador_B": "B" if doc_id in ids_seleccionados else "",
                "doble_anotacion": "si" if doc_id in ids_seleccionados else "no",
            }
        )
    return asignadas, seleccionados


def escribir_csv(ruta: Path, filas: list[dict]) -> None:
    campos = [
        "doc_id",
        "estrato",
        "estrato_nombre",
        "texto",
        "contexto_antes",
        "contexto_despues",
        "anotador_A",
        "anotador_B",
        "doble_anotacion",
    ]
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)


def escribir_markdown(
    ruta: Path,
    filas: list[dict],
    seleccionados: dict[str, list[dict]],
    cuentas: dict[str, int],
) -> None:
    total = len(filas)
    doble = sum(1 for fila in filas if fila["doble_anotacion"] == "si")
    lineas = [
        "# Asignación de doble anotación del piloto",
        "",
        "> **Generado por:** `06_corpus/herramientas/asignar_doble_anotacion.py`.",
        "> No editar a mano: volver a ejecutar el script si cambia la selección.",
        "",
        f"**Total:** {total} documentos. **Doble anotación:** {doble} documentos "
        f"({doble / total:.0%}).",
        "",
        "**Regla de selección:** dentro de cada estrato se eligen documentos "
        "equiespaciados por `doc_id`, sin aleatoriedad. La selección es "
        "reproducible y queda registrada en el CSV.",
        "",
        "## Documentos que anota también B",
        "",
        "| Estrato | Documentos | Cantidad |",
        "|---|---|---|",
    ]
    for estrato in sorted(cuentas):
        ids = ", ".join(
            str(fila["doc_id"]) for fila in seleccionados.get(estrato, [])
        )
        lineas.append(f"| {estrato} | {ids} | {cuentas[estrato]} |")
    lineas.extend(
        [
            "",
            "## Reglas para la segunda pasada",
            "",
            "1. B anota solo los documentos marcados con `doble_anotacion = si`.",
            "2. B no ve la anotación de A ni una preanotación automática.",
            "3. B usa la misma guía y la misma versión del esquema.",
            "4. Al terminar, B exporta su TSV a "
            "`06_corpus/piloto/anotaciones/tsv/B/`.",
            "5. El acuerdo se calcula con `06_corpus/herramientas/acuerdo.py`.",
            "",
            "## Tabla completa",
            "",
            "| doc_id | Estrato | Doble | Texto |",
            "|---|---|---|---|",
        ]
    )
    for fila in filas:
        texto = str(fila["texto"]).replace("|", "\\|")
        if len(texto) > 110:
            texto = texto[:107] + "…"
        lineas.append(
            f"| {fila['doc_id']} | {fila['estrato']} | "
            f"{fila['doble_anotacion']} | {texto} |"
        )
    lineas.append("")
    ruta.write_text("\n".join(lineas), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Asigna la doble anotación estratificada del piloto"
    )
    parser.add_argument("--oraciones", type=Path, default=ORACIONES)
    parser.add_argument("--csv", type=Path, default=CSV_SALIDA)
    parser.add_argument("--markdown", type=Path, default=MD_SALIDA)
    parser.add_argument("--s1", type=int, default=CUENTAS_POR_DEFECTO["S1"])
    parser.add_argument("--s2", type=int, default=CUENTAS_POR_DEFECTO["S2"])
    parser.add_argument("--s3", type=int, default=CUENTAS_POR_DEFECTO["S3"])
    parser.add_argument("--s4", type=int, default=CUENTAS_POR_DEFECTO["S4"])
    args = parser.parse_args(argv)

    cuentas = {"S1": args.s1, "S2": args.s2, "S3": args.s3, "S4": args.s4}
    filas = cargar_oraciones(args.oraciones)
    asignadas, seleccionados = asignar(filas, cuentas)
    escribir_csv(args.csv, asignadas)
    escribir_markdown(args.markdown, asignadas, seleccionados, cuentas)

    doble = sum(1 for fila in asignadas if fila["doble_anotacion"] == "si")
    print(f"Documentos: {len(asignadas)}")
    print(f"Doble anotación: {doble} ({doble / len(asignadas):.0%})")
    for estrato in sorted(cuentas):
        ids = ", ".join(
            str(fila["doc_id"]) for fila in seleccionados.get(estrato, [])
        )
        print(f"  {estrato}: {ids}")
    print(f"CSV: {args.csv}")
    print(f"Markdown: {args.markdown}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
