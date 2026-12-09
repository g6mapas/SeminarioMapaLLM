"""Pruebas del baseline B4: pipeline lineal con validadores deterministas."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from baselines.b0_reglas import cargar_gazetteer
from baselines.b4_lineal import (
    construir_prompt,
    detectar_candidatos,
    main as b4_main,
    notas_candidatos,
    reparar_documento,
    validar_reglas,
)
from pruebas.ayudas import documento as doc, entidad, relacion, ruta

TEXTO = "El castillo estaba al norte del río."


def entidades() -> list[dict]:
    return [
        entidad("ent_001", 0, 11, tipo="FACILITY", texto=TEXTO),
        entidad("ent_002", 28, 35, texto=TEXTO),
    ]


def documento_coherente() -> dict:
    return doc(
        "D1",
        entidades=entidades(),
        relaciones=[
            relacion("rel_001", "ent_001", "ent_002", evidencia=(19, 32))
        ],
        rutas=[
            ruta(
                "route_001",
                "protagonista",
                [("depart", "ent_001"), ("arrive", "ent_002")],
                origen="ent_001",
                destino="ent_002",
            )
        ],
    )


def payload_llm() -> dict:
    return {
        "entities": [
            {
                "id": "e1",
                "spans": [{"start": 0, "end": 11}],
                "head": "castillo",
                "type": "FACILITY",
                "place_class": "unknown",
                "mention_type": "literal",
                "named": False,
                "geometry_type": "point",
                "confidence": 0.9,
            },
            {
                "id": "e2",
                "spans": [{"start": 28, "end": 35}],
                "head": "río",
                "type": "LOCATION",
                "place_class": "unknown",
                "mention_type": "literal",
                "named": False,
                "geometry_type": "line",
                "confidence": 0.9,
            },
        ],
        "relations": [
            {
                "id": "r1",
                "source": "e1",
                "target": "e2",
                "predicate": "north_of",
                "category": "direction",
                "evidence": [{"start": 19, "end": 32}],
                "confidence": 0.9,
            }
        ],
        "routes": [],
    }


def escribir_oraciones(ruta: Path, filas: list[dict]) -> None:
    ruta.write_text(
        "\n".join(json.dumps(f, ensure_ascii=False) for f in filas),
        encoding="utf-8",
    )


class PruebasPreprocesamiento(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gazetteer = cargar_gazetteer()

    def test_detecta_candidatos_del_gazetteer(self) -> None:
        texto = "El río Biobío nace cerca de la laguna Galletué."
        candidatos = detectar_candidatos(texto, self.gazetteer)
        textos = [c["text"] for c in candidatos]
        self.assertTrue(any("Biobío" in t for t in textos))
        self.assertTrue(any("Galletué" in t for t in textos))
        for candidato in candidatos:
            self.assertEqual(
                texto[candidato["start"] : candidato["end"]],
                candidato["text"],
            )

    def test_candidatos_no_se_solapan(self) -> None:
        texto = "El río Biobío y la laguna Galletué."
        candidatos = detectar_candidatos(texto, self.gazetteer)
        for i, a in enumerate(candidatos):
            for b in candidatos[i + 1 :]:
                self.assertTrue(
                    a["end"] <= b["start"] or b["end"] <= a["start"],
                    (a["text"], b["text"]),
                )

    def test_prompt_incluye_candidatos(self) -> None:
        texto = "El río Biobío nace cerca de la laguna Galletué."
        candidatos = detectar_candidatos(texto, self.gazetteer)
        prompt = construir_prompt({"oracion": texto}, [], candidatos)
        self.assertIn("Candidatos de gazetteer", prompt)
        self.assertIn("Biobío", prompt)
        self.assertIn("offsets se refieren solo a la oración objetivo", prompt)

    def test_notas_vacias(self) -> None:
        self.assertEqual(notas_candidatos([]), [])


class PruebasReparaciones(unittest.TestCase):
    def test_ajusta_origen_y_destino(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            rutas=[
                ruta(
                    "route_001",
                    "protagonista",
                    [("depart", "ent_001"), ("arrive", "ent_002")],
                    origen="ent_002",
                    destino="ent_001",
                )
            ],
        )
        reparado, reparaciones = reparar_documento(documento, TEXTO)
        self.assertEqual(reparado["routes"][0]["origin"], "ent_001")
        self.assertEqual(reparado["routes"][0]["destination"], "ent_002")
        self.assertEqual(len(reparaciones), 2)

    def test_ruta_que_continua_no_declara_destino(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            rutas=[
                ruta(
                    "route_001",
                    "protagonista",
                    [("depart", "ent_001"), ("follow", "ent_002")],
                    origen="ent_002",
                    destino="ent_002",
                )
            ],
        )
        reparado, _ = reparar_documento(documento, TEXTO)
        self.assertEqual(reparado["routes"][0]["origin"], "ent_001")
        self.assertIsNone(reparado["routes"][0]["destination"])

    def test_elimina_relacion_reflexiva(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            relaciones=[
                relacion("rel_001", "ent_001", "ent_001", evidencia=(19, 32))
            ],
        )
        reparado, reparaciones = reparar_documento(documento, TEXTO)
        self.assertEqual(reparado["relations"], [])
        self.assertTrue(any("R002" in r for r in reparaciones))

    def test_elimina_relacion_duplicada(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            relaciones=[
                relacion("rel_001", "ent_001", "ent_002", evidencia=(19, 32)),
                relacion("rel_002", "ent_001", "ent_002", evidencia=(19, 32)),
            ],
        )
        reparado, reparaciones = reparar_documento(documento, TEXTO)
        self.assertEqual(len(reparado["relations"]), 1)
        self.assertTrue(any("R003" in r for r in reparaciones))


class PruebasReglas(unittest.TestCase):
    def test_documento_coherente_sin_problemas(self) -> None:
        self.assertEqual(validar_reglas(documento_coherente(), TEXTO), [])

    def test_ciclo_direccional(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            relaciones=[
                relacion(
                    "rel_001",
                    "ent_001",
                    "ent_002",
                    predicado="north_of",
                    evidencia=(19, 32),
                ),
                relacion(
                    "rel_002",
                    "ent_002",
                    "ent_001",
                    predicado="north_of",
                    evidencia=(19, 32),
                ),
            ],
        )
        problemas = validar_reglas(documento, TEXTO)
        self.assertTrue(any(p["codigo"] == "R005" for p in problemas))

    def test_relaciones_opuestas_consistentes_no_forman_ciclo(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            relaciones=[
                relacion(
                    "rel_001",
                    "ent_001",
                    "ent_002",
                    predicado="north_of",
                    evidencia=(19, 32),
                ),
                relacion(
                    "rel_002",
                    "ent_002",
                    "ent_001",
                    predicado="south_of",
                    evidencia=(19, 32),
                ),
            ],
        )
        problemas = validar_reglas(documento, TEXTO)
        self.assertFalse(any(p["codigo"] == "R005" for p in problemas))

    def test_evidencia_fuera_de_rango(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            relaciones=[
                relacion("rel_001", "ent_001", "ent_002", evidencia=(200, 210))
            ],
        )
        problemas = validar_reglas(documento, TEXTO)
        self.assertTrue(
            any(
                p["codigo"] == "E001"
                and p["ruta"] == "relations[0].evidence[0]"
                for p in problemas
            )
        )

    def test_origen_incoherente(self) -> None:
        documento = documento_coherente()
        documento["routes"][0]["origin"] = "ent_002"
        problemas = validar_reglas(documento, TEXTO)
        self.assertTrue(any(p["codigo"] == "P004" for p in problemas))

    def test_relacion_reflexiva(self) -> None:
        documento = doc(
            "D1",
            entidades=entidades(),
            relaciones=[
                relacion("rel_001", "ent_001", "ent_001", evidencia=(19, 32))
            ],
        )
        problemas = validar_reglas(documento, TEXTO)
        self.assertTrue(any(p["codigo"] == "R002" for p in problemas))


class PruebasCLI(unittest.TestCase):
    def _montar(self, tmp: Path, guion: dict[str, str]) -> dict[str, Path]:
        entrada = tmp / "oraciones.jsonl"
        escribir_oraciones(
            entrada,
            [{"doc_id": "D1", "oracion": TEXTO, "estrato": "S1"}],
        )
        ruta_guion = tmp / "guion.json"
        ruta_guion.write_text(
            json.dumps(guion, ensure_ascii=False), encoding="utf-8"
        )
        return {
            "entrada": entrada,
            "guion": ruta_guion,
            "salida": tmp / "salida",
        }

    def test_cli_con_guion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rutas = self._montar(
                base, {"D1": json.dumps(payload_llm(), ensure_ascii=False)}
            )
            codigo = b4_main(
                [
                    "--oraciones",
                    str(rutas["entrada"]),
                    "--salida",
                    str(rutas["salida"]),
                    "--proveedor",
                    "guion",
                    "--guion",
                    str(rutas["guion"]),
                    "--sin-cache",
                    "--guardar-crudas",
                    "--sistema",
                    "prueba_b4",
                ]
            )
            self.assertEqual(codigo, 0)
            self.assertTrue((rutas["salida"] / "D1.json").exists())
            self.assertTrue((rutas["salida"] / "crudas" / "D1.txt").exists())
            resumen = json.loads(
                (rutas["salida"] / "_resumen.json").read_text(encoding="utf-8")
            )
            self.assertEqual(resumen["totales"]["procesadas"], 1)
            self.assertEqual(resumen["totales"]["entidades"], 2)
            self.assertEqual(resumen["totales"]["relaciones"], 1)
            self.assertEqual(resumen["totales"]["errores"], 0)
            validacion = json.loads(
                (rutas["salida"] / "_validacion.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertTrue(validacion["D1"]["schema_ok"])
            self.assertEqual(validacion["D1"]["estado_reglas"], "valid")
            reglas = json.loads(
                (rutas["salida"] / "_reglas.json").read_text(encoding="utf-8")
            )
            self.assertEqual(reglas["D1"]["estado"], "valid")
            self.assertEqual(reglas["D1"]["problemas"], [])

    def test_cli_registra_error_llm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rutas = self._montar(base, {})
            codigo = b4_main(
                [
                    "--oraciones",
                    str(rutas["entrada"]),
                    "--salida",
                    str(rutas["salida"]),
                    "--proveedor",
                    "guion",
                    "--guion",
                    str(rutas["guion"]),
                    "--defecto",
                    "sin json",
                    "--sin-cache",
                ]
            )
            self.assertEqual(codigo, 1)
            resumen = json.loads(
                (rutas["salida"] / "_resumen.json").read_text(encoding="utf-8")
            )
            self.assertEqual(resumen["totales"]["errores"], 1)
            validacion = json.loads(
                (rutas["salida"] / "_validacion.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertFalse(validacion["D1"]["schema_ok"])
            reglas = json.loads(
                (rutas["salida"] / "_reglas.json").read_text(encoding="utf-8")
            )
            self.assertEqual(reglas["D1"]["estado"], "error_llm")
            documento = json.loads(
                (rutas["salida"] / "D1.json").read_text(encoding="utf-8")
            )
            self.assertEqual(documento["status"], "error")

    def test_cli_sin_reparaciones_conserva_relacion_reflexiva(self) -> None:
        payload = payload_llm()
        payload["relations"][0]["target"] = "e1"
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            rutas = self._montar(
                base, {"D1": json.dumps(payload, ensure_ascii=False)}
            )
            codigo = b4_main(
                [
                    "--oraciones",
                    str(rutas["entrada"]),
                    "--salida",
                    str(rutas["salida"]),
                    "--proveedor",
                    "guion",
                    "--guion",
                    str(rutas["guion"]),
                    "--sin-cache",
                    "--sin-reparaciones",
                ]
            )
            self.assertEqual(codigo, 0)
            documento = json.loads(
                (rutas["salida"] / "D1.json").read_text(encoding="utf-8")
            )
            self.assertEqual(len(documento["relations"]), 1)
            reglas = json.loads(
                (rutas["salida"] / "_reglas.json").read_text(encoding="utf-8")
            )
            self.assertEqual(reglas["D1"]["estado"], "inconsistent")
            self.assertTrue(
                any(p["codigo"] == "R002" for p in reglas["D1"]["problemas"])
            )

    def test_cli_sin_oraciones_falla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "vacio.jsonl"
            entrada.write_text("", encoding="utf-8")
            codigo = b4_main(
                [
                    "--oraciones",
                    str(entrada),
                    "--salida",
                    str(Path(tmp) / "salida"),
                    "--proveedor",
                    "guion",
                    "--sin-cache",
                ]
            )
            self.assertEqual(codigo, 2)


if __name__ == "__main__":
    unittest.main()
