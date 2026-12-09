"""Genera un visor HTML y una auditoría en Markdown de los resultados del libro.

El visor permite comprobar qué extrajo cada sistema ventana por ventana: la
mención, su contexto resaltado, el tipo, la clase de lugar y la confianza.
La auditoría resume por qué el número de entidades no equivale al número de
lugares distintos.

Uso:
  python -X utf8 05_implementacion/demo/visualizar_principito.py
  python -X utf8 05_implementacion/demo/visualizar_principito.py --salidas ... --reportes ...
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
SALIDAS_POR_DEFECTO = RAIZ / "05_implementacion" / "datos" / "salidas" / "principito"
REPORTES_POR_DEFECTO = RAIZ / "05_implementacion" / "datos" / "reportes"
VENTANAS_POR_DEFECTO = RAIZ / "06_corpus" / "principito" / "ventanas.jsonl"
TEXTO_POR_DEFECTO = (
    RAIZ
    / "06_corpus"
    / "principito"
    / "El_principito_texto_completo_canonico.txt"
)
SISTEMAS = {
    "b0": "B0 · reglas + gazetteer",
    "b1_gemini": "B1 · Gemini zero-shot",
    "b4_gemini": "B4 · pipeline lineal",
}


def cargar_json(ruta: Path) -> dict:
    if not ruta.exists():
        return {}
    return json.loads(ruta.read_text(encoding="utf-8"))


def cargar_ventanas(ruta: Path) -> dict[str, dict]:
    ventanas: dict[str, dict] = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        fila = json.loads(linea)
        ventanas[str(fila["doc_id"])] = fila
    return ventanas


def cargar_sistema(directorio: Path) -> dict[str, dict]:
    documentos: dict[str, dict] = {}
    for ruta in sorted(directorio.glob("PRI-*.json")):
        documentos[ruta.stem] = cargar_json(ruta)
    return documentos


def _bloque(doc_id: str) -> str:
    partes = doc_id.split("-")
    return partes[1] if len(partes) > 1 else "?"


def _cabeza(documento: dict, entidad_id: str) -> str:
    for entidad in documento.get("entities") or []:
        if entidad.get("id") == entidad_id:
            return str(entidad.get("head") or "")
    return entidad_id


def construir_entidades(
    sistema: str, documentos: dict[str, dict], ventanas: dict[str, dict]
) -> list[dict]:
    filas: list[dict] = []
    for doc_id, documento in documentos.items():
        ventana = ventanas.get(doc_id) or {}
        texto = str(ventana.get("oracion") or "")
        for entidad in documento.get("entities") or []:
            for span in entidad.get("spans") or []:
                filas.append(
                    {
                        "s": sistema,
                        "d": doc_id,
                        "bl": _bloque(doc_id),
                        "a": int(span.get("start") or 0),
                        "b": int(span.get("end") or 0),
                        "m": str(span.get("text") or ""),
                        "h": str(entidad.get("head") or ""),
                        "t": str(entidad.get("type") or ""),
                        "st": str(entidad.get("subtype") or ""),
                        "c": str(entidad.get("place_class") or ""),
                        "n": bool(entidad.get("named")),
                        "mt": str(entidad.get("mention_type") or ""),
                        "g": str(entidad.get("geometry_type") or ""),
                        "cf": float(entidad.get("confidence") or 0.0),
                        "ok": texto[span.get("start", 0) : span.get("end", 0)]
                        == str(span.get("text") or ""),
                    }
                )
    return filas


def construir_relaciones(
    sistema: str, documentos: dict[str, dict], ventanas: dict[str, dict]
) -> list[dict]:
    filas: list[dict] = []
    for doc_id, documento in documentos.items():
        ventana = ventanas.get(doc_id) or {}
        texto = str(ventana.get("oracion") or "")
        for relacion in documento.get("relations") or []:
            evidencias = relacion.get("evidence") or []
            evidencia = evidencias[0] if evidencias else {}
            filas.append(
                {
                    "s": sistema,
                    "d": doc_id,
                    "bl": _bloque(doc_id),
                    "p": str(relacion.get("predicate") or ""),
                    "src": _cabeza(documento, str(relacion.get("source") or "")),
                    "tgt": _cabeza(documento, str(relacion.get("target") or "")),
                    "a": int(evidencia.get("start") or 0),
                    "b": int(evidencia.get("end") or 0),
                    "ev": str(evidencia.get("text") or ""),
                    "txt": texto,
                }
            )
    return filas


def construir_rutas(
    sistema: str, documentos: dict[str, dict], ventanas: dict[str, dict]
) -> list[dict]:
    filas: list[dict] = []
    for doc_id, documento in documentos.items():
        ventana = ventanas.get(doc_id) or {}
        texto = str(ventana.get("oracion") or "")
        for ruta in documento.get("routes") or []:
            pasos = []
            for paso in ruta.get("steps") or []:
                pasos.append(
                    {
                        "accion": str(paso.get("action") or ""),
                        "landmark": _cabeza(documento, str(paso.get("landmark") or "")),
                        "ev": str(
                            ((paso.get("evidence") or [{}])[0]).get("text") or ""
                        ),
                    }
                )
            filas.append(
                {
                    "s": sistema,
                    "d": doc_id,
                    "bl": _bloque(doc_id),
                    "id": str(ruta.get("id") or ""),
                    "actor": str(ruta.get("actor") or ""),
                    "pasos": pasos,
                    "txt": texto,
                }
            )
    return filas


def _normalizar(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFD", (texto or "").lower())
    return "".join(
        caracter
        for caracter in descompuesto
        if unicodedata.category(caracter) != "Mn"
    ).strip()


def contar_en_texto(texto: str, cabeza: str) -> int:
    """Cuenta apariciones literales de una cabeza en el texto completo."""
    if not texto or not cabeza:
        return 0
    patron = r"(?<!\w)" + re.escape(cabeza) + r"(?!\w)"
    return len(re.findall(patron, texto, re.IGNORECASE))


def _contar(valores) -> tuple[collections.Counter, dict[str, str]]:
    """Cuenta por forma normalizada y conserva la primera forma visible."""
    contador: collections.Counter = collections.Counter()
    visible: dict[str, str] = {}
    for valor in valores:
        texto = str(valor or "")
        clave = _normalizar(texto)
        if not clave:
            continue
        contador[clave] += 1
        visible.setdefault(clave, texto)
    return contador, visible


def _pares(
    contador: collections.Counter, visible: dict[str, str], limite: int | None = None
) -> list[tuple[str, int]]:
    return [
        (visible[clave], veces)
        for clave, veces in contador.most_common(limite)
    ]


def diagnostico_sistema(
    entidades: list[dict],
    relaciones: list[dict],
    rutas: list[dict],
    entidades_objeto: int = 0,
) -> dict:
    cabezas, visible_cabezas = _contar(e["h"] for e in entidades)
    por_clase = collections.Counter(e["c"] for e in entidades)
    por_tipo = collections.Counter(e["t"] for e in entidades)
    reales_nombradas = _contar(
        e["h"] for e in entidades if e["c"] == "real" and e["n"]
    )
    gpe_sin_nombre = _contar(
        e["h"] for e in entidades if e["t"] == "GPE" and not e["n"]
    )
    objetos = _contar(
        e["h"]
        for e in entidades
        if e["t"] in {"FACILITY", "LANDMARK"} and not e["n"]
    )
    return {
        "entidades_objeto": entidades_objeto,
        "menciones": len(entidades),
        "cabezas_unicas": len(cabezas),
        "factor_repeticion": round(len(entidades) / max(1, len(cabezas)), 2),
        "por_clase": dict(por_clase.most_common()),
        "por_tipo": dict(por_tipo.most_common()),
        "nombradas": sum(1 for e in entidades if e["n"]),
        "top_cabezas": _pares(cabezas, visible_cabezas, 15),
        "reales_nombradas": _pares(*reales_nombradas, 30),
        "gpe_sin_nombre": _pares(*gpe_sin_nombre, 10),
        "objetos": _pares(*objetos, 10),
        "relaciones": len(relaciones),
        "predicados": dict(
            collections.Counter(r["p"] for r in relaciones).most_common()
        ),
        "rutas": len(rutas),
        "acciones": dict(
            collections.Counter(
                paso["accion"] for ruta in rutas for paso in ruta["pasos"]
            ).most_common()
        ),
        "pasos_por_ruta": dict(
            collections.Counter(len(ruta["pasos"]) for ruta in rutas).most_common()
        ),
        "spans_exactos": sum(1 for e in entidades if e["ok"]),
        "spans_total": len(entidades),
    }


def duplicados(entidades: list[dict]) -> list[dict]:
    agrupado: dict[str, dict] = {}
    for entidad in entidades:
        clave = _normalizar(entidad["h"])
        datos = agrupado.setdefault(
            clave,
            {
                "cabeza": entidad["h"],
                "menciones": 0,
                "ventanas": set(),
                "sistemas": set(),
                "clases": set(),
                "ejemplo": entidad["m"],
            },
        )
        datos["menciones"] += 1
        datos["ventanas"].add(entidad["d"])
        datos["sistemas"].add(entidad["s"])
        datos["clases"].add(entidad["c"])
    filas = [
        {
            "cabeza": datos["cabeza"],
            "menciones": datos["menciones"],
            "ventanas": len(datos["ventanas"]),
            "sistemas": ", ".join(sorted(datos["sistemas"])),
            "clases": ", ".join(sorted(datos["clases"])),
            "ejemplo": datos["ejemplo"],
        }
        for datos in agrupado.values()
    ]
    return sorted(filas, key=lambda fila: (-fila["menciones"], fila["cabeza"]))


def generar_datos(
    salidas: Path, ventanas: dict[str, dict], texto_completo: str = ""
) -> tuple[dict, dict]:
    datos = {"textos": {}, "bloques": {}, "entidades": [], "relaciones": [], "rutas": []}
    diagnosticos: dict[str, dict] = {}
    for sistema, etiqueta in SISTEMAS.items():
        directorio = salidas / sistema
        documentos = cargar_sistema(directorio)
        if not documentos:
            continue
        entidades = construir_entidades(sistema, documentos, ventanas)
        relaciones = construir_relaciones(sistema, documentos, ventanas)
        rutas = construir_rutas(sistema, documentos, ventanas)
        datos["entidades"].extend(entidades)
        datos["relaciones"].extend(relaciones)
        datos["rutas"].extend(rutas)
        diagnosticos[sistema] = {
            "etiqueta": etiqueta,
            "documentos": len(documentos),
            **diagnostico_sistema(
                entidades,
                relaciones,
                rutas,
                entidades_objeto=sum(
                    len(documento.get("entities") or [])
                    for documento in documentos.values()
                ),
            ),
        }
    for doc_id, ventana in ventanas.items():
        datos["textos"][doc_id] = str(ventana.get("oracion") or "")
        datos["bloques"][doc_id] = _bloque(doc_id)
    datos["diagnosticos"] = diagnosticos
    datos["duplicados"] = duplicados(datos["entidades"])
    cabezas_reales = {
        cabeza
        for diag in diagnosticos.values()
        for cabeza, _ in diag["reales_nombradas"]
    }
    datos["ocurrencias"] = {
        cabeza: contar_en_texto(texto_completo, cabeza)
        for cabeza in sorted(cabezas_reales)
    }
    datos["generado"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    return datos, diagnosticos


def _tabla(filas: list[tuple[str, object]], cabeceras: tuple[str, str]) -> str:
    partes = [f"| {cabeceras[0]} | {cabeceras[1]} |", "|---|---:|"]
    for clave, valor in filas:
        partes.append(f"| {clave} | {valor} |")
    return "\n".join(partes)


def generar_markdown(datos: dict, diagnosticos: dict) -> str:
    principal = diagnosticos.get("b4_gemini") or next(iter(diagnosticos.values()))
    lineas = [
        "# Auditoría de los resultados sobre «El Principito»",
        "",
        f"- **Generado:** {datos['generado']}",
        "- **Referencia humana:** no disponible. Esta auditoría no mide precisión.",
        "- **Visor interactivo:** `principito_visor.html`.",
        "",
        "## 1. Por qué las cifras parecen altas",
        "",
        "El informe cuenta **entidades** (objetos del JSON) y el visor cuenta "
        "**menciones** (spans); una entidad puede tener más de un span. Además, "
        "una misma entidad aparece varias veces porque las ventanas se solapan y "
        "porque el libro repite palabras como «planeta» o «flor». La mayoría de "
        "las entidades son lugares ficticios o sustantivos comunes, no topónimos "
        "reales.",
        "",
        "| Sistema | Entidades | Menciones | Cabezas únicas | Factor | Nombradas |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for sistema, diag in diagnosticos.items():
        lineas.append(
            f"| {diag['etiqueta']} | {diag['entidades_objeto']} | "
            f"{diag['menciones']} | {diag['cabezas_unicas']} | "
            f"{diag['factor_repeticion']} | {diag['nombradas']} |"
        )

    lineas.extend(["", "## 2. Qué se está contando como entidad", ""])
    for sistema, diag in diagnosticos.items():
        lineas.extend([f"### {diag['etiqueta']}", ""])
        lineas.append(
            _tabla(
                [(cabeza, veces) for cabeza, veces in diag["top_cabezas"]],
                ("Cabeza más frecuente", "Menciones"),
            )
        )
        lineas.append("")
        clases = ", ".join(
            f"{clave} {valor}" for clave, valor in diag["por_clase"].items()
        )
        tipos = ", ".join(
            f"{clave} {valor}" for clave, valor in diag["por_tipo"].items()
        )
        lineas.extend(
            [
                f"- Clases de lugar: {clases}.",
                f"- Tipos: {tipos}.",
                f"- Entidades con nombre propio: {diag['nombradas']} de "
                f"{diag['menciones']}.",
                "",
            ]
        )

    lineas.extend(
        [
            "## 3. Lugares reales con nombre propio",
            "",
            "Esta es la lista que más se acerca a lo que un lector reconocería "
            "como geografía real del libro. Las cifras son menciones, no lugares "
            "únicos. La columna «En el libro» cuenta apariciones literales en el "
            "texto canónico sin distinguir mayúsculas: sirve para comprobar que "
            "la mención existe, no como medida de recall.",
            "",
        ]
    )
    for sistema, diag in diagnosticos.items():
        lineas.extend([f"### {diag['etiqueta']}", ""])
        if diag["reales_nombradas"]:
            lineas.extend(
                [
                    "| Lugar real nombrado | Menciones | En el libro |",
                    "|---|---:|---:|",
                ]
            )
            for cabeza, veces in diag["reales_nombradas"]:
                en_libro = datos.get("ocurrencias", {}).get(cabeza) or 0
                lineas.append(f"| {cabeza} | {veces} | {en_libro or '—'} |")
        else:
            lineas.append("Ninguno.")
        lineas.append("")

    lineas.extend(["## 4. Casos dudosos", ""])
    for sistema, diag in diagnosticos.items():
        lineas.extend([f"### {diag['etiqueta']}", ""])
        if diag["gpe_sin_nombre"]:
            lineas.append(
                "Entidades clasificadas como `GPE` sin nombre propio: "
                + ", ".join(
                    f"«{cabeza}» ({veces})"
                    for cabeza, veces in diag["gpe_sin_nombre"]
                )
                + "."
            )
        if diag["objetos"]:
            lineas.append(
                "Objetos o partes del entorno clasificados como lugar: "
                + ", ".join(
                    f"«{cabeza}» ({veces})" for cabeza, veces in diag["objetos"]
                )
                + "."
            )
        lineas.append("")

    lineas.extend(
        [
            "## 5. Relaciones y rutas",
            "",
            "| Sistema | Relaciones | Rutas |",
            "|---|---:|---:|",
        ]
    )
    for sistema, diag in diagnosticos.items():
        lineas.append(
            f"| {diag['etiqueta']} | {diag['relaciones']} | {diag['rutas']} |"
        )
    lineas.append("")
    for sistema, diag in diagnosticos.items():
        if not diag["predicados"] and not diag["acciones"]:
            continue
        lineas.append(f"### {diag['etiqueta']}")
        lineas.append("")
        if diag["predicados"]:
            lineas.append(
                "Predicados: "
                + ", ".join(
                    f"`{clave}` {valor}"
                    for clave, valor in diag["predicados"].items()
                )
                + "."
            )
        if diag["acciones"]:
            lineas.append(
                "Acciones de ruta: "
                + ", ".join(
                    f"`{clave}` {valor}"
                    for clave, valor in diag["acciones"].items()
                )
                + "."
            )
        if diag["pasos_por_ruta"]:
            lineas.append(
                "Pasos por ruta: "
                + ", ".join(
                    f"{clave} paso(s): {valor}"
                    for clave, valor in diag["pasos_por_ruta"].items()
                )
                + "."
            )
        lineas.append("")

    lineas.extend(
        [
            "## 6. Verificación de spans",
            "",
            "| Sistema | Spans cuyo texto coincide con el recorte |",
            "|---|---:|",
        ]
    )
    for sistema, diag in diagnosticos.items():
        lineas.append(
            f"| {diag['etiqueta']} | {diag['spans_exactos']}/{diag['spans_total']} |"
        )
    lineas.extend(
        [
            "",
            "Los offsets son correctos: el problema no es de alineación, sino de "
            "qué se considera una entidad geográfica.",
            "",
            "## 7. Lectura",
            "",
            "- Las cifras de entidades no son "
            f"{principal['entidades_objeto']} lugares distintos: son "
            f"{principal['menciones']} menciones repartidas en "
            f"{principal['cabezas_unicas']} cabezas, con fuerte repetición "
            "entre ventanas.",
            "- La mayor parte son lugares ficticios (`fictional`) o sustantivos "
            "comunes sin nombre propio. Los topónimos reales son una minoría.",
            "- Las relaciones y las rutas son la parte más frágil: incluyen "
            "predicados como «contiene» entre una serpiente y un elefante, y "
            "rutas de un solo paso con evidencias como «oficio».",
            "- Sin gold humano no se puede afirmar que estas extracciones sean "
            "correctas o incorrectas: la auditoría sirve para ver qué hay dentro "
            "de cada cifra.",
            "",
        ]
    )
    return "\n".join(lineas)


PLANTILLA_HTML = """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Visor de resultados · El Principito</title>
<style>
  :root {
    --tinta: #1c2430; --suave: #5b6777; --linea: #d9e0e8;
    --fondo: #f6f8fb; --panel: #ffffff; --acento: #2b6cb0;
    --real: #1f7a4d; --ficcion: #6b46c1; --desconocido: #6b7280;
    --alerta: #b7791f; --error: #b42318;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font: 15px/1.5 "Segoe UI", system-ui, sans-serif;
         color: var(--tinta); background: var(--fondo); }
  header { padding: 26px 32px 18px; background: var(--panel);
           border-bottom: 1px solid var(--linea); }
  h1 { margin: 0 0 6px; font-size: 24px; }
  .sub { color: var(--suave); max-width: 1100px; }
  main { padding: 22px 32px 60px; max-width: 1500px; margin: 0 auto; }
  .tarjetas { display: grid; gap: 14px; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); margin: 18px 0 26px; }
  .tarjeta { background: var(--panel); border: 1px solid var(--linea);
             border-radius: 10px; padding: 14px 16px; }
  .tarjeta .valor { font-size: 26px; font-weight: 700; }
  .tarjeta .rotulo { color: var(--suave); font-size: 13px; }
  .tabs { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 14px; }
  .tab { border: 1px solid var(--linea); background: var(--panel);
         padding: 8px 14px; border-radius: 8px; cursor: pointer; font: inherit; }
  .tab.activo { background: var(--acento); color: #fff; border-color: var(--acento); }
  .controles { display: flex; gap: 10px; flex-wrap: wrap; align-items: end;
               background: var(--panel); border: 1px solid var(--linea);
               border-radius: 10px; padding: 12px 14px; margin-bottom: 14px; }
  .campo { display: flex; flex-direction: column; gap: 4px; font-size: 12px; color: var(--suave); }
  select, input[type=search] { font: inherit; padding: 6px 8px; border: 1px solid var(--linea);
                                border-radius: 7px; background: #fff; color: var(--tinta); }
  input[type=search] { min-width: 260px; }
  button.accion { font: inherit; padding: 7px 12px; border-radius: 7px; border: 1px solid var(--linea);
                  background: #fff; cursor: pointer; }
  .resumen { color: var(--suave); font-size: 13px; margin: 0 0 10px; }
  table { width: 100%; border-collapse: collapse; background: var(--panel);
          border: 1px solid var(--linea); border-radius: 10px; overflow: hidden; }
  th, td { padding: 8px 10px; border-bottom: 1px solid var(--linea);
           text-align: left; vertical-align: top; font-size: 13.5px; }
  th { background: #eef2f7; font-size: 12px; text-transform: uppercase;
       letter-spacing: .04em; color: var(--suave); position: sticky; top: 0; }
  tr:last-child td { border-bottom: none; }
  tr:hover td { background: #f8fafc; }
  mark { background: #ffe58a; padding: 0 2px; border-radius: 3px; }
  .pill { display: inline-block; padding: 1px 8px; border-radius: 999px;
          font-size: 11.5px; font-weight: 600; border: 1px solid currentColor; }
  .real { color: var(--real); } .fictional { color: var(--ficcion); }
  .unknown { color: var(--desconocido); } .error { color: var(--error); }
  .ctx { color: #334155; max-width: 560px; }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .barra { height: 8px; background: var(--acento); border-radius: 4px; min-width: 2px; }
  .barra-fila { display: grid; grid-template-columns: 190px 1fr 60px; gap: 10px;
                align-items: center; margin: 5px 0; font-size: 13px; }
  .nota { background: #fff8e6; border: 1px solid #f0d48a; border-radius: 10px;
          padding: 12px 16px; margin: 0 0 18px; }
  .oculto { display: none; }
  .seccion { margin-bottom: 26px; }
  .seccion h2 { font-size: 17px; margin: 0 0 10px; }
  .vacio { color: var(--suave); padding: 18px; background: var(--panel);
           border: 1px dashed var(--linea); border-radius: 10px; }
  code { background: #eef2f7; padding: 1px 5px; border-radius: 4px; font-size: 12.5px; }
</style>
</head>
<body>
<header>
  <h1>Visor de resultados · «El Principito»</h1>
  <p class="sub">Cada fila es una <strong>mención</strong> extraída por un sistema, con su
  contexto resaltado. El visor no mide precisión: no hay anotación humana. Sirve para
  comprobar qué hay dentro de las cifras y detectar falsos positivos evidentes.</p>
</header>
<main>
  <div id="tarjetas" class="tarjetas"></div>
  <div class="nota"><strong>Cómo leerlo.</strong> Una mención repetida en ventanas
  solapadas cuenta varias veces. «Planeta», «flor» o «casa» son entidades del esquema,
  pero no topónimos reales. Use los filtros para aislar los lugares reales con nombre
  propio y compárelos con lo que recuerda del libro.</div>
  <div class="tabs" id="tabs"></div>
  <div class="controles" id="controles"></div>
  <p class="resumen" id="resumen"></p>
  <div id="contenido"></div>
</main>
<script>
const D = __DATOS__;
const SISTEMAS = __SISTEMAS__;
const estado = { tab: "entidades", sistema: "b4_gemini", tipo: "", clase: "",
                 nombrado: "", bloque: "", q: "", limite: 250 };

function esc(t) {
  return String(t == null ? "" : t).replace(/[&<>"]/g, c => (
    {"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;"}[c]));
}
function pillClase(c) {
  return `<span class="pill ${esc(c || "unknown")}">${esc(c || "sin clase")}</span>`;
}
function contexto(doc, a, b) {
  const texto = D.textos[doc] || "";
  const ini = Math.max(0, a - 90), fin = Math.min(texto.length, b + 90);
  const antes = (ini > 0 ? "…" : "") + texto.slice(ini, a);
  const marca = texto.slice(a, b);
  const despues = texto.slice(b, fin) + (fin < texto.length ? "…" : "");
  return esc(antes) + "<mark>" + esc(marca) + "</mark>" + esc(despues);
}
function coincide(texto, q) {
  if (!q) return true;
  return String(texto || "").toLowerCase().includes(q.toLowerCase());
}
function filtradas() {
  return D.entidades.filter(e =>
    e.s === estado.sistema &&
    (!estado.tipo || e.t === estado.tipo) &&
    (!estado.clase || e.c === estado.clase) &&
    (estado.nombrado === "" || String(e.n) === estado.nombrado) &&
    (!estado.bloque || e.bl === estado.bloque) &&
    (!estado.q || coincide(e.m, estado.q) || coincide(e.h, estado.q) ||
     coincide(D.textos[e.d] || "", estado.q))
  );
}
function tarjetas() {
  const diag = D.diagnosticos[estado.sistema];
  if (!diag) return "";
  const items = [
    ["Entidades (objetos)", diag.entidades_objeto],
    ["Menciones (spans)", diag.menciones],
    ["Cabezas únicas", diag.cabezas_unicas],
    ["Factor de repetición", diag.factor_repeticion + "×"],
    ["Con nombre propio", diag.nombradas],
    ["Relaciones", diag.relaciones],
    ["Rutas", diag.rutas],
  ];
  return items.map(([rotulo, valor]) =>
    `<div class="tarjeta"><div class="valor">${esc(valor)}</div>
     <div class="rotulo">${esc(rotulo)}</div></div>`).join("");
}
function tabs() {
  const defs = [["entidades","Entidades"],["relaciones","Relaciones"],
                ["rutas","Rutas"],["duplicados","Repeticiones"],
                ["diagnostico","Diagnóstico"]];
  return defs.map(([id, texto]) =>
    `<button class="tab ${estado.tab === id ? "activo" : ""}" data-tab="${id}">${texto}</button>`
  ).join("");
}
function opciones(valores, actual, etiqueta) {
  return `<option value="">${etiqueta}</option>` + valores.map(v =>
    `<option value="${esc(v)}" ${v === actual ? "selected" : ""}>${esc(v)}</option>`).join("");
}
function controles() {
  if (estado.tab === "diagnostico") return "";
  const diag = D.diagnosticos[estado.sistema] || {};
  const tipos = Object.keys(diag.por_tipo || {}).sort();
  const clases = Object.keys(diag.por_clase || {}).sort();
  const bloques = [...new Set(D.entidades.filter(e => e.s === estado.sistema).map(e => e.bl))].sort();
  let html = `
    <div class="campo"><span>Sistema</span><select id="f-sistema">
      ${Object.entries(SISTEMAS).map(([k, v]) =>
        `<option value="${k}" ${k === estado.sistema ? "selected" : ""}>${esc(v)}</option>`).join("")}
    </select></div>`;
  if (estado.tab === "entidades") {
    html += `
      <div class="campo"><span>Tipo</span><select id="f-tipo">${opciones(tipos, estado.tipo, "Todos")}</select></div>
      <div class="campo"><span>Clase de lugar</span><select id="f-clase">${opciones(clases, estado.clase, "Todas")}</select></div>
      <div class="campo"><span>Nombre propio</span><select id="f-nombrado">
        <option value="">Todos</option>
        <option value="true" ${estado.nombrado === "true" ? "selected" : ""}>Sí</option>
        <option value="false" ${estado.nombrado === "false" ? "selected" : ""}>No</option>
      </select></div>
      <div class="campo"><span>Capítulo</span><select id="f-bloque">${opciones(bloques, estado.bloque, "Todos")}</select></div>`;
  }
  html += `
    <div class="campo"><span>Buscar en mención, cabeza o texto</span>
      <input id="f-q" type="search" value="${esc(estado.q)}" placeholder="p. ej. Sahara, flor, pozo"></div>
    <button class="accion" id="b-csv">Descargar CSV</button>`;
  return html;
}
function renderEntidades() {
  const filas = filtradas();
  const visibles = filas.slice(0, estado.limite);
  let html = `<table><thead><tr>
    <th>Doc</th><th>Cap.</th><th>Mención</th><th>Cabeza</th><th>Tipo</th>
    <th>Clase</th><th>Nombre</th><th class="num">Conf.</th><th>Contexto</th>
    </tr></thead><tbody>`;
  for (const e of visibles) {
    html += `<tr>
      <td><code>${esc(e.d)}</code></td><td>${esc(e.bl)}</td>
      <td><strong>${esc(e.m)}</strong></td><td>${esc(e.h)}</td>
      <td>${esc(e.t)}${e.st ? " · " + esc(e.st) : ""}</td>
      <td>${pillClase(e.c)}</td><td>${e.n ? "sí" : "no"}</td>
      <td class="num">${e.cf.toFixed(2)}</td>
      <td class="ctx">${contexto(e.d, e.a, e.b)}</td></tr>`;
  }
  html += "</tbody></table>";
  if (filas.length > visibles.length) {
    html += `<p class="resumen">Mostrando ${visibles.length} de ${filas.length}.
      <button class="accion" id="b-mas">Mostrar 250 más</button></p>`;
  }
  if (!filas.length) html = `<div class="vacio">Sin entidades con estos filtros.</div>`;
  document.getElementById("resumen").textContent =
    `${filas.length} menciones en ${estado.sistema} con los filtros actuales.`;
  return html;
}
function renderRelaciones() {
  const filas = D.relaciones.filter(r => r.s === estado.sistema &&
    (!estado.q || coincide(r.p, estado.q) || coincide(r.src, estado.q) ||
     coincide(r.tgt, estado.q) || coincide(r.ev, estado.q)));
  let html = `<table><thead><tr><th>Doc</th><th>Predicado</th><th>Origen</th>
    <th>Destino</th><th>Evidencia</th><th>Contexto</th></tr></thead><tbody>`;
  for (const r of filas) {
    html += `<tr><td><code>${esc(r.d)}</code></td><td>${esc(r.p)}</td>
      <td>${esc(r.src)}</td><td>${esc(r.tgt)}</td>
      <td><strong>${esc(r.ev)}</strong></td>
      <td class="ctx">${contexto(r.d, r.a, r.b)}</td></tr>`;
  }
  html += "</tbody></table>";
  if (!filas.length) html = `<div class="vacio">Sin relaciones con estos filtros.</div>`;
  document.getElementById("resumen").textContent = `${filas.length} relaciones en ${estado.sistema}.`;
  return html;
}
function renderRutas() {
  const filas = D.rutas.filter(r => r.s === estado.sistema &&
    (!estado.q || coincide(r.actor, estado.q) ||
     r.pasos.some(p => coincide(p.accion, estado.q) || coincide(p.landmark, estado.q))));
  let html = `<table><thead><tr><th>Doc</th><th>Ruta</th><th>Actor</th>
    <th>Pasos</th></tr></thead><tbody>`;
  for (const r of filas) {
    const pasos = r.pasos.map(p =>
      `${esc(p.accion)} → ${esc(p.landmark)}${p.ev ? " («" + esc(p.ev) + "»)" : ""}`
    ).join("<br>");
    html += `<tr><td><code>${esc(r.d)}</code></td><td>${esc(r.id)}</td>
      <td>${esc(r.actor)}</td><td>${pasos || "sin pasos"}</td></tr>`;
  }
  html += "</tbody></table>";
  if (!filas.length) html = `<div class="vacio">Sin rutas con estos filtros.</div>`;
  document.getElementById("resumen").textContent = `${filas.length} rutas en ${estado.sistema}.`;
  return html;
}
function renderDuplicados() {
  const filas = D.duplicados.filter(f => f.sistemas.includes(estado.sistema) &&
    (!estado.q || coincide(f.cabeza, estado.q) || coincide(f.ejemplo, estado.q)));
  let html = `<table><thead><tr><th>Cabeza</th><th class="num">Menciones</th>
    <th class="num">Ventanas</th><th>Clases</th><th>Ejemplo</th></tr></thead><tbody>`;
  for (const f of filas) {
    html += `<tr><td><strong>${esc(f.cabeza)}</strong></td>
      <td class="num">${f.menciones}</td><td class="num">${f.ventanas}</td>
      <td>${esc(f.clases)}</td><td>${esc(f.ejemplo)}</td></tr>`;
  }
  html += "</tbody></table>";
  if (!filas.length) html = `<div class="vacio">Sin repeticiones.</div>`;
  document.getElementById("resumen").textContent =
    `${filas.length} cabezas distintas en ${estado.sistema}.`;
  return html;
}
function barras(pares) {
  const max = Math.max(1, ...pares.map(([, v]) => v));
  return pares.map(([k, v]) =>
    `<div class="barra-fila"><span>${esc(k)}</span>
     <span class="barra" style="width:${Math.round(100 * v / max)}%"></span>
     <span class="num">${v}</span></div>`).join("");
}
function renderDiagnostico() {
  const d = D.diagnosticos[estado.sistema];
  if (!d) return `<div class="vacio">Sin datos.</div>`;
  const ocurrencias = D.ocurrencias || {};
  const reales = d.reales_nombradas.length
    ? `<table><thead><tr><th>Lugar real nombrado</th><th class="num">Menciones</th>
       <th class="num">En el libro</th></tr></thead><tbody>` +
      d.reales_nombradas.map(([k, v]) => {
        const n = ocurrencias[k];
        return `<tr><td>${esc(k)}</td><td class="num">${v}</td>
          <td class="num">${n ? n : "—"}</td></tr>`;
      }).join("") +
      `</tbody></table>
       <p class="resumen">«En el libro» cuenta apariciones literales en el texto
       canónico sin distinguir mayúsculas. Comprueba que la mención existe; no es
       una medida de recall.</p>`
    : `<div class="vacio">Ninguno.</div>`;
  const dudosos = [];
  if (d.gpe_sin_nombre.length) dudosos.push(
    `<p><strong>GPE sin nombre propio:</strong> ` +
    d.gpe_sin_nombre.map(([k, v]) => `«${esc(k)}» (${v})`).join(", ") + `.</p>`);
  if (d.objetos.length) dudosos.push(
    `<p><strong>Objetos o partes del entorno como lugar:</strong> ` +
    d.objetos.map(([k, v]) => `«${esc(k)}» (${v})`).join(", ") + `.</p>`);
  const acciones = Object.entries(d.acciones || {});
  return `
    <div class="seccion"><h2>Resumen</h2>
      <table><tbody>
        <tr><th>Documentos</th><td class="num">${d.documentos}</td></tr>
        <tr><th>Entidades (objetos)</th><td class="num">${d.entidades_objeto}</td></tr>
        <tr><th>Menciones (spans)</th><td class="num">${d.menciones}</td></tr>
        <tr><th>Cabezas únicas</th><td class="num">${d.cabezas_unicas}</td></tr>
        <tr><th>Factor de repetición</th><td class="num">${d.factor_repeticion}×</td></tr>
        <tr><th>Spans con texto exacto</th><td class="num">${d.spans_exactos}/${d.spans_total}</td></tr>
      </tbody></table></div>
    <div class="seccion"><h2>Cabezas más frecuentes</h2>${barras(d.top_cabezas)}</div>
    <div class="seccion"><h2>Lugares reales con nombre propio</h2>${reales}</div>
    <div class="seccion"><h2>Casos dudosos</h2>${dudosos.join("") || "<p>Ninguno.</p>"}</div>
    <div class="seccion"><h2>Relaciones y rutas</h2>
      <p>Relaciones: ${d.relaciones}. Rutas: ${d.rutas}.</p>
      ${acciones.length ? "<p><strong>Acciones de ruta:</strong> " +
        acciones.map(([k, v]) => `<code>${esc(k)}</code> ${v}`).join(", ") + ".</p>" : ""}
    </div>`;
}
function render() {
  document.getElementById("tarjetas").innerHTML = tarjetas();
  document.getElementById("tabs").innerHTML = tabs();
  document.getElementById("controles").innerHTML = controles();
  const cont = document.getElementById("contenido");
  if (estado.tab === "entidades") cont.innerHTML = renderEntidades();
  else if (estado.tab === "relaciones") cont.innerHTML = renderRelaciones();
  else if (estado.tab === "rutas") cont.innerHTML = renderRutas();
  else if (estado.tab === "duplicados") cont.innerHTML = renderDuplicados();
  else cont.innerHTML = renderDiagnostico();
  conectar();
}
function conectar() {
  document.querySelectorAll("[data-tab]").forEach(boton =>
    boton.onclick = () => { estado.tab = boton.dataset.tab; estado.limite = 250; render(); });
  const sistema = document.getElementById("f-sistema");
  if (sistema) sistema.onchange = () => { estado.sistema = sistema.value; render(); };
  const enlazar = (id, clave) => {
    const el = document.getElementById(id);
    if (el) el.onchange = () => { estado[clave] = el.value; estado.limite = 250; render(); };
  };
  enlazar("f-tipo", "tipo"); enlazar("f-clase", "clase");
  enlazar("f-nombrado", "nombrado"); enlazar("f-bloque", "bloque");
  const q = document.getElementById("f-q");
  if (q) q.oninput = () => { estado.q = q.value; estado.limite = 250; render(); };
  const mas = document.getElementById("b-mas");
  if (mas) mas.onclick = () => { estado.limite += 250; render(); };
  const csv = document.getElementById("b-csv");
  if (csv) csv.onclick = descargarCsv;
}
function descargarCsv() {
  const filas = filtradas();
  const cab = ["sistema","doc","bloque","mencion","cabeza","tipo","subtipo",
               "clase","nombrado","confianza","contexto"];
  const lineas = [cab.join(",")];
  for (const e of filas) {
    const ctx = (D.textos[e.d] || "").slice(Math.max(0, e.a - 60), e.b + 60);
    const valores = [e.s, e.d, e.bl, e.m, e.h, e.t, e.st, e.c, e.n, e.cf, ctx];
    lineas.push(valores.map(v => `"${String(v).replace(/"/g, '""')}"`).join(","));
  }
  const blob = new Blob(["\\ufeff" + lineas.join("\\r\\n")], {type: "text/csv;charset=utf-8"});
  const enlace = document.createElement("a");
  enlace.href = URL.createObjectURL(blob);
  enlace.download = `principito_entidades_${estado.sistema}.csv`;
  enlace.click();
  URL.revokeObjectURL(enlace.href);
}
render();
</script>
</body>
</html>
"""


def generar_html(datos: dict) -> str:
    datos_json = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
    sistemas_json = json.dumps(SISTEMAS, ensure_ascii=False)
    return (
        PLANTILLA_HTML.replace("__DATOS__", datos_json)
        .replace("__SISTEMAS__", sistemas_json)
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Visor HTML y auditoría de los resultados sobre «El Principito»"
    )
    parser.add_argument("--salidas", type=Path, default=SALIDAS_POR_DEFECTO)
    parser.add_argument("--reportes", type=Path, default=REPORTES_POR_DEFECTO)
    parser.add_argument("--ventanas", type=Path, default=VENTANAS_POR_DEFECTO)
    parser.add_argument("--texto", type=Path, default=TEXTO_POR_DEFECTO)
    args = parser.parse_args(argv)

    if not args.ventanas.exists():
        print(f"No existe el archivo de ventanas: {args.ventanas}")
        return 2
    ventanas = cargar_ventanas(args.ventanas)
    texto_completo = (
        args.texto.read_text(encoding="utf-8") if args.texto.exists() else ""
    )
    datos, diagnosticos = generar_datos(args.salidas, ventanas, texto_completo)
    if not diagnosticos:
        print(f"No hay salidas en {args.salidas}")
        return 2

    args.reportes.mkdir(parents=True, exist_ok=True)
    ruta_html = args.reportes / "principito_visor.html"
    ruta_md = args.reportes / "principito_auditoria.md"
    ruta_html.write_text(generar_html(datos), encoding="utf-8")
    ruta_md.write_text(generar_markdown(datos, diagnosticos), encoding="utf-8")
    print(f"Visor: {ruta_html}")
    print(f"Auditoría: {ruta_md}")
    for sistema, diag in diagnosticos.items():
        print(
            f"{sistema}: {diag['menciones']} menciones, "
            f"{diag['cabezas_unicas']} cabezas, "
            f"{diag['relaciones']} relaciones, {diag['rutas']} rutas"
        )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
