"""Pruebas del CLI de evaluación y de la carga de anotaciones."""
from __future__ import annotations

import csv
import json
import tempfile
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator

from evaluacion.evaluar import (
    ESQUEMA,
    cargar_directorio,
    cargar_estratos,
    contar_estados,
    errores_esquema,
    generar_markdown,
    main,
    vacios_inesperados,
)
from pruebas.ayudas import documento as doc, entidad, relacion


def escribir(ruta: Path, datos: dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def gold_d1() -> dict:
    texto = "El castillo estaba al norte del río."
    return doc(
        "D1",
        entidades=[
            entidad("ent_001", 0, 11, tipo="FACILITY", texto=texto),
            entidad("ent_002", 28, 35, texto=texto),
        ],
        relaciones=[relacion("rel_001", "ent_001", "ent_002", evidencia=(19, 30))],
    )


def pred_d1() -> dict:
    texto = "El castillo estaba al norte del río."
    return doc(
        "D1",
        entidades=[
            entidad("ent_101", 0, 11, tipo="FACILITY", texto=texto),
            entidad("ent_102", 28, 35, texto=texto),
        ],
        relaciones=[relacion("rel_101", "ent_101", "ent_102", evidencia=(19, 30))],
    )


def gold_d2() -> dict:
    texto = "La aldea está cerca del bosque."
    return doc(
        "D2",
        entidades=[
            entidad("ent_001", 0, 8, tipo="GPE", texto=texto),
            entidad("ent_002", 24, 30, tipo="LOCATION", texto=texto),
        ],
        relaciones=[
            relacion(
                "rel_001",
                "ent_001",
                "ent_002",
                predicado="near",
                categoria="distance",
                evidencia=(14, 19),
            )
        ],
    )


def pred_d2() -> dict:
    texto = "La aldea está cerca del bosque."
    return doc(
        "D2",
        entidades=[
            entidad("ent_101", 0, 8, tipo="GPE", texto=texto),
            entidad("ent_102", 24, 30, tipo="LOCATION", texto=texto),
        ],
        relaciones=[
            relacion(
                "rel_101",
                "ent_101",
                "ent_102",
                predicado="near",
                categoria="distance",
                evidencia=(14, 19),
            )
        ],
    )


class PruebasCargaDirectorio(unittest.TestCase):
    def test_ignora_archivos_con_guion_bajo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            escribir(base / "A.json", doc("A"))
            escribir(base / "B.json", doc("B"))
            escribir(base / "_validacion.json", {"A": {"schema_ok": True}})
            docs = cargar_directorio(base)
        self.assertEqual(sorted(docs), ["A", "B"])

    def test_excluir_por_patron(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            escribir(base / "A.json", doc("A"))
            escribir(base / "B.json", doc("B"))
            docs = cargar_directorio(base, ["B.json"])
        self.assertEqual(sorted(docs), ["A"])

    def test_doc_id_duplicado_falla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            escribir(base / "A.json", doc("MISMO"))
            escribir(base / "B.json", doc("MISMO"))
            with self.assertRaises(ValueError):
                cargar_directorio(base)

    def test_sin_doc_id_falla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            escribir(base / "A.json", {"schema_version": "0.2"})
            with self.assertRaises(ValueError):
                cargar_directorio(base)

    def test_json_que_no_es_objeto_falla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "A.json").write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar_directorio(base)


class PruebasCargaEstratos(unittest.TestCase):
    def test_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "oraciones.jsonl"
            ruta.write_text(
                '{"doc_id": "D1", "estrato": "S1"}\n'
                '{"oracion_id": "D2", "estrato": "S2"}\n'
                '{"doc_id": "D3"}\n',
                encoding="utf-8",
            )
            estratos = cargar_estratos(ruta)
        self.assertEqual(estratos, {"D1": "S1", "D2": "S2"})

    def test_csv(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "oraciones.csv"
            with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
                escritor = csv.DictWriter(
                    archivo, fieldnames=["oracion_id", "estrato"]
                )
                escritor.writeheader()
                escritor.writerow({"oracion_id": "D1", "estrato": "S1"})
            estratos = cargar_estratos(ruta)
        self.assertEqual(estratos, {"D1": "S1"})

    def test_extension_no_soportada(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "oraciones.txt"
            ruta.write_text("hola", encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar_estratos(ruta)


class PruebasEsquema(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.validador = Draft202012Validator(
            json.loads(ESQUEMA.read_text(encoding="utf-8"))
        )

    def test_documento_valido(self) -> None:
        self.assertEqual(errores_esquema(doc("D1"), self.validador), [])

    def test_documento_invalido(self) -> None:
        malo = doc("D1")
        malo["schema_version"] = "0.1"
        self.assertTrue(errores_esquema(malo, self.validador))


class PruebasCLIEvaluacion(unittest.TestCase):
    def _montar(self, tmp: Path, *, sidecar: dict | None = None) -> dict:
        gold = tmp / "gold"
        pred = tmp / "pred"
        escribir(gold / "D1.json", gold_d1())
        escribir(gold / "D2.json", gold_d2())
        escribir(pred / "D1.json", pred_d1())
        escribir(pred / "D2.json", pred_d2())
        if sidecar is not None:
            escribir(pred / "_validacion.json", sidecar)
        oraciones = tmp / "oraciones.jsonl"
        oraciones.write_text(
            '{"doc_id": "D1", "estrato": "S1"}\n'
            '{"doc_id": "D2", "estrato": "S2"}\n',
            encoding="utf-8",
        )
        return {"gold": gold, "pred": pred, "oraciones": oraciones}

    def test_reporte_completo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rutas = self._montar(
                base,
                sidecar={"D1": {"schema_ok": True}, "D2": {"schema_ok": True}},
            )
            reporte_json = base / "reporte.json"
            reporte_md = base / "reporte.md"
            codigo = main(
                [
                    "--gold",
                    str(rutas["gold"]),
                    "--pred",
                    str(rutas["pred"]),
                    "--oraciones",
                    str(rutas["oraciones"]),
                    "--json",
                    str(reporte_json),
                    "--markdown",
                    str(reporte_md),
                    "--iteraciones",
                    "0",
                    "--sistema",
                    "prueba",
                ]
            )
            self.assertEqual(codigo, 0)
            reporte = json.loads(reporte_json.read_text(encoding="utf-8"))
            self.assertEqual(reporte["metadata"]["documentos_comunes"], 2)
            self.assertEqual(reporte["metadata"]["svr_fuente"], "sidecar")
            self.assertAlmostEqual(reporte["agregado"]["spans_exactos"]["f1"], 1.0)
            self.assertAlmostEqual(reporte["agregado"]["relaciones"]["f1"], 1.0)
            self.assertAlmostEqual(reporte["agregado"]["em"]["tasa"], 1.0)
            self.assertAlmostEqual(reporte["agregado"]["svr"]["tasa"], 1.0)
            self.assertEqual(sorted(reporte["por_estrato"]), ["S1", "S2"])
            self.assertEqual(reporte["errores_esquema"]["gold"], {"D1": [], "D2": []})
            self.assertEqual(reporte["errores_esquema"]["pred"], {"D1": [], "D2": []})
            markdown = reporte_md.read_text(encoding="utf-8")
            self.assertIn("Evaluación de prueba", markdown)
            self.assertIn("S1", markdown)
            self.assertIn("EGR", markdown)

    def test_svr_desde_sidecar(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rutas = self._montar(
                base,
                sidecar={"D1": {"schema_ok": True}, "D2": {"schema_ok": False}},
            )
            reporte_json = base / "reporte.json"
            codigo = main(
                [
                    "--gold",
                    str(rutas["gold"]),
                    "--pred",
                    str(rutas["pred"]),
                    "--json",
                    str(reporte_json),
                    "--iteraciones",
                    "0",
                ]
            )
            self.assertEqual(codigo, 0)
            reporte = json.loads(reporte_json.read_text(encoding="utf-8"))
            self.assertAlmostEqual(reporte["agregado"]["svr"]["tasa"], 0.5)
            self.assertAlmostEqual(reporte["agregado"]["svr"]["validos"], 1)
            self.assertAlmostEqual(reporte["agregado"]["svr"]["total"], 2)

    def test_sin_documentos_comunes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            gold = base / "gold"
            pred = base / "pred"
            escribir(gold / "D1.json", doc("D1"))
            escribir(pred / "D9.json", doc("D9"))
            codigo = main(
                [
                    "--gold",
                    str(gold),
                    "--pred",
                    str(pred),
                    "--iteraciones",
                    "0",
                ]
            )
            self.assertEqual(codigo, 2)

    def test_excluir_documentos_de_pred(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rutas = self._montar(base)
            escribir(rutas["pred"] / "D3.json", doc("D3"))
            reporte_json = base / "reporte.json"
            codigo = main(
                [
                    "--gold",
                    str(rutas["gold"]),
                    "--pred",
                    str(rutas["pred"]),
                    "--json",
                    str(reporte_json),
                    "--iteraciones",
                    "0",
                    "--excluir",
                    "D3.json",
                ]
            )
            self.assertEqual(codigo, 0)
            reporte = json.loads(reporte_json.read_text(encoding="utf-8"))
            self.assertEqual(reporte["metadata"]["solo_pred"], [])

    def test_sin_excluir_reporta_solo_pred(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rutas = self._montar(base)
            escribir(rutas["pred"] / "D3.json", doc("D3"))
            reporte_json = base / "reporte.json"
            codigo = main(
                [
                    "--gold",
                    str(rutas["gold"]),
                    "--pred",
                    str(rutas["pred"]),
                    "--json",
                    str(reporte_json),
                    "--iteraciones",
                    "0",
                ]
            )
            self.assertEqual(codigo, 0)
            reporte = json.loads(reporte_json.read_text(encoding="utf-8"))
            self.assertEqual(reporte["metadata"]["solo_pred"], ["D3"])


class PruebasMarkdown(unittest.TestCase):
    def test_generar_markdown_minimo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            gold = base / "gold"
            pred = base / "pred"
            escribir(gold / "D1.json", doc("D1"))
            escribir(pred / "D1.json", doc("D1"))
            reporte_json = base / "r.json"
            main(
                [
                    "--gold",
                    str(gold),
                    "--pred",
                    str(pred),
                    "--json",
                    str(reporte_json),
                    "--iteraciones",
                    "0",
                ]
            )
            reporte = json.loads(reporte_json.read_text(encoding="utf-8"))
            markdown = generar_markdown(reporte)
        self.assertIn("# Evaluación de sistema", markdown)
        self.assertIn("## Métricas globales", markdown)
        self.assertIn("## Notas", markdown)


class PruebasEstados(unittest.TestCase):
    def test_contar_estados(self) -> None:
        documentos = {
            "D1": {"status": "ok"},
            "D2": {"status": "no_spatial_content"},
            "D3": {"status": "error"},
            "D4": {},
        }
        self.assertEqual(
            contar_estados(documentos),
            {"ok": 1, "no_spatial_content": 1, "error": 1, "desconocido": 1},
        )

    def test_vacios_inesperados(self) -> None:
        gold = {
            "D1": doc("D1", entidades=[entidad("ent_001", 0, 4)]),
            "D2": doc("D2"),
        }
        pred = {"D1": doc("D1"), "D2": doc("D2")}
        self.assertEqual(vacios_inesperados(gold, pred), ["D1"])

    def test_markdown_reporta_vacios_inesperados(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            gold = base / "gold"
            pred = base / "pred"
            escribir(gold / "D1.json", doc("D1", entidades=[entidad("ent_001", 0, 4)]))
            escribir(pred / "D1.json", doc("D1"))
            reporte_json = base / "r.json"
            main(
                [
                    "--gold",
                    str(gold),
                    "--pred",
                    str(pred),
                    "--json",
                    str(reporte_json),
                    "--iteraciones",
                    "0",
                ]
            )
            reporte = json.loads(reporte_json.read_text(encoding="utf-8"))
            markdown = generar_markdown(reporte)
        self.assertEqual(reporte["estados"]["vacios_inesperados"], ["D1"])
        self.assertIn("Vacíos inesperados", markdown)


if __name__ == "__main__":
    unittest.main()
