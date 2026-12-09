"""Métricas de evaluación para extracción espacial v0.2.

Compara una anotación de referencia (gold) con la salida de un sistema
(predicción). Todas las funciones trabajan con documentos ya cargados como
diccionarios; no leen archivos ni validan el esquema.

Regímenes de coincidencia
-------------------------
- **Estricto:** dos entidades coinciden si sus spans son idénticos.
- **Relajado:** dos entidades coinciden si sus spans se solapan; el
  emparejamiento es greedy y uno a uno, priorizando el mayor solapamiento.

Las relaciones y los *landmarks* de las rutas se comparan en el espacio de
entidades de la referencia, no por ID. Así, dos sistemas pueden numerar las
entidades de forma distinta sin que ello cuente como error.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from typing import Any, Callable

Span = tuple[int, int]


# ---------------------------------------------------------------------------
# Utilidades de spans y emparejamiento
# ---------------------------------------------------------------------------


def spans_entidad(entidad: dict) -> list[Span]:
    """Devuelve todos los spans válidos de una entidad."""
    resultado: list[Span] = []
    for span in entidad.get("spans") or []:
        inicio = span.get("start")
        fin = span.get("end")
        if isinstance(inicio, int) and isinstance(fin, int) and 0 <= inicio < fin:
            resultado.append((inicio, fin))
    return resultado


def span_entidad(entidad: dict) -> Span | None:
    """Devuelve el primer span válido de una entidad."""
    spans = spans_entidad(entidad)
    return spans[0] if spans else None


def solapamiento(a: Span, b: Span) -> int:
    return max(0, min(a[1], b[1]) - max(a[0], b[0]))


def _emparejar(
    a_items: list[dict],
    b_items: list[dict],
    clave_a: Callable[[dict], Span | None],
    clave_b: Callable[[dict], Span | None],
    *,
    exacto: bool,
) -> list[tuple[dict, dict]]:
    """Emparejamiento greedy uno a uno por igualdad o solapamiento de spans."""
    candidatos: list[tuple[float, int, int]] = []
    for i, a in enumerate(a_items):
        ka = clave_a(a)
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


def emparejar_entidades(
    gold: list[dict], pred: list[dict], *, exacto: bool
) -> list[tuple[dict, dict]]:
    return _emparejar(gold, pred, span_entidad, span_entidad, exacto=exacto)


# ---------------------------------------------------------------------------
# Claves de relaciones y rutas
# ---------------------------------------------------------------------------


def _clave_relacion(
    relacion: dict,
    mapa: dict[str, str] | None = None,
    *,
    con_polaridad: bool = False,
) -> tuple | None:
    """Clave de comparación de una relación en el espacio de la referencia.

    `mapa` traduce IDs de entidad de la predicción a IDs de la referencia.
    Si una entidad no está emparejada, la relación no es comparable y se
    devuelve `None`.
    """
    source = relacion.get("source")
    target = relacion.get("target")
    if not source or not target:
        return None
    if mapa is not None:
        source = mapa.get(source)
        target = mapa.get(target)
        if not source or not target:
            return None
    clave: tuple = (source, target, relacion.get("predicate"))
    if con_polaridad:
        clave += (relacion.get("polarity"), relacion.get("modality"))
    if relacion.get("predicate") == "between":
        objetivos = relacion.get("targets") or []
        if mapa is not None:
            objetivos = [mapa.get(o) for o in objetivos]
        if not objetivos or any(o is None for o in objetivos):
            return None
        clave += (tuple(sorted(objetivos)),)
    return clave


def _lcs(a: list, b: list) -> int:
    """Longitud de la subsecuencia común más larga."""
    if not a or not b:
        return 0
    anterior = [0] * (len(b) + 1)
    for x in a:
        actual = [0] * (len(b) + 1)
        for j, y in enumerate(b, 1):
            actual[j] = anterior[j - 1] + 1 if x == y else max(anterior[j], actual[j - 1])
        anterior = actual
    return anterior[-1]


def _secuencia_ruta(
    ruta: dict,
    entidades: list[dict],
    mapa: dict[str, str] | None = None,
) -> list[tuple]:
    """Secuencia `(acción, span del landmark)` de una ruta."""
    spans = {e.get("id"): span_entidad(e) for e in entidades}
    secuencia: list[tuple] = []
    pasos = sorted(ruta.get("steps") or [], key=lambda p: p.get("order", 0))
    for paso in pasos:
        landmark = paso.get("landmark")
        if landmark is None:
            clave_landmark = None
        else:
            original = landmark
            if mapa is not None:
                landmark = mapa.get(landmark)
            clave_landmark = spans.get(landmark) if landmark else ("sin_mapa", original)
        secuencia.append((paso.get("action"), clave_landmark))
    return secuencia


def _similitud_ruta(a: list[tuple], b: list[tuple]) -> float:
    largo = max(len(a), len(b))
    return _lcs(a, b) / largo if largo else 1.0


def _evidencia_solapa(pred: dict, gold: dict) -> bool:
    spans_pred = [
        (s.get("start"), s.get("end"))
        for s in pred.get("evidence") or []
        if isinstance(s.get("start"), int) and isinstance(s.get("end"), int)
    ]
    spans_gold = [
        (s.get("start"), s.get("end"))
        for s in gold.get("evidence") or []
        if isinstance(s.get("start"), int) and isinstance(s.get("end"), int)
    ]
    return any(solapamiento(a, b) > 0 for a in spans_pred for b in spans_gold)


# ---------------------------------------------------------------------------
# Métricas por documento
# ---------------------------------------------------------------------------


def _prf(tp: int, fp: int, fn: int) -> dict[str, float | None]:
    total = tp + fp + fn
    precision = tp / (tp + fp) if tp + fp else (0.0 if total else None)
    recall = tp / (tp + fn) if tp + fn else (0.0 if total else None)
    if total == 0:
        f1 = None
    elif not precision or not recall or precision + recall == 0:
        f1 = 0.0
    else:
        f1 = 2 * precision * recall / (precision + recall)
    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
    }


def _canonico(documento: dict) -> tuple[frozenset, frozenset, frozenset]:
    """Forma canónica para *exact match*: ignora IDs, confianza y notas."""
    entidades = documento.get("entities") or []
    spans = {e.get("id"): span_entidad(e) for e in entidades}
    ents = frozenset(
        (
            span[0],
            span[1],
            e.get("type"),
            e.get("place_class"),
            e.get("mention_type"),
            bool(e.get("named")),
            e.get("geometry_type"),
        )
        for e in entidades
        for span in spans_entidad(e)
    )
    rels = []
    for rel in documento.get("relations") or []:
        objetivos = tuple(
            sorted(
                s
                for s in (spans.get(o) for o in rel.get("targets") or [])
                if s is not None
            )
        )
        rels.append(
            (
                spans.get(rel.get("source")),
                spans.get(rel.get("target")),
                rel.get("predicate"),
                rel.get("category"),
                rel.get("polarity"),
                rel.get("modality"),
                bool(rel.get("explicit")),
                objetivos,
            )
        )
    rutas = []
    for ruta in documento.get("routes") or []:
        pasos = tuple(
            (
                paso.get("action"),
                spans.get(paso.get("landmark")),
                spans.get(paso.get("path")),
            )
            for paso in sorted(
                ruta.get("steps") or [], key=lambda p: p.get("order", 0)
            )
        )
        rutas.append((ruta.get("actor"), pasos))
    return frozenset(ents), frozenset(rels), frozenset(rutas)


def _por_clave(
    claves_gold: Counter,
    claves_pred: Counter,
    indice_gold: dict,
    indice_pred: dict,
    campo: str,
) -> dict[str, dict[str, int]]:
    """Desglosa TP/FP/FN de relaciones por predicado o categoría."""
    tp_c: Counter = Counter()
    fp_c: Counter = Counter()
    fn_c: Counter = Counter()
    for clave in set(claves_gold) | set(claves_pred):
        tp = min(claves_gold.get(clave, 0), claves_pred.get(clave, 0))
        fp = max(0, claves_pred.get(clave, 0) - claves_gold.get(clave, 0))
        fn = max(0, claves_gold.get(clave, 0) - claves_pred.get(clave, 0))
        if tp:
            rel = indice_gold.get(clave) or indice_pred.get(clave)
            tp_c[rel.get(campo) if rel else None] += tp
        if fp:
            rel = indice_pred.get(clave)
            fp_c[rel.get(campo) if rel else None] += fp
        if fn:
            rel = indice_gold.get(clave)
            fn_c[rel.get(campo) if rel else None] += fn
    resultado: dict[str, dict[str, int]] = {}
    for clase in set(tp_c) | set(fp_c) | set(fn_c):
        resultado[str(clase)] = {
            "tp": tp_c.get(clase, 0),
            "fp": fp_c.get(clase, 0),
            "fn": fn_c.get(clase, 0),
        }
    return resultado


def documento(gold: dict, pred: dict, *, svr: bool | None = None) -> dict[str, Any]:
    """Calcula todas las métricas de un documento.

    `svr` es el resultado de validar la predicción contra el esquema. Si no se
    proporciona, queda como `None` y no entra en el promedio de SVR.
    """
    ent_gold = gold.get("entities") or []
    ent_pred = pred.get("entities") or []

    exactos = emparejar_entidades(ent_gold, ent_pred, exacto=True)
    relajados = emparejar_entidades(ent_gold, ent_pred, exacto=False)

    tp_tipo = sum(1 for g, p in exactos if g.get("type") == p.get("type"))
    tp_clase = sum(
        1 for g, p in exactos if g.get("place_class") == p.get("place_class")
    )
    tp_mencion = sum(
        1 for g, p in exactos if g.get("mention_type") == p.get("mention_type")
    )

    gold_por_tipo = Counter(g.get("type") or "UNKNOWN" for g in ent_gold)
    pred_por_tipo = Counter(p.get("type") or "UNKNOWN" for p in ent_pred)
    tp_por_tipo = Counter(
        g.get("type") or "UNKNOWN"
        for g, p in exactos
        if g.get("type") == p.get("type")
    )
    por_tipo = {
        clase: {
            "tp": tp_por_tipo.get(clase, 0),
            "fp": pred_por_tipo.get(clase, 0) - tp_por_tipo.get(clase, 0),
            "fn": gold_por_tipo.get(clase, 0) - tp_por_tipo.get(clase, 0),
        }
        for clase in set(gold_por_tipo) | set(pred_por_tipo)
    }

    mapa = {
        p.get("id"): g.get("id")
        for g, p in relajados
        if p.get("id") and g.get("id")
    }
    rel_gold = gold.get("relations") or []
    rel_pred = pred.get("relations") or []

    claves_gold = Counter(filter(None, (_clave_relacion(r) for r in rel_gold)))
    claves_pred = Counter(
        filter(None, (_clave_relacion(r, mapa) for r in rel_pred))
    )
    tp_rel = sum((claves_gold & claves_pred).values())
    fp_rel = sum(claves_pred.values()) - tp_rel
    fn_rel = sum(claves_gold.values()) - tp_rel

    claves_gold_est = Counter(
        filter(None, (_clave_relacion(r, con_polaridad=True) for r in rel_gold))
    )
    claves_pred_est = Counter(
        filter(
            None,
            (_clave_relacion(r, mapa, con_polaridad=True) for r in rel_pred),
        )
    )
    tp_rel_est = sum((claves_gold_est & claves_pred_est).values())

    indice_gold: dict[tuple, dict] = {}
    for rel in rel_gold:
        clave = _clave_relacion(rel)
        if clave is not None and clave not in indice_gold:
            indice_gold[clave] = rel
    indice_pred: dict[tuple, dict] = {}
    for rel in rel_pred:
        clave = _clave_relacion(rel, mapa)
        if clave is not None and clave not in indice_pred:
            indice_pred[clave] = rel

    rutas_gold = gold.get("routes") or []
    rutas_pred = pred.get("routes") or []
    sec_gold = [_secuencia_ruta(r, ent_gold) for r in rutas_gold]
    sec_pred = [_secuencia_ruta(r, ent_gold, mapa) for r in rutas_pred]

    candidatos: list[tuple[float, int, int]] = []
    for i, secuencia_g in enumerate(sec_gold):
        actor_g = rutas_gold[i].get("actor")
        for j, secuencia_p in enumerate(sec_pred):
            actor_p = rutas_pred[j].get("actor")
            if actor_g and actor_p and actor_g != actor_p:
                continue
            candidatos.append((_similitud_ruta(secuencia_g, secuencia_p), i, j))
    candidatos.sort(key=lambda x: (-x[0], x[1], x[2]))
    usados_gold: set[int] = set()
    usados_pred: set[int] = set()
    pares_rutas: list[tuple[int, int]] = []
    for _, i, j in candidatos:
        if i in usados_gold or j in usados_pred:
            continue
        usados_gold.add(i)
        usados_pred.add(j)
        pares_rutas.append((i, j))

    tp_pasos = fp_pasos = fn_pasos = 0
    similitudes: list[float] = []
    exactas = 0
    for i, j in pares_rutas:
        secuencia_g, secuencia_p = sec_gold[i], sec_pred[j]
        comunes = _lcs(secuencia_g, secuencia_p)
        tp_pasos += comunes
        fp_pasos += len(secuencia_p) - comunes
        fn_pasos += len(secuencia_g) - comunes
        similitudes.append(_similitud_ruta(secuencia_g, secuencia_p))
        if secuencia_g == secuencia_p:
            exactas += 1
    for i, secuencia_g in enumerate(sec_gold):
        if i not in usados_gold:
            similitudes.append(0.0)
            fn_pasos += len(secuencia_g)
    for j, secuencia_p in enumerate(sec_pred):
        if j not in usados_pred:
            similitudes.append(0.0)
            fp_pasos += len(secuencia_p)

    # Evidence Grounding Rate (EGR)
    mapa_pred_gold = {
        p.get("id"): g for g, p in relajados if p.get("id")
    }
    ok_entidades = 0
    for entidad in ent_pred:
        gold_entidad = mapa_pred_gold.get(entidad.get("id"))
        if gold_entidad and any(
            solapamiento(a, b) > 0
            for a in spans_entidad(entidad)
            for b in spans_entidad(gold_entidad)
        ):
            ok_entidades += 1
    ok_relaciones = 0
    for relacion in rel_pred:
        clave = _clave_relacion(relacion, mapa)
        gold_relacion = indice_gold.get(clave) if clave else None
        if gold_relacion and _evidencia_solapa(relacion, gold_relacion):
            ok_relaciones += 1
    pares_por_pred = {j: i for i, j in pares_rutas}
    ok_pasos = 0
    for j, ruta in enumerate(rutas_pred):
        i = pares_por_pred.get(j)
        if i is None:
            continue
        pasos_gold = rutas_gold[i].get("steps") or []
        for paso in ruta.get("steps") or []:
            if any(_evidencia_solapa(paso, gold_paso) for gold_paso in pasos_gold):
                ok_pasos += 1
    total_pasos_pred = sum(len(r.get("steps") or []) for r in rutas_pred)

    return {
        "doc_id": gold.get("doc_id") or pred.get("doc_id"),
        "entidades_gold": len(ent_gold),
        "entidades_pred": len(ent_pred),
        "spans_exactos": _prf(
            len(exactos), len(ent_pred) - len(exactos), len(ent_gold) - len(exactos)
        ),
        "spans_relajados": _prf(
            len(relajados),
            len(ent_pred) - len(relajados),
            len(ent_gold) - len(relajados),
        ),
        "tipos": {
            **_prf(tp_tipo, len(ent_pred) - tp_tipo, len(ent_gold) - tp_tipo),
            "aciertos": tp_tipo,
            "total_emparejados": len(exactos),
            "exactitud": tp_tipo / len(exactos) if exactos else None,
            "por_clase": por_tipo,
        },
        "clase": {
            "aciertos": tp_clase,
            "total": len(exactos),
            "exactitud": tp_clase / len(exactos) if exactos else None,
        },
        "mencion": {
            "aciertos": tp_mencion,
            "total": len(exactos),
            "exactitud": tp_mencion / len(exactos) if exactos else None,
        },
        "relaciones": {
            **_prf(tp_rel, fp_rel, fn_rel),
            "por_predicado": _por_clave(
                claves_gold, claves_pred, indice_gold, indice_pred, "predicate"
            ),
            "por_categoria": _por_clave(
                claves_gold, claves_pred, indice_gold, indice_pred, "category"
            ),
        },
        "relaciones_estrictas": _prf(
            tp_rel_est,
            sum(claves_pred_est.values()) - tp_rel_est,
            sum(claves_gold_est.values()) - tp_rel_est,
        ),
        "rutas": {
            "pasos_tp": tp_pasos,
            "pasos_fp": fp_pasos,
            "pasos_fn": fn_pasos,
            "similitudes": similitudes,
            "rutas_gold": len(rutas_gold),
            "rutas_pred": len(rutas_pred),
            "emparejadas": len(pares_rutas),
            "exactas": exactas,
        },
        "egr": {
            "entidades_ok": ok_entidades,
            "entidades_total": len(ent_pred),
            "relaciones_ok": ok_relaciones,
            "relaciones_total": len(rel_pred),
            "pasos_ok": ok_pasos,
            "pasos_total": total_pasos_pred,
        },
        "em": _canonico(gold) == _canonico(pred),
        "svr": svr,
    }


# ---------------------------------------------------------------------------
# Agregación y resumen
# ---------------------------------------------------------------------------


def _macro_f1(por_clase: dict[str, dict[str, int]]) -> float | None:
    """Macro-F1 sobre las clases con apoyo en la referencia (tp + fn > 0)."""
    valores: list[float] = []
    for conteos in por_clase.values():
        if conteos["tp"] + conteos["fn"] > 0:
            f1 = _prf(conteos["tp"], conteos["fp"], conteos["fn"])["f1"]
            if f1 is not None:
                valores.append(f1)
    return sum(valores) / len(valores) if valores else None


def _sumar_por_clase(destino: dict[str, dict[str, int]], origen: dict[str, dict[str, int]]) -> None:
    for clase, conteos in origen.items():
        actual = destino.setdefault(clase, {"tp": 0, "fp": 0, "fn": 0})
        for campo in ("tp", "fp", "fn"):
            actual[campo] += conteos.get(campo, 0)


def agregar(por_documento: dict[str, dict]) -> dict[str, Any]:
    """Agrega métricas por documento en micro y macro promedios."""
    docs = list(por_documento.values())
    n = len(docs)

    def suma(campo: str) -> int:
        return sum(int(d.get(campo, 0)) for d in docs)

    spans_exactos = _prf(
        sum(d["spans_exactos"]["tp"] for d in docs),
        sum(d["spans_exactos"]["fp"] for d in docs),
        sum(d["spans_exactos"]["fn"] for d in docs),
    )
    spans_relajados = _prf(
        sum(d["spans_relajados"]["tp"] for d in docs),
        sum(d["spans_relajados"]["fp"] for d in docs),
        sum(d["spans_relajados"]["fn"] for d in docs),
    )

    tipos_tp = sum(d["tipos"]["tp"] for d in docs)
    tipos_fp = sum(d["tipos"]["fp"] for d in docs)
    tipos_fn = sum(d["tipos"]["fn"] for d in docs)
    por_tipo: dict[str, dict[str, int]] = {}
    for d in docs:
        _sumar_por_clase(por_tipo, d["tipos"]["por_clase"])
    aciertos_tipo = sum(d["tipos"]["aciertos"] for d in docs)
    total_tipo = sum(d["tipos"]["total_emparejados"] for d in docs)

    aciertos_clase = sum(d["clase"]["aciertos"] for d in docs)
    total_clase = sum(d["clase"]["total"] for d in docs)
    aciertos_mencion = sum(d["mencion"]["aciertos"] for d in docs)
    total_mencion = sum(d["mencion"]["total"] for d in docs)

    relaciones = _prf(
        sum(d["relaciones"]["tp"] for d in docs),
        sum(d["relaciones"]["fp"] for d in docs),
        sum(d["relaciones"]["fn"] for d in docs),
    )
    por_predicado: dict[str, dict[str, int]] = {}
    por_categoria: dict[str, dict[str, int]] = {}
    for d in docs:
        _sumar_por_clase(por_predicado, d["relaciones"]["por_predicado"])
        _sumar_por_clase(por_categoria, d["relaciones"]["por_categoria"])
    relaciones_estrictas = _prf(
        sum(d["relaciones_estrictas"]["tp"] for d in docs),
        sum(d["relaciones_estrictas"]["fp"] for d in docs),
        sum(d["relaciones_estrictas"]["fn"] for d in docs),
    )

    pasos_tp = sum(d["rutas"]["pasos_tp"] for d in docs)
    pasos_fp = sum(d["rutas"]["pasos_fp"] for d in docs)
    pasos_fn = sum(d["rutas"]["pasos_fn"] for d in docs)
    similitudes = [s for d in docs for s in d["rutas"]["similitudes"]]
    rutas_gold = sum(d["rutas"]["rutas_gold"] for d in docs)
    rutas_pred = sum(d["rutas"]["rutas_pred"] for d in docs)
    rutas_exactas = sum(d["rutas"]["exactas"] for d in docs)
    rutas_emparejadas = sum(d["rutas"]["emparejadas"] for d in docs)
    denominador_rutas = max(rutas_gold, rutas_pred)

    egr = {
        "entidades_ok": sum(d["egr"]["entidades_ok"] for d in docs),
        "entidades_total": sum(d["egr"]["entidades_total"] for d in docs),
        "relaciones_ok": sum(d["egr"]["relaciones_ok"] for d in docs),
        "relaciones_total": sum(d["egr"]["relaciones_total"] for d in docs),
        "pasos_ok": sum(d["egr"]["pasos_ok"] for d in docs),
        "pasos_total": sum(d["egr"]["pasos_total"] for d in docs),
    }
    egr_ok = egr["entidades_ok"] + egr["relaciones_ok"] + egr["pasos_ok"]
    egr_total = egr["entidades_total"] + egr["relaciones_total"] + egr["pasos_total"]
    egr["tasa"] = egr_ok / egr_total if egr_total else None

    em_aciertos = sum(1 for d in docs if d.get("em"))
    svr_validos = sum(1 for d in docs if d.get("svr") is True)
    svr_total = sum(1 for d in docs if d.get("svr") is not None)

    return {
        "documentos": n,
        "entidades_gold": suma("entidades_gold"),
        "entidades_pred": suma("entidades_pred"),
        "spans_exactos": spans_exactos,
        "spans_relajados": spans_relajados,
        "tipos": {
            **_prf(tipos_tp, tipos_fp, tipos_fn),
            "aciertos": aciertos_tipo,
            "total_emparejados": total_tipo,
            "exactitud": aciertos_tipo / total_tipo if total_tipo else None,
            "por_clase": por_tipo,
            "macro_f1": _macro_f1(por_tipo),
        },
        "clase": {
            "aciertos": aciertos_clase,
            "total": total_clase,
            "exactitud": aciertos_clase / total_clase if total_clase else None,
        },
        "mencion": {
            "aciertos": aciertos_mencion,
            "total": total_mencion,
            "exactitud": aciertos_mencion / total_mencion if total_mencion else None,
        },
        "relaciones": {
            **relaciones,
            "por_predicado": por_predicado,
            "por_categoria": por_categoria,
            "macro_f1_predicado": _macro_f1(por_predicado),
            "macro_f1_categoria": _macro_f1(por_categoria),
        },
        "relaciones_estrictas": relaciones_estrictas,
        "rutas": {
            "pasos_tp": pasos_tp,
            "pasos_fp": pasos_fp,
            "pasos_fn": pasos_fn,
            **_prf(pasos_tp, pasos_fp, pasos_fn),
            "f1_pasos": _prf(pasos_tp, pasos_fp, pasos_fn)["f1"],
            "similitud_media": sum(similitudes) / len(similitudes) if similitudes else None,
            "rutas_gold": rutas_gold,
            "rutas_pred": rutas_pred,
            "emparejadas": rutas_emparejadas,
            "exactas": rutas_exactas,
            "tasa_exacta": rutas_exactas / denominador_rutas if denominador_rutas else None,
        },
        "egr": egr,
        "em": {"aciertos": em_aciertos, "total": n, "tasa": em_aciertos / n if n else None},
        "svr": {
            "validos": svr_validos,
            "total": svr_total,
            "tasa": svr_validos / svr_total if svr_total else None,
        },
    }


def resumen(agregado: dict[str, Any]) -> dict[str, float | None]:
    """Aplana un agregado en las métricas escalares usadas por el bootstrap."""
    return {
        "f1_spans_exactos": agregado["spans_exactos"]["f1"],
        "f1_spans_relajados": agregado["spans_relajados"]["f1"],
        "f1_tipos": agregado["tipos"]["f1"],
        "macro_f1_tipos": agregado["tipos"]["macro_f1"],
        "exactitud_tipo": agregado["tipos"]["exactitud"],
        "exactitud_clase": agregado["clase"]["exactitud"],
        "exactitud_mencion": agregado["mencion"]["exactitud"],
        "f1_relaciones": agregado["relaciones"]["f1"],
        "macro_f1_predicado": agregado["relaciones"]["macro_f1_predicado"],
        "macro_f1_categoria": agregado["relaciones"]["macro_f1_categoria"],
        "f1_relaciones_estrictas": agregado["relaciones_estrictas"]["f1"],
        "f1_pasos": agregado["rutas"]["f1_pasos"],
        "similitud_rutas": agregado["rutas"]["similitud_media"],
        "tasa_rutas_exactas": agregado["rutas"]["tasa_exacta"],
        "egr": agregado["egr"]["tasa"],
        "em": agregado["em"]["tasa"],
        "svr": agregado["svr"]["tasa"],
    }
