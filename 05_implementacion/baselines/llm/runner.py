"""Runner de los baselines B1 (zero-shot) y B2 (few-shot).

Uso:
  python -m baselines.llm.runner \
      --oraciones 06_corpus/piloto/oraciones_piloto.jsonl \
      --salida 05_implementacion/datos/salidas/b1 \
      --modo zero-shot --proveedor openai --modelo gpt-4o-mini

Para probar sin red:
  python -m baselines.llm.runner ... --proveedor guion --guion respuestas.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

try:
    from ..comun import (
        cargar_oraciones,
        documento_base,
        escribir_json,
        limpiar_json,
        normalizar_payload,
        source_desde_fila,
        validar,
    )
    from .cliente import ErrorLLM, MODELO_GEMINI_POR_DEFECTO, crear_cliente
    from .prompts import SISTEMA, cargar_ejemplos, prompt_usuario
except ImportError:  # pragma: no cover
    from comun import (  # type: ignore
        cargar_oraciones,
        documento_base,
        escribir_json,
        limpiar_json,
        normalizar_payload,
        source_desde_fila,
        validar,
    )
    from llm.cliente import (  # type: ignore
        ErrorLLM,
        MODELO_GEMINI_POR_DEFECTO,
        crear_cliente,
    )
    from llm.prompts import SISTEMA, cargar_ejemplos, prompt_usuario  # type: ignore

RAIZ = Path(__file__).resolve().parents[3]
SALIDA_POR_DEFECTO = {
    "zero-shot": RAIZ / "05_implementacion" / "datos" / "salidas" / "b1",
    "few-shot": RAIZ / "05_implementacion" / "datos" / "salidas" / "b2",
}


def _nombre_archivo(doc_id: str) -> str:
    import re

    return re.sub(r"[^A-Za-z0-9_.-]", "_", doc_id) + ".json"


def _cargar_validacion(ruta: Path) -> dict[str, dict]:
    if not ruta.exists():
        return {}
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}
    return {k: v for k, v in datos.items() if isinstance(v, dict)}


def _documento_error(
    fila: dict, doc_id: str, extractor: str, modelo: str, mensaje: str
) -> dict:
    documento_json = documento_base(
        doc_id, source_desde_fila(fila, doc_id), extractor, modelo
    )
    documento_json["status"] = "error"
    documento_json["metadata"]["warnings"] = [f"error_llm: {mensaje}"]
    return documento_json


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Baselines B1/B2: extracción con un LLM"
    )
    parser.add_argument("--oraciones", required=True, type=Path)
    parser.add_argument("--salida", type=Path, default=None)
    parser.add_argument(
        "--modo", choices=["zero-shot", "few-shot"], default="zero-shot"
    )
    parser.add_argument(
        "--proveedor", choices=["openai", "gemini", "ollama", "guion"], default="guion"
    )
    parser.add_argument("--modelo", default="modelo-demo")
    parser.add_argument("--base-url", default=None)
    parser.add_argument("--api-key", default=None)
    parser.add_argument(
        "--api-key-file",
        type=Path,
        default=None,
        help="archivo con la clave; evita pasarla por la línea de comandos",
    )
    parser.add_argument("--guion", type=Path, default=None)
    parser.add_argument(
        "--defecto",
        default="{}",
        help="respuesta del cliente guion cuando no hay coincidencia",
    )
    parser.add_argument("--cache", type=Path, default=None)
    parser.add_argument("--sin-cache", action="store_true")
    parser.add_argument("--ejemplos", type=Path, default=None)
    parser.add_argument("--num-ejemplos", type=int, default=5)
    parser.add_argument("--temperatura", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=2048)
    parser.add_argument("--limite", type=int, default=None)
    parser.add_argument("--sobrescribir", action="store_true")
    parser.add_argument("--guardar-crudas", action="store_true")
    parser.add_argument("--pausa", type=float, default=0.0)
    parser.add_argument(
        "--sin-formato-json",
        action="store_true",
        help="no pedir response_format a OpenAI",
    )
    parser.add_argument("--sistema", default=None)
    args = parser.parse_args(argv)

    salida = args.salida or SALIDA_POR_DEFECTO[args.modo]
    sistema_nombre = args.sistema or (
        "b1_zero_shot" if args.modo == "zero-shot" else "b2_few_shot"
    )
    modelo = args.modelo
    if args.proveedor == "gemini" and modelo in (None, "", "modelo-demo"):
        modelo = MODELO_GEMINI_POR_DEFECTO
    cache = None
    if not args.sin_cache:
        cache = args.cache or (RAIZ / "05_implementacion" / "datos" / "cache" / f"{sistema_nombre}.json")

    cliente = crear_cliente(
        args.proveedor,
        modelo=modelo,
        base_url=args.base_url,
        api_key=args.api_key,
        api_key_file=args.api_key_file,
        guion=args.guion,
        defecto=args.defecto,
        cache=cache,
        formato_json=not args.sin_formato_json,
    )

    filas = cargar_oraciones(args.oraciones)
    if args.limite is not None:
        filas = filas[: args.limite]
    if not filas:
        print("No hay oraciones para anotar.", file=sys.stderr)
        return 2

    ejemplos: list[dict] = []
    if args.modo == "few-shot":
        ruta_ejemplos = args.ejemplos
        ejemplos = cargar_ejemplos(ruta_ejemplos) if ruta_ejemplos else cargar_ejemplos()
        ejemplos = ejemplos[: max(0, args.num_ejemplos)]
        if not ejemplos:
            print("No hay ejemplos few-shot disponibles.", file=sys.stderr)
            return 2

    validacion = _cargar_validacion(salida / "_validacion.json")
    totales = {
        "oraciones": len(filas),
        "procesadas": 0,
        "omitidas": 0,
        "invalidas": 0,
        "con_descartes": 0,
        "errores": 0,
        "entidades": 0,
        "relaciones": 0,
        "rutas": 0,
    }
    errores: list[dict] = []
    inicio = time.time()

    for indice, fila in enumerate(filas, 1):
        doc_id = str(fila.get("doc_id") or fila.get("oracion_id") or "")
        if not doc_id:
            print(f"[{indice}] oración sin doc_id; se omite", file=sys.stderr)
            continue
        destino = salida / _nombre_archivo(doc_id)
        if destino.exists() and not args.sobrescribir:
            totales["omitidas"] += 1
            continue

        texto = str(fila.get("oracion") or fila.get("texto") or "")
        usuario = prompt_usuario(fila, ejemplos)
        try:
            bruto = cliente.completar(
                SISTEMA,
                usuario,
                doc_id=doc_id,
                temperatura=args.temperatura,
                max_tokens=args.max_tokens,
            )
            if args.guardar_crudas:
                crudas = salida / "crudas"
                crudas.mkdir(parents=True, exist_ok=True)
                (crudas / f"{doc_id}.txt").write_text(bruto, encoding="utf-8")
            payload = limpiar_json(bruto)
            documento_json, info = normalizar_payload(
                payload,
                doc_id=doc_id,
                source=source_desde_fila(fila, doc_id),
                extractor=sistema_nombre,
                modelo=modelo,
                texto=texto,
            )
            info["error"] = None
            info["caracteres_respuesta"] = len(bruto)
        except (ErrorLLM, ValueError, json.JSONDecodeError) as error:
            mensaje = f"{type(error).__name__}: {error}"
            documento_json = _documento_error(
                fila, doc_id, sistema_nombre, modelo, mensaje
            )
            errores_validacion = validar(documento_json)
            info = {
                "schema_ok": False,
                "errores": errores_validacion,
                "descartes": [],
                "avisos": [mensaje],
                "error": mensaje,
                "entidades": 0,
                "relaciones": 0,
                "rutas": 0,
            }
            totales["errores"] += 1
            errores.append({"doc_id": doc_id, "error": mensaje})
        except Exception as error:  # pragma: no cover - defensa
            mensaje = f"{type(error).__name__}: {error}"
            documento_json = _documento_error(
                fila, doc_id, sistema_nombre, modelo, mensaje
            )
            info = {
                "schema_ok": False,
                "errores": validar(documento_json),
                "descartes": [],
                "avisos": [mensaje],
                "error": mensaje,
                "entidades": 0,
                "relaciones": 0,
                "rutas": 0,
                "traza": traceback.format_exc(limit=3),
            }
            totales["errores"] += 1
            errores.append({"doc_id": doc_id, "error": mensaje})

        escribir_json(destino, documento_json)
        validacion[doc_id] = info
        totales["procesadas"] += 1
        totales["entidades"] += int(info.get("entidades") or 0)
        totales["relaciones"] += int(info.get("relaciones") or 0)
        totales["rutas"] += int(info.get("rutas") or 0)
        if not info.get("schema_ok"):
            # Un descarte (una relación o un paso rechazado por el validador)
            # no invalida el documento: el resto de la anotación sigue siendo
            # válida. Solo cuentan como inválidos los fallos de esquema y los
            # errores del modelo.
            if info.get("error") or info.get("errores"):
                totales["invalidas"] += 1
            if info.get("descartes"):
                totales["con_descartes"] += 1
        if args.pausa > 0 and indice < len(filas):
            time.sleep(args.pausa)
        if info.get("error"):
            etiqueta = "  [ERROR]"
        elif info.get("errores"):
            etiqueta = "  [INVÁLIDA]"
        elif info.get("descartes"):
            etiqueta = "  [CON DESCARTES]"
        else:
            etiqueta = ""
        print(
            f"[{indice}/{len(filas)}] {doc_id}: "
            f"{info.get('entidades', 0)} entidades, "
            f"{info.get('relaciones', 0)} relaciones, "
            f"{info.get('rutas', 0)} rutas"
            + etiqueta
        )

    escribir_json(salida / "_validacion.json", validacion)
    escribir_json(
        salida / "_resumen.json",
        {
            "sistema": sistema_nombre,
            "modo": args.modo,
            "proveedor": args.proveedor,
            "modelo": modelo,
            "oraciones_entrada": str(args.oraciones),
            "fecha": datetime.now(timezone.utc)
            .replace(microsecond=0)
            .isoformat()
            .replace("+00:00", "Z"),
            "duracion_segundos": round(time.time() - inicio, 2),
            "totales": totales,
            "errores": errores,
            "cache": str(cache) if cache else None,
        },
    )

    print(
        "Procesadas: {procesadas}  omitidas: {omitidas}  inválidas: {invalidas}  "
        "con descartes: {con_descartes}  errores: {errores}".format(**totales)
    )
    print(
        "Entidades: {entidades}  relaciones: {relaciones}  rutas: {rutas}".format(
            **totales
        )
    )
    print(f"Salida: {salida}")
    return 0 if totales["invalidas"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
