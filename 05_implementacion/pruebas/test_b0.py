"""Pruebas del baseline determinista B0."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from baselines.b0_reglas import (
    _lema,
    anotar_oracion,
    cargar_gazetteer,
    detectar_entidades,
    detectar_relaciones,
    detectar_rutas,
    main,
)
from baselines.comun import validar


class PruebasEntidades(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gazetteer = cargar_gazetteer()

    def test_gazetteer_marca_lugar_real(self) -> None:
        texto = "El río Biobío nace en la ribera este de la laguna Galletué."
        entidades = detectar_entidades(texto, self.gazetteer)
        biobio = next(e for e in entidades if "Biobío" in e["text"])
        self.assertEqual(biobio["type"], "LOCATION")
        self.assertEqual(biobio["place_class"], "real")
        self.assertTrue(biobio["named"])
        self.assertEqual(biobio["text"], texto[biobio["start"] : biobio["end"]])

    def test_entidades_no_se_solapan(self) -> None:
        texto = "La ciudad de San Rosendo está cerca del río Laja."
        entidades = detectar_entidades(texto, self.gazetteer)
        for i, a in enumerate(entidades):
            for b in entidades[i + 1 :]:
                self.assertTrue(
                    a["end"] <= b["start"] or b["end"] <= a["start"],
                    (a["text"], b["text"]),
                )

    def test_lugar_ficticio_no_se_marca_real(self) -> None:
        texto = "La aldea de Bruma se encuentra al norte del bosque de Ceniza."
        entidades = detectar_entidades(texto, self.gazetteer)
        bruma = next(e for e in entidades if "Bruma" in e["text"])
        self.assertEqual(bruma["type"], "GPE")
        self.assertEqual(bruma["place_class"], "unknown")
        self.assertNotEqual(bruma["place_class"], "real")

    def test_lema_reduce_plurales(self) -> None:
        self.assertEqual(_lema("ciudades"), "ciudad")
        self.assertEqual(_lema("ríos"), "río")
        self.assertEqual(_lema("países"), "país")
        self.assertEqual(_lema("castillo"), "castillo")

    def test_span_excluye_determinante_fusionado(self) -> None:
        texto = "El castillo estaba al norte del río."
        entidades = detectar_entidades(texto, self.gazetteer)
        rio = next(e for e in entidades if "río" in e["text"])
        self.assertEqual(rio["text"], "río")
        self.assertEqual(texto[rio["start"] : rio["end"]], "río")

    def test_span_no_atraviesa_preposiciones(self) -> None:
        texto = "Está delimitado por el océano Pacífico hasta la cordillera de los Andes."
        entidades = detectar_entidades(texto, self.gazetteer)
        for entidad in entidades:
            self.assertNotIn("hasta", entidad["text"])
            self.assertNotIn("por ", entidad["text"])
        cordillera = next(e for e in entidades if "cordillera" in e["text"])
        self.assertTrue(cordillera["text"].startswith("la cordillera"))


class PruebasRelaciones(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gazetteer = cargar_gazetteer()

    def test_direccion(self) -> None:
        texto = "El castillo estaba al norte del río."
        entidades = detectar_entidades(texto, self.gazetteer)
        relaciones = detectar_relaciones(texto, entidades)
        self.assertEqual(len(relaciones), 1)
        relacion = relaciones[0]
        self.assertEqual(relacion["predicate"], "north_of")
        self.assertEqual(relacion["category"], "direction")
        self.assertEqual(relacion["source"], "ent_001")
        self.assertEqual(relacion["target"], "ent_002")
        self.assertIn("al norte de", relacion["evidence"][0]["text"])

    def test_distancia_con_valor_y_unidad(self) -> None:
        texto = "La posada está a tres leguas del castillo."
        entidades = detectar_entidades(texto, self.gazetteer)
        relaciones = detectar_relaciones(texto, entidades)
        self.assertEqual(len(relaciones), 1)
        relacion = relaciones[0]
        self.assertEqual(relacion["predicate"], "distance_of")
        self.assertEqual(relacion["value"], 3.0)
        self.assertEqual(relacion["unit"], "leguas")
        self.assertEqual(relacion["distance_type"], "metric")

    def test_no_duplica_relaciones(self) -> None:
        texto = "El castillo estaba al norte del río."
        entidades = detectar_entidades(texto, self.gazetteer)
        relaciones = detectar_relaciones(texto, entidades)
        claves = {
            (r["source"], r["target"], r["predicate"]) for r in relaciones
        }
        self.assertEqual(len(claves), len(relaciones))

    def test_between_no_repite_target_principal(self) -> None:
        texto = "La comarca se extiende entre el río y la montaña."
        entidades = detectar_entidades(texto, self.gazetteer)
        relaciones = detectar_relaciones(texto, entidades)
        relacion = next(r for r in relaciones if r["predicate"] == "between")
        self.assertTrue(relacion.get("targets"))
        self.assertNotIn(relacion["target"], relacion["targets"])


class PruebasRutas(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gazetteer = cargar_gazetteer()

    def test_ruta_con_origen_y_destino(self) -> None:
        texto = "El viajero salió de la aldea y llegó al puente."
        entidades = detectar_entidades(texto, self.gazetteer)
        rutas = detectar_rutas(texto, entidades)
        self.assertEqual(len(rutas), 1)
        ruta = rutas[0]
        self.assertEqual(ruta["actor"], "El viajero")
        self.assertEqual(ruta["origin"], "ent_001")
        self.assertEqual(ruta["destination"], "ent_002")
        self.assertEqual(
            [(p["order"], p["action"]) for p in ruta["steps"]],
            [(1, "depart"), (2, "arrive")],
        )

    def test_sin_verbos_de_movimiento_no_hay_ruta(self) -> None:
        texto = "El castillo estaba al norte del río."
        entidades = detectar_entidades(texto, self.gazetteer)
        self.assertEqual(detectar_rutas(texto, entidades), [])

    def test_ruta_que_continua_tras_llegar_no_declara_destino(self) -> None:
        texto = "El viajero llegó a un camino y siguió el sendero."
        entidades = detectar_entidades(texto, self.gazetteer)
        rutas = detectar_rutas(texto, entidades)
        self.assertEqual(len(rutas), 1)
        ruta = rutas[0]
        self.assertEqual(ruta["steps"][-1]["action"], "follow")
        self.assertIsNone(ruta["destination"])
        llegada = next(
            (p["landmark"] for p in ruta["steps"] if p["action"] == "arrive"),
            None,
        )
        self.assertIsNotNone(llegada)
        self.assertNotEqual(ruta["destination"], llegada)


class PruebasAnotacion(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gazetteer = cargar_gazetteer()

    def test_documento_valido_y_offsets_coherentes(self) -> None:
        texto = "El camino de Vardhal salía de la aldea de Bruma y ascendía hacia el norte."
        documento, info = anotar_oracion(
            {"doc_id": "T1", "oracion": texto}, self.gazetteer
        )
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(validar(documento), [])
        for entidad in documento["entities"]:
            span = entidad["spans"][0]
            self.assertEqual(span["text"], texto[span["start"] : span["end"]])
        for relacion in documento["relations"]:
            for span in relacion["evidence"]:
                self.assertTrue(0 <= span["start"] < span["end"] <= len(texto))
        for ruta in documento["routes"]:
            for paso in ruta["steps"]:
                for span in paso["evidence"]:
                    self.assertTrue(0 <= span["start"] < span["end"] <= len(texto))

    def test_sin_contenido_espacial(self) -> None:
        documento, info = anotar_oracion(
            {"doc_id": "T2", "oracion": "El cielo estaba azul y el viento soplaba."},
            self.gazetteer,
        )
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(documento["entities"], [])
        self.assertEqual(documento["status"], "no_spatial_content")
        self.assertEqual(documento["metadata"]["warnings"], [])

    def test_oracion_sin_doc_id_falla(self) -> None:
        with self.assertRaises(ValueError):
            anotar_oracion({"oracion": "El río."}, self.gazetteer)


class PruebasGazetteer(unittest.TestCase):
    def test_no_contiene_lugares_ficticios_del_corpus(self) -> None:
        gazetteer = cargar_gazetteer()
        formas = set()
        for lugar in gazetteer:
            formas.add(str(lugar["nombre"]).lower())
            formas.update(str(a).lower() for a in lugar.get("alias") or [])
        for ficticio in ("vardhal", "bruma", "alderán", "elyria"):
            self.assertNotIn(ficticio, formas)

    def test_gazetteer_sin_lista_falla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "gazetteer.json"
            ruta.write_text('{"lugares": "nada"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar_gazetteer(ruta)


class PruebasCLI(unittest.TestCase):
    def test_main_escribe_salidas(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "oraciones.jsonl"
            filas = [
                {
                    "oracion_id": "D1",
                    "doc_id": "D1",
                    "oracion": "El castillo estaba al norte del río.",
                },
                {
                    "oracion_id": "D2",
                    "doc_id": "D2",
                    "oracion": "El cielo estaba azul.",
                },
            ]
            entrada.write_text(
                "\n".join(json.dumps(f, ensure_ascii=False) for f in filas),
                encoding="utf-8",
            )
            salida = Path(tmp) / "salida"
            codigo = main(
                ["--oraciones", str(entrada), "--salida", str(salida)]
            )
            self.assertEqual(codigo, 0)
            self.assertTrue((salida / "D1.json").exists())
            self.assertTrue((salida / "D2.json").exists())
            self.assertTrue((salida / "_validacion.json").exists())
            resumen = json.loads((salida / "_resumen.json").read_text(encoding="utf-8"))
            self.assertEqual(resumen["oraciones"], 2)
            self.assertTrue(resumen["schema_ok"])
            self.assertEqual(resumen["totales"]["invalidos"], 0)
            self.assertEqual(resumen["totales"]["entidades"], 2)
            validacion = json.loads(
                (salida / "_validacion.json").read_text(encoding="utf-8")
            )
            self.assertTrue(validacion["D1"]["schema_ok"])
            self.assertEqual(validacion["D2"]["avisos"], [])

    def test_main_sin_oraciones_falla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "vacio.jsonl"
            entrada.write_text("", encoding="utf-8")
            codigo = main(
                ["--oraciones", str(entrada), "--salida", str(Path(tmp) / "s")]
            )
            self.assertEqual(codigo, 2)


if __name__ == "__main__":
    unittest.main()
