"""Pruebas del portero determinista de admisión geográfica."""
from __future__ import annotations

import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from extraccion.portero import (
    cargar_lexico,
    cargar_ventanas,
    construir_reporte,
    decidir_entidad,
    main,
    normalizar_cabeza,
    procesar_directorio,
    procesar_documento,
    render_markdown,
)


def entidad(
    id_: str,
    head: str,
    texto: str,
    *,
    tipo: str = "LOCATION",
    clase: str = "real",
    named: bool = True,
    geometria: str = "point",
    start: int = 0,
) -> dict:
    return {
        "id": id_,
        "spans": [{"start": start, "end": start + len(texto), "text": texto}],
        "head": head,
        "type": tipo,
        "place_class": clase,
        "mention_type": "literal",
        "named": named,
        "geometry_type": geometria,
        "confidence": 0.9,
    }


def relacion(
    id_: str,
    source: str,
    target: str,
    *,
    predicado: str = "near",
    targets: list[str] | None = None,
) -> dict:
    datos = {
        "id": id_,
        "source": source,
        "target": target,
        "predicate": predicado,
        "category": "topology",
        "frame": "absolute",
        "polarity": "positive",
        "modality": "asserted",
        "explicit": True,
        "evidence": [{"start": 0, "end": 3}],
        "confidence": 0.9,
    }
    if targets is not None:
        datos["targets"] = targets
    return datos


def ruta(
    id_: str,
    pasos: list[str | None],
    *,
    origen: str | None = None,
    destino: str | None = None,
) -> dict:
    return {
        "id": id_,
        "actor": "narrador",
        "steps": [
            {
                "order": numero + 1,
                "action": "pass_through",
                "landmark": landmark,
                "explicit": True,
                "evidence": [{"start": 0, "end": 3}],
            }
            for numero, landmark in enumerate(pasos)
        ],
        "origin": origen,
        "destination": destino,
        "means": "walk",
        "confidence": 0.9,
    }


def documento(
    doc_id: str,
    *,
    entidades: list[dict] | None = None,
    relaciones: list[dict] | None = None,
    rutas: list[dict] | None = None,
) -> dict:
    return {
        "schema_version": "0.2",
        "doc_id": doc_id,
        "source": {
            "text_id": "prueba",
            "language": "es",
            "genre": "fictional",
            "reference_frame": "mixed",
            "spatial_mode": "mixed",
        },
        "status": "ok" if entidades or relaciones or rutas else "no_spatial_content",
        "entities": entidades or [],
        "relations": relaciones or [],
        "routes": rutas or [],
        "metadata": {
            "annotator": "prueba",
            "extractor": "prueba",
            "timestamp": "2026-11-18T00:00:00Z",
            "iteration": 0,
        },
    }


class PruebasLexico(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lexico = cargar_lexico()

    def test_version_y_listas(self) -> None:
        self.assertEqual(self.lexico.version, "0.1")
        self.assertIn("francia", self.lexico.lugar)
        self.assertIn("avión", self.lexico.no_lugar_plano)
        self.assertIn("planeta", self.lexico.marco)

    def test_normaliza_articulo_y_espacios(self) -> None:
        self.assertEqual(normalizar_cabeza("  La   Tierra "), "tierra")
        self.assertEqual(normalizar_cabeza("las estrellas"), "estrellas")
        self.assertEqual(normalizar_cabeza("una"), "una")

    def test_lexico_invalido(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta_json = Path(tmp) / "lexico.json"
            ruta_json.write_text('{"no_lugar": {"x": "no-es-lista"}}', encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar_lexico(ruta_json)


class PruebasDecisiones(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lexico = cargar_lexico()

    def decidir(self, head: str, texto: str | None = None, **kwargs):
        texto = texto or head
        return decidir_entidad(
            entidad("ent_001", head, texto, **kwargs), lexico=self.lexico
        )

    def test_elefante_y_serpiente_no_son_lugar(self) -> None:
        self.assertEqual(self.decidir("elefante")["decision"], "no_lugar")
        self.assertEqual(self.decidir("serpiente")["decision"], "no_lugar")
        self.assertEqual(
            self.decidir("elefante dentro de una serpiente")["decision"], "no_lugar"
        )

    def test_avion_y_flor_no_son_lugar(self) -> None:
        self.assertEqual(self.decidir("avión", tipo="FACILITY")["decision"], "no_lugar")
        self.assertEqual(self.decidir("flor", tipo="LANDMARK")["decision"], "no_lugar")

    def test_planeta_y_mundo_son_marco(self) -> None:
        self.assertEqual(self.decidir("planeta", tipo="REGION")["decision"], "marco")
        self.assertEqual(self.decidir("mundo", tipo="REGION")["decision"], "marco")
        self.assertFalse(self.decidir("planeta")["sugerencia"]["mappable"])

    def test_francia_es_lugar_mapeable(self) -> None:
        d = self.decidir("Francia", tipo="GPE")
        self.assertEqual(d["decision"], "lugar")
        self.assertEqual(d["sugerencia"]["geographic_scope"], "national")
        self.assertEqual(d["sugerencia"]["map_role"], "area")
        self.assertTrue(d["sugerencia"]["mappable"])

    def test_desierto_es_lugar(self) -> None:
        d = self.decidir("desierto", tipo="LOCATION", clase="unknown")
        self.assertEqual(d["decision"], "lugar")
        self.assertEqual(d["sugerencia"]["geographic_scope"], "regional")
        self.assertTrue(d["sugerencia"]["mappable"])

    def test_casa_pozo_jardin_son_lugar(self) -> None:
        for head in ("casa", "pozo", "jardín"):
            self.assertEqual(self.decidir(head, tipo="FACILITY")["decision"], "lugar", head)

    def test_muro_y_farol_son_dudosos(self) -> None:
        self.assertEqual(self.decidir("muro", tipo="FACILITY")["decision"], "dudoso")
        self.assertEqual(self.decidir("farol", tipo="FACILITY")["decision"], "dudoso")

    def test_tierra_posesiva_es_dudosa(self) -> None:
        d = decidir_entidad(
            entidad("ent_001", "tierra", "tierra"),
            contexto="En mi tierra todo es muy pequeñito.",
            lexico=self.lexico,
        )
        self.assertEqual(d["decision"], "dudoso")
        self.assertEqual(d["motivo"], "tierra_posesiva")
        self.assertEqual(d["sugerencia"]["sense"], "territory")

    def test_tierra_planeta_es_marco(self) -> None:
        d = decidir_entidad(
            entidad("ent_001", "tierra", "la Tierra"),
            contexto="El principito llegó a la Tierra, un planeta.",
            lexico=self.lexico,
        )
        self.assertEqual(d["decision"], "marco")
        self.assertEqual(d["motivo"], "tierra_planeta")
        self.assertEqual(d["sugerencia"]["sense"], "planet")

    def test_tierra_suelo_es_no_lugar(self) -> None:
        d = decidir_entidad(
            entidad("ent_001", "tierra", "la tierra"),
            contexto="Las semillas duermen en el secreto de la tierra.",
            lexico=self.lexico,
        )
        self.assertEqual(d["decision"], "no_lugar")
        self.assertEqual(d["motivo"], "tierra_suelo")
        self.assertEqual(d["sugerencia"]["sense"], "soil")

    def test_tierra_de_granito_es_no_lugar(self) -> None:
        self.assertEqual(
            self.decidir("tierra de granito")["decision"], "no_lugar"
        )

    def test_genericos_y_deicticos(self) -> None:
        self.assertEqual(self.decidir("ciudades", tipo="LOCATION")["decision"], "generico")
        self.assertEqual(self.decidir("montañas", tipo="LOCATION")["decision"], "generico")
        self.assertEqual(self.decidir("aquí", tipo="LOCATION")["decision"], "dudoso")
        self.assertEqual(
            self.decidir("aquí", tipo="LOCATION")["motivo"], "deictico_sin_antecedente"
        )

    def test_paso_no_es_lugar(self) -> None:
        self.assertEqual(self.decidir("paso", tipo="LOCATION")["decision"], "no_lugar")

    def test_mundo_todo_el_mundo_es_generico(self) -> None:
        d = decidir_entidad(
            entidad("ent_001", "mundo", "mundo"),
            contexto="Todo el mundo sabe que los adultos son así.",
            lexico=self.lexico,
        )
        self.assertEqual(d["decision"], "generico")
        self.assertEqual(d["motivo"], "mundo_idioma")

    def test_mundo_por_todo_el_mundo_es_marco(self) -> None:
        d = decidir_entidad(
            entidad("ent_001", "mundo", "mundo"),
            contexto="He volado un poco por todo el mundo.",
            lexico=self.lexico,
        )
        self.assertEqual(d["decision"], "marco")

    def test_ficcion_sin_anclaje_no_es_mapeable(self) -> None:
        d = self.decidir("selva virgen", tipo="REGION", clase="fictional", named=False)
        self.assertEqual(d["decision"], "lugar")
        self.assertFalse(d["sugerencia"]["mappable"])

    def test_sugerencia_narrativa(self) -> None:
        d = decidir_entidad(
            entidad("ent_001", "Villa Esperanza", "Villa Esperanza", tipo="GPE", clase="fictional"),
            lexico=self.lexico,
            marco="narrative",
        )
        self.assertEqual(d["decision"], "lugar")
        self.assertTrue(d["sugerencia"]["mappable"])


class PruebasRelacionesYRutas(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lexico = cargar_lexico()

    def test_relacion_con_no_lugar_se_descarta(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                entidad("ent_002", "avión", "avión", tipo="FACILITY"),
            ],
            relaciones=[relacion("rel_001", "ent_001", "ent_002")],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(len(salida["relaciones_conservadas"]), 0)
        self.assertEqual(len(salida["relaciones_descartadas"]), 1)
        self.assertEqual(salida["relaciones_descartadas"][0]["motivo"], "extremo_no_lugar")

    def test_relacion_entre_lugares_se_conserva(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                entidad("ent_002", "desierto", "desierto", tipo="LOCATION"),
            ],
            relaciones=[relacion("rel_001", "ent_001", "ent_002")],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(len(salida["relaciones_conservadas"]), 1)
        self.assertEqual(len(salida["relaciones_descartadas"]), 0)

    def test_contains_lugar_marco_se_descarta(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "desierto", "desierto", tipo="LOCATION"),
                entidad("ent_002", "planeta", "planeta", tipo="REGION"),
            ],
            relaciones=[relacion("rel_001", "ent_001", "ent_002", predicado="contains")],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(salida["relaciones_descartadas"][0]["motivo"], "contains_no_geografico")

    def test_contains_marco_lugar_se_conserva(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Tierra", "la Tierra", tipo="REGION"),
                entidad("ent_002", "Sahara", "el Sahara", tipo="LOCATION"),
            ],
            relaciones=[relacion("rel_001", "ent_001", "ent_002", predicado="contains")],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(len(salida["relaciones_conservadas"]), 1)

    def test_contains_objeto_se_descarta(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "serpiente", "serpiente", tipo="LOCATION"),
                entidad("ent_002", "elefante", "elefante", tipo="LOCATION"),
            ],
            relaciones=[relacion("rel_001", "ent_001", "ent_002", predicado="contains")],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(len(salida["relaciones_descartadas"]), 1)
        self.assertEqual(salida["relaciones_descartadas"][0]["motivo"], "extremo_no_lugar")

    def test_ruta_con_paso_no_lugar_filtra_el_paso(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                entidad("ent_002", "avión", "avión", tipo="FACILITY"),
            ],
            rutas=[ruta("route_001", ["ent_001", "ent_002"])],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(len(salida["rutas_conservadas"]), 1)
        self.assertEqual(salida["rutas_conservadas"][0]["pasos_conservados"], 1)
        self.assertEqual(salida["rutas_conservadas"][0]["pasos_descartados"], 1)
        self.assertEqual(salida["rutas_conservadas"][0]["motivo"], "pasos_descartados")

    def test_ruta_valida_se_conserva(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                entidad("ent_002", "Sahara", "el Sahara", tipo="LOCATION"),
            ],
            rutas=[ruta("route_001", ["ent_001", "ent_002"])],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(len(salida["rutas_conservadas"]), 1)
        self.assertEqual(salida["rutas_conservadas"][0]["pasos_conservados"], 2)

    def test_ruta_con_destino_no_lugar_se_descarta(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                entidad("ent_002", "avión", "avión", tipo="FACILITY"),
            ],
            rutas=[ruta("route_001", ["ent_001"], destino="ent_002")],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        self.assertEqual(len(salida["rutas_descartadas"]), 1)
        self.assertEqual(salida["rutas_descartadas"][0]["motivo"], "destino_no_lugar")


class PruebasIntegracion(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.lexico = cargar_lexico()

    def test_documento_no_se_modifica(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta_doc = Path(tmp) / "D1.json"
            doc = documento(
                "D1",
                entidades=[
                    entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                    entidad("ent_002", "avión", "avión", tipo="FACILITY"),
                ],
                relaciones=[relacion("rel_001", "ent_001", "ent_002")],
            )
            ruta_doc.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            antes = hashlib.sha256(ruta_doc.read_bytes()).hexdigest()
            procesar_directorio(ruta_doc, lexico=self.lexico)
            despues = hashlib.sha256(ruta_doc.read_bytes()).hexdigest()
            self.assertEqual(antes, despues)

    def test_procesar_directorio_y_ventanas(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp) / "docs"
            carpeta.mkdir()
            doc1 = documento(
                "D1",
                entidades=[
                    entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                    entidad("ent_002", "avión", "avión", tipo="FACILITY"),
                ],
            )
            doc2 = documento("D2")
            (carpeta / "D1.json").write_text(json.dumps(doc1, ensure_ascii=False), encoding="utf-8")
            (carpeta / "D2.json").write_text(json.dumps(doc2, ensure_ascii=False), encoding="utf-8")
            ventanas = Path(tmp) / "ventanas.jsonl"
            ventanas.write_text(
                json.dumps({"doc_id": "D1", "oracion": "Francia y un avión."}, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            reporte = procesar_directorio(
                carpeta, ventanas=cargar_ventanas(ventanas), lexico=self.lexico
            )
            self.assertEqual(reporte["resumen"]["documentos"], 2)
            self.assertEqual(reporte["resumen"]["entidades"], 2)
            self.assertEqual(reporte["decisiones"]["lugar"], 1)
            self.assertEqual(reporte["decisiones"]["no_lugar"], 1)
            self.assertEqual(reporte["resumen"]["relaciones_descartadas"], 0)

    def test_reporte_y_markdown(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                entidad("ent_002", "avión", "avión", tipo="FACILITY"),
            ],
        )
        salida = procesar_documento(doc, lexico=self.lexico)
        reporte = construir_reporte([salida], sistema="prueba")
        self.assertEqual(reporte["resumen"]["entidades"], 2)
        self.assertEqual(reporte["descartes"][0]["decision"], "no_lugar")
        md = render_markdown(reporte)
        self.assertIn("# Portero de admisión geográfica — prueba", md)
        self.assertIn("avión", md)

    def test_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta_doc = Path(tmp) / "D1.json"
            doc = documento(
                "D1",
                entidades=[entidad("ent_001", "Francia", "Francia", tipo="GPE")],
            )
            ruta_doc.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            salida = Path(tmp) / "reportes"
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                codigo = main(
                    [
                        "--entrada",
                        str(ruta_doc),
                        "--salida",
                        str(salida),
                        "--json",
                        "portero.json",
                        "--md",
                        "portero.md",
                    ]
                )
            self.assertEqual(codigo, 0)
            self.assertTrue((salida / "portero.json").exists())
            self.assertTrue((salida / "portero.md").exists())
            datos = json.loads((salida / "portero.json").read_text(encoding="utf-8"))
            self.assertEqual(datos["resumen"]["entidades"], 1)
            self.assertIn("Portero:", buffer.getvalue())

    def test_determinismo(self) -> None:
        doc = documento(
            "D1",
            entidades=[
                entidad("ent_001", "Francia", "Francia", tipo="GPE"),
                entidad("ent_002", "tierra", "tierra", tipo="REGION"),
            ],
        )
        a = procesar_documento(doc, contexto="En mi tierra.", lexico=self.lexico)
        b = procesar_documento(doc, contexto="En mi tierra.", lexico=self.lexico)
        self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
