"""Espera al reinicio de la cuota de Gemini y lanza B4 sobre «El Principito».

El nivel gratuito de Gemini limita a 500 peticiones diarias y B1 las agotó.
B4 solo necesita diez llamadas reales: 295 de las 305 ventanas tienen un
prompt byte a byte idéntico al de B1 y se resuelven desde la caché.

Uso:
  python -X utf8 05_implementacion/demo/lanzar_b4_principito.py
  python -X utf8 05_implementacion/demo/lanzar_b4_principito.py --hora 05:10
  python -X utf8 05_implementacion/demo/lanzar_b4_principito.py --simular

El progreso queda en `05_implementacion/datos/reportes/b4_lanzamiento.log`.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
HARNESS = RAIZ / "05_implementacion"
CACHE_B1 = HARNESS / "datos" / "cache" / "b1_zero_shot.json"
CACHE_B4 = HARNESS / "datos" / "cache" / "b4_desde_b1.json"
SALIDA = HARNESS / "datos" / "salidas" / "principito" / "b4_gemini"
RESUMEN = SALIDA / "_resumen.json"
ORACIONES = RAIZ / "06_corpus" / "principito" / "ventanas.jsonl"
LOG = HARNESS / "datos" / "reportes" / "b4_lanzamiento.log"
CLAVE_POR_DEFECTO = Path.home() / ".config" / "gemini_api_key.txt"
MODELO_POR_DEFECTO = "gemini-3.1-flash-lite"


def log(mensaje: str) -> None:
    linea = f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {mensaje}"
    print(linea, flush=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as archivo:
        archivo.write(linea + "\n")


def _calcular_objetivo(ahora: datetime, hora: str) -> datetime:
    partes = hora.split(":")
    if len(partes) != 2:
        raise SystemExit("--hora debe tener el formato HH:MM")
    destino = ahora.replace(
        hour=int(partes[0]), minute=int(partes[1]), second=0, microsecond=0
    )
    return destino if destino > ahora else ahora


def objetivo(hora: str) -> datetime:
    return _calcular_objetivo(datetime.now(), hora)


def esperar_hasta(destino: datetime) -> None:
    restante = (destino - datetime.now()).total_seconds()
    if restante <= 0:
        log("La hora objetivo ya pasó; se ejecuta de inmediato.")
        return
    log(f"Esperando {restante / 60:.0f} min hasta {destino:%Y-%m-%d %H:%M}.")
    ultimo_aviso = -1
    while True:
        restante = (destino - datetime.now()).total_seconds()
        if restante <= 0:
            break
        minutos = int(restante // 60)
        if minutos // 15 != ultimo_aviso:
            ultimo_aviso = minutos // 15
            log(f"Faltan {minutos} min.")
        time.sleep(min(60, max(1, restante)))
    log("Hora objetivo alcanzada.")


def copiar_cache(*, forzar: bool = False) -> None:
    if CACHE_B4.exists() and not forzar:
        log(f"Caché ya preparada: {CACHE_B4}")
        return
    if not CACHE_B1.exists():
        raise SystemExit(f"No existe la caché de B1: {CACHE_B1}")
    CACHE_B4.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(CACHE_B1, CACHE_B4)
    datos = json.loads(CACHE_B4.read_text(encoding="utf-8"))
    log(f"Caché copiada: {len(datos)} respuestas en {CACHE_B4}")


def comando_b4(clave: Path | None, modelo: str, pausa: float) -> list[str]:
    comando = [
        sys.executable,
        "-X",
        "utf8",
        "-m",
        "baselines.b4_lineal",
        "--oraciones",
        str(ORACIONES),
        "--salida",
        str(SALIDA),
        "--modo",
        "zero-shot",
        "--proveedor",
        "gemini",
        "--modelo",
        modelo,
        "--cache",
        str(CACHE_B4),
        "--guardar-crudas",
        "--pausa",
        str(pausa),
        "--sobrescribir",
    ]
    if clave is not None:
        comando.extend(["--api-key-file", str(clave)])
    return comando


def cuota_agotada() -> bool:
    if not RESUMEN.exists():
        return False
    try:
        resumen = json.loads(RESUMEN.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return False
    return any(
        "429" in str(error.get("error", ""))
        for error in resumen.get("errores") or []
    )


def completo() -> bool:
    if not RESUMEN.exists():
        return False
    try:
        resumen = json.loads(RESUMEN.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return False
    totales = resumen.get("totales") or {}
    return (
        not resumen.get("errores")
        and totales.get("procesadas") == totales.get("oraciones")
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Espera a la cuota de Gemini y lanza B4 sobre «El Principito»"
    )
    parser.add_argument("--hora", default="05:10", help="hora local HH:MM")
    parser.add_argument("--modelo", default=MODELO_POR_DEFECTO)
    parser.add_argument("--api-key-file", type=Path, default=None)
    parser.add_argument("--pausa", type=float, default=5.0)
    parser.add_argument("--intentos", type=int, default=6)
    parser.add_argument(
        "--espera-reintento",
        type=float,
        default=20.0,
        help="minutos entre reintentos si la cuota sigue agotada",
    )
    parser.add_argument("--sin-espera", action="store_true")
    parser.add_argument("--simular", action="store_true")
    parser.add_argument("--forzar", action="store_true")
    args = parser.parse_args(argv)

    log("Lanzador de B4 sobre «El Principito»")
    clave = args.api_key_file
    if clave is None and CLAVE_POR_DEFECTO.exists():
        clave = CLAVE_POR_DEFECTO
    if clave is not None and not clave.exists():
        raise SystemExit(f"No existe el archivo de clave: {clave}")

    if not args.forzar and completo():
        log("B4 ya está completo; nada que hacer (use --forzar para repetir).")
        return 0

    if args.sin_espera:
        log("--sin-espera: se omite la espera.")
    else:
        esperar_hasta(objetivo(args.hora))

    copiar_cache()
    comando = comando_b4(clave, args.modelo, args.pausa)
    log("Comando: " + " ".join(comando))
    if args.simular:
        log("Simulación: no se ejecuta B4.")
        return 0

    if SALIDA.exists():
        shutil.rmtree(SALIDA)
        log("Salida parcial anterior eliminada; la caché se conserva.")

    for intento in range(1, args.intentos + 1):
        codigo = subprocess.run(comando, cwd=HARNESS).returncode
        log(f"B4 terminó con código {codigo} (intento {intento}).")
        if codigo == 0:
            break
        if not cuota_agotada():
            log("El fallo no es de cuota; no se reintenta.")
            return codigo
        if intento == args.intentos:
            log("Se agotaron los intentos.")
            return 1
        log(
            f"Cuota agotada. Reintento en {args.espera_reintento:.0f} min."
        )
        time.sleep(args.espera_reintento * 60)
        if SALIDA.exists():
            shutil.rmtree(SALIDA)
            log("Salida parcial eliminada; la caché se conserva.")

    log("Regenerando el informe...")
    codigo = subprocess.run(
        [sys.executable, "-X", "utf8", str(HARNESS / "demo" / "resumir_libro.py")],
        cwd=RAIZ,
    ).returncode
    log(f"Informe regenerado con código {codigo}.")
    return 0 if codigo == 0 else codigo


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
