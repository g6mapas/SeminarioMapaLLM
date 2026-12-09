"""Pruebas de las utilidades compartidas de los baselines."""
from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from baselines.comun import (
    cargar_oraciones,
    documento_base,
    estado_documento,
    finalizar_documento,
    limpiar_json,
    normalizar_payload,
    source_desde_fila,
    validar,
)

TEXTO = "El castillo estaba al norte del río."


def _entidad(id_: str, start: int, end: int, **extra) -> dict:
    datos = {
        "id": id_,
        "spans": [{"start": start, "end": end}],
        "head": "entidad",
        "type": "LOCATION",
        "subtype": None,
        "place_class": "unknown",
        "mention_type": "literal",
        "named": False,
        "geometry_type": "point",
        "referent": None,
        "attributes": {},
        "confidence": 0.9,
        "notes": None,
    }
    datos.update(extra)
    return datos


def payload_valido() -> dict:
    return {
        "entities": [
            _entidad("e1", 0, 11, head="castillo", type="FACILITY"),
            _entidad("e2", 28, 35, head="río"),
        ],
        "relations": [
            {
                "id": "r1",
                "source": "e1",
                "target": "e2",
                "predicate": "north_of",
                "category": "direction",
                "evidence": [{"start": 19, "end": 30}],
                "confidence": 0.9,
            }
        ],
        "routes": [
            {
                "id": "z1",
                "actor": "protagonista",
                "steps": [
                    {
                        "order": 5,
                        "action": "depart",
                        "landmark": "e1",
                        "evidence": [{"start": 12, "end": 18}],
                    },
                    {
                        "order": 9,
                        "action": "arrive",
                        "landmark": "e2",
                        "evidence": [{"start": 31, "end": 35}],
                    },
                ],
                "origin": "e1",
                "destination": "e2",
                "means": "walk",
                "confidence": 0.8,
            }
        ],
    }


def _normalizar(payload: dict, texto: str | None = TEXTO):
    return normalizar_payload(
        payload,
        doc_id="D1",
        source=source_desde_fila({}, "D1"),
        extractor="prueba",
        texto=texto,
    )


class PruebasLimpiezaJSON(unittest.TestCase):
    def test_objeto_plano(self) -> None:
        self.assertEqual(limpiar_json('{"a": 1}'), {"a": 1})

    def test_cerca_markdown(self) -> None:
        self.assertEqual(
            limpiar_json('```json\n{"a": [1, 2]}\n```'), {"a": [1, 2]}
        )

    def test_prosa_alrededor(self) -> None:
        self.assertEqual(
            limpiar_json('Aquí está: {"a": "texto con } y { dentro"} fin'),
            {"a": "texto con } y { dentro"},
        )

    def test_varios_objetos_toma_el_primero(self) -> None:
        self.assertEqual(limpiar_json('{"a": 1} {"b": 2}'), {"a": 1})

    def test_sin_json(self) -> None:
        with self.assertRaises(ValueError):
            limpiar_json("no hay nada")

    def test_json_incompleto(self) -> None:
        with self.assertRaises(ValueError):
            limpiar_json('{"a": [1, 2')

    def test_json_que_no_es_objeto(self) -> None:
        with self.assertRaises(ValueError):
            limpiar_json("[1, 2, 3]")


class PruebasCargaOraciones(unittest.TestCase):
    def test_jsonl_normaliza_campos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "oraciones.jsonl"
            ruta.write_text(
                '{"oracion_id": "X1", "texto": "Hola", "estrato": "S1"}\n\n'
                '{"oracion_id": "X2", "oracion": "Mundo"}\n',
                encoding="utf-8",
            )
            filas = cargar_oraciones(ruta)
        self.assertEqual(len(filas), 2)
        self.assertEqual(filas[0]["doc_id"], "X1")
        self.assertEqual(filas[0]["oracion"], "Hola")
        self.assertEqual(filas[1]["doc_id"], "X2")
        self.assertEqual(filas[1]["texto"], "Mundo")

    def test_csv_con_bom(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "oraciones.csv"
            with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
                escritor = csv.DictWriter(
                    archivo, fieldnames=["oracion_id", "texto", "estrato"]
                )
                escritor.writeheader()
                escritor.writerow(
                    {"oracion_id": "C1", "texto": "Una oración", "estrato": "S2"}
                )
            filas = cargar_oraciones(ruta)
        self.assertEqual(filas[0]["doc_id"], "C1")
        self.assertEqual(filas[0]["oracion"], "Una oración")

    def test_extension_no_soportada(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "oraciones.txt"
            ruta.write_text("hola", encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar_oraciones(ruta)


class PruebasSource(unittest.TestCase):
    def test_campos_completos(self) -> None:
        source = source_desde_fila(
            {
                "text_id": "t1",
                "titulo": "Título",
                "autor": "Autora",
                "anio": "1598",
                "genero": "historical",
                "marco_referencia": "relative",
                "modo_espacial": "mixed",
                "licencia": "CC0",
                "url": "https://ejemplo.org",
            },
            "D1",
        )
        self.assertEqual(source["text_id"], "t1")
        self.assertEqual(source["year"], 1598)
        self.assertEqual(source["genre"], "historical")
        self.assertEqual(source["reference_frame"], "relative")
        self.assertEqual(source["spatial_mode"], "mixed")
        self.assertEqual(source["language"], "es")

    def test_source_existente_se_conserva(self) -> None:
        source = source_desde_fila(
            {"source": {"text_id": "previo", "language": "en"}}, "D1"
        )
        self.assertEqual(source["text_id"], "previo")
        self.assertEqual(source["language"], "es")

    def test_enums_invalidos_caen_al_defecto(self) -> None:
        source = source_desde_fila(
            {
                "genero": "poesia",
                "marco_referencia": "cosmico",
                "modo_espacial": "onirico",
                "anio": "desconocido",
            },
            "D1",
        )
        self.assertEqual(source["genre"], "mixed")
        self.assertEqual(source["reference_frame"], "absolute")
        self.assertEqual(source["spatial_mode"], "geographic")
        self.assertIsNone(source["year"])


class PruebasDocumentoBase(unittest.TestCase):
    def test_estructura_minima_valida(self) -> None:
        doc = documento_base("D1", source_desde_fila({}, "D1"), "prueba", "modelo")
        self.assertEqual(doc["schema_version"], "0.2")
        self.assertEqual(doc["doc_id"], "D1")
        self.assertEqual(doc["status"], "no_spatial_content")
        self.assertEqual(doc["metadata"]["extractor"], "prueba")
        self.assertEqual(doc["metadata"]["model"], "modelo")
        self.assertEqual(validar(doc), [])

    def test_validar_detecta_version_incorrecta(self) -> None:
        doc = documento_base("D1", source_desde_fila({}, "D1"), "prueba")
        doc["schema_version"] = "9.9"
        self.assertTrue(validar(doc))

    def test_estado_documento_sin_contenido(self) -> None:
        doc = documento_base("D1", source_desde_fila({}, "D1"), "prueba")
        self.assertEqual(estado_documento(doc), "no_spatial_content")

    def test_finalizar_marca_ok_con_contenido(self) -> None:
        doc = documento_base("D1", source_desde_fila({}, "D1"), "prueba")
        doc["entities"] = [_entidad("ent_001", 0, 11)]
        finalizar_documento(doc)
        self.assertEqual(doc["status"], "ok")
        self.assertEqual(validar(doc), [])

    def test_estado_ok_sin_contenido_no_valida(self) -> None:
        doc = documento_base("D1", source_desde_fila({}, "D1"), "prueba")
        doc["status"] = "ok"
        self.assertTrue(validar(doc))

    def test_estado_sin_contenido_con_elementos_no_valida(self) -> None:
        doc = documento_base("D1", source_desde_fila({}, "D1"), "prueba")
        doc["entities"] = [_entidad("ent_001", 0, 11)]
        self.assertTrue(validar(doc))

    def test_error_es_pegajoso(self) -> None:
        doc = documento_base("D1", source_desde_fila({}, "D1"), "prueba")
        doc["status"] = "error"
        doc["entities"] = [_entidad("ent_001", 0, 11)]
        self.assertEqual(estado_documento(doc), "error")


class PruebasNormalizacion(unittest.TestCase):
    def test_payload_valido(self) -> None:
        doc, info = _normalizar(payload_valido())
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(info["entidades"], 2)
        self.assertEqual(info["relaciones"], 1)
        self.assertEqual(info["rutas"], 1)
        self.assertEqual([e["id"] for e in doc["entities"]], ["ent_001", "ent_002"])
        self.assertEqual(doc["entities"][0]["spans"][0]["text"], "El castillo")
        self.assertEqual(doc["entities"][0]["surface_forms"], ["castillo"])
        self.assertEqual(doc["relations"][0]["source"], "ent_001")
        self.assertEqual(doc["relations"][0]["target"], "ent_002")
        self.assertEqual(
            doc["relations"][0]["evidence"][0]["text"], "al norte del río"
        )
        self.assertEqual([p["order"] for p in doc["routes"][0]["steps"]], [1, 2])
        self.assertEqual(doc["routes"][0]["origin"], "ent_001")
        self.assertEqual(doc["routes"][0]["destination"], "ent_002")
        self.assertIsNone(doc["entities"][0]["position"])

    def test_ids_duplicados_se_reasignan(self) -> None:
        payload = {
            "entities": [
                _entidad("ent_001", 0, 11),
                _entidad("ent_001", 28, 35),
            ],
            "relations": [],
            "routes": [],
        }
        doc, info = _normalizar(payload)
        ids = [e["id"] for e in doc["entities"]]
        self.assertEqual(len(set(ids)), 2)
        self.assertTrue(info["schema_ok"], info)
        self.assertTrue(any("reasignado" in aviso for aviso in info["avisos"]))

    def test_entidad_sin_spans_se_descarta(self) -> None:
        payload = payload_valido()
        payload["entities"][0]["spans"] = []
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(len(doc["entities"]), 1)
        self.assertTrue(any("sin spans" in d for d in info["descartes"]))

    def test_span_fuera_del_texto_se_descarta(self) -> None:
        payload = payload_valido()
        payload["entities"][1]["spans"] = [{"start": 200, "end": 210}]
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(len(doc["entities"]), 1)
        self.assertTrue(any("fuera del texto" in a for a in info["avisos"]))

    def test_texto_de_span_se_corrige(self) -> None:
        payload = payload_valido()
        payload["entities"][0]["spans"][0]["text"] = "texto inventado"
        doc, info = _normalizar(payload)
        self.assertEqual(doc["entities"][0]["spans"][0]["text"], "El castillo")
        self.assertTrue(any("corregido" in a for a in info["avisos"]))

    def test_relacion_con_entidad_inexistente_se_descarta(self) -> None:
        payload = payload_valido()
        payload["relations"][0]["target"] = "no_existe"
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(doc["relations"], [])
        self.assertTrue(any("inexistente" in d for d in info["descartes"]))

    def test_relacion_con_predicado_invalido_se_descarta(self) -> None:
        payload = payload_valido()
        payload["relations"][0]["predicate"] = "volando"
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(doc["relations"], [])

    def test_relacion_sin_evidencia_se_descarta(self) -> None:
        payload = payload_valido()
        payload["relations"][0]["evidence"] = []
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(doc["relations"], [])

    def test_distance_of_incompleta_se_descarta(self) -> None:
        payload = payload_valido()
        payload["relations"][0].update(
            {"predicate": "distance_of", "category": "distance"}
        )
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(doc["relations"], [])
        self.assertTrue(any("distance_of" in d for d in info["descartes"]))

    def test_distance_of_completa_se_acepta(self) -> None:
        payload = payload_valido()
        payload["relations"][0].update(
            {
                "predicate": "distance_of",
                "category": "distance",
                "value": 3,
                "unit": "leguas",
                "distance_type": "metric",
            }
        )
        doc, info = _normalizar(payload)
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(doc["relations"][0]["value"], 3)
        self.assertEqual(doc["relations"][0]["distance_type"], "metric")

    def test_between_sin_targets_se_descarta(self) -> None:
        payload = payload_valido()
        payload["relations"][0].update(
            {"predicate": "between", "category": "topology"}
        )
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(doc["relations"], [])

    def test_between_con_targets_se_mapea(self) -> None:
        payload = payload_valido()
        payload["entities"].append(_entidad("e3", 12, 18))
        payload["relations"][0].update(
            {
                "predicate": "between",
                "category": "topology",
                "targets": ["e2", "e3"],
            }
        )
        doc, info = _normalizar(payload)
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(doc["relations"][0]["targets"], ["ent_002", "ent_003"])

    def test_relacion_inferida_sin_premisas_se_marca_explicita(self) -> None:
        payload = payload_valido()
        payload["relations"][0]["explicit"] = False
        doc, info = _normalizar(payload)
        self.assertTrue(doc["relations"][0]["explicit"])
        self.assertTrue(any("inferida sin premisas" in a for a in info["avisos"]))

    def test_relacion_inferida_con_premisas_se_conserva(self) -> None:
        payload = payload_valido()
        payload["relations"].append(
            {
                "id": "r2",
                "source": "e1",
                "target": "e2",
                "predicate": "near",
                "category": "distance",
                "explicit": False,
                "derived_from": ["rel_001"],
                "evidence": [{"start": 12, "end": 18}],
            }
        )
        doc, info = _normalizar(payload)
        self.assertTrue(info["schema_ok"], info)
        inferida = doc["relations"][1]
        self.assertFalse(inferida["explicit"])
        self.assertEqual(inferida["derived_from"], ["rel_001"])

    def test_ruta_sin_pasos_validos_se_descarta(self) -> None:
        payload = payload_valido()
        payload["routes"][0]["steps"] = [
            {"action": "volar", "evidence": [{"start": 0, "end": 3}]}
        ]
        doc, info = _normalizar(payload)
        self.assertFalse(info["schema_ok"])
        self.assertEqual(doc["routes"], [])

    def test_eventos_se_descartan_con_aviso(self) -> None:
        payload = payload_valido()
        payload["events"] = [
            {
                "id": "evt_001",
                "description": "algo",
                "entity_refs": [],
                "evidence": [{"start": 0, "end": 3}],
            }
        ]
        doc, info = _normalizar(payload)
        self.assertEqual(doc["events"], [])
        self.assertTrue(any("eventos" in a for a in info["avisos"]))

    def test_payload_sin_listas(self) -> None:
        doc, info = _normalizar({"entities": "nada", "relations": 3, "routes": {}})
        self.assertFalse(info["schema_ok"])
        self.assertEqual(len(info["descartes"]), 3)
        self.assertEqual(doc["entities"], [])
        self.assertEqual(doc["relations"], [])
        self.assertEqual(doc["routes"], [])


class PruebasRealineacion(unittest.TestCase):
    """La realineación corrige spans desplazados sin salir de la oración."""

    def test_entidad_desplazada_se_realinea(self) -> None:
        texto = "Al final del sendero había un puente de piedra sobre el río Claro."
        payload = {
            "entities": [_entidad("e1", 24, 39, head="puente", type="FACILITY")],
            "relations": [],
            "routes": [],
        }
        doc, info = _normalizar(payload, texto=texto)
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(doc["entities"][0]["spans"][0]["text"], "un puente")
        self.assertTrue(any("realineado" in aviso for aviso in info["avisos"]))

    def test_evidencia_se_extiende_hasta_el_ancla(self) -> None:
        texto = "Al este de la villa se levantaba el cerro Alto."
        payload = {
            "entities": [
                _entidad("e1", 11, 19, head="villa", type="GPE"),
                _entidad("e2", 33, 46, head="cerro Alto", type="LANDMARK"),
            ],
            "relations": [
                {
                    "id": "r1",
                    "source": "e2",
                    "target": "e1",
                    "predicate": "east_of",
                    "category": "direction",
                    "evidence": [{"start": 0, "end": 9}],
                }
            ],
            "routes": [],
        }
        doc, info = _normalizar(payload, texto=texto)
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(
            doc["relations"][0]["evidence"][0]["text"], "Al este de la villa"
        )

    def test_evidencia_truncada_se_completa(self) -> None:
        texto = "En el centro del bosque crecía un roble enorme."
        payload = {
            "entities": [
                _entidad("e1", 17, 23, head="bosque", type="REGION"),
                _entidad("e2", 34, 39, head="roble", type="LANDMARK"),
            ],
            "relations": [
                {
                    "id": "r1",
                    "source": "e2",
                    "target": "e1",
                    "predicate": "contains",
                    "category": "connectivity",
                    "evidence": [{"start": 3, "end": 11}],
                }
            ],
            "routes": [],
        }
        doc, info = _normalizar(payload, texto=texto)
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(
            doc["relations"][0]["evidence"][0]["text"], "el centro del bosque"
        )

    def test_evidencia_no_cruza_puntuacion(self) -> None:
        texto = "Al este. La villa se alza."
        payload = {
            "entities": [
                _entidad("e1", 9, 17, head="villa", type="GPE"),
                _entidad("e2", 18, 26, head="cerro", type="LANDMARK"),
            ],
            "relations": [
                {
                    "id": "r1",
                    "source": "e2",
                    "target": "e1",
                    "predicate": "east_of",
                    "category": "direction",
                    "evidence": [{"start": 0, "end": 6}],
                }
            ],
            "routes": [],
        }
        doc, info = _normalizar(payload, texto=texto)
        self.assertTrue(info["schema_ok"], info)
        self.assertEqual(doc["relations"][0]["evidence"][0]["text"], "Al este")


if __name__ == "__main__":
    unittest.main()
