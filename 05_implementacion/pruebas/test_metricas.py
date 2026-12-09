"""Pruebas de las métricas de evaluación."""
from __future__ import annotations

import unittest

from evaluacion.metricas import agregar, documento, resumen


def ent(i: str, s: int, e: int, tipo: str = "LOCATION", clase: str = "real") -> dict:
    return {
        "id": i,
        "spans": [{"start": s, "end": e}],
        "type": tipo,
        "place_class": clase,
        "mention_type": "literal",
        "named": True,
        "geometry_type": "point",
    }


def rel(
    i: str,
    fuente: str,
    objetivo: str,
    predicado: str = "north_of",
    categoria: str = "direction",
    evidencia: tuple[int, int] = (0, 3),
) -> dict:
    return {
        "id": i,
        "source": fuente,
        "target": objetivo,
        "predicate": predicado,
        "category": categoria,
        "polarity": "positive",
        "modality": "asserted",
        "explicit": True,
        "evidence": [{"start": evidencia[0], "end": evidencia[1]}],
        "confidence": 0.9,
    }


def ruta(i: str, actor: str, pasos: list[tuple[str, str | None]]) -> dict:
    return {
        "id": i,
        "actor": actor,
        "steps": [
            {
                "order": n + 1,
                "action": accion,
                "landmark": landmark,
                "evidence": [{"start": 0, "end": 3}],
            }
            for n, (accion, landmark) in enumerate(pasos)
        ],
        "means": "walk",
        "confidence": 0.9,
    }


def doc(
    doc_id: str,
    entidades: list[dict],
    relaciones: list[dict] | None = None,
    rutas: list[dict] | None = None,
) -> dict:
    return {
        "doc_id": doc_id,
        "entities": entidades,
        "relations": relaciones or [],
        "routes": rutas or [],
    }


class PruebasMetricas(unittest.TestCase):
    def test_documento_identico(self) -> None:
        gold = doc(
            "d1",
            [ent("ent_001", 0, 11), ent("ent_002", 28, 35)],
            [rel("rel_001", "ent_001", "ent_002")],
            [ruta("route_001", "Ana", [("depart", "ent_001"), ("arrive", "ent_002")])],
        )
        pred = doc(
            "d1",
            [ent("x1", 0, 11), ent("x2", 28, 35)],
            [rel("y1", "x1", "x2")],
            [ruta("z1", "Ana", [("depart", "x1"), ("arrive", "x2")])],
        )
        m = documento(gold, pred, svr=True)
        self.assertEqual(m["spans_exactos"]["f1"], 1.0)
        self.assertEqual(m["relaciones"]["f1"], 1.0)
        self.assertEqual(m["rutas"]["pasos_tp"], 2)
        self.assertTrue(m["em"])
        self.assertEqual(m["egr"]["entidades_ok"], 2)
        self.assertEqual(m["egr"]["relaciones_ok"], 1)

    def test_entidad_extra(self) -> None:
        gold = doc("d1", [ent("ent_001", 0, 11), ent("ent_002", 28, 35)])
        pred = doc(
            "d1",
            [ent("x1", 0, 11), ent("x2", 28, 35), ent("x3", 40, 45)],
        )
        m = documento(gold, pred, svr=True)
        self.assertAlmostEqual(m["spans_exactos"]["f1"], 0.8)
        self.assertEqual(m["spans_exactos"]["fp"], 1)
        self.assertFalse(m["em"])

    def test_span_relajado(self) -> None:
        gold = doc("d1", [ent("ent_001", 0, 11)])
        pred = doc("d1", [ent("x1", 0, 7)])
        m = documento(gold, pred, svr=True)
        self.assertEqual(m["spans_exactos"]["f1"], 0.0)
        self.assertEqual(m["spans_relajados"]["f1"], 1.0)

    def test_relaciones_por_span_no_por_id(self) -> None:
        gold = doc(
            "d1",
            [ent("ent_001", 0, 11), ent("ent_002", 28, 35)],
            [rel("rel_001", "ent_001", "ent_002")],
        )
        pred = doc(
            "d1",
            [ent("zzz_1", 0, 11), ent("zzz_2", 28, 35)],
            [rel("rel_999", "zzz_1", "zzz_2")],
        )
        m = documento(gold, pred, svr=True)
        self.assertEqual(m["relaciones"]["f1"], 1.0)

    def test_relacion_con_entidad_no_emparejada_no_cuenta(self) -> None:
        gold = doc(
            "d1",
            [ent("ent_001", 0, 11), ent("ent_002", 28, 35)],
            [rel("rel_001", "ent_001", "ent_002")],
        )
        pred = doc(
            "d1",
            [ent("x1", 0, 11)],
            [rel("y1", "x1", "x2")],
        )
        m = documento(gold, pred, svr=True)
        self.assertEqual(m["relaciones"]["f1"], 0.0)
        self.assertEqual(m["relaciones"]["fn"], 1)

    def test_rutas_con_actor_distinto_no_se_emparejan(self) -> None:
        gold = doc(
            "d1",
            [ent("ent_001", 0, 11), ent("ent_002", 28, 35)],
            rutas=[ruta("route_001", "Sancho", [("depart", "ent_001")])],
        )
        pred = doc(
            "d1",
            [ent("x1", 0, 11), ent("x2", 28, 35)],
            rutas=[ruta("z1", "Quijote", [("depart", "x1")])],
        )
        m = documento(gold, pred, svr=True)
        self.assertEqual(m["rutas"]["emparejadas"], 0)
        self.assertEqual(m["rutas"]["similitudes"], [0.0, 0.0])

    def test_sin_casos_f1_indefinido(self) -> None:
        gold = doc("d1", [])
        pred = doc("d1", [])
        m = documento(gold, pred, svr=True)
        self.assertIsNone(m["spans_exactos"]["f1"])
        self.assertIsNone(m["relaciones"]["f1"])
        self.assertIsNone(m["rutas"]["f1_pasos"] if "f1_pasos" in m["rutas"] else None)

    def test_agregacion_micro(self) -> None:
        gold = doc("d1", [ent("ent_001", 0, 11), ent("ent_002", 28, 35)])
        pred = doc("d1", [ent("x1", 0, 11), ent("x2", 28, 35), ent("x3", 40, 45)])
        m1 = documento(gold, pred, svr=True)
        m2 = documento(gold, pred, svr=False)
        agregado = agregar({"d1": m1, "d2": m2})
        self.assertEqual(agregado["documentos"], 2)
        self.assertAlmostEqual(agregado["spans_exactos"]["f1"], 0.8)
        self.assertEqual(agregado["svr"]["total"], 2)
        self.assertEqual(agregado["svr"]["validos"], 1)
        self.assertAlmostEqual(agregado["svr"]["tasa"], 0.5)
        self.assertEqual(agregado["em"]["aciertos"], 0)

    def test_resumen_claves(self) -> None:
        gold = doc("d1", [ent("ent_001", 0, 11)])
        pred = doc("d1", [ent("x1", 0, 11)])
        resumen_doc = resumen(agregar({"d1": documento(gold, pred, svr=True)}))
        for clave in (
            "f1_spans_exactos",
            "f1_relaciones",
            "egr",
            "em",
            "svr",
        ):
            self.assertIn(clave, resumen_doc)
        self.assertEqual(resumen_doc["f1_spans_exactos"], 1.0)


if __name__ == "__main__":
    unittest.main()
