"""Harness de evaluación de extracción espacial v0.2.

Uso:
  python -m evaluacion.evaluar --gold DIR_GOLD --pred DIR_PRED \
      [--oraciones oraciones.jsonl] [--json reporte.json] [--markdown reporte.md]

El directorio de referencia y el de predicciones contienen un `.json` por
documento. El `doc_id` se toma del contenido, no del nombre del archivo.

La tasa de validez de esquema (SVR) se lee del sidecar `_validacion.json` que
generan los baselines. Si no existe, se valida directamente cada predicción.
"""
from __future__ import annotations

import argparse
import csv
import fnmatch
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

from .bootstrap import intervalos
from .metricas import agregar, documento, resumen

RAIZ = Path(__file__).resolve().parents[2]
ESQUEMA = RAIZ / "06_corpus" / "esquema" / "spatial-annotation-0.2.json"


# ---------------------------------------------------------------------------
# Carga
# ---------------------------------------------------------------------------


def cargar_directorio(directorio: Path, excluir: list[str] | None = None) -> dict[str, dict]:
    excluir = excluir or []
    docs: dict[str, dict] = {}
    for ruta in sorted(Path(directorio).glob("*.json")):
        if ruta.name.startswith("_"):
            continue
        if any(fnmatch.fnmatch(ruta.name, patron) for patron in excluir):
            continue
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(datos, dict):
            raise ValueError(f"{ruta}: el documento no es un objeto JSON")
        doc_id = datos.get("doc_id")
        if not doc_id:
            raise ValueError(f"{ruta}: falta doc_id")
        if doc_id in docs:
            raise ValueError(f"doc_id duplicado: {doc_id}")
        docs[doc_id] = datos
    return docs


def cargar_estratos(ruta: Path) -> dict[str, str]:
    if ruta.suffix.lower() == ".jsonl":
        filas = [
            json.loads(linea)
            for linea in ruta.read_text(encoding="utf-8").splitlines()
            if linea.strip()
        ]
    elif ruta.suffix.lower() == ".csv":
        with ruta.open(encoding="utf-8-sig", newline="") as archivo:
            filas = list(csv.DictReader(archivo))
    else:
        raise ValueError("--oraciones debe ser .jsonl o .csv")
    estratos: dict[str, str] = {}
    for fila in filas:
        doc_id = fila.get("doc_id") or fila.get("oracion_id")
        estrato = fila.get("estrato")
        if doc_id and estrato:
            estratos[str(doc_id)] = str(estrato)
    return estratos


def cargar_svr(directorio: Path) -> dict[str, dict]:
    ruta = Path(directorio) / "_validacion.json"
    if not ruta.exists():
        return {}
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    if not isinstance(datos, dict):
        return {}
    return {k: v for k, v in datos.items() if isinstance(v, dict)}


# ---------------------------------------------------------------------------
# Validación
# ---------------------------------------------------------------------------


def errores_esquema(documento_json: dict, validador: Draft202012Validator) -> list[str]:
    errores = sorted(validador.iter_errors(documento_json), key=lambda e: list(e.path))
    return [f"{e.json_path}: {e.message}" for e in errores]


def contar_estados(documentos: dict[str, dict]) -> dict[str, int]:
    """Cuenta documentos por `status`; los que no lo declaran van a `desconocido`."""
    cuenta = {"ok": 0, "no_spatial_content": 0, "error": 0, "desconocido": 0}
    for documento in documentos.values():
        estado = documento.get("status")
        cuenta[estado if estado in cuenta else "desconocido"] += 1
    return cuenta


def vacios_inesperados(gold: dict[str, dict], pred: dict[str, dict]) -> list[str]:
    """Documentos predichos como sin contenido cuando la referencia sí lo tiene."""
    return sorted(
        doc_id
        for doc_id in set(gold) & set(pred)
        if pred[doc_id].get("status") == "no_spatial_content"
        and (
            gold[doc_id].get("entities")
            or gold[doc_id].get("relations")
            or gold[doc_id].get("routes")
        )
    )


# ---------------------------------------------------------------------------
# Presentación
# ---------------------------------------------------------------------------


def _fmt(valor: float | None, decimales: int = 3) -> str:
    return "—" if valor is None else f"{valor:.{decimales}f}"


def _tabla_principal(agregado: dict, bootstrap: dict) -> list[str]:
    def intervalo(nombre: str) -> str:
        datos = bootstrap.get(nombre)
        if not datos:
            return ""
        return f"{_fmt(datos.get('ic_bajo'))}–{_fmt(datos.get('ic_alto'))}"

    filas = [
        ("Spans exactos (F1)", agregado["spans_exactos"]["f1"], "f1_spans_exactos"),
        ("Spans relajados (F1)", agregado["spans_relajados"]["f1"], "f1_spans_relajados"),
        ("Tipos de entidad (F1)", agregado["tipos"]["f1"], "f1_tipos"),
        ("Tipos (macro-F1)", agregado["tipos"]["macro_f1"], "macro_f1_tipos"),
        ("Exactitud de tipo | span exacto", agregado["tipos"]["exactitud"], "exactitud_tipo"),
        ("Exactitud de clase | span exacto", agregado["clase"]["exactitud"], "exactitud_clase"),
        ("Exactitud de mención | span exacto", agregado["mencion"]["exactitud"], "exactitud_mencion"),
        ("Relaciones (F1)", agregado["relaciones"]["f1"], "f1_relaciones"),
        ("Relaciones estrictas (F1)", agregado["relaciones_estrictas"]["f1"], "f1_relaciones_estrictas"),
        ("Predicado (macro-F1)", agregado["relaciones"]["macro_f1_predicado"], "macro_f1_predicado"),
        ("Categoría (macro-F1)", agregado["relaciones"]["macro_f1_categoria"], "macro_f1_categoria"),
        ("Pasos de ruta (F1)", agregado["rutas"]["f1_pasos"], "f1_pasos"),
        ("Similitud de rutas", agregado["rutas"]["similitud_media"], "similitud_rutas"),
        ("Rutas exactas (tasa)", agregado["rutas"]["tasa_exacta"], "tasa_rutas_exactas"),
        ("Evidencia anclada (EGR)", agregado["egr"]["tasa"], "egr"),
        ("Documentos exactos (EM)", agregado["em"]["tasa"], "em"),
        ("Validez de esquema (SVR)", agregado["svr"]["tasa"], "svr"),
    ]
    lineas = [
        "| Métrica | Valor | IC 95 % |",
        "|---|---:|---:|",
    ]
    for etiqueta, valor, clave in filas:
        lineas.append(f"| {etiqueta} | {_fmt(valor)} | {intervalo(clave)} |")
    return lineas


def _tabla_estados(estados: dict) -> list[str]:
    if not estados:
        return ["- Sin información de estado."]
    gold = estados.get("gold", {})
    pred = estados.get("pred", {})
    inesperados = estados.get("vacios_inesperados") or []
    lineas = [
        "| Conjunto | ok | sin contenido | error | desconocido |",
        "|---|---:|---:|---:|---:|",
        "| Gold | {ok} | {sin} | {error} | {desc} |".format(
            ok=gold.get("ok", 0),
            sin=gold.get("no_spatial_content", 0),
            error=gold.get("error", 0),
            desc=gold.get("desconocido", 0),
        ),
        "| Pred | {ok} | {sin} | {error} | {desc} |".format(
            ok=pred.get("ok", 0),
            sin=pred.get("no_spatial_content", 0),
            error=pred.get("error", 0),
            desc=pred.get("desconocido", 0),
        ),
        "",
        f"- **Vacíos inesperados** (predicción sin contenido con referencia no vacía): {len(inesperados)}",
    ]
    if inesperados:
        muestra = ", ".join(inesperados[:10])
        sufijo = " …" if len(inesperados) > 10 else "" ""
        lineas.append(f"  - {muestra}{sufijo}")
    return lineas


def _tabla_estratos(por_estrato: dict[str, dict]) -> list[str]:
    lineas = [
        "| Estrato | Docs | F1 exacto | F1 relajado | F1 tipos | F1 relaciones | EGR |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for estrato in sorted(por_estrato):
        datos = por_estrato[estrato]
        lineas.append(
            "| {estrato} | {docs} | {exacto} | {relajado} | {tipos} | {relaciones} | {egr} |".format(
                estrato=estrato,
                docs=datos["documentos"],
                exacto=_fmt(datos["spans_exactos"]["f1"]),
                relajado=_fmt(datos["spans_relajados"]["f1"]),
                tipos=_fmt(datos["tipos"]["f1"]),
                relaciones=_fmt(datos["relaciones"]["f1"]),
                egr=_fmt(datos["egr"]["tasa"]),
            )
        )
    return lineas


def generar_markdown(reporte: dict) -> str:
    meta = reporte["metadata"]
    agregado = reporte["agregado"]
    lineas = [
        f"# Evaluación de {meta['sistema']}",
        "",
        f"- **Referencia:** `{meta['gold']}`",
        f"- **Predicción:** `{meta['pred']}`",
        f"- **Documentos comunes:** {meta['documentos_comunes']}",
        f"- **Fecha:** {meta['fecha']}",
        f"- **Bootstrap:** {meta['iteraciones']} réplicas, semilla {meta['semilla']}",
        "",
        "## Métricas globales",
        "",
        *_tabla_principal(agregado, reporte.get("bootstrap", {})),
        "",
    ]
    if reporte.get("por_estrato"):
        lineas.extend(
            [
                "## Por estrato",
                "",
                *_tabla_estratos(reporte["por_estrato"]),
                "",
            ]
        )
    lineas.extend(
        [
            "## Conteos",
            "",
            f"- Entidades: gold {agregado['entidades_gold']}, pred {agregado['entidades_pred']}",
            f"- Relaciones: gold {agregado['relaciones']['tp'] + agregado['relaciones']['fn']}, "
            f"pred {agregado['relaciones']['tp'] + agregado['relaciones']['fp']}",
            f"- Rutas: gold {agregado['rutas']['rutas_gold']}, pred {agregado['rutas']['rutas_pred']}",
            f"- Documentos exactos: {agregado['em']['aciertos']} de {agregado['em']['total']}",
            f"- Predicciones válidas: {agregado['svr']['validos']} de {agregado['svr']['total']}",
            "",
            "## Estado de los documentos",
            "",
            *_tabla_estados(reporte.get("estados") or {}),
            "",
            "## Notas",
            "",
            "- El emparejamiento estricto exige spans idénticos; el relajado admite solapamiento.",
            "- Las relaciones y los landmarks de las rutas se comparan en el espacio de entidades",
            "  de la referencia, no por ID.",
            "- EGR es la proporción de elementos predichos cuya evidencia se solapa con la",
            "  evidencia de la referencia. No sustituye la tasa de alucinación por adjudicación humana.",
            "- EM compara la forma canónica completa (entidades, relaciones y rutas) e ignora",
            "  IDs, confianza y notas.",
            "",
        ]
    )
    return "\n".join(lineas)


# ---------------------------------------------------------------------------
# Principal
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Evalúa predicciones de extracción espacial v0.2")
    parser.add_argument("--gold", required=True, type=Path, help="directorio de referencia")
    parser.add_argument("--pred", required=True, type=Path, help="directorio de predicciones")
    parser.add_argument("--oraciones", type=Path, default=None, help="JSONL/CSV con doc_id y estrato")
    parser.add_argument("--json", type=Path, default=None, help="reporte JSON de salida")
    parser.add_argument("--markdown", type=Path, default=None, help="reporte Markdown de salida")
    parser.add_argument("--esquema", type=Path, default=ESQUEMA)
    parser.add_argument("--sistema", default="sistema", help="nombre del sistema evaluado")
    parser.add_argument("--excluir", action="append", default=[], metavar="PATRON")
    parser.add_argument("--iteraciones", type=int, default=1000)
    parser.add_argument("--semilla", type=int, default=13)
    args = parser.parse_args(argv)

    validador = Draft202012Validator(
        json.loads(args.esquema.read_text(encoding="utf-8")),
        format_checker=FormatChecker(),
    )
    gold = cargar_directorio(args.gold)
    pred = cargar_directorio(args.pred, args.excluir)
    comunes = sorted(set(gold) & set(pred))
    if not comunes:
        print("No hay documentos comunes entre gold y pred.", file=sys.stderr)
        return 2

    sidecar = cargar_svr(args.pred)
    metricas: dict[str, dict] = {}
    for doc_id in comunes:
        svr = sidecar.get(doc_id, {}).get("schema_ok")
        if svr is None:
            svr = not errores_esquema(pred[doc_id], validador)
        metricas[doc_id] = documento(gold[doc_id], pred[doc_id], svr=bool(svr))

    agregado = agregar(metricas)
    por_estrato: dict[str, dict] = {}
    if args.oraciones:
        estratos = cargar_estratos(args.oraciones)
        grupos: dict[str, dict[str, dict]] = {}
        sin_estrato: dict[str, dict] = {}
        for doc_id, datos in metricas.items():
            estrato = estratos.get(doc_id)
            if estrato:
                grupos.setdefault(estrato, {})[doc_id] = datos
            else:
                sin_estrato[doc_id] = datos
        for estrato, grupo in grupos.items():
            por_estrato[estrato] = agregar(grupo)
        if sin_estrato:
            por_estrato["sin_estrato"] = agregar(sin_estrato)

    bootstrap = (
        intervalos(metricas, iteraciones=args.iteraciones, semilla=args.semilla)
        if args.iteraciones > 0
        else {}
    )

    reporte = {
        "metadata": {
            "sistema": args.sistema,
            "gold": str(args.gold),
            "pred": str(args.pred),
            "esquema": str(args.esquema),
            "documentos_comunes": len(comunes),
            "solo_gold": sorted(set(gold) - set(pred)),
            "solo_pred": sorted(set(pred) - set(gold)),
            "iteraciones": args.iteraciones,
            "semilla": args.semilla,
            "fecha": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "svr_fuente": "sidecar" if sidecar else "validacion_directa",
        },
        "agregado": agregado,
        "estados": {
            "gold": contar_estados(gold),
            "pred": contar_estados(pred),
            "vacios_inesperados": vacios_inesperados(gold, pred),
        },
        "resumen": resumen(agregado),
        "por_estrato": por_estrato,
        "por_documento": metricas,
        "bootstrap": bootstrap,
        "errores_esquema": {
            "gold": {doc_id: errores_esquema(doc, validador) for doc_id, doc in gold.items()},
            "pred": {doc_id: errores_esquema(doc, validador) for doc_id, doc in pred.items()},
        },
    }

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(generar_markdown(reporte), encoding="utf-8")

    print(f"Documentos comunes: {len(comunes)}")
    print(
        "Spans exactos: F1={}  relajados: F1={}".format(
            _fmt(agregado["spans_exactos"]["f1"]),
            _fmt(agregado["spans_relajados"]["f1"]),
        )
    )
    print(
        "Tipos: F1={}  Relaciones: F1={}  Rutas: F1 pasos={}".format(
            _fmt(agregado["tipos"]["f1"]),
            _fmt(agregado["relaciones"]["f1"]),
            _fmt(agregado["rutas"]["f1_pasos"]),
        )
    )
    print(
        "EGR={}  EM={}  SVR={}".format(
            _fmt(agregado["egr"]["tasa"]),
            _fmt(agregado["em"]["tasa"]),
            _fmt(agregado["svr"]["tasa"]),
        )
    )
    estados_pred = reporte["estados"]["pred"]
    print(
        "Estado pred: ok={}  sin_contenido={}  error={}  vacios_inesperados={}".format(
            estados_pred["ok"],
            estados_pred["no_spatial_content"],
            estados_pred["error"],
            len(reporte["estados"]["vacios_inesperados"]),
        )
    )
    if reporte["metadata"]["solo_gold"]:
        print(f"Solo en gold: {', '.join(reporte['metadata']['solo_gold'])}")
    if reporte["metadata"]["solo_pred"]:
        print(f"Solo en pred: {', '.join(reporte['metadata']['solo_pred'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
