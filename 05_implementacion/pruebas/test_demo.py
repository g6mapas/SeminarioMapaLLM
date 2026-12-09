"""Pruebas de la demostración sin gold y del orquestador con Gemini."""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from demo import lanzar_b4_principito as lanzador
from demo.ejecutar_demo import construir_pasos, main as demo_main
from demo.resumir_demo import (
    _motivos_descarte,
    _normalizar_motivo,
    concordancia,
    generar_markdown,
    main as resumen_main,
    resumen_sistema,
)
from demo.resumir_libro import bloque_de, main as resumen_libro_main


def documento_vacio(doc_id: str, estado: str = "no_spatial_content") -> dict:
    return {
        "schema_version": "0.2",
        "doc_id": doc_id,
        "source": {"text_id": "demo", "title": "Demo", "language": "es"},
        "status": estado,
        "entities": [],
        "relations": [],
        "routes": [],
    }


def documento_con_entidad(doc_id: str) -> dict:
    documento = documento_vacio(doc_id, "ok")
    documento["entities"] = [
        {
            "id": "ent_001",
            "spans": [{"start": 0, "end": 4, "kind": "direct", "text": "río "}],
            "head": "río",
            "type": "LOCATION",
            "place_class": "unknown",
            "mention_type": "literal",
            "named": False,
            "geometry_type": "line",
            "confidence": 0.8,
        }
    ]
    return documento


class PruebasOrquestador(unittest.TestCase):
    def test_construye_cinco_pasos(self) -> None:
        pasos = construir_pasos(
            oraciones=Path("oraciones.jsonl"),
            base=Path("salida"),
            modelo="gemini-2.5-flash",
            api_key_file=Path("clave.txt"),
        )
        self.assertEqual(len(pasos), 5)
        nombres = [paso["nombre"] for paso in pasos]
        self.assertIn("B0 · reglas + gazetteer", nombres)
        self.assertIn("B1 · Gemini zero-shot", nombres)
        self.assertIn("B1 · Gemini zero-shot (repetición)", nombres)
        self.assertIn("B2 · Gemini few-shot", nombres)
        self.assertIn("B4 · pipeline lineal + validadores", nombres)

    def test_repeticion_sin_cache_y_clave(self) -> None:
        pasos = construir_pasos(
            oraciones=Path("oraciones.jsonl"),
            base=Path("salida"),
            modelo="gemini-2.5-flash",
            api_key_file=Path("clave.txt"),
        )
        repeticion = next(p for p in pasos if "repetición" in p["nombre"])
        self.assertIn("--sin-cache", repeticion["comando"])
        self.assertIn("clave.txt", repeticion["comando"])
        self.assertIn("gemini", repeticion["comando"])

    def test_b0_no_recibe_sobrescribir(self) -> None:
        pasos = construir_pasos(
            oraciones=Path("oraciones.jsonl"),
            base=Path("salida"),
            modelo="m",
            api_key_file=None,
        )
        b0 = next(p for p in pasos if p["nombre"].startswith("B0"))
        self.assertNotIn("--sobrescribir", b0["comando"])

    def test_simular_no_exige_clave(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            salida = io.StringIO()
            with contextlib.redirect_stdout(salida):
                codigo = demo_main(["--simular"])
        self.assertEqual(codigo, 0)
        self.assertIn("=== B1 · Gemini zero-shot ===", salida.getvalue())
        self.assertIn("--proveedor gemini", salida.getvalue())

    def test_sin_clave_devuelve_error(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            salida = io.StringIO()
            with contextlib.redirect_stderr(salida):
                codigo = demo_main(["--sin-resumen"])
        self.assertEqual(codigo, 2)
        self.assertIn("Falta la clave de Gemini", salida.getvalue())


class PruebasResumen(unittest.TestCase):
    def test_concordancia_consigo_mismo(self) -> None:
        docs = {"DEMO01": documento_con_entidad("DEMO01")}
        resultado = concordancia(docs, docs)
        self.assertEqual(resultado["documentos"], 1)
        self.assertEqual(resultado["spans_f1"], 1.0)

    def test_concordancia_sin_documentos(self) -> None:
        self.assertEqual(concordancia({}, {}), {"documentos": 0})

    def test_informe_sin_gold_no_habla_de_precision(self) -> None:
        reporte = {
            "texto": "El mapa de Tomás",
            "oraciones": 1,
            "modelo": "gemini-2.5-flash",
            "fecha": "2026-11-17T00:00:00Z",
            "sistemas": {
                "b0": {
                    "documentos": 1,
                    "entidades": 0,
                    "relaciones": 0,
                    "rutas": 0,
                    "estados": {
                        "ok": 0,
                        "no_spatial_content": 1,
                        "error": 0,
                        "desconocido": 0,
                    },
                    "validos": 1,
                    "reparaciones": 0,
                    "modelo": None,
                    "duracion": None,
                }
            },
            "parejas": [],
            "ejemplos": [],
            "solo_gemini": [],
            "solo_b0": [],
        }
        markdown = generar_markdown(reporte)
        self.assertIn("no se calcula precisión", markdown.lower())
        self.assertIn("no son precisión", markdown.lower())
        self.assertIn("La validez de esquema", markdown)
        self.assertNotIn("Precisión:", markdown)

    def test_ejemplos_markdown_con_entidades(self) -> None:
        from demo.resumir_demo import ejemplos_markdown

        lineas = ejemplos_markdown(
            {"DEMO01": documento_con_entidad("DEMO01")},
            {"DEMO01": "río "},
        )
        self.assertIn("[LOCATION]", lineas[-1])
        self.assertIn("río", lineas[-1])

    def test_resumen_solo_b0(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "demo"
            (base / "b0").mkdir(parents=True)
            (base / "b0" / "DEMO01.json").write_text(
                json.dumps(documento_vacio("DEMO01"), ensure_ascii=False),
                encoding="utf-8",
            )
            oraciones = Path(tmp) / "oraciones.jsonl"
            oraciones.write_text(
                json.dumps(
                    {"doc_id": "DEMO01", "oracion": "Un pueblo."},
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            markdown = Path(tmp) / "informe.md"
            codigo = resumen_main(
                [
                    "--base",
                    str(base),
                    "--oraciones",
                    str(oraciones),
                    "--json",
                    str(Path(tmp) / "informe.json"),
                    "--markdown",
                    str(markdown),
                ]
            )
            self.assertEqual(codigo, 0)
            texto = markdown.read_text(encoding="utf-8")
            self.assertIn("B0 · reglas + gazetteer", texto)
            self.assertNotIn("B1 · Gemini zero-shot |", texto)


class PruebasControlesNegativos(unittest.TestCase):
    def test_oraciones_demo_incluye_ocho_controles(self) -> None:
        raiz = Path(__file__).resolve().parents[2]
        ruta = raiz / "06_corpus" / "demo" / "oraciones_demo.jsonl"
        filas = [
            json.loads(linea)
            for linea in ruta.read_text(encoding="utf-8").splitlines()
            if linea.strip()
        ]
        self.assertEqual(len(filas), 24)
        controles = [f for f in filas if f.get("control") == "negativo"]
        self.assertEqual(len(controles), 8)
        self.assertEqual(len({f["doc_id"] for f in filas}), 24)
        self.assertTrue(all(not f.get("contexto_antes") for f in controles))

    def test_controles_no_contienen_pistas_espaciales(self) -> None:
        raiz = Path(__file__).resolve().parents[2]
        ruta = raiz / "06_corpus" / "demo" / "oraciones_demo.jsonl"
        filas = [
            json.loads(linea)
            for linea in ruta.read_text(encoding="utf-8").splitlines()
            if linea.strip()
        ]
        pistas = {
            "norte", "sur", "este", "oeste", "río", "bosque", "pueblo", "villa",
            "cerro", "cueva", "puente", "sendero", "camino", "laguna", "arroyo",
            "dentro", "fuera", "cerca", "lejos", "sobre", "bajo", "entre",
            "detrás", "delante", "centro", "lado", "orilla", "mapa",
        }
        for fila in filas:
            if fila.get("control") != "negativo":
                continue
            palabras = set(re.findall(r"\w+", fila["oracion"].lower()))
            self.assertFalse(
                palabras & pistas,
                f"control con pista espacial: {fila['oracion']}",
            )

    def test_resumen_sistema_cuenta_extraccion_en_control(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            resumen = resumen_sistema(
                Path(tmp), {"DEMO17": documento_con_entidad("DEMO17")}
            )
        self.assertEqual(resumen["con_extraccion"], 1)
        self.assertEqual(resumen["tasa_extraccion"], 1.0)

    def test_resumen_separa_controles_y_cuenta_falsos_positivos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "demo"
            for sistema in ("b0", "b1_gemini"):
                (base / sistema).mkdir(parents=True)
            (base / "b0" / "DEMO01.json").write_text(
                json.dumps(documento_con_entidad("DEMO01"), ensure_ascii=False),
                encoding="utf-8",
            )
            (base / "b0" / "DEMO17.json").write_text(
                json.dumps(documento_vacio("DEMO17"), ensure_ascii=False),
                encoding="utf-8",
            )
            (base / "b1_gemini" / "DEMO01.json").write_text(
                json.dumps(documento_con_entidad("DEMO01"), ensure_ascii=False),
                encoding="utf-8",
            )
            (base / "b1_gemini" / "DEMO17.json").write_text(
                json.dumps(documento_con_entidad("DEMO17"), ensure_ascii=False),
                encoding="utf-8",
            )
            oraciones = Path(tmp) / "oraciones.jsonl"
            filas = [
                {"doc_id": "DEMO01", "oracion": "El río.", "control": None},
                {
                    "doc_id": "DEMO17",
                    "oracion": "Contó diez ovejas.",
                    "control": "negativo",
                },
            ]
            oraciones.write_text(
                "\n".join(json.dumps(f, ensure_ascii=False) for f in filas) + "\n",
                encoding="utf-8",
            )
            markdown = Path(tmp) / "informe.md"
            codigo = resumen_main(
                [
                    "--base",
                    str(base),
                    "--oraciones",
                    str(oraciones),
                    "--json",
                    str(Path(tmp) / "informe.json"),
                    "--markdown",
                    str(markdown),
                ]
            )
            self.assertEqual(codigo, 0)
            texto = markdown.read_text(encoding="utf-8")
            self.assertIn("Controles negativos", texto)
            self.assertIn("1/1", texto)
            self.assertIn("0/1", texto)
            self.assertIn("Contó diez ovejas.", texto)
            tabla_principal = texto.split("## Controles negativos")[0]
            self.assertNotIn("Contó diez ovejas.", tabla_principal)


class PruebasResumenLibro(unittest.TestCase):
    def test_bloque_de_doc_id(self) -> None:
        self.assertEqual(bloque_de("PRI-C10-003"), "C10")
        self.assertEqual(bloque_de("PRI-PRE-001"), "PRE")
        self.assertEqual(bloque_de("SIN"), "?")

    def test_resumen_extremo_a_extremo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "salidas"
            for sistema in ("b0", "b1_gemini", "b4_gemini"):
                carpeta = base / sistema
                carpeta.mkdir(parents=True)
                documento = documento_con_entidad("PRI-C01-001")
                documento["source"]["text_id"] = "principito"
                (carpeta / "PRI-C01-001.json").write_text(
                    json.dumps(documento, ensure_ascii=False), encoding="utf-8"
                )
                (carpeta / "_resumen.json").write_text(
                    json.dumps({"modelo": "gemini-3.1-flash-lite"}),
                    encoding="utf-8",
                )
            reportes = Path(tmp) / "reportes"
            with contextlib.redirect_stdout(io.StringIO()):
                codigo = resumen_libro_main(
                    [
                        "--salidas",
                        str(base),
                        "--reportes",
                        str(reportes),
                    ]
                )
            self.assertEqual(codigo, 0)
            markdown = (reportes / "principito.md").read_text(encoding="utf-8")
            self.assertIn("sin gold", markdown)
            self.assertIn("B1 · Gemini zero-shot", markdown)
            self.assertIn("Cobertura por bloque", markdown)
            self.assertIn("| C01 |", markdown)
            self.assertIn("No se calcula precisión", markdown)
            datos = json.loads((reportes / "principito.json").read_text(encoding="utf-8"))
            self.assertEqual(datos["ventanas"], 1)
            self.assertEqual(datos["bloques_b1"][0]["bloque"], "C01")

    def test_resumen_libro_avisa_si_falta_b4(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp) / "salidas"
            for sistema in ("b0", "b1_gemini"):
                carpeta = base / sistema
                carpeta.mkdir(parents=True)
                documento = documento_con_entidad("PRI-C01-001")
                documento["source"]["text_id"] = "principito"
                (carpeta / "PRI-C01-001.json").write_text(
                    json.dumps(documento, ensure_ascii=False), encoding="utf-8"
                )
            reportes = Path(tmp) / "reportes"
            with contextlib.redirect_stdout(io.StringIO()):
                codigo = resumen_libro_main(
                    ["--salidas", str(base), "--reportes", str(reportes)]
                )
            self.assertEqual(codigo, 0)
            markdown = (reportes / "principito.md").read_text(encoding="utf-8")
            self.assertIn("Sistemas todavía sin salida", markdown)
            self.assertIn("B4 · pipeline lineal", markdown)

    def test_normalizar_motivo_de_descarte(self) -> None:
        self.assertEqual(
            _normalizar_motivo("relación rel_001 distance_of incompleta"),
            "relación: distance_of incompleta",
        )
        self.assertEqual(
            _normalizar_motivo("ruta 1 sin pasos válidos"),
            "ruta: sin pasos válidos",
        )
        self.assertEqual(
            _normalizar_motivo("paso de ruta con acción inválida"),
            "paso de ruta con acción inválida",
        )

    def test_motivos_descarte_agrega_por_motivo(self) -> None:
        validacion = {
            "D1": {"descartes": ["relación rel_001 sin evidencia"]},
            "D2": {"descartes": ["relación rel_002 sin evidencia"]},
            "D3": {"descartes": []},
        }
        documentos = {"D1": {}, "D2": {}, "D3": {}}
        motivos = _motivos_descarte(validacion, documentos)
        self.assertEqual(motivos, {"relación: sin evidencia": 2})


class PruebasLanzadorB4(unittest.TestCase):
    def test_comando_reutiliza_cache_y_pide_clave(self) -> None:
        comando = lanzador.comando_b4(
            Path("C:/clave.txt"), "gemini-3.1-flash-lite", 5
        )
        self.assertIn("baselines.b4_lineal", comando)
        indice = comando.index("--cache")
        self.assertTrue(comando[indice + 1].endswith("b4_desde_b1.json"))
        self.assertIn("--api-key-file", comando)
        self.assertIn("--sobrescribir", comando)
        self.assertEqual(comando[comando.index("--modelo") + 1], "gemini-3.1-flash-lite")

    def test_comando_sin_clave_no_pasa_archivo(self) -> None:
        comando = lanzador.comando_b4(None, "gemini-3.1-flash-lite", 5)
        self.assertNotIn("--api-key-file", comando)

    def test_objetivo_normaliza_la_hora(self) -> None:
        fijo = datetime(2026, 11, 18, 1, 0, 0)
        destino = lanzador._calcular_objetivo(fijo, "05:10")
        self.assertEqual(destino, datetime(2026, 11, 18, 5, 10, 0))

    def test_objetivo_rechaza_formato_invalido(self) -> None:
        with self.assertRaises(SystemExit):
            lanzador._calcular_objetivo(datetime(2026, 11, 18, 1, 0, 0), "5")

    def test_objetivo_con_hora_pasada_no_espera(self) -> None:
        fijo = datetime(2026, 11, 18, 9, 0, 0)
        self.assertEqual(
            lanzador._calcular_objetivo(fijo, "05:10"),
            datetime(2026, 11, 18, 9, 0, 0),
        )

    def test_cuota_agotada_detecta_429(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "_resumen.json"
            ruta.write_text(
                json.dumps(
                    {
                        "errores": [
                            {"doc_id": "D1", "error": "ErrorLLM: HTTP 429: quota"}
                        ]
                    }
                ),
                encoding="utf-8",
            )
            with patch.object(lanzador, "RESUMEN", ruta):
                self.assertTrue(lanzador.cuota_agotada())

    def test_cuota_agotada_ignora_timeout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "_resumen.json"
            ruta.write_text(
                json.dumps(
                    {
                        "errores": [
                            {
                                "doc_id": "D1",
                                "error": "TimeoutError: The read operation timed out",
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            with patch.object(lanzador, "RESUMEN", ruta):
                self.assertFalse(lanzador.cuota_agotada())

    def test_completo_exige_todas_las_oraciones(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "_resumen.json"
            ruta.write_text(
                json.dumps(
                    {
                        "totales": {"procesadas": 305, "oraciones": 305},
                        "errores": [],
                    }
                ),
                encoding="utf-8",
            )
            with patch.object(lanzador, "RESUMEN", ruta):
                self.assertTrue(lanzador.completo())
            ruta.write_text(
                json.dumps(
                    {
                        "totales": {"procesadas": 305, "oraciones": 305},
                        "errores": [{"doc_id": "D1", "error": "TimeoutError"}],
                    }
                ),
                encoding="utf-8",
            )
            with patch.object(lanzador, "RESUMEN", ruta):
                self.assertFalse(lanzador.completo())


if __name__ == "__main__":
    unittest.main()