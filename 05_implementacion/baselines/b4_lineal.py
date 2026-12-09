"""Baseline B4: pipeline lineal con validadores deterministas.

Pipeline:
  preprocesar -> extraer (LLM) -> validar esquema (normalizar) ->
  reparar reglas -> validar reglas -> finalizar

No hay bucle de crítica ni de reparación con LLM. Las reparaciones son
deterministas y quedan registradas; los problemas que no se pueden reparar sin
ambigüedad se conservan como advertencias o errores en el sidecar `_reglas.json`.

Uso (desde `05_implementacion`):
  python -m baselines.b4_lineal \
      --oraciones ..\\06_corpus\\piloto\\oraciones_piloto.jsonl \
      --salida datos\\salidas\\b4 \
      --modo zero-shot --proveedor openai --modelo gpt-4o-mini
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import traceback
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:  # permite ejecutar como módulo y como script
    from .comun import (
        cargar_oraciones,
        documento_base,
        escribir_json,
        finalizar_documento,
        limpiar_json,
        normalizar_payload,
        source_desde_fila,
        validar,
    )
    from .b0_reglas import cargar_gazetteer
    from .llm.cliente import ErrorLLM, MODELO_GEMINI_POR_DEFECTO, crear_cliente
    from .llm.prompts import SISTEMA, cargar_ejemplos, prompt_usuario
except ImportError:  # pragma: no cover
    from comun import (  # type: ignore
        cargar_oraciones,
        documento_base,
        escribir_json,
        finalizar_documento,
        limpiar_json,
        normalizar_payload,
        source_desde_fila,
        validar,
    )
    from b0_reglas import cargar_gazetteer  # type: ignore
    from llm.cliente import (  # type: ignore
        ErrorLLM,
        MODELO_GEMINI_POR_DEFECTO,
        crear_cliente,
    )
    from llm.prompts import SISTEMA, cargar_ejemplos, prompt_usuario  # type: ignore

RAIZ = Path(__file__).resolve().parents[2]
GAZETTEER = Path(__file__).with_name("gazetteer.json")
SALIDA_POR_DEFECTO = RAIZ / "05_implementacion" / "datos" / "salidas" / "b4"

# Predicados cardinales y su proyección sobre los ejes norte-sur y este-oeste.
# El signo indica el extremo que queda más al norte o más al este.
EJES = {
    "north_of": (("ns", 1),),
    "south_of": (("ns", -1),),
    "east_of": (("ew", 1),),
    "west_of": (("ew", -1),),
    "northeast_of": (("ns", 1), ("ew", 1)),
    "northwest_of": (("ns", 1), ("ew", -1)),
    "southeast_of": (("ns", -1), ("ew", 1)),
    "southwest_of": (("ns", -1), ("ew", -1)),
}


# ---------------------------------------------------------------------------
# Preprocesamiento determinista
# ---------------------------------------------------------------------------


def _formas_lugar(lugar: dict) -> list[str]:
    formas = [str(lugar.get("nombre") or "")]
    formas.extend(str(a) for a in lugar.get("alias") or [] if isinstance(a, str))
    return sorted({f for f in formas if f}, key=len, reverse=True)


def detectar_candidatos(texto: str, gazetteer: list[dict]) -> list[dict]:
    """Devuelve menciones del gazetteer sin asignar IDs ni proponer spans finales."""
    candidatos: list[dict] = []
    for lugar in gazetteer:
        for forma in _formas_lugar(lugar):
            patron = re.compile(
                rf"(?<![\wáéíóúñü]){re.escape(forma)}(?![\wáéíóúñü])",
                re.IGNORECASE,
            )
            for coincidencia in patron.finditer(texto):
                candidatos.append(
                    {
                        "start": coincidencia.start(),
                        "end": coincidencia.end(),
                        "text": coincidencia.group(0),
                        "nombre": lugar.get("nombre"),
                        "type": lugar.get("tipo") or "UNKNOWN",
                        "place_class": lugar.get("clase") or "unknown",
                    }
                )
    ordenados = sorted(
        candidatos, key=lambda c: (-(c["end"] - c["start"]), c["start"])
    )
    aceptados: list[dict] = []
    for candidato in ordenados:
        solapa = any(
            not (
                candidato["end"] <= aceptado["start"]
                or candidato["start"] >= aceptado["end"]
            )
            for aceptado in aceptados
        )
        if not solapa:
            aceptados.append(candidato)
    return sorted(aceptados, key=lambda c: c["start"])


def notas_candidatos(candidatos: list[dict], limite: int = 20) -> list[str]:
    if not candidatos:
        return []
    notas = [
        "Candidatos de gazetteer (verificar en el texto; no son obligatorios):"
    ]
    for candidato in candidatos[:limite]:
        notas.append(
            f"- «{candidato['text']}» en [{candidato['start']}, "
            f"{candidato['end']}]: posible {candidato['type']} / "
            f"{candidato['place_class']}"
        )
    return notas


def construir_prompt(
    fila: dict, ejemplos: list[dict], candidatos: list[dict]
) -> str:
    return prompt_usuario(fila, ejemplos, notas=notas_candidatos(candidatos))


# ---------------------------------------------------------------------------
# Validación de reglas
# ---------------------------------------------------------------------------


def _problema(
    codigo: str, severidad: str, ruta: str, mensaje: str
) -> dict[str, Any]:
    return {
        "codigo": codigo,
        "severidad": severidad,
        "ruta": ruta,
        "mensaje": mensaje,
    }


def _validar_span(span: Any, texto: str, ruta: str) -> list[dict[str, Any]]:
    if not isinstance(span, dict):
        return [_problema("E001", "error", ruta, "el span no es un objeto")]
    inicio, fin = span.get("start"), span.get("end")
    if (
        not isinstance(inicio, int)
        or not isinstance(fin, int)
        or not (0 <= inicio < fin <= len(texto))
    ):
        return [
            _problema(
                "E001",
                "error",
                ruta,
                f"span fuera de rango: ({inicio}, {fin}) sobre {len(texto)} caracteres",
            )
        ]
    problemas: list[dict[str, Any]] = []
    esperado = texto[inicio:fin]
    if isinstance(span.get("text"), str) and span["text"] != esperado:
        problemas.append(
            _problema(
                "E002",
                "error",
                ruta,
                f"texto del span no coincide: «{span['text']}» != «{esperado}»",
            )
        )
    return problemas


def _ids_entidades(documento: dict) -> set[str]:
    return {
        str(entidad.get("id"))
        for entidad in documento.get("entities") or []
        if isinstance(entidad, dict) and entidad.get("id")
    }


def _validar_entidades(documento: dict, texto: str) -> list[dict[str, Any]]:
    problemas: list[dict[str, Any]] = []
    vistos: set[str] = set()
    for i, entidad in enumerate(documento.get("entities") or []):
        ruta = f"entities[{i}]"
        if not isinstance(entidad, dict):
            problemas.append(
                _problema("E003", "error", ruta, "la entidad no es un objeto")
            )
            continue
        identificador = entidad.get("id")
        if identificador in vistos:
            problemas.append(
                _problema("E004", "error", ruta, f"ID duplicado: {identificador}")
            )
        vistos.add(str(identificador))
        spans = entidad.get("spans") or []
        if not spans:
            problemas.append(
                _problema("E003", "error", ruta, "entidad sin spans")
            )
        for j, span in enumerate(spans):
            problemas.extend(
                _validar_span(span, texto, f"{ruta}.spans[{j}]")
            )
        if entidad.get("mention_type") == "associative" and (
            entidad.get("position") is not None
            or entidad.get("referent") is not None
        ):
            problemas.append(
                _problema(
                    "E005",
                    "error",
                    ruta,
                    "entidad asociativa con posición o referente geográfico",
                )
            )
    return problemas


def _validar_relaciones(documento: dict, texto: str) -> list[dict[str, Any]]:
    problemas: list[dict[str, Any]] = []
    ids = _ids_entidades(documento)
    vistos: set[tuple[Any, Any, Any]] = set()
    for i, relacion in enumerate(documento.get("relations") or []):
        ruta = f"relations[{i}]"
        if not isinstance(relacion, dict):
            problemas.append(
                _problema("R001", "error", ruta, "la relación no es un objeto")
            )
            continue
        fuente = relacion.get("source")
        objetivo = relacion.get("target")
        if fuente not in ids or objetivo not in ids:
            problemas.append(
                _problema(
                    "R001",
                    "error",
                    ruta,
                    f"referencia inexistente: {fuente} -> {objetivo}",
                )
            )
        if fuente and objetivo and fuente == objetivo:
            problemas.append(
                _problema("R002", "error", ruta, "relación reflexiva")
            )
        clave = (fuente, objetivo, relacion.get("predicate"))
        if clave in vistos:
            problemas.append(
                _problema(
                    "R003",
                    "advertencia",
                    ruta,
                    f"relación duplicada: {clave}",
                )
            )
        vistos.add(clave)
        evidencia = relacion.get("evidence") or []
        if not evidencia:
            problemas.append(
                _problema("R004", "error", ruta, "relación sin evidencia")
            )
        for j, span in enumerate(evidencia):
            problemas.extend(
                _validar_span(span, texto, f"{ruta}.evidence[{j}]")
            )
        if relacion.get("predicate") == "distance_of":
            if (
                not isinstance(relacion.get("value"), (int, float))
                or not relacion.get("unit")
                or relacion.get("distance_type") not in {"metric", "travel_time"}
            ):
                problemas.append(
                    _problema(
                        "R006",
                        "error",
                        ruta,
                        "distance_of sin valor, unidad o tipo de distancia",
                    )
                )
        if relacion.get("predicate") == "between" and not relacion.get("targets"):
            problemas.append(
                _problema("R007", "error", ruta, "between sin targets")
            )
        for objetivo_extra in relacion.get("targets") or []:
            if objetivo_extra not in ids:
                problemas.append(
                    _problema(
                        "R001",
                        "error",
                        ruta,
                        f"target inexistente: {objetivo_extra}",
                    )
                )
        if relacion.get("explicit") is False and not relacion.get("derived_from"):
            problemas.append(
                _problema(
                    "R008",
                    "advertencia",
                    ruta,
                    "relación inferida sin premisas",
                )
            )
    return problemas


def _validar_rutas(documento: dict, texto: str) -> list[dict[str, Any]]:
    problemas: list[dict[str, Any]] = []
    ids = _ids_entidades(documento)
    for i, ruta in enumerate(documento.get("routes") or []):
        prefijo = f"routes[{i}]"
        if not isinstance(ruta, dict):
            problemas.append(
                _problema("P001", "error", prefijo, "la ruta no es un objeto")
            )
            continue
        if not ruta.get("actor"):
            problemas.append(
                _problema("P007", "error", prefijo, "ruta sin actor")
            )
        pasos = ruta.get("steps") or []
        if not pasos:
            problemas.append(
                _problema("P001", "error", prefijo, "ruta sin pasos")
            )
        ordenes = [
            paso.get("order") for paso in pasos if isinstance(paso, dict)
        ]
        if ordenes != list(range(1, len(pasos) + 1)):
            problemas.append(
                _problema(
                    "P002",
                    "error",
                    prefijo,
                    f"orden de pasos inválido: {ordenes}",
                )
            )
        for j, paso in enumerate(pasos):
            if not isinstance(paso, dict):
                problemas.append(
                    _problema(
                        "P003",
                        "error",
                        f"{prefijo}.steps[{j}]",
                        "el paso no es un objeto",
                    )
                )
                continue
            for campo in ("landmark", "path"):
                referencia = paso.get(campo)
                if referencia and referencia not in ids:
                    problemas.append(
                        _problema(
                            "P003",
                            "error",
                            f"{prefijo}.steps[{j}].{campo}",
                            f"referencia inexistente: {referencia}",
                        )
                    )
            evidencia = paso.get("evidence") or []
            if not evidencia:
                problemas.append(
                    _problema(
                        "P008",
                        "error",
                        f"{prefijo}.steps[{j}]",
                        "paso sin evidencia",
                    )
                )
            for k, span in enumerate(evidencia):
                problemas.extend(
                    _validar_span(
                        span, texto, f"{prefijo}.steps[{j}].evidence[{k}]"
                    )
                )
        origen = ruta.get("origin")
        destino = ruta.get("destination")
        if (
            origen
            and pasos
            and isinstance(pasos[0], dict)
            and pasos[0].get("landmark") != origen
        ):
            problemas.append(
                _problema(
                    "P004",
                    "error",
                    f"{prefijo}.origin",
                    "origin no coincide con el primer paso",
                )
            )
        if (
            destino
            and pasos
            and isinstance(pasos[-1], dict)
            and pasos[-1].get("landmark") != destino
        ):
            problemas.append(
                _problema(
                    "P005",
                    "error",
                    f"{prefijo}.destination",
                    "destination no coincide con el último paso",
                )
            )
        actor_entidad = ruta.get("actor_entity")
        if actor_entidad and actor_entidad not in ids:
            problemas.append(
                _problema(
                    "P006",
                    "error",
                    f"{prefijo}.actor_entity",
                    f"referencia inexistente: {actor_entidad}",
                )
            )
    return problemas


def _ciclos_direccionales(
    relaciones: list[dict],
) -> list[dict[str, Any]]:
    """Detecta ciclos en los ejes norte-sur y este-oeste.

    Cada predicado cardinal se proyecta como una arista «mayor que» en uno o dos
    ejes. Así, `A north_of B` y `B south_of A` producen la misma arista y no se
    consideran contradictorias, mientras que `A north_of B` y `B north_of A`
    forman un ciclo.
    """
    problemas: list[dict[str, Any]] = []
    for eje in ("ns", "ew"):
        grafo: dict[str, set[str]] = defaultdict(set)
        for relacion in relaciones:
            if not isinstance(relacion, dict):
                continue
            if relacion.get("polarity", "positive") != "positive":
                continue
            if relacion.get("modality", "asserted") != "asserted":
                continue
            fuente = relacion.get("source")
            objetivo = relacion.get("target")
            if not fuente or not objetivo or fuente == objetivo:
                continue
            for nombre, signo in EJES.get(relacion.get("predicate"), ()):
                if nombre != eje:
                    continue
                origen, destino = (
                    (fuente, objetivo) if signo > 0 else (objetivo, fuente)
                )
                grafo[origen].add(destino)
        color: dict[str, int] = {}
        hay_ciclo = False

        def visitar(nodo: str) -> bool:
            color[nodo] = 1
            for vecino in grafo.get(nodo, ()):
                if color.get(vecino, 0) == 0:
                    if visitar(vecino):
                        return True
                elif color.get(vecino) == 1:
                    return True
            color[nodo] = 2
            return False

        for nodo in list(grafo):
            if color.get(nodo, 0) == 0 and visitar(nodo):
                hay_ciclo = True
                break
        if hay_ciclo:
            problemas.append(
                _problema(
                    "R005",
                    "advertencia",
                    "relations",
                    f"ciclo direccional en el eje {eje}",
                )
            )
    return problemas


def validar_reglas(documento: dict, texto: str) -> list[dict[str, Any]]:
    """Valida el documento final sin modificarlo."""
    problemas: list[dict[str, Any]] = []
    problemas.extend(_validar_entidades(documento, texto))
    problemas.extend(_validar_relaciones(documento, texto))
    problemas.extend(_validar_rutas(documento, texto))
    problemas.extend(_ciclos_direccionales(documento.get("relations") or []))
    return problemas


# ---------------------------------------------------------------------------
# Reparaciones deterministas
# ---------------------------------------------------------------------------


def reparar_documento(
    documento: dict, texto: str
) -> tuple[dict, list[str]]:
    """Aplica reparaciones conservadoras y devuelve el documento y el registro.

    Solo se reparan casos sin ambigüedad semántica: relaciones reflexivas o
    duplicadas y extremos de ruta incoherentes con sus pasos. Los ciclos y las
    referencias dudosas se conservan para que el validador los reporte.
    """
    reparaciones: list[str] = []

    relaciones: list[dict] = []
    vistos: set[tuple[Any, Any, Any]] = set()
    for relacion in documento.get("relations") or []:
        if not isinstance(relacion, dict):
            continue
        fuente = relacion.get("source")
        objetivo = relacion.get("target")
        if fuente and objetivo and fuente == objetivo:
            reparaciones.append(
                f"R002: relación {relacion.get('id')} reflexiva eliminada"
            )
            continue
        clave = (fuente, objetivo, relacion.get("predicate"))
        if clave in vistos:
            reparaciones.append(
                f"R003: relación {relacion.get('id')} duplicada eliminada"
            )
            continue
        vistos.add(clave)
        relaciones.append(relacion)
    documento["relations"] = relaciones

    for ruta in documento.get("routes") or []:
        if not isinstance(ruta, dict):
            continue
        pasos = ruta.get("steps") or []
        if not pasos or not isinstance(pasos[0], dict):
            continue
        origen = (
            pasos[0].get("landmark")
            if pasos[0].get("action") == "depart"
            else None
        )
        destino = (
            pasos[-1].get("landmark")
            if isinstance(pasos[-1], dict)
            and pasos[-1].get("action") == "arrive"
            else None
        )
        if ruta.get("origin") != origen:
            reparaciones.append(
                f"P004: origen de {ruta.get('id')} ajustado a {origen}"
            )
            ruta["origin"] = origen
        if ruta.get("destination") != destino:
            reparaciones.append(
                f"P005: destino de {ruta.get('id')} ajustado a {destino}"
            )
            ruta["destination"] = destino
    return documento, reparaciones


# ---------------------------------------------------------------------------
# Finalización y CLI
# ---------------------------------------------------------------------------


def _estado_reglas(problemas: list[dict]) -> str:
    if any(p.get("severidad") == "error" for p in problemas):
        return "inconsistent"
    if problemas:
        return "valid_with_warnings"
    return "valid"


def _nombre_archivo(doc_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", doc_id) + ".json"


def _cargar_json(ruta: Path) -> dict[str, dict]:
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


def _finalizar(
    documento: dict,
    texto: str,
    info_normalizacion: dict,
    problemas: list[dict],
    reparaciones: list[str],
) -> dict:
    avisos = list(documento.get("metadata", {}).get("warnings") or [])
    avisos.extend(reparaciones)
    avisos.extend(
        f"{p['codigo']}: {p['mensaje']}"
        for p in problemas
        if p.get("severidad") == "advertencia"
    )
    documento.setdefault("metadata", {})["warnings"] = avisos
    finalizar_documento(documento)
    errores_esquema = validar(documento)
    return {
        "schema_ok": not errores_esquema,
        "errores": errores_esquema,
        "normalizacion_ok": bool(info_normalizacion.get("schema_ok")),
        "descartes": info_normalizacion.get("descartes") or [],
        "avisos": avisos,
        "entidades": len(documento.get("entities") or []),
        "relaciones": len(documento.get("relations") or []),
        "rutas": len(documento.get("routes") or []),
        "reglas_ok": not any(
            p.get("severidad") == "error" for p in problemas
        ),
        "estado_reglas": _estado_reglas(problemas),
        "problemas_reglas": len(problemas),
        "reparaciones": len(reparaciones),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Baseline B4: pipeline lineal con validadores deterministas"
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
    parser.add_argument("--gazetteer", type=Path, default=GAZETTEER)
    parser.add_argument(
        "--sin-candidatos",
        action="store_true",
        help="no incluir candidatos del gazetteer en el prompt",
    )
    parser.add_argument(
        "--sin-reparaciones",
        action="store_true",
        help="no aplicar reparaciones deterministas; solo validar",
    )
    args = parser.parse_args(argv)

    salida = args.salida or SALIDA_POR_DEFECTO
    sistema_nombre = args.sistema or (
        "b4_lineal_zero_shot"
        if args.modo == "zero-shot"
        else "b4_lineal_few_shot"
    )
    modelo = args.modelo
    if args.proveedor == "gemini" and modelo in (None, "", "modelo-demo"):
        modelo = MODELO_GEMINI_POR_DEFECTO
    cache = None
    if not args.sin_cache:
        cache = args.cache or (
            RAIZ
            / "05_implementacion"
            / "datos"
            / "cache"
            / f"{sistema_nombre}.json"
        )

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
        ejemplos = (
            cargar_ejemplos(ruta_ejemplos) if ruta_ejemplos else cargar_ejemplos()
        )
        ejemplos = ejemplos[: max(0, args.num_ejemplos)]
        if not ejemplos:
            print("No hay ejemplos few-shot disponibles.", file=sys.stderr)
            return 2

    gazetteer = [] if args.sin_candidatos else cargar_gazetteer(args.gazetteer)
    validacion = _cargar_json(salida / "_validacion.json")
    reglas = _cargar_json(salida / "_reglas.json")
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
        "reparaciones": 0,
        "con_advertencias": 0,
        "inconsistentes": 0,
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
        candidatos = (
            detectar_candidatos(texto, gazetteer) if gazetteer else []
        )
        usuario = construir_prompt(fila, ejemplos, candidatos)
        problemas: list[dict] = []
        reparaciones: list[str] = []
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
                (crudas / f"{doc_id}.txt").write_text(
                    bruto, encoding="utf-8"
                )
            payload = limpiar_json(bruto)
            documento_json, info_normalizacion = normalizar_payload(
                payload,
                doc_id=doc_id,
                source=source_desde_fila(fila, doc_id),
                extractor=sistema_nombre,
                modelo=modelo,
                texto=texto,
            )
            if not args.sin_reparaciones:
                documento_json, reparaciones = reparar_documento(
                    documento_json, texto
                )
            problemas = validar_reglas(documento_json, texto)
            info = _finalizar(
                documento_json,
                texto,
                info_normalizacion,
                problemas,
                reparaciones,
            )
            info["error"] = None
            info["caracteres_respuesta"] = len(bruto)
            info["candidatos"] = len(candidatos)
        except (ErrorLLM, ValueError, json.JSONDecodeError) as error:
            mensaje = f"{type(error).__name__}: {error}"
            documento_json = _documento_error(
                fila, doc_id, sistema_nombre, modelo, mensaje
            )
            info = {
                "schema_ok": False,
                "errores": validar(documento_json),
                "normalizacion_ok": False,
                "descartes": [],
                "avisos": [mensaje],
                "error": mensaje,
                "entidades": 0,
                "relaciones": 0,
                "rutas": 0,
                "reglas_ok": False,
                "estado_reglas": "error_llm",
                "problemas_reglas": 0,
                "reparaciones": 0,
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
                "normalizacion_ok": False,
                "descartes": [],
                "avisos": [mensaje],
                "error": mensaje,
                "entidades": 0,
                "relaciones": 0,
                "rutas": 0,
                "reglas_ok": False,
                "estado_reglas": "error_llm",
                "problemas_reglas": 0,
                "reparaciones": 0,
                "traza": traceback.format_exc(limit=3),
            }
            totales["errores"] += 1
            errores.append({"doc_id": doc_id, "error": mensaje})

        escribir_json(destino, documento_json)
        validacion[doc_id] = info
        reglas[doc_id] = {
            "estado": info.get("estado_reglas"),
            "problemas": problemas,
            "reparaciones": reparaciones,
        }
        totales["procesadas"] += 1
        totales["entidades"] += int(info.get("entidades") or 0)
        totales["relaciones"] += int(info.get("relaciones") or 0)
        totales["rutas"] += int(info.get("rutas") or 0)
        totales["reparaciones"] += int(info.get("reparaciones") or 0)
        if info.get("estado_reglas") == "valid_with_warnings":
            totales["con_advertencias"] += 1
        if info.get("estado_reglas") == "inconsistent":
            totales["inconsistentes"] += 1
        if not info.get("schema_ok"):
            totales["invalidas"] += 1
        if info.get("descartes"):
            totales["con_descartes"] += 1
        if args.pausa > 0 and indice < len(filas):
            time.sleep(args.pausa)
        print(
            f"[{indice}/{len(filas)}] {doc_id}: "
            f"{info.get('entidades', 0)} entidades, "
            f"{info.get('relaciones', 0)} relaciones, "
            f"{info.get('rutas', 0)} rutas, "
            f"{info.get('reparaciones', 0)} reparaciones"
            + (
                ""
                if info.get("estado_reglas") == "valid"
                else f"  [{info.get('estado_reglas')}]"
            )
        )

    escribir_json(salida / "_validacion.json", validacion)
    escribir_json(salida / "_reglas.json", reglas)
    escribir_json(
        salida / "_resumen.json",
        {
            "sistema": sistema_nombre,
            "modo": args.modo,
            "proveedor": args.proveedor,
            "modelo": modelo,
            "candidatos_gazetteer": not args.sin_candidatos,
            "reparaciones_activas": not args.sin_reparaciones,
            "oraciones": len(filas),
            "totales": totales,
            "errores": errores,
            "duracion_s": round(time.time() - inicio, 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        },
    )

    print()
    print(f"Oraciones anotadas: {totales['procesadas']}")
    print(
        f"Entidades: {totales['entidades']}  "
        f"Relaciones: {totales['relaciones']}  "
        f"Rutas: {totales['rutas']}"
    )
    print(
        f"Reparaciones: {totales['reparaciones']}  "
        f"Con advertencias: {totales['con_advertencias']}  "
        f"Inconsistentes: {totales['inconsistentes']}"
    )
    print(f"Documentos inválidos: {totales['invalidas']}")
    print(f"Documentos con descartes: {totales['con_descartes']}")
    print(f"Salida: {salida}")
    return 0 if totales["errores"] == 0 else 1


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
