r"""Orquesta la demostración completa con Gemini sobre el cuento de Tomás.

Ejecuta, en orden:

1. B0 · reglas deterministas + gazetteer.
2. B1 · Gemini zero-shot.
3. B1 · Gemini zero-shot, repetición sin caché (estabilidad).
4. B2 · Gemini few-shot.
5. B4 · pipeline lineal + validadores deterministas.

Después resume cobertura, validez, estados y concordancia. No calcula
precisión porque no hay gold.

Uso (desde la raíz del proyecto):

  python 05_implementacion/demo/ejecutar_demo.py `
    --api-key-file "%USERPROFILE%\.config\gemini_api_key.txt"

Para ver los comandos sin ejecutarlos:

  python 05_implementacion/demo/ejecutar_demo.py --simular
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
HARNESS = RAIZ / "05_implementacion"
sys.path.insert(0, str(HARNESS))

from baselines.llm.cliente import leer_api_key  # noqa: E402
from demo.resumir_demo import main as resumir_main  # noqa: E402

ORACIONES = RAIZ / "06_corpus" / "demo" / "oraciones_demo.jsonl"
BASE = HARNESS / "datos" / "salidas" / "demo"
MODELO = "gemini-3.1-flash-lite"


def _comando(modulo: str, *argumentos: str) -> list[str]:
    return [sys.executable, "-X", "utf8", "-m", modulo, *argumentos]


def construir_pasos(
    *,
    oraciones: Path,
    base: Path,
    modelo: str,
    api_key_file: Path | None,
    sin_b0: bool = False,
) -> list[dict]:
    """Devuelve los pasos de la demo con su nombre, comando y salida."""
    pasos: list[dict] = []

    if not sin_b0:
        pasos.append(
            {
                "nombre": "B0 · reglas + gazetteer",
                "salida": base / "b0",
                "comando": _comando(
                    "baselines.b0_reglas",
                    "--oraciones",
                    str(oraciones),
                    "--salida",
                    str(base / "b0"),
                ),
            }
        )

    def gemini(nombre: str, salida: str, modo: str, *extra: str) -> dict:
        argumentos = [
            "--oraciones",
            str(oraciones),
            "--salida",
            str(base / salida),
            "--modo",
            modo,
            "--proveedor",
            "gemini",
            "--modelo",
            modelo,
            "--guardar-crudas",
            "--pausa",
            "5",
            *extra,
        ]
        if api_key_file is not None:
            argumentos.extend(["--api-key-file", str(api_key_file)])
        return {
            "nombre": nombre,
            "salida": base / salida,
            "comando": _comando("baselines.llm.runner", *argumentos),
        }

    pasos.append(
        gemini("B1 · Gemini zero-shot", "b1_gemini", "zero-shot")
    )
    pasos.append(
        gemini(
            "B1 · Gemini zero-shot (repetición)",
            "b1_gemini_r2",
            "zero-shot",
            "--sin-cache",
        )
    )
    pasos.append(gemini("B2 · Gemini few-shot", "b2_gemini", "few-shot"))

    argumentos_b4 = [
        "--oraciones",
        str(oraciones),
        "--salida",
        str(base / "b4_gemini"),
        "--modo",
        "zero-shot",
        "--proveedor",
        "gemini",
        "--modelo",
        modelo,
        "--guardar-crudas",
        "--pausa",
        "5",
    ]
    if api_key_file is not None:
        argumentos_b4.extend(["--api-key-file", str(api_key_file)])
    pasos.append(
        {
            "nombre": "B4 · pipeline lineal + validadores",
            "salida": base / "b4_gemini",
            "comando": _comando("baselines.b4_lineal", *argumentos_b4),
        }
    )
    return pasos


def _ejecutar(paso: dict, *, sobrescribir: bool) -> int:
    comando = list(paso["comando"])
    if sobrescribir and "baselines.b0_reglas" not in comando:
        comando.append("--sobrescribir")
    print(f"\n=== {paso['nombre']} ===")
    print(" ".join(f'"{parte}"' if " " in parte else parte for parte in comando))
    resultado = subprocess.run(comando, cwd=HARNESS)
    if resultado.returncode != 0:
        print(
            f"El paso «{paso['nombre']}» falló con código {resultado.returncode}.",
            file=sys.stderr,
        )
    return resultado.returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Demostración completa con Gemini")
    parser.add_argument("--oraciones", type=Path, default=ORACIONES)
    parser.add_argument("--base", type=Path, default=BASE)
    parser.add_argument("--modelo", default=MODELO)
    parser.add_argument(
        "--api-key-file",
        type=Path,
        default=None,
        help="archivo con la clave de Gemini; también se lee de GEMINI_API_KEY",
    )
    parser.add_argument(
        "--sin-b0",
        action="store_true",
        help="omite B0 si ya está ejecutado",
    )
    parser.add_argument(
        "--sobrescribir",
        action="store_true",
        help="repite llamadas ya hechas en vez de omitirlas",
    )
    parser.add_argument(
        "--simular",
        action="store_true",
        help="muestra los comandos sin ejecutarlos",
    )
    parser.add_argument(
        "--sin-resumen",
        action="store_true",
        help="no genera el informe final",
    )
    args = parser.parse_args(argv)

    clave = None
    if not args.simular:
        clave = leer_api_key(archivo=args.api_key_file)
        if not clave:
            print(
                "Falta la clave de Gemini. Guardarla en un archivo y pasar "
                "--api-key-file, o definir GEMINI_API_KEY.",
                file=sys.stderr,
            )
            return 2
        os.environ.setdefault("GEMINI_API_KEY", clave)

    pasos = construir_pasos(
        oraciones=args.oraciones,
        base=args.base,
        modelo=args.modelo,
        api_key_file=args.api_key_file,
        sin_b0=args.sin_b0,
    )

    for paso in pasos:
        if args.simular:
            print(f"\n=== {paso['nombre']} ===")
            print(
                " ".join(
                    f'"{parte}"' if " " in parte else parte
                    for parte in paso["comando"]
                )
            )
            continue
        codigo = _ejecutar(paso, sobrescribir=args.sobrescribir)
        if codigo != 0:
            resumen = paso["salida"] / "_resumen.json"
            errores = 0
            if resumen.exists():
                try:
                    datos = json.loads(resumen.read_text(encoding="utf-8"))
                    errores = len(datos.get("errores") or [])
                except (json.JSONDecodeError, OSError):
                    errores = 1
            if errores:
                print(
                    f"El paso «{paso['nombre']}» registró {errores} errores de "
                    "extracción; se detiene la demo.",
                    file=sys.stderr,
                )
                return codigo
            print(
                f"El paso «{paso['nombre']}» terminó con documentos inválidos "
                "o descartes; se continúa porque no hubo errores de extracción."
            )

    if args.simular or args.sin_resumen:
        return 0

    print("\n=== Resumen sin gold ===")
    return resumir_main(["--base", str(args.base), "--oraciones", str(args.oraciones)])


if __name__ == "__main__":
    raise SystemExit(main())
