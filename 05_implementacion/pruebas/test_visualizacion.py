"""Pruebas del visor y de la auditoría de los resultados sobre el libro."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from demo import visualizar_principito as visor


def documento(doc_id: str = "PRI-C01-001") -> dict:
    return {
        "schema_version": "0.2",
        "doc_id": doc_id,
        "source": {"text_id": "principito"},
        "status": "ok",
        "entities": [
            {
                "id": "ent_001",
                "spans": [{"start": 0, "end": 10, "text": "la montaña"}],
                "head": "montaña",
                "type": "LANDMARK",
                "subtype": "mountain",
                "place_class": "real",
                "named": False,
                "mention_type": "literal",
                "geometry_type": "point",
                "confidence": 0.9,
            },
            {
                "id": "ent_002",
                "spans": [
                    {"start": 22, "end": 27, "text": "París"},
                    {"start": 45, "end": 50, "text": "París"},
                ],
                "head": "París",
                "type": "GPE",
                "subtype": "city",
                "place_class": "real",
                "named": True,
                "mention_type": "literal",
                "geometry_type": "point",
                "confidence": 1.0,
            },
        ],
        "relations": [
            {
                "id": "rel_001",
                "source": "ent_001",
                "target": "ent_002",
                "predicate": "near",
                "evidence": [{"start": 0, "end": 10, "text": "la montaña"}],
            }
        ],
        "routes": [
            {
                "id": "route_001",
                "actor": "yo",
                "steps": [
                    {
                        "order": 1,
                        "action": "depart",
                        "landmark": "ent_002",
                        "evidence": [{"start": 22, "end": 27, "text": "París"}],
                    }
                ],
            }
        ],
    }


class PruebasVisualizacion(unittest.TestCase):
    def test_normalizar_quita_acentos_y_mayusculas(self) -> None:
        self.assertEqual(visor._normalizar("Montaña"), "montana")
        self.assertEqual(visor._normalizar("  África "), "africa")

    def test_construir_entidades_marca_spans_exactos(self) -> None:
        texto = "la montaña sube hacia París y luego vuelve a París"
        ventanas = {"PRI-C01-001": {"doc_id": "PRI-C01-001", "oracion": texto}}
        entidades = visor.construir_entidades(
            "b4_gemini", {"PRI-C01-001": documento()}, ventanas
        )
        self.assertEqual(len(entidades), 3)
        self.assertTrue(all(e["ok"] for e in entidades))
        self.assertEqual(entidades[0]["m"], "la montaña")
        self.assertEqual(entidades[0]["bl"], "C01")
        self.assertTrue(entidades[1]["n"])

    def test_contar_en_texto_ignora_mayusculas_y_respeta_palabras(self) -> None:
        texto = "El Sahara es un desierto. En el Sáhara hay arena; Sahara."
        self.assertEqual(visor.contar_en_texto(texto, "Sahara"), 2)
        self.assertEqual(visor.contar_en_texto(texto, "Sáhara"), 1)
        self.assertEqual(visor.contar_en_texto(texto, "Sahar"), 0)
        self.assertEqual(visor.contar_en_texto("", "Sahara"), 0)

    def test_diagnostico_agrupa_por_cabeza_y_conserva_acentos(self) -> None:
        texto = "la montaña sube hacia París y luego vuelve a París"
        ventanas = {"PRI-C01-001": {"doc_id": "PRI-C01-001", "oracion": texto}}
        entidades = visor.construir_entidades(
            "b4_gemini", {"PRI-C01-001": documento()}, ventanas
        )
        relaciones = visor.construir_relaciones(
            "b4_gemini", {"PRI-C01-001": documento()}, ventanas
        )
        rutas = visor.construir_rutas(
            "b4_gemini", {"PRI-C01-001": documento()}, ventanas
        )
        diag = visor.diagnostico_sistema(
            entidades, relaciones, rutas, entidades_objeto=2
        )
        self.assertEqual(diag["entidades_objeto"], 2)
        self.assertEqual(diag["menciones"], 3)
        self.assertEqual(diag["cabezas_unicas"], 2)
        cabezas = dict(diag["top_cabezas"])
        self.assertEqual(cabezas["montaña"], 1)
        self.assertEqual(cabezas["París"], 2)
        self.assertEqual(diag["reales_nombradas"], [("París", 2)])
        self.assertEqual(diag["relaciones"], 1)
        self.assertEqual(diag["rutas"], 1)
        self.assertEqual(diag["acciones"], {"depart": 1})

    def test_duplicados_cuenta_ventanas(self) -> None:
        entidades = [
            {"h": "París", "d": "D1", "s": "b4", "c": "real", "m": "París"},
            {"h": "paris", "d": "D2", "s": "b4", "c": "real", "m": "París"},
            {"h": "montaña", "d": "D1", "s": "b4", "c": "real", "m": "la montaña"},
        ]
        filas = visor.duplicados(entidades)
        self.assertEqual(filas[0]["cabeza"], "París")
        self.assertEqual(filas[0]["menciones"], 2)
        self.assertEqual(filas[0]["ventanas"], 2)

    def test_html_embebe_datos_y_escapa_cierres_de_script(self) -> None:
        datos = {
            "textos": {"D1": "texto con </script>"},
            "bloques": {"D1": "C01"},
            "entidades": [],
            "relaciones": [],
            "rutas": [],
            "duplicados": [],
            "diagnosticos": {},
            "generado": "2026-01-01 00:00 UTC",
        }
        html = visor.generar_html(datos)
        self.assertIn("const D =", html)
        self.assertNotIn("</script>", html.split("const D =", 1)[1].split(";", 1)[0])
        self.assertIn("Visor de resultados", html)

    def test_markdown_incluye_secciones_y_cifras(self) -> None:
        datos = {
            "generado": "2026-01-01 00:00 UTC",
            "ocurrencias": {"París": 4},
        }
        diagnosticos = {
            "b4_gemini": {
                "etiqueta": "B4",
                "documentos": 1,
                "entidades_objeto": 2,
                "menciones": 3,
                "cabezas_unicas": 2,
                "factor_repeticion": 1.5,
                "nombradas": 1,
                "por_clase": {"real": 3},
                "por_tipo": {"GPE": 2},
                "top_cabezas": [("París", 2)],
                "reales_nombradas": [("París", 2)],
                "gpe_sin_nombre": [],
                "objetos": [],
                "relaciones": 1,
                "predicados": {"near": 1},
                "rutas": 1,
                "acciones": {"depart": 1},
                "pasos_por_ruta": {1: 1},
                "spans_exactos": 3,
                "spans_total": 3,
            }
        }
        markdown = visor.generar_markdown(datos, diagnosticos)
        self.assertIn("Por qué las cifras parecen altas", markdown)
        self.assertIn("Lugares reales con nombre propio", markdown)
        self.assertIn("3 menciones repartidas en 2 cabezas", markdown)
        self.assertIn("| B4 | 2 | 3 |", markdown)
        self.assertIn("| París | 2 | 4 |", markdown)

    def test_main_genera_visor_y_auditoria(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            salidas = base / "salidas"
            for sistema in ("b0", "b1_gemini", "b4_gemini"):
                carpeta = salidas / sistema
                carpeta.mkdir(parents=True)
                (carpeta / "PRI-C01-001.json").write_text(
                    json.dumps(documento(), ensure_ascii=False), encoding="utf-8"
                )
            ventanas = base / "ventanas.jsonl"
            ventanas.write_text(
                json.dumps(
                    {
                        "doc_id": "PRI-C01-001",
                        "oracion": "la montaña sube hacia París y luego vuelve a París",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            reportes = base / "reportes"
            codigo = visor.main(
                [
                    "--salidas",
                    str(salidas),
                    "--reportes",
                    str(reportes),
                    "--ventanas",
                    str(ventanas),
                ]
            )
            self.assertEqual(codigo, 0)
            self.assertTrue((reportes / "principito_visor.html").exists())
            self.assertTrue((reportes / "principito_auditoria.md").exists())

    def test_main_sin_salidas_devuelve_dos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            ventanas = base / "ventanas.jsonl"
            ventanas.write_text(
                json.dumps({"doc_id": "D1", "oracion": "texto"}, ensure_ascii=False)
                + "\n",
                encoding="utf-8",
            )
            codigo = visor.main(
                [
                    "--salidas",
                    str(base / "vacio"),
                    "--reportes",
                    str(base / "reportes"),
                    "--ventanas",
                    str(ventanas),
                ]
            )
            self.assertEqual(codigo, 2)


if __name__ == "__main__":
    unittest.main()
