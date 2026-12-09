"""Pruebas de los intervalos bootstrap y de la comparación pareada."""
from __future__ import annotations

import unittest

from evaluacion.bootstrap import _percentil, comparar, intervalos
from evaluacion.metricas import documento
from pruebas.ayudas import documento as doc, entidad, relacion, ruta


def metricas_para(gold: dict, pred: dict) -> dict:
    return documento(gold, pred, svr=True)


class PruebasBootstrap(unittest.TestCase):
    def setUp(self) -> None:
        texto = "El castillo estaba al norte del río."
        self.gold = doc(
            "d1",
            entidades=[
                entidad("ent_001", 0, 11, tipo="FACILITY", texto=texto),
                entidad("ent_002", 28, 35, texto=texto),
            ],
            relaciones=[relacion("rel_001", "ent_001", "ent_002", evidencia=(19, 30))],
            rutas=[
                ruta(
                    "route_001",
                    "Ana",
                    [("depart", "ent_001"), ("arrive", "ent_002")],
                    origen="ent_001",
                    destino="ent_002",
                )
            ],
        )
        self.perfecto = doc(
            "d1",
            entidades=[
                entidad("x1", 0, 11, tipo="FACILITY", texto=texto),
                entidad("x2", 28, 35, texto=texto),
            ],
            relaciones=[relacion("y1", "x1", "x2", evidencia=(19, 30))],
            rutas=[
                ruta(
                    "z1",
                    "Ana",
                    [("depart", "x1"), ("arrive", "x2")],
                    origen="x1",
                    destino="x2",
                )
            ],
        )
        self.parcial = doc(
            "d1",
            entidades=[entidad("x1", 0, 11, tipo="FACILITY", texto=texto)],
        )

    def test_percentil_interpola(self) -> None:
        valores = [1.0, 2.0, 3.0, 4.0]
        self.assertEqual(_percentil(valores, 0), 1.0)
        self.assertEqual(_percentil(valores, 100), 4.0)
        self.assertAlmostEqual(_percentil(valores, 50), 2.5)
        self.assertEqual(_percentil([7.0], 95), 7.0)
        self.assertIsNone(_percentil([], 50))

    def test_intervalos_documentos_identicos(self) -> None:
        por_documento = {
            "d1": metricas_para(self.gold, self.perfecto),
            "d2": metricas_para(self.gold, self.perfecto),
        }
        resultado = intervalos(por_documento, iteraciones=100, semilla=7)
        self.assertIn("f1_spans_exactos", resultado)
        datos = resultado["f1_spans_exactos"]
        self.assertAlmostEqual(datos["media"], 1.0)
        self.assertAlmostEqual(datos["ic_bajo"], 1.0)
        self.assertAlmostEqual(datos["ic_alto"], 1.0)
        self.assertEqual(datos["n"], 100)

    def test_intervalos_omite_metricas_indefinidas(self) -> None:
        vacio = doc("d1")
        resultado = intervalos({"d1": metricas_para(vacio, vacio)}, iteraciones=20)
        self.assertNotIn("f1_spans_exactos", resultado)
        self.assertNotIn("f1_relaciones", resultado)
        self.assertIn("em", resultado)
        self.assertAlmostEqual(resultado["em"]["media"], 1.0)

    def test_intervalos_sin_documentos(self) -> None:
        self.assertEqual(intervalos({}, iteraciones=10), {})

    def test_comparar_favorece_al_sistema_exacto(self) -> None:
        a = {
            "d1": metricas_para(self.gold, self.perfecto),
            "d2": metricas_para(self.gold, self.perfecto),
        }
        b = {
            "d1": metricas_para(self.gold, self.parcial),
            "d2": metricas_para(self.gold, self.parcial),
        }
        resultado = comparar(a, b, iteraciones=200, semilla=3)
        datos = resultado["f1_spans_exactos"]
        self.assertAlmostEqual(datos["delta"], 1.0 - 2.0 / 3.0)
        self.assertGreater(datos["ic_bajo"], 0.0)
        self.assertEqual(datos["p_valor"], 0.0)
        self.assertEqual(datos["n"], 200)

    def test_comparar_es_determinista(self) -> None:
        a = {"d1": metricas_para(self.gold, self.perfecto), "d2": metricas_para(self.gold, self.perfecto)}
        b = {"d1": metricas_para(self.gold, self.parcial), "d2": metricas_para(self.gold, self.parcial)}
        primera = comparar(a, b, iteraciones=50, semilla=11)
        segunda = comparar(a, b, iteraciones=50, semilla=11)
        self.assertEqual(primera, segunda)

    def test_comparar_exige_dos_documentos_comunes(self) -> None:
        a = {"d1": metricas_para(self.gold, self.perfecto)}
        b = {"d1": metricas_para(self.gold, self.parcial)}
        with self.assertRaises(ValueError):
            comparar(a, b, iteraciones=10)


if __name__ == "__main__":
    unittest.main()
