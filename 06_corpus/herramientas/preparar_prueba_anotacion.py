"""Prepara el paquete de prueba de anotación con tres oraciones del piloto.

La prueba usa una oración de cada estrato relevante:

- P01 (S1, Wikipedia, lugar real)
- P31 (S3, ficción, lugar inventado)
- P41 (S4, crónica histórica)

El script copia los documentos y las fichas, genera el JSONL/CSV de la prueba y
crea las carpetas de anotación. No crea ni modifica anotaciones.

Uso:
  python -X utf8 06_corpus/herramientas/preparar_prueba_anotacion.py

Después, seguir `06_corpus/piloto/prueba_anotacion/README.md`.
"""
from __future__ import annotations

import csv
import json
import shutil
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
PILOTO = RAIZ / "06_corpus" / "piloto"
PRUEBA = PILOTO / "prueba_anotacion"
ORACIONES = PILOTO / "oraciones_piloto.jsonl"
CSV_ORIGEN = PILOTO / "oraciones_piloto.csv"

DOC_IDS = ("P01", "P31", "P41")
CAMPOS_CSV = [
    "oracion_id",
    "doc_id",
    "estrato",
    "estrato_nombre",
    "fuente",
    "text_id",
    "titulo",
    "autor",
    "anio",
    "genero",
    "marco_referencia",
    "modo_espacial",
    "licencia",
    "url",
    "texto",
    "contexto_antes",
    "contexto_despues",
    "palabras",
]


def cargar_jsonl(ruta: Path) -> list[dict]:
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
        filas.append(fila)
    return filas


def cargar_csv(ruta: Path) -> list[dict]:
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def preparar() -> None:
    filas_jsonl = cargar_jsonl(ORACIONES)
    por_id = {str(fila.get("doc_id")): fila for fila in filas_jsonl}
    faltantes = [doc_id for doc_id in DOC_IDS if doc_id not in por_id]
    if faltantes:
        raise ValueError(f"faltan documentos en el piloto: {faltantes}")

    PRUEBA.mkdir(parents=True, exist_ok=True)
    for sub in (
        "documentos",
        "fichas",
        "anotaciones/tsv/A",
        "anotaciones/tsv/B",
        "anotaciones/json/A",
        "anotaciones/json/B",
    ):
        (PRUEBA / sub).mkdir(parents=True, exist_ok=True)

    seleccionadas = [por_id[doc_id] for doc_id in DOC_IDS]
    (PRUEBA / "oraciones_prueba.jsonl").write_text(
        "\n".join(
            json.dumps(fila, ensure_ascii=False) for fila in seleccionadas
        )
        + "\n",
        encoding="utf-8",
    )

    filas_csv = cargar_csv(CSV_ORIGEN)
    por_id_csv = {str(fila.get("doc_id")): fila for fila in filas_csv}
    with (PRUEBA / "oraciones_prueba.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=CAMPOS_CSV)
        escritor.writeheader()
        for doc_id in DOC_IDS:
            fila = por_id_csv.get(doc_id)
            if fila is None:
                raise ValueError(f"{doc_id} falta en {CSV_ORIGEN}")
            escritor.writerow({campo: fila.get(campo, "") for campo in CAMPOS_CSV})

    for doc_id in DOC_IDS:
        documento = PILOTO / "documentos" / f"{doc_id}.txt"
        ficha = PILOTO / "fichas" / f"{doc_id}.md"
        if not documento.exists():
            raise FileNotFoundError(documento)
        if not ficha.exists():
            raise FileNotFoundError(ficha)
        shutil.copy2(documento, PRUEBA / "documentos" / documento.name)
        shutil.copy2(ficha, PRUEBA / "fichas" / ficha.name)

    print(f"Paquete de prueba: {PRUEBA}")
    print(f"Documentos: {', '.join(DOC_IDS)}")
    print()
    print("Siguiente paso: seguir prueba_anotacion/README.md")
    print()
    print("Conversión de la prueba (anotador A):")
    print(
        "  python -X utf8 06_corpus/herramientas/convertir_incepcion.py "
        "tsv-a-json \\"
    )
    print("    --entrada 06_corpus/piloto/prueba_anotacion/anotaciones/tsv/A \\")
    print("    --salida 06_corpus/piloto/prueba_anotacion/anotaciones/json/A \\")
    print("    --oraciones 06_corpus/piloto/prueba_anotacion/oraciones_prueba.jsonl \\")
    print("    --anotador A")
    print()
    print("Validación de la prueba:")
    print(
        "  python -X utf8 06_corpus/herramientas/validar_anotaciones.py \\"
    )
    print(
        "    --anotaciones 06_corpus/piloto/prueba_anotacion/anotaciones/json/A \\"
    )
    print("    --textos 06_corpus/piloto/prueba_anotacion/documentos")


if __name__ == "__main__":
    preparar()
