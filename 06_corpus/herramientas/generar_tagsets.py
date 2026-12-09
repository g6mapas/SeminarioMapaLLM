"""Genera los tag sets TSV que INCEpTION importa desde Tagsets > Import.

Formato de importación (TagsetImportExportUtils):
  línea 1: nombre<TAB>descripción
  línea 2: idioma
  líneas siguientes: etiqueta<TAB>descripción
"""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PLANTILLAS = BASE / "plantillas"
DEFINICION = PLANTILLAS / "tagsets.json"
SALIDA = PLANTILLAS / "tagsets"


def main() -> None:
    datos = json.loads(DEFINICION.read_text(encoding="utf-8"))
    SALIDA.mkdir(exist_ok=True)
    for nombre, tagset in datos.items():
        lineas = [
            f"{nombre}\t{tagset['descripcion']}",
            tagset["idioma"],
        ]
        for tag in tagset["tags"]:
            lineas.append(f"{tag['name']}\t{tag['description']}")
        ruta = SALIDA / f"{nombre}.tsv"
        ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        print(f"{ruta.name}: {len(tagset['tags'])} etiquetas")
    print(f"total: {len(datos)} tag sets en {SALIDA}")


if __name__ == "__main__":
    main()
