"""Resume la demostración con Gemini sin usar anotación gold.

No calcula precisión: calcula cobertura, validez de esquema, estados y
concordancia entre sistemas. La concordancia se etiqueta como tal en el informe.

Uso (desde la raíz del proyecto):
  python 05_implementacion/demo/resumir_demo.py
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "05_implementacion"))

from baselines.comun import cargar_oraciones, validar  # noqa: E402
from evaluacion.metricas import agregar, documento  # noqa: E402

SALIDAS = RAIZ / "05_implementacion" / "datos" / "salidas" / "demo"
REPORTES = RAIZ / "05_implementacion" / "datos" / "reportes"
ORACIONES = RAIZ / "06_corpus" / "demo" / "oraciones_demo.jsonl"

SISTEMAS = {
    "b0": "B0 · reglas + gazetteer",
    "b1_gemini": "B1 · Gemini zero-shot",
    "b1_gemini_r2": "B1 · Gemini zero-shot (repetición)",
    "b2_gemini": "B2 · Gemini few-shot",
    "b4_gemini": "B4 · pipeline lineal + validadores",
}

PAREJAS = [
    ("b1_gemini", "b1_gemini_r2", "Estabilidad: misma configuración, dos ejecuciones"),
    ("b1_gemini", "b2_gemini", "Sensibilidad al prompt: zero-shot frente a few-shot"),
    ("b1_gemini", "b4_gemini", "Efecto del pipeline: B1 frente a B4"),
    ("b0", "b1_gemini", "Concordancia con el baseline determinista"),
]


def cargar_documentos(directorio: Path) -> dict[str, dict]:
    if not directorio.exists():
        return {}
    documentos = {}
    for ruta in sorted(directorio.glob("*.json")):
        if ruta.name.startswith("_"):
            continue
        try:
            documentos[ruta.stem] = json.loads(ruta.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
    return documentos


def cargar_json(ruta: Path) -> dict:
    if not ruta.exists():
        return {}
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}
    return datos if isinstance(datos, dict) else {}


def _tiene_extraccion(documento_json: dict) -> bool:
    return bool(
        documento_json.get("entities")
        or documento_json.get("relations")
        or documento_json.get("routes")
    )


def _motivos_descarte(validacion: dict, documentos: dict) -> dict[str, int]:
    """Agrupa los motivos de descarte, normalizando el identificador."""
    motivos: Counter = Counter()
    for doc_id, info in validacion.items():
        if doc_id not in documentos or not isinstance(info, dict):
            continue
        for motivo in info.get("descartes") or []:
            motivos[_normalizar_motivo(str(motivo))] += 1
    return dict(sorted(motivos.items(), key=lambda par: (-par[1], par[0])))


def _normalizar_motivo(motivo: str) -> str:
    """Quita el número de relación o ruta para poder agregar motivos."""
    partes = motivo.split()
    if len(partes) >= 2 and partes[0] == "relación" and partes[1].startswith("rel_"):
        return "relación: " + " ".join(partes[2:])
    if len(partes) >= 2 and partes[0] == "ruta":
        return "ruta: " + " ".join(partes[2:])
    return motivo


def resumen_sistema(directorio: Path, documentos: dict[str, dict]) -> dict:
    estados = Counter(doc.get("status") or "desconocido" for doc in documentos.values())
    resumen = cargar_json(directorio / "_resumen.json")
    validacion = cargar_json(directorio / "_validacion.json")
    reglas = cargar_json(directorio / "_reglas.json")
    if reglas:
        reparaciones = sum(
            len((reglas.get(doc_id) or {}).get("reparaciones") or [])
            for doc_id in documentos
        )
    else:
        reparaciones = 0
    con_extraccion = sum(
        1 for doc in documentos.values() if _tiene_extraccion(doc)
    )
    return {
        "documentos": len(documentos),
        "entidades": sum(len(d.get("entities") or []) for d in documentos.values()),
        "relaciones": sum(len(d.get("relations") or []) for d in documentos.values()),
        "rutas": sum(len(d.get("routes") or []) for d in documentos.values()),
        "estados": {
            "ok": estados.get("ok", 0),
            "no_spatial_content": estados.get("no_spatial_content", 0),
            "error": estados.get("error", 0),
            "desconocido": estados.get("desconocido", 0),
        },
        "validos": sum(1 for d in documentos.values() if not validar(d)),
        "con_descartes": sum(
            1
            for doc_id, info in validacion.items()
            if doc_id in documentos
            and isinstance(info, dict)
            and info.get("descartes")
        ),
        "descartes_motivos": _motivos_descarte(validacion, documentos),
        "errores_llm": [
            {"doc_id": doc_id, "error": (info or {}).get("error")}
            for doc_id, info in sorted(validacion.items())
            if doc_id in documentos
            and isinstance(info, dict)
            and info.get("error")
        ],
        "con_extraccion": con_extraccion,
        "tasa_extraccion": (
            con_extraccion / len(documentos) if documentos else None
        ),
        "reparaciones": reparaciones,
        "modelo": resumen.get("modelo"),
        "duracion": resumen.get("duracion_segundos"),
    }


def concordancia(
    referencia: dict[str, dict], prediccion: dict[str, dict]
) -> dict:
    comunes = sorted(set(referencia) & set(prediccion))
    por_documento = {
        doc_id: documento(
            referencia[doc_id],
            prediccion[doc_id],
            svr=not validar(prediccion[doc_id]),
        )
        for doc_id in comunes
    }
    if not por_documento:
        return {"documentos": 0}
    agregado = agregar(por_documento)
    return {
        "documentos": agregado["documentos"],
        "spans_f1": agregado["spans_exactos"]["f1"],
        "relaciones_f1": agregado["relaciones"]["f1"],
        "pasos_f1": agregado["rutas"]["f1_pasos"],
        "entidades_ref": agregado["entidades_gold"],
        "entidades_pred": agregado["entidades_pred"],
    }


def _fmt(valor: float | None, decimales: int = 3) -> str:
    return "—" if valor is None else f"{valor:.{decimales}f}"


def _texto_span(documento_json: dict, span: dict, oraciones: dict[str, str]) -> str:
    texto = span.get("text")
    if texto:
        return str(texto)
    base = oraciones.get(documento_json.get("doc_id", ""), "")
    inicio, fin = span.get("start"), span.get("end")
    if isinstance(inicio, int) and isinstance(fin, int):
        return base[inicio:fin]
    return "?"


def _entidades(documento_json: dict, oraciones: dict[str, str]) -> dict[str, str]:
    resultado = {}
    for entidad in documento_json.get("entities") or []:
        textos = [
            _texto_span(documento_json, span, oraciones)
            for span in entidad.get("spans") or []
        ]
        resultado[entidad.get("id")] = " / ".join(textos) or entidad.get("head") or "?"
    return resultado


def _evidencia(documento_json: dict, spans: list[dict], oraciones: dict[str, str]) -> str:
    textos = [_texto_span(documento_json, span, oraciones) for span in spans or []]
    return " / ".join(textos)


def _fila_ejemplo(
    documento_json: dict, oraciones: dict[str, str]
) -> tuple[list[str], list[str], list[str]]:
    nombres = _entidades(documento_json, oraciones)
    entidades = [
        f"{nombres.get(entidad.get('id'), '?')} [{entidad.get('type')}]"
        for entidad in documento_json.get("entities") or []
    ]
    relaciones = []
    for relacion in documento_json.get("relations") or []:
        origen = nombres.get(relacion.get("source"), "?")
        destino = nombres.get(relacion.get("target"), "?")
        evidencia = _evidencia(
            documento_json, relacion.get("evidence") or [], oraciones
        )
        relaciones.append(
            f"{origen} —{relacion.get('predicate')}→ {destino} "
            f"(«{evidencia}»)"
        )
    rutas = []
    for ruta in documento_json.get("routes") or []:
        origen = nombres.get(ruta.get("origin"), "—")
        destino = nombres.get(ruta.get("destination"), "—")
        pasos = "; ".join(
            f"{paso.get('action')} {nombres.get(paso.get('landmark'), '')}".strip()
            for paso in ruta.get("steps") or []
        )
        rutas.append(f"{origen} → {destino}: {pasos}")
    return entidades, relaciones, rutas


def ejemplos_markdown(documentos: dict[str, dict], oraciones: dict[str, str]) -> list[str]:
    lineas = [
        "| Oración | Entidades | Relaciones | Rutas |",
        "|---|---|---|---|",
    ]
    for doc_id in sorted(documentos):
        entidades, relaciones, rutas = _fila_ejemplo(documentos[doc_id], oraciones)
        lineas.append(
            "| {oracion} | {entidades} | {relaciones} | {rutas} |".format(
                oracion=oraciones.get(doc_id, doc_id).replace("|", "\\|"),
                entidades=("; ".join(entidades) if entidades else "—").replace("|", "\\|"),
                relaciones=("; ".join(relaciones) if relaciones else "—").replace("|", "\\|"),
                rutas=("; ".join(rutas) if rutas else "—").replace("|", "\\|"),
            )
        )
    return lineas


def controles_markdown(
    documentos: dict[str, dict], oraciones: dict[str, str]
) -> list[str]:
    lineas = [
        "| Oración | Estado | Entidades | Relaciones | Rutas |",
        "|---|---|---|---|---|",
    ]
    for doc_id in sorted(documentos):
        documento_json = documentos[doc_id]
        entidades, relaciones, rutas = _fila_ejemplo(documento_json, oraciones)
        lineas.append(
            "| {oracion} | {estado} | {entidades} | {relaciones} | {rutas} |".format(
                oracion=oraciones.get(doc_id, doc_id).replace("|", "\\|"),
                estado=documento_json.get("status") or "—",
                entidades=("; ".join(entidades) if entidades else "—").replace("|", "\\|"),
                relaciones=("; ".join(relaciones) if relaciones else "—").replace("|", "\\|"),
                rutas=("; ".join(rutas) if rutas else "—").replace("|", "\\|"),
            )
        )
    return lineas


def cobertura(
    referencia: dict[str, dict], prediccion: dict[str, dict], oraciones: dict[str, str]
) -> tuple[list[str], list[str]]:
    def textos(documentos: dict[str, dict]) -> set[str]:
        encontrados = set()
        for doc in documentos.values():
            for entidad in doc.get("entities") or []:
                for span in entidad.get("spans") or []:
                    texto = _texto_span(doc, span, oraciones).strip().lower()
                    if texto:
                        encontrados.add(texto)
        return encontrados

    solo_pred = sorted(textos(prediccion) - textos(referencia))
    solo_ref = sorted(textos(referencia) - textos(prediccion))
    return solo_pred, solo_ref


def generar_markdown(reporte: dict) -> str:
    lineas = [
        "# Demostración con Gemini: resultados preliminares sin gold",
        "",
        f"- **Texto:** {reporte['texto']} ({reporte['oraciones']} oraciones narrativas"
        f" + {reporte.get('controles_total', 0)} controles negativos)",
        f"- **Modelo:** `{reporte['modelo']}`",
        f"- **Fecha:** {reporte['fecha']}",
        "- **Referencia humana:** no disponible. No se calcula precisión.",
        "",
        "## Cobertura y validez",
        "",
        "| Sistema | Docs | Entidades | Relaciones | Rutas | ok | sin contenido | error | Válidos | Con descartes | Reparaciones |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for clave, resumen in reporte["sistemas"].items():
        if not resumen["documentos"]:
            continue
        lineas.append(
            "| {nombre} | {docs} | {ent} | {rel} | {rut} | {ok} | {sin} | {error} | "
            "{validos}/{docs} | {desc} | {rep} |".format(
                nombre=SISTEMAS.get(clave, clave),
                docs=resumen["documentos"],
                ent=resumen["entidades"],
                rel=resumen["relaciones"],
                rut=resumen["rutas"],
                ok=resumen["estados"]["ok"],
                sin=resumen["estados"]["no_spatial_content"],
                error=resumen["estados"]["error"],
                validos=resumen["validos"],
                desc=resumen.get("con_descartes", 0),
                rep=resumen["reparaciones"],
            )
        )

    controles = reporte.get("controles") or {}
    if controles.get("total"):
        lineas.extend(
            [
                "",
                "## Controles negativos (oraciones sin información geográfica)",
                "",
                f"Se añadieron {controles['total']} oraciones construidas sin nombres de "
                "lugar ni relaciones espaciales. No son gold: son controles de sanidad. "
                "Cualquier extracción en ellas es un falso positivo por construcción.",
                "",
                "| Sistema | Controles | Sin contenido | `ok` | Con extracción | Tasa de FP | Entidades | Relaciones | Rutas |",
                "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for clave, resumen in controles["sistemas"].items():
            if not resumen["documentos"]:
                continue
            tasa = resumen.get("tasa_extraccion")
            tasa_texto = "—" if tasa is None else f"{100 * tasa:.0f} %"
            lineas.append(
                "| {nombre} | {docs} | {sin} | {ok} | {fp}/{docs} | {tasa} | "
                "{ent} | {rel} | {rut} |".format(
                    nombre=SISTEMAS.get(clave, clave),
                    docs=resumen["documentos"],
                    sin=resumen["estados"]["no_spatial_content"],
                    ok=resumen["estados"]["ok"],
                    fp=resumen.get("con_extraccion", 0),
                    tasa=tasa_texto,
                    ent=resumen["entidades"],
                    rel=resumen["relaciones"],
                    rut=resumen["rutas"],
                )
            )
        lineas.extend(
            [
                "",
                "### Detalle de los controles (B1, Gemini zero-shot)",
                "",
                *reporte.get("detalle_controles", []),
            ]
        )

    lineas.extend(
        [
            "",
            "## Concordancia entre sistemas",
            "",
            "Estas cifras **no son precisión**: miden cuánto coincide un sistema con "
            "otro. La referencia de cada fila es el primer sistema de la pareja.",
            "",
            "| Pareja | Docs | F1 spans | F1 relaciones | F1 pasos | Lectura |",
            "|---|---:|---:|---:|---:|---|",
        ]
    )
    for pareja in reporte["parejas"]:
        if not pareja.get("documentos"):
            continue
        lineas.append(
            "| {a} ↔ {b} | {docs} | {spans} | {rel} | {pasos} | {lectura} |".format(
                a=SISTEMAS.get(pareja["a"], pareja["a"]),
                b=SISTEMAS.get(pareja["b"], pareja["b"]),
                docs=pareja["documentos"],
                spans=_fmt(pareja.get("spans_f1")),
                rel=_fmt(pareja.get("relaciones_f1")),
                pasos=_fmt(pareja.get("pasos_f1")),
                lectura=pareja["lectura"],
            )
        )
    lineas.extend(
        [
            "",
            f"## Anotación de las {reporte['oraciones']} oraciones narrativas "
            "(B1, Gemini zero-shot)",
            "",
            *reporte["ejemplos"],
            "",
            "## Cobertura diferencial frente a B0",
            "",
            "**Menciones que Gemini encuentra y B0 no:** "
            + (", ".join(reporte["solo_gemini"]) or "—"),
            "",
            "**Menciones que B0 encuentra y Gemini no:** "
            + (", ".join(reporte["solo_b0"]) or "—"),
            "",
            "## Lectura",
            "",
            "- La validez de esquema y el estado de los documentos sí son resultados "
            "reales y verificables; no dependen de un gold.",
            "- La columna «Con descartes» cuenta documentos donde el normalizador "
            "eliminó algún elemento; no implica que el documento final sea inválido.",
            "- La realineación de spans es determinista: corrige menciones desplazadas "
            "o truncadas y deja constancia en `metadata.warnings`.",
            "- La concordancia entre ejecuciones mide estabilidad, no corrección.",
            "- Los controles negativos no son gold: son oraciones sin contenido "
            "geográfico por construcción. Un `ok` o una lista no vacía en ellos "
            "cuenta como falso positivo.",
            "- La tasa de falsos positivos sobre controles es una señal acotada; "
            "no sustituye la precisión medida contra el gold del corpus.",
            "- La diferencia con B0 es esperable: el gazetteer no contiene los lugares "
            "ficticios del cuento, mientras que el LLM puede reconocerlos por el contexto.",
            "- Falta la anotación humana para convertir estas señales en precisión, "
            "recall y F1. Esa parte queda para la siguiente entrega.",
            "",
        ]
    )
    return "\n".join(lineas)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resume la demo con Gemini")
    parser.add_argument("--base", type=Path, default=SALIDAS)
    parser.add_argument("--oraciones", type=Path, default=ORACIONES)
    parser.add_argument("--json", type=Path, default=REPORTES / "demo_gemini.json")
    parser.add_argument("--markdown", type=Path, default=REPORTES / "demo_gemini.md")
    args = parser.parse_args(argv)

    filas = cargar_oraciones(args.oraciones)
    oraciones = {str(f.get("doc_id")): str(f.get("oracion") or "") for f in filas}
    controles = {
        str(f.get("doc_id")) for f in filas if f.get("control") == "negativo"
    }
    documentos = {
        clave: cargar_documentos(args.base / clave) for clave in SISTEMAS
    }
    documentos_cuento = {
        clave: {
            doc_id: doc for doc_id, doc in docs.items() if doc_id not in controles
        }
        for clave, docs in documentos.items()
    }
    documentos_control = {
        clave: {
            doc_id: doc for doc_id, doc in docs.items() if doc_id in controles
        }
        for clave, docs in documentos.items()
    }
    resumenes = {
        clave: resumen_sistema(args.base / clave, docs)
        for clave, docs in documentos_cuento.items()
    }
    resumenes_control = {
        clave: resumen_sistema(args.base / clave, docs)
        for clave, docs in documentos_control.items()
    }

    parejas = []
    for a, b, lectura in PAREJAS:
        if not documentos_cuento[a] or not documentos_cuento[b]:
            continue
        metricas = concordancia(documentos_cuento[a], documentos_cuento[b])
        parejas.append({"a": a, "b": b, "lectura": lectura, **metricas})

    solo_gemini, solo_b0 = cobertura(
        documentos_cuento.get("b0", {}),
        documentos_cuento.get("b1_gemini", {}),
        oraciones,
    )
    modelos = [r.get("modelo") for r in resumenes.values() if r.get("modelo")]
    reporte = {
        "texto": "El mapa de Tomás",
        "oraciones": len(filas) - len(controles),
        "controles_total": len(controles),
        "modelo": modelos[0] if modelos else "desconocido",
        "fecha": datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z"),
        "sistemas": resumenes,
        "controles": {
            "total": len(controles),
            "doc_ids": sorted(controles),
            "sistemas": resumenes_control,
        },
        "parejas": parejas,
        "solo_gemini": solo_gemini,
        "solo_b0": solo_b0,
    }
    reporte["ejemplos"] = ejemplos_markdown(
        documentos_cuento.get("b1_gemini", {}), oraciones
    )
    reporte["detalle_controles"] = controles_markdown(
        documentos_control.get("b1_gemini", {}), oraciones
    )

    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(
        json.dumps(reporte, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    args.markdown.parent.mkdir(parents=True, exist_ok=True)
    args.markdown.write_text(generar_markdown(reporte), encoding="utf-8")
    print(f"Informe: {args.markdown}")
    print(f"JSON: {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
