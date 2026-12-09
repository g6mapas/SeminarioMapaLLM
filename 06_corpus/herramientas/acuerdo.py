"""Calcula el acuerdo interanotador entre dos conjuntos de anotaciones v0.2.

Medidas:
  - F1 de spans de entidad, exacta y relajada (solapamiento).
  - Kappa de Cohen para tipo de entidad, clase de lugar y tipo de mención.
  - F1 de relaciones y kappa del predicado.
  - Acuerdo de rutas: proporción de secuencias de pasos idénticas y similitud
    media por subsecuencia común más larga (LCS).
  - Intervalos de confianza bootstrap por documento (percentiles 2.5 y 97.5).

Uso:
  python acuerdo.py --a DIR_A --b DIR_B [--oraciones oraciones_piloto.jsonl] \
      [--json reporte.json] [--iteraciones 1000] [--semilla 13]

Los directorios contienen un .json por documento, con el mismo `doc_id` en ambos.
Los IDs de entidad pueden diferir entre anotadores: las relaciones y los
landmarks de las rutas se comparan en el espacio de entidades emparejadas por
solapamiento, no por ID.
Los umbrales de la guía se evalúan automáticamente:
  tipo >= 0.70, clase >= 0.70, predicado >= 0.60, F1 spans >= 0.80, rutas >= 0.60.
El código de salida es 0 solo si se cumplen todos los umbrales.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Callable

UMBRALES = {
    "kappa_tipo": 0.70,
    "kappa_clase": 0.70,
    "kappa_predicado": 0.60,
    "f1_spans_exactos": 0.80,
    "acuerdo_rutas": 0.60,
}


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def cargar_directorio(ruta: Path) -> dict[str, dict]:
    documentos: dict[str, dict] = {}
    for archivo in sorted(ruta.rglob("*.json")):
        documento = json.loads(archivo.read_text(encoding="utf-8"))
        doc_id = documento.get("doc_id") or archivo.stem
        documentos[doc_id] = documento
    return documentos


def span_entidad(entidad: dict) -> tuple[int, int] | None:
    spans = entidad.get("spans") or []
    if not spans:
        return None
    span = spans[0]
    if not isinstance(span.get("start"), int) or not isinstance(span.get("end"), int):
        return None
    return span["start"], span["end"]


def solapamiento(a: tuple[int, int], b: tuple[int, int]) -> int:
    return max(0, min(a[1], b[1]) - max(a[0], b[0]))


def emparejar(
    a_items: list[dict],
    b_items: list[dict],
    clave: Callable[[dict], tuple | None],
    *,
    exacto: bool,
    clave_b: Callable[[dict], tuple | None] | None = None,
) -> list[tuple[dict, dict]]:
    """Emparejamiento greedy uno a uno por solapamiento o igualdad exacta.

    `clave_b` permite calcular la clave de B en el espacio de A (por ejemplo,
    para comparar relaciones cuando los IDs de entidad difieren entre anotadores).
    """
    clave_b = clave_b or clave
    candidatos: list[tuple[float, int, int]] = []
    for i, a in enumerate(a_items):
        ka = clave(a)
        if ka is None:
            continue
        for j, b in enumerate(b_items):
            kb = clave_b(b)
            if kb is None:
                continue
            if exacto:
                if ka == kb:
                    candidatos.append((1.0, i, j))
            else:
                inter = solapamiento(ka, kb)
                if inter > 0:
                    union = max(ka[1], kb[1]) - min(ka[0], kb[0])
                    candidatos.append((inter / union if union else 0.0, i, j))
    candidatos.sort(key=lambda x: (-x[0], x[1], x[2]))
    usados_a: set[int] = set()
    usados_b: set[int] = set()
    pares: list[tuple[dict, dict]] = []
    for _, i, j in candidatos:
        if i in usados_a or j in usados_b:
            continue
        usados_a.add(i)
        usados_b.add(j)
        pares.append((a_items[i], b_items[j]))
    return pares


def prf(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def kappa_cohen(a: list[str], b: list[str]) -> float | None:
    if not a or len(a) != len(b):
        return None
    n = len(a)
    ca, cb = Counter(a), Counter(b)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if pe >= 1.0:
        return 1.0 if po >= 1.0 else 0.0
    return (po - pe) / (1.0 - pe)


def lcs(a: list[Any], b: list[Any]) -> int:
    if not a or not b:
        return 0
    anterior = [0] * (len(b) + 1)
    for x in a:
        actual = [0]
        for j, y in enumerate(b, 1):
            if x == y:
                actual.append(anterior[j - 1] + 1)
            else:
                actual.append(max(anterior[j], actual[j - 1]))
        anterior = actual
    return anterior[-1]


# ---------------------------------------------------------------------------
# Métricas por documento
# ---------------------------------------------------------------------------

def metricas_documento(a: dict, b: dict) -> dict:
    ea = [e for e in a.get("entities", []) if span_entidad(e)]
    eb = [e for e in b.get("entities", []) if span_entidad(e)]

    pares_exactos = emparejar(ea, eb, span_entidad, exacto=True)
    pares_relajados = emparejar(ea, eb, span_entidad, exacto=False)

    resultado: dict[str, Any] = {
        "entidades_a": len(ea),
        "entidades_b": len(eb),
        "tp_exacto": len(pares_exactos),
        "tp_relajado": len(pares_relajados),
    }

    resultado["tipos"] = [x["type"] for x, _ in pares_relajados if x.get("type")]
    resultado["tipos_b"] = [y["type"] for _, y in pares_relajados if y.get("type")]
    resultado["clases"] = [x["place_class"] for x, _ in pares_relajados if x.get("place_class")]
    resultado["clases_b"] = [y["place_class"] for _, y in pares_relajados if y.get("place_class")]
    resultado["menciones"] = [x["mention_type"] for x, _ in pares_relajados if x.get("mention_type")]
    resultado["menciones_b"] = [y["mention_type"] for _, y in pares_relajados if y.get("mention_type")]

    # Relaciones: se comparan en el espacio de IDs de A. Los IDs de B se
    # traducen mediante el emparejamiento de entidades, de modo que dos
    # anotadores pueden numerar las entidades de forma distinta.
    mapa_b_a = {
        b_ent.get("id"): a_ent.get("id")
        for a_ent, b_ent in pares_relajados
        if b_ent.get("id") and a_ent.get("id")
    }

    def clave_relacion(rel: dict) -> tuple | None:
        source = rel.get("source")
        target = rel.get("target")
        if not source or not target:
            return None
        return (source, target, rel.get("predicate"))

    def clave_relacion_b(rel: dict) -> tuple | None:
        source = mapa_b_a.get(rel.get("source"))
        target = mapa_b_a.get(rel.get("target"))
        if not source or not target:
            return None
        return (source, target, rel.get("predicate"))

    def clave_relacion_sin_predicado(rel: dict) -> tuple | None:
        clave = clave_relacion(rel)
        return clave[:2] if clave else None

    def clave_relacion_b_sin_predicado(rel: dict) -> tuple | None:
        clave = clave_relacion_b(rel)
        return clave[:2] if clave else None

    ra = a.get("relations", [])
    rb = b.get("relations", [])
    pares_rel_exactos = emparejar(
        ra, rb, clave_relacion, exacto=True, clave_b=clave_relacion_b
    )
    pares_rel_por_par = emparejar(
        ra,
        rb,
        clave_relacion_sin_predicado,
        exacto=True,
        clave_b=clave_relacion_b_sin_predicado,
    )
    resultado["relaciones_a"] = len(ra)
    resultado["relaciones_b"] = len(rb)
    resultado["tp_relaciones"] = len(pares_rel_exactos)
    resultado["predicados"] = [x.get("predicate") for x, _ in pares_rel_por_par if x.get("predicate")]
    resultado["predicados_b"] = [y.get("predicate") for _, y in pares_rel_por_par if y.get("predicate")]

    # Rutas: emparejamiento greedy por similitud de la secuencia de pasos.
    # Dos rutas solo se emparejan si el actor coincide (o falta en alguna).
    def secuencia(
        ruta: dict,
        entidades: list[dict],
        mapa: dict[str, str] | None = None,
    ) -> list[tuple]:
        indice = {e.get("id"): span_entidad(e) for e in entidades}
        mapa = mapa or {}
        return [
            (paso.get("action"), indice.get(mapa.get(paso.get("landmark"), paso.get("landmark"))))
            for paso in ruta.get("steps", [])
        ]

    def similitud(sa: list[tuple], sb: list[tuple]) -> float:
        largo = max(len(sa), len(sb))
        return lcs(sa, sb) / largo if largo else 1.0

    rutas_a = a.get("routes", [])
    rutas_b = b.get("routes", [])
    resultado["rutas_a"] = len(rutas_a)
    resultado["rutas_b"] = len(rutas_b)

    candidatos_ruta: list[tuple[float, int, int]] = []
    for i, ruta_a in enumerate(rutas_a):
        sa = secuencia(ruta_a, ea)
        actor_a = ruta_a.get("actor")
        for j, ruta_b in enumerate(rutas_b):
            actor_b = ruta_b.get("actor")
            if actor_a and actor_b and actor_a != actor_b:
                continue
            candidatos_ruta.append((similitud(sa, secuencia(ruta_b, ea, mapa_b_a)), i, j))
    candidatos_ruta.sort(key=lambda x: (-x[0], x[1], x[2]))
    usados_a: set[int] = set()
    usados_b: set[int] = set()
    pares_rutas: list[tuple[dict, dict]] = []
    for _, i, j in candidatos_ruta:
        if i in usados_a or j in usados_b:
            continue
        usados_a.add(i)
        usados_b.add(j)
        pares_rutas.append((rutas_a[i], rutas_b[j]))

    similitudes: list[float] = []
    exactas = 0
    tp_pasos = fp_pasos = fn_pasos = 0
    for ruta_a, ruta_b in pares_rutas:
        sa = secuencia(ruta_a, ea)
        sb = secuencia(ruta_b, ea, mapa_b_a)
        comunes = lcs(sa, sb)
        similitudes.append(similitud(sa, sb))
        if sa == sb:
            exactas += 1
        tp_pasos += comunes
        fp_pasos += len(sa) - comunes
        fn_pasos += len(sb) - comunes

    # Las rutas sin pareja cuentan como desacuerdo total, no se ignoran.
    for i, ruta in enumerate(rutas_a):
        if i not in usados_a:
            similitudes.append(0.0)
            fp_pasos += len(secuencia(ruta, ea))
    for j, ruta in enumerate(rutas_b):
        if j not in usados_b:
            similitudes.append(0.0)
            fn_pasos += len(secuencia(ruta, ea, mapa_b_a))

    resultado["rutas_emparejadas"] = len(pares_rutas)
    resultado["rutas_exactas"] = exactas
    resultado["similitudes_ruta"] = similitudes
    resultado["tp_pasos"] = tp_pasos
    resultado["fp_pasos"] = fp_pasos
    resultado["fn_pasos"] = fn_pasos
    return resultado


# ---------------------------------------------------------------------------
# Agregación
# ---------------------------------------------------------------------------

def agregar(metricas: dict[str, dict]) -> dict:
    tp_exacto = sum(m["tp_exacto"] for m in metricas.values())
    tp_relajado = sum(m["tp_relajado"] for m in metricas.values())
    ent_a = sum(m["entidades_a"] for m in metricas.values())
    ent_b = sum(m["entidades_b"] for m in metricas.values())
    fp_exacto = ent_a - tp_exacto
    fn_exacto = ent_b - tp_exacto
    fp_relajado = ent_a - tp_relajado
    fn_relajado = ent_b - tp_relajado

    p_ex, r_ex, f_ex = prf(tp_exacto, fp_exacto, fn_exacto)
    p_re, r_re, f_re = prf(tp_relajado, fp_relajado, fn_relajado)

    tp_rel = sum(m["tp_relaciones"] for m in metricas.values())
    rel_a = sum(m["relaciones_a"] for m in metricas.values())
    rel_b = sum(m["relaciones_b"] for m in metricas.values())
    p_rel, r_rel, f_rel = prf(tp_rel, rel_a - tp_rel, rel_b - tp_rel)

    tipos_a = [x for m in metricas.values() for x in m["tipos"]]
    tipos_b = [x for m in metricas.values() for x in m["tipos_b"]]
    clases_a = [x for m in metricas.values() for x in m["clases"]]
    clases_b = [x for m in metricas.values() for x in m["clases_b"]]
    menciones_a = [x for m in metricas.values() for x in m["menciones"]]
    menciones_b = [x for m in metricas.values() for x in m["menciones_b"]]
    pred_a = [x for m in metricas.values() for x in m["predicados"]]
    pred_b = [x for m in metricas.values() for x in m["predicados_b"]]

    tp_pasos = sum(m["tp_pasos"] for m in metricas.values())
    fp_pasos = sum(m["fp_pasos"] for m in metricas.values())
    fn_pasos = sum(m["fn_pasos"] for m in metricas.values())
    _, _, f_pasos = prf(tp_pasos, fp_pasos, fn_pasos)

    similitudes = [s for m in metricas.values() for s in m["similitudes_ruta"]]
    rutas_emparejadas = sum(m["rutas_emparejadas"] for m in metricas.values())
    rutas_exactas = sum(m["rutas_exactas"] for m in metricas.values())

    return {
        "documentos": len(metricas),
        "entidades_a": ent_a,
        "entidades_b": ent_b,
        "spans_exactos": {
            "tp": tp_exacto, "fp": fp_exacto, "fn": fn_exacto,
            "precision": p_ex, "recall": r_ex, "f1": f_ex,
        },
        "spans_relajados": {
            "tp": tp_relajado, "fp": fp_relajado, "fn": fn_relajado,
            "precision": p_re, "recall": r_re, "f1": f_re,
        },
        "relaciones": {
            "tp": tp_rel, "fp": rel_a - tp_rel, "fn": rel_b - tp_rel,
            "precision": p_rel, "recall": r_rel, "f1": f_rel,
        },
        "kappa_tipo": kappa_cohen(tipos_a, tipos_b),
        "kappa_clase": kappa_cohen(clases_a, clases_b),
        "kappa_mencion": kappa_cohen(menciones_a, menciones_b),
        "kappa_predicado": kappa_cohen(pred_a, pred_b),
        "rutas": {
            "emparejadas": rutas_emparejadas,
            "exactas": rutas_exactas,
            "tasa_exacta": rutas_exactas / rutas_emparejadas if rutas_emparejadas else None,
            "similitud_media": sum(similitudes) / len(similitudes) if similitudes else None,
            "f1_pasos": f_pasos,
        },
    }


def bootstrap(
    metricas: dict[str, dict],
    iteraciones: int,
    semilla: int,
) -> dict:
    if not metricas:
        return {}
    claves = sorted(metricas)
    rng = random.Random(semilla)
    valores: dict[str, list[float]] = defaultdict(list)

    for _ in range(iteraciones):
        muestra = [rng.choice(claves) for _ in claves]
        sub = {f"{i}::{clave}": metricas[clave] for i, clave in enumerate(muestra)}
        agregado = agregar(sub)
        exactos = agregado["spans_exactos"]
        relajados = agregado["spans_relajados"]
        relaciones = agregado["relaciones"]
        candidatos: dict[str, float | None] = {
            "kappa_tipo": agregado["kappa_tipo"],
            "kappa_clase": agregado["kappa_clase"],
            "kappa_predicado": agregado["kappa_predicado"],
            "acuerdo_rutas": agregado["rutas"]["similitud_media"],
        }
        # Un F1 sin casos en el numerador ni en los denominadores es indefinido,
        # no cero: no debe arrastrar la media del bootstrap hacia abajo.
        if exactos["tp"] + exactos["fp"] + exactos["fn"] > 0:
            candidatos["f1_spans_exactos"] = exactos["f1"]
        if relajados["tp"] + relajados["fp"] + relajados["fn"] > 0:
            candidatos["f1_spans_relajados"] = relajados["f1"]
        if relaciones["tp"] + relaciones["fp"] + relaciones["fn"] > 0:
            candidatos["f1_relaciones"] = relaciones["f1"]
        for nombre, valor in candidatos.items():
            if valor is not None:
                valores[nombre].append(valor)

    def percentiles(xs: list[float]) -> dict:
        xs = sorted(xs)
        if not xs:
            return {"media": None, "inf": None, "sup": None}
        def p(q: float) -> float:
            pos = q * (len(xs) - 1)
            base = int(pos)
            resto = pos - base
            if base + 1 < len(xs):
                return xs[base] * (1 - resto) + xs[base + 1] * resto
            return xs[base]
        return {"media": sum(xs) / len(xs), "inf": p(0.025), "sup": p(0.975)}

    return {nombre: percentiles(xs) for nombre, xs in valores.items()}


def evaluar_umbrales(agregado: dict) -> dict:
    valores = {
        "kappa_tipo": agregado["kappa_tipo"],
        "kappa_clase": agregado["kappa_clase"],
        "kappa_predicado": agregado["kappa_predicado"],
        "f1_spans_exactos": agregado["spans_exactos"]["f1"],
        "acuerdo_rutas": agregado["rutas"]["similitud_media"],
    }
    resultado = {}
    for nombre, umbral in UMBRALES.items():
        valor = valores.get(nombre)
        resultado[nombre] = {
            "valor": valor,
            "umbral": umbral,
            "cumple": valor is not None and valor >= umbral,
        }
    return resultado


def metricas_por_estrato(
    documentos: dict[str, tuple[dict, dict]],
    estratos: dict[str, str],
) -> dict[str, dict]:
    grupos: dict[str, dict[str, dict]] = defaultdict(dict)
    for doc_id, (a, b) in documentos.items():
        estrato = estratos.get(doc_id, "sin_estrato")
        grupos[estrato][doc_id] = metricas_documento(a, b)
    return {estrato: agregar(metricas) for estrato, metricas in sorted(grupos.items())}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Acuerdo interanotador para anotaciones espaciales v0.2")
    parser.add_argument("--a", required=True, type=Path, help="directorio del anotador A")
    parser.add_argument("--b", required=True, type=Path, help="directorio del anotador B")
    parser.add_argument("--oraciones", type=Path, default=None,
                        help="oraciones_piloto.jsonl para agrupar por estrato")
    parser.add_argument("--json", type=Path, default=None, help="archivo de reporte JSON")
    parser.add_argument("--iteraciones", type=int, default=1000, help="iteraciones bootstrap")
    parser.add_argument("--semilla", type=int, default=13, help="semilla del bootstrap")
    args = parser.parse_args()

    if not args.a.is_dir() or not args.b.is_dir():
        print("--a y --b deben ser directorios", file=sys.stderr)
        return 2

    docs_a = cargar_directorio(args.a)
    docs_b = cargar_directorio(args.b)
    comunes = sorted(set(docs_a) & set(docs_b))
    solo_a = sorted(set(docs_a) - set(docs_b))
    solo_b = sorted(set(docs_b) - set(docs_a))

    if not comunes:
        print("no hay documentos en común entre A y B", file=sys.stderr)
        return 2
    if solo_a:
        print(f"aviso: {len(solo_a)} documentos solo en A: {', '.join(solo_a[:10])}")
    if solo_b:
        print(f"aviso: {len(solo_b)} documentos solo en B: {', '.join(solo_b[:10])}")

    documentos = {doc_id: (docs_a[doc_id], docs_b[doc_id]) for doc_id in comunes}
    por_documento = {doc_id: metricas_documento(a, b) for doc_id, (a, b) in documentos.items()}
    agregado = agregar(por_documento)
    umbrales = evaluar_umbrales(agregado)
    intervalos = bootstrap(por_documento, args.iteraciones, args.semilla)

    estratos: dict[str, str] = {}
    if args.oraciones and args.oraciones.exists():
        if args.oraciones.suffix.lower() == ".jsonl":
            filas = [json.loads(l) for l in args.oraciones.read_text(encoding="utf-8").splitlines() if l.strip()]
        else:
            import csv
            with args.oraciones.open(encoding="utf-8-sig", newline="") as f:
                filas = list(csv.DictReader(f))
        estratos = {f["doc_id"]: f.get("estrato", "sin_estrato") for f in filas if f.get("doc_id")}

    reporte = {
        "documentos_comunes": comunes,
        "documentos_solo_a": solo_a,
        "documentos_solo_b": solo_b,
        "agregado": agregado,
        "umbrales": umbrales,
        "bootstrap": intervalos,
        "por_documento": por_documento,
    }
    if estratos:
        reporte["por_estrato"] = metricas_por_estrato(documentos, estratos)

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def fmt(valor: float | None) -> str:
        return "n/d" if valor is None else f"{valor:.3f}"

    print(f"Documentos comunes: {len(comunes)}")
    print(f"Entidades: A={agregado['entidades_a']}, B={agregado['entidades_b']}")
    print()
    print("Spans de entidad")
    print(f"  exactos:   P={fmt(agregado['spans_exactos']['precision'])} "
          f"R={fmt(agregado['spans_exactos']['recall'])} "
          f"F1={fmt(agregado['spans_exactos']['f1'])}")
    print(f"  relajados: P={fmt(agregado['spans_relajados']['precision'])} "
          f"R={fmt(agregado['spans_relajados']['recall'])} "
          f"F1={fmt(agregado['spans_relajados']['f1'])}")
    print()
    print("Acuerdo categórico")
    print(f"  kappa tipo de entidad:  {fmt(agregado['kappa_tipo'])}")
    print(f"  kappa clase de lugar:   {fmt(agregado['kappa_clase'])}")
    print(f"  kappa tipo de mención:  {fmt(agregado['kappa_mencion'])}")
    print(f"  kappa predicado:        {fmt(agregado['kappa_predicado'])}")
    print()
    print("Relaciones")
    print(f"  P={fmt(agregado['relaciones']['precision'])} "
          f"R={fmt(agregado['relaciones']['recall'])} "
          f"F1={fmt(agregado['relaciones']['f1'])}")
    print()
    print("Rutas")
    print(f"  emparejadas={agregado['rutas']['emparejadas']}, "
          f"exactas={agregado['rutas']['exactas']}, "
          f"tasa exacta={fmt(agregado['rutas']['tasa_exacta'])}")
    print(f"  similitud media={fmt(agregado['rutas']['similitud_media'])}, "
          f"F1 de pasos={fmt(agregado['rutas']['f1_pasos'])}")
    print()
    print("Umbrales de la guía")
    for nombre, info in umbrales.items():
        estado = "cumple" if info["cumple"] else "NO cumple"
        print(f"  {nombre}: {fmt(info['valor'])} (umbral {info['umbral']:.2f}) -> {estado}")
    print()
    print(f"Bootstrap ({args.iteraciones} iteraciones, semilla {args.semilla})")
    for nombre, intervalo in intervalos.items():
        print(f"  {nombre}: media={fmt(intervalo['media'])} "
              f"IC95=[{fmt(intervalo['inf'])}, {fmt(intervalo['sup'])}]")
    if "por_estrato" in reporte:
        print()
        print("Por estrato")
        for estrato, valores in reporte["por_estrato"].items():
            print(f"  {estrato}: F1 exacto={fmt(valores['spans_exactos']['f1'])}, "
                  f"kappa tipo={fmt(valores['kappa_tipo'])}, "
                  f"kappa predicado={fmt(valores['kappa_predicado'])}")

    return 0 if all(info["cumple"] for info in umbrales.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
