"""Resume la ejecución de B1 y B4 con Gemini sobre «El Principito».

No hay gold: el informe presenta cobertura, validez, estados, reparaciones y
concordancia entre sistemas. No calcula precisión.

Uso (desde la raíz del proyecto):
  python 05_implementacion/demo/resumir_libro.py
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

from demo.resumir_demo import (  # noqa: E402
    cargar_documentos,
    concordancia,
    resumen_sistema,
)

SALIDAS = RAIZ / "05_implementacion" / "datos" / "salidas" / "principito"
REPORTES = RAIZ / "05_implementacion" / "datos" / "reportes"

SISTEMAS = {
    "b0": "B0 · reglas + gazetteer",
    "b1_gemini": "B1 · Gemini zero-shot",
    "b4_gemini": "B4 · pipeline lineal + validadores",
}

PAREJAS = [
    ("b1_gemini", "b4_gemini", "Efecto del pipeline: B1 frente a B4"),
    ("b0", "b1_gemini", "Concordancia con el baseline determinista"),
]


def _fmt(valor: float | None, decimales: int = 3) -> str:
    return "—" if valor is None else f"{valor:.{decimales}f}"


def bloque_de(doc_id: str) -> str:
    partes = doc_id.split("-")
    return partes[1] if len(partes) > 1 else "?"


def cobertura_por_bloque(documentos: dict[str, dict]) -> list[dict]:
    por_bloque: dict[str, Counter] = {}
    for doc_id, doc in documentos.items():
        bloque = bloque_de(doc_id)
        datos = por_bloque.setdefault(bloque, Counter())
        datos["ventanas"] += 1
        datos["ok"] += 1 if doc.get("status") == "ok" else 0
        datos["sin"] += 1 if doc.get("status") == "no_spatial_content" else 0
        datos["error"] += 1 if doc.get("status") == "error" else 0
        datos["entidades"] += len(doc.get("entities") or [])
        datos["relaciones"] += len(doc.get("relations") or [])
        datos["rutas"] += len(doc.get("routes") or [])
    filas = []
    for bloque in sorted(por_bloque, key=lambda b: (b != "PRE", len(b), b)):
        datos = por_bloque[bloque]
        filas.append(
            {
                "bloque": bloque,
                "ventanas": datos["ventanas"],
                "ok": datos["ok"],
                "no_spatial_content": datos["sin"],
                "error": datos["error"],
                "entidades": datos["entidades"],
                "relaciones": datos["relaciones"],
                "rutas": datos["rutas"],
            }
        )
    return filas


def bloques_markdown(filas: list[dict]) -> list[str]:
    lineas = [
        "| Bloque | Ventanas | ok | sin contenido | error | Entidades | Relaciones | Rutas |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for fila in filas:
        lineas.append(
            "| {bloque} | {ventanas} | {ok} | {no_spatial_content} | {error} | "
            "{entidades} | {relaciones} | {rutas} |".format(**fila)
        )
    return lineas


def descartes_y_errores_markdown(sistemas: dict) -> list[str]:
    """Tabla agregada de motivos de descarte y de errores del modelo."""
    barra = "\\|"
    lineas = ["## Descartes y errores", ""]
    hay = False
    for clave, resumen in sistemas.items():
        motivos = resumen.get("descartes_motivos") or {}
        errores = resumen.get("errores_llm") or []
        if not motivos and not errores:
            continue
        hay = True
        lineas.extend([f"### {SISTEMAS.get(clave, clave)}", ""])
        if motivos:
            lineas.extend(
                ["| Motivo del descarte | Documentos |", "|---|---:|"]
            )
            for motivo, veces in motivos.items():
                lineas.append(f"| {motivo.replace('|', barra)} | {veces} |")
            lineas.append("")
        if errores:
            lineas.extend(["| Documento | Error |", "|---|---|"])
            for error in errores:
                texto = " ".join((error.get("error") or "").split())[:180]
                lineas.append(
                    f"| {error.get('doc_id')} | {texto.replace('|', barra)} |"
                )
            lineas.append("")
    if not hay:
        lineas.extend(["Ningún sistema registró descartes ni errores.", ""])
    return lineas


def generar_markdown(reporte: dict) -> str:
    lineas = [
        "# «El Principito»: resultados preliminares sin gold",
        "",
        f"- **Texto:** {reporte['texto']}",
        f"- **Ventanas:** {reporte['ventanas']} de 5 oraciones con solape 1",
        f"- **Modelo:** `{reporte['modelo']}`",
        f"- **Fecha:** {reporte['fecha']}",
        "- **Referencia humana:** no disponible. No se calcula precisión.",
        "- **Licencia:** pendiente de confirmación documental.",
        "",
        "## Cobertura y validez",
        "",
        "| Sistema | Docs | Entidades | Relaciones | Rutas | ok | sin contenido | error | Esquema OK | Con descartes | Reparaciones |",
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

    lineas.extend(
        [
            "",
            "La tasa de extracción es la proporción de ventanas con al menos una "
            "entidad, relación o ruta. Un valor bajo no es un error: el libro "
            "contiene muchos pasajes sin contenido geográfico.",
            "",
            "«Esquema OK» cuenta los documentos que satisfacen el JSON Schema y "
            "las invariantes, aunque su `status` sea `error`. Un documento con "
            "descartes sigue siendo válido: el validador retiró una relación o "
            "un paso de ruta, no el documento. «Con descartes» cuenta esos "
            "documentos por separado.",
            "",
        ]
    )
    faltantes = reporte.get("faltantes") or []
    if faltantes:
        lineas.extend(
            [
                "Sistemas todavía sin salida: "
                + ", ".join(SISTEMAS.get(clave, clave) for clave in faltantes)
                + ". Las cifras de esta tabla son parciales.",
                "",
            ]
        )
    lineas.extend(
        [
            "## Concordancia entre sistemas",
            "",
            "| Pareja | Docs | F1 spans | F1 relaciones | F1 pasos de ruta |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for clave_a, clave_b, etiqueta in PAREJAS:
        datos = reporte["parejas"].get(f"{clave_a}__{clave_b}") or {}
        if not datos.get("documentos"):
            continue
        lineas.append(
            "| {etiqueta} | {docs} | {spans} | {rel} | {pasos} |".format(
                etiqueta=etiqueta,
                docs=datos["documentos"],
                spans=_fmt(datos.get("spans_f1")),
                rel=_fmt(datos.get("relaciones_f1")),
                pasos=_fmt(datos.get("pasos_f1")),
            )
        )

    lineas.extend(
        [
            "",
            "La concordancia no es precisión: mide cuánto coinciden dos sistemas "
            "entre sí, no cuánto coinciden con una anotación humana.",
            "",
        ]
    )
    lineas.extend(descartes_y_errores_markdown(reporte["sistemas"]))
    lineas.extend(
        [
            "## Cobertura por bloque",
            "",
            "Se muestran los bloques con al menos una ventana con extracción.",
            "",
        ]
    )
    lineas.extend(bloques_markdown(reporte["bloques_b1"]))

    lineas.extend(
        [
            "",
            "## Lectura",
            "",
            "- B0 solo reconoce lugares de su gazetteer y rutas simples; por eso "
            "produce menos entidades y ninguna relación.",
            "- B1 y B4 usan el mismo modelo y el mismo prompt base. Las diferencias "
            "provienen del preprocesamiento, la normalización y las reparaciones "
            "deterministas de B4.",
            "- Las cifras son descriptivas. La evaluación real requiere anotación "
            "humana y la fusión de entidades entre ventanas solapadas.",
            "",
            "## Limitaciones",
            "",
            "- No hay gold humano.",
            "- La licencia del texto está pendiente de confirmación.",
            "- La misma entidad puede aparecer en dos ventanas solapadas con dos "
            "identificadores distintos.",
            "- El texto canónico es la referencia de offsets; no coincide byte a "
            "byte con el archivo de entrada.",
        ]
    )
    return "\n".join(lineas) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resume la ejecución del libro")
    parser.add_argument("--salidas", type=Path, default=SALIDAS)
    parser.add_argument("--reportes", type=Path, default=REPORTES)
    parser.add_argument("--nombre", default="principito")
    args = parser.parse_args(argv)

    documentos = {
        clave: cargar_documentos(args.salidas / clave)
        for clave in SISTEMAS
    }
    if not documentos["b1_gemini"]:
        print(f"No hay salida de B1 en {args.salidas / 'b1_gemini'}")
        return 1

    sistemas = {
        clave: resumen_sistema(args.salidas / clave, docs)
        for clave, docs in documentos.items()
    }
    parejas = {
        f"{a}__{b}": concordancia(documentos[a], documentos[b])
        for a, b, _ in PAREJAS
        if documentos[a] and documentos[b]
    }
    modelo = next(
        (s["modelo"] for s in sistemas.values() if s.get("modelo")),
        "gemini-3.1-flash-lite",
    )
    reporte = {
        "texto": "«El Principito» (Antoine de Saint-Exupéry, 1943)",
        "ventanas": len(documentos["b1_gemini"]),
        "modelo": modelo,
        "fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "sistemas": sistemas,
        "parejas": parejas,
        "bloques_b1": cobertura_por_bloque(documentos["b1_gemini"]),
        "faltantes": [clave for clave in SISTEMAS if not documentos[clave]],
    }

    args.reportes.mkdir(parents=True, exist_ok=True)
    ruta_json = args.reportes / f"{args.nombre}.json"
    ruta_md = args.reportes / f"{args.nombre}.md"
    ruta_json.write_text(
        json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    ruta_md.write_text(generar_markdown(reporte), encoding="utf-8")
    print(f"Informe: {ruta_md}")
    for clave, resumen in sistemas.items():
        if not resumen["documentos"]:
            continue
        print(
            f"{clave}: {resumen['documentos']} docs, "
            f"{resumen['entidades']}/{resumen['relaciones']}/{resumen['rutas']}, "
            f"{resumen['validos']} válidos"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
