"""Verifica de extremo a extremo el paquete del piloto.

Comprueba, en un solo comando:
  1. Que el JSON Schema es válido (JSON Schema 2020-12).
  2. Que las plantillas `ejemplo_relacion` y `ejemplo_ruta` validan.
  3. Que el conversor JSON -> TSV -> JSON conserva el contenido semántico.
  4. Que el JSON convertido pasa el validador de invariantes.
  5. Que el acuerdo entre el original y el convertido es perfecto.

Uso:
  python verificar_paquete.py [--temporal DIR]

El código de salida es 0 si todas las comprobaciones pasan y 1 si alguna falla.
No modifica los archivos del repositorio: trabaja en un directorio temporal.
"""
from __future__ import annotations

import argparse
import json
import shutil
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

BASE = Path(__file__).resolve().parents[1]
HERRAMIENTAS = BASE / "herramientas"
PLANTILLAS = BASE / "plantillas"
ESQUEMA = BASE / "esquema" / "spatial-annotation-0.2.json"
EJEMPLOS = ("ejemplo_relacion", "ejemplo_ruta")


def ejecutar(argumentos: list[Path | str]) -> subprocess.CompletedProcess:
    resultado = subprocess.run(
        [sys.executable, *[str(a) for a in argumentos]],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    if resultado.returncode != 0:
        print("FALLO al ejecutar:", " ".join(str(a) for a in argumentos), file=sys.stderr)
        if resultado.stdout:
            print(resultado.stdout, file=sys.stderr)
        if resultado.stderr:
            print(resultado.stderr, file=sys.stderr)
        raise SystemExit(1)
    return resultado


def normalizar(documento: dict) -> dict:
    """Elimina los campos que el TSV no puede transportar."""
    copia = json.loads(json.dumps(documento, ensure_ascii=False))
    for campo in ("source", "uncertainty", "metadata"):
        copia.pop(campo, None)
    for entidad in copia.get("entities", []):
        entidad.pop("surface_forms", None)
    return copia


def main() -> int:
    parser = argparse.ArgumentParser(description="Verificación de extremo a extremo del paquete del piloto")
    parser.add_argument("--temporal", type=Path, default=None,
                        help="directorio temporal (por defecto, uno del sistema)")
    args = parser.parse_args()

    if args.temporal is not None:
        args.temporal.mkdir(parents=True, exist_ok=True)

    comprobaciones: list[str] = []

    # 1. Esquema
    esquema = json.loads(ESQUEMA.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(esquema)
    validador = Draft202012Validator(esquema, format_checker=FormatChecker())
    comprobaciones.append("esquema JSON Schema 2020-12 válido")

    # 2. Plantillas
    for nombre in EJEMPLOS:
        documento = json.loads((PLANTILLAS / f"{nombre}.json").read_text(encoding="utf-8"))
        errores = sorted(validador.iter_errors(documento), key=lambda e: list(e.path))
        if errores:
            for error in errores:
                print(f"{nombre}: {error.json_path}: {error.message}", file=sys.stderr)
            print(f"FALLO: {nombre} no valida contra el esquema", file=sys.stderr)
            return 1
        comprobaciones.append(f"{nombre}: válido contra el esquema")

    temporal = Path(tempfile.mkdtemp(prefix="verificar_paquete_", dir=args.temporal))
    try:
        tsv = temporal / "tsv"
        convertido = temporal / "json"
        original = temporal / "A"
        for directorio in (tsv, convertido, original):
            directorio.mkdir(parents=True, exist_ok=True)
        for nombre in EJEMPLOS:
            shutil.copy2(PLANTILLAS / f"{nombre}.json", original / f"{nombre}.json")

        # 3. Conversión de ida y vuelta
        ejecutar([
            HERRAMIENTAS / "convertir_incepcion.py", "json-a-tsv",
            "--entrada", original, "--salida", tsv, "--textos", PLANTILLAS,
        ])
        ejecutar([
            HERRAMIENTAS / "convertir_incepcion.py", "tsv-a-json",
            "--entrada", tsv, "--salida", convertido, "--anotador", "verificacion",
        ])
        for nombre in EJEMPLOS:
            antes = json.loads((PLANTILLAS / f"{nombre}.json").read_text(encoding="utf-8"))
            despues = json.loads((convertido / f"{nombre}.json").read_text(encoding="utf-8"))
            if normalizar(antes) != normalizar(despues):
                print(f"FALLO: {nombre} cambia en el round-trip", file=sys.stderr)
                return 1
            comprobaciones.append(f"{nombre}: round-trip semántico exacto")

        # 4. Validación de las anotaciones convertidas
        resultado = ejecutar([
            HERRAMIENTAS / "validar_anotaciones.py",
            "--anotaciones", convertido, "--textos", PLANTILLAS,
        ])
        if "0 errores" not in resultado.stdout:
            print("FALLO: el validador reporta errores", file=sys.stderr)
            print(resultado.stdout, file=sys.stderr)
            return 1
        comprobaciones.append("validador: 0 errores en las anotaciones convertidas")

        # 5. Acuerdo entre original y convertido
        reporte = temporal / "acuerdo.json"
        ejecutar([
            HERRAMIENTAS / "acuerdo.py",
            "--a", original, "--b", convertido,
            "--iteraciones", "50", "--semilla", "1", "--json", reporte,
        ])
        datos = json.loads(reporte.read_text(encoding="utf-8"))
        agregado = datos["agregado"]
        esperado = {
            "f1_spans_exactos": agregado["spans_exactos"]["f1"],
            "f1_relaciones": agregado["relaciones"]["f1"],
            "kappa_tipo": agregado["kappa_tipo"],
            "kappa_predicado": agregado["kappa_predicado"],
            "acuerdo_rutas": agregado["rutas"]["similitud_media"],
        }
        for nombre, valor in esperado.items():
            if valor is not None and abs(valor - 1.0) > 1e-9:
                print(f"FALLO: {nombre}={valor} (se esperaba 1.0)", file=sys.stderr)
                return 1
        comprobaciones.append("acuerdo: original y convertido coinciden al 100 %")
    finally:
        shutil.rmtree(temporal, ignore_errors=True)

    print("Verificación del paquete")
    for comprobacion in comprobaciones:
        print(f"  [OK] {comprobacion}")
    print(f"\n{len(comprobaciones)} comprobaciones, 0 fallos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
