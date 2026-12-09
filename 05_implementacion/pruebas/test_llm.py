"""Pruebas de los clientes LLM, los prompts y el runner B1/B2."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from baselines.comun import normalizar_payload, source_desde_fila
from baselines.llm.cliente import (
    ClienteCache,
    ClienteGemini,
    ClienteGuion,
    ErrorLLM,
    _hash_mensajes,
    cargar_guion,
    crear_cliente,
    leer_api_key,
)
from baselines.llm.prompts import (
    SISTEMA,
    cargar_ejemplos,
    prompt_usuario,
    sistema_para_modo,
)
from baselines.llm.runner import main as runner_main


def payload_p01() -> dict:
    return {
        "entities": [
            {
                "id": "e1",
                "spans": [{"start": 0, "end": 13}],
                "head": "río",
                "type": "LOCATION",
                "place_class": "real",
                "mention_type": "literal",
                "named": True,
                "geometry_type": "line",
                "confidence": 0.9,
            },
            {
                "id": "e2",
                "spans": [{"start": 40, "end": 58}],
                "head": "laguna",
                "type": "LOCATION",
                "place_class": "real",
                "mention_type": "literal",
                "named": True,
                "geometry_type": "polygon",
                "confidence": 0.9,
            },
        ],
        "relations": [
            {
                "id": "r1",
                "source": "e1",
                "target": "e2",
                "predicate": "connected_to",
                "category": "connectivity",
                "evidence": [{"start": 14, "end": 21}],
                "confidence": 0.9,
            }
        ],
        "routes": [],
    }


ORACIONES = [
    {
        "oracion_id": "P01",
        "doc_id": "P01",
        "estrato": "S1",
        "oracion": "El río Biobío nace en la ribera este de la laguna Galletué, en la reserva nacional homónima.",
    },
    {
        "oracion_id": "P02",
        "doc_id": "P02",
        "estrato": "S1",
        "oracion": "El cielo estaba azul y el viento soplaba con fuerza.",
    },
]


def escribir_oraciones(ruta: Path, filas: list[dict] = ORACIONES) -> None:
    ruta.write_text(
        "\n".join(json.dumps(f, ensure_ascii=False) for f in filas),
        encoding="utf-8",
    )


class ClienteContador:
    modelo = "contador"

    def __init__(self) -> None:
        self.llamadas = 0

    def completar(self, sistema: str, usuario: str, **_: object) -> str:
        self.llamadas += 1
        return '{"ok": true}'


class PruebasClienteGuion(unittest.TestCase):
    def test_responde_por_doc_id(self) -> None:
        cliente = ClienteGuion({"D1": "A", "D2": "B"})
        self.assertEqual(cliente.completar("s", "u", doc_id="D1"), "A")

    def test_responde_por_hash(self) -> None:
        clave = _hash_mensajes("sistema", "usuario")
        cliente = ClienteGuion({clave: "hash"})
        self.assertEqual(cliente.completar("sistema", "usuario"), "hash")

    def test_doc_id_tiene_prioridad(self) -> None:
        clave = _hash_mensajes("s", "u")
        cliente = ClienteGuion({"D1": "doc", clave: "hash"})
        self.assertEqual(cliente.completar("s", "u", doc_id="D1"), "doc")

    def test_defecto(self) -> None:
        cliente = ClienteGuion(defecto="{}")
        self.assertEqual(cliente.completar("s", "u"), "{}")


class PruebasClienteGemini(unittest.TestCase):
    def test_peticion_nativa(self) -> None:
        capturado: dict = {}

        def falso(url, cuerpo, cabeceras, timeout):
            capturado.update(url=url, cuerpo=cuerpo, cabeceras=cabeceras)
            return {
                "candidates": [
                    {
                        "content": {"parts": [{"text": '{"entities": []}'}]},
                        "finishReason": "STOP",
                    }
                ]
            }

        with patch("baselines.llm.cliente._post_json", side_effect=falso):
            cliente = ClienteGemini("gemini-2.5-flash", api_key="clave-prueba")
            salida = cliente.completar("sistema", "usuario")

        self.assertEqual(salida, '{"entities": []}')
        self.assertIn("/models/gemini-2.5-flash:generateContent", capturado["url"])
        self.assertIn("key=clave-prueba", capturado["url"])
        self.assertEqual(capturado["cabeceras"], {})
        self.assertEqual(
            capturado["cuerpo"]["systemInstruction"]["parts"][0]["text"], "sistema"
        )
        self.assertEqual(
            capturado["cuerpo"]["contents"][0]["parts"][0]["text"], "usuario"
        )
        self.assertEqual(
            capturado["cuerpo"]["generationConfig"]["responseMimeType"],
            "application/json",
        )

    def test_sin_clave(self) -> None:
        with patch.dict("os.environ", {}, clear=True):
            cliente = ClienteGemini("m")
            with self.assertRaises(ErrorLLM):
                cliente.completar("s", "u")

    def test_respuesta_bloqueada(self) -> None:
        with patch(
            "baselines.llm.cliente._post_json",
            return_value={"promptFeedback": {"blockReason": "SAFETY"}},
        ):
            cliente = ClienteGemini("m", api_key="k")
            with self.assertRaises(ErrorLLM):
                cliente.completar("s", "u")

    def test_respuesta_vacia(self) -> None:
        with patch(
            "baselines.llm.cliente._post_json",
            return_value={
                "candidates": [
                    {"content": {"parts": []}, "finishReason": "MAX_TOKENS"}
                ]
            },
        ):
            cliente = ClienteGemini("m", api_key="k")
            with self.assertRaises(ErrorLLM):
                cliente.completar("s", "u")

    def test_no_reintenta_error_400(self) -> None:
        with patch(
            "baselines.llm.cliente._post_json",
            side_effect=ErrorLLM("HTTP 400: petición inválida"),
        ) as falso:
            cliente = ClienteGemini("m", api_key="k")
            with self.assertRaises(ErrorLLM):
                cliente.completar("s", "u")
        self.assertEqual(falso.call_count, 1)

    def test_leer_api_key_desde_archivo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "clave.txt"
            ruta.write_text("  secreta\n", encoding="utf-8")
            self.assertEqual(leer_api_key(archivo=ruta), "secreta")
            self.assertEqual(leer_api_key("directa", ruta), "directa")

    def test_crear_cliente_gemini(self) -> None:
        cliente = crear_cliente(
            "gemini", modelo="gemini-2.5-flash", api_key="k"
        )
        self.assertIsInstance(cliente, ClienteGemini)


class PruebasCache(unittest.TestCase):
    def test_cache_persistente(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "cache.json"
            contador = ClienteContador()
            cache = ClienteCache(contador, ruta)
            self.assertEqual(cache.completar("s", "u"), '{"ok": true}')
            self.assertEqual(cache.completar("s", "u"), '{"ok": true}')
            self.assertEqual(contador.llamadas, 1)
            self.assertTrue(ruta.exists())

            otro = ClienteCache(ClienteContador(), ruta)
            self.assertEqual(otro.completar("s", "u"), '{"ok": true}')
            self.assertEqual(otro.cliente.llamadas, 0)

            self.assertEqual(cache.completar("s", "otra"), '{"ok": true}')
            self.assertEqual(contador.llamadas, 2)

    def test_cache_corrupta_se_ignora(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "cache.json"
            ruta.write_text("no es json", encoding="utf-8")
            contador = ClienteContador()
            cache = ClienteCache(contador, ruta)
            self.assertEqual(cache.completar("s", "u"), '{"ok": true}')
            self.assertEqual(contador.llamadas, 1)


class PruebasCreacion(unittest.TestCase):
    def test_guion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "guion.json"
            ruta.write_text('{"D1": "A"}', encoding="utf-8")
            cliente = crear_cliente("guion", modelo="m", guion=ruta)
            self.assertIsInstance(cliente, ClienteGuion)

    def test_cache_envuelve(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "guion.json"
            ruta.write_text('{"D1": "A"}', encoding="utf-8")
            cliente = crear_cliente(
                "guion",
                modelo="m",
                guion=ruta,
                cache=Path(tmp) / "cache.json",
            )
            self.assertIsInstance(cliente, ClienteCache)

    def test_proveedor_desconocido(self) -> None:
        with self.assertRaises(ValueError):
            crear_cliente("inventado", modelo="m")

    def test_guion_que_no_es_objeto(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "guion.json"
            ruta.write_text("[]", encoding="utf-8")
            with self.assertRaises(ValueError):
                cargar_guion(ruta)


class PruebasPrompts(unittest.TestCase):
    def test_prompt_incluye_contexto(self) -> None:
        fila = {
            "oracion": "El castillo estaba al norte del río.",
            "contexto_antes": "Antes.",
            "contexto_despues": "Después.",
        }
        prompt = prompt_usuario(fila)
        self.assertIn("El castillo estaba al norte del río.", prompt)
        self.assertIn("Contexto anterior", prompt)
        self.assertIn("Contexto posterior", prompt)
        self.assertIn("offsets se refieren solo a la oración objetivo", prompt)

    def test_prompt_few_shot_incluye_ejemplos(self) -> None:
        ejemplos = cargar_ejemplos()
        prompt = prompt_usuario({"oracion": "Una oración."}, ejemplos)
        self.assertIn("Ejemplos:", prompt)
        self.assertIn(ejemplos[0]["texto"], prompt)

    def test_sistema_para_modo(self) -> None:
        self.assertEqual(sistema_para_modo("zero-shot"), SISTEMA)
        self.assertEqual(sistema_para_modo("few-shot"), SISTEMA)
        with self.assertRaises(ValueError):
            sistema_para_modo("otro")

    def test_ejemplos_son_anotaciones_validas(self) -> None:
        ejemplos = cargar_ejemplos()
        self.assertEqual(len(ejemplos), 5)
        for ejemplo in ejemplos:
            texto = ejemplo["texto"]
            documento, info = normalizar_payload(
                ejemplo["anotacion"],
                doc_id="EJ",
                source=source_desde_fila({}, "EJ"),
                extractor="prueba",
                texto=texto,
            )
            self.assertTrue(info["schema_ok"], (texto, info))
            for entidad in documento["entities"]:
                for span in entidad["spans"]:
                    self.assertLessEqual(span["end"], len(texto))


class PruebasRunner(unittest.TestCase):
    def test_runner_con_guion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "oraciones.jsonl"
            escribir_oraciones(entrada)
            guion = Path(tmp) / "guion.json"
            guion.write_text(
                json.dumps({"P01": json.dumps(payload_p01(), ensure_ascii=False)}),
                encoding="utf-8",
            )
            salida = Path(tmp) / "salida"
            codigo = runner_main(
                [
                    "--oraciones",
                    str(entrada),
                    "--salida",
                    str(salida),
                    "--proveedor",
                    "guion",
                    "--guion",
                    str(guion),
                    "--sin-cache",
                    "--sistema",
                    "prueba",
                    "--guardar-crudas",
                ]
            )
            self.assertEqual(codigo, 0)
            self.assertTrue((salida / "P01.json").exists())
            self.assertTrue((salida / "crudas" / "P01.txt").exists())
            resumen = json.loads((salida / "_resumen.json").read_text(encoding="utf-8"))
            self.assertEqual(resumen["totales"]["procesadas"], 2)
            self.assertEqual(resumen["totales"]["entidades"], 2)
            self.assertEqual(resumen["totales"]["relaciones"], 1)
            validacion = json.loads(
                (salida / "_validacion.json").read_text(encoding="utf-8")
            )
            self.assertTrue(validacion["P01"]["schema_ok"])
            self.assertTrue(validacion["P02"]["schema_ok"])

    def test_runner_reanuda_sin_sobrescribir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "oraciones.jsonl"
            escribir_oraciones(entrada)
            guion = Path(tmp) / "guion.json"
            guion.write_text(
                json.dumps({"P01": json.dumps(payload_p01(), ensure_ascii=False)}),
                encoding="utf-8",
            )
            salida = Path(tmp) / "salida"
            argumentos = [
                "--oraciones",
                str(entrada),
                "--salida",
                str(salida),
                "--proveedor",
                "guion",
                "--guion",
                str(guion),
                "--sin-cache",
            ]
            self.assertEqual(runner_main(argumentos), 0)
            self.assertEqual(runner_main(argumentos), 0)
            resumen = json.loads((salida / "_resumen.json").read_text(encoding="utf-8"))
            self.assertEqual(resumen["totales"]["procesadas"], 0)
            self.assertEqual(resumen["totales"]["omitidas"], 2)

    def test_runner_registra_respuesta_invalida(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "oraciones.jsonl"
            escribir_oraciones(entrada)
            guion = Path(tmp) / "guion.json"
            guion.write_text(
                json.dumps({"P01": json.dumps(payload_p01(), ensure_ascii=False)}),
                encoding="utf-8",
            )
            salida = Path(tmp) / "salida"
            codigo = runner_main(
                [
                    "--oraciones",
                    str(entrada),
                    "--salida",
                    str(salida),
                    "--proveedor",
                    "guion",
                    "--guion",
                    str(guion),
                    "--defecto",
                    "sin json",
                    "--sin-cache",
                ]
            )
            self.assertEqual(codigo, 1)
            resumen = json.loads((salida / "_resumen.json").read_text(encoding="utf-8"))
            self.assertEqual(resumen["totales"]["errores"], 1)
            self.assertEqual(len(resumen["errores"]), 1)
            documento = json.loads((salida / "P02.json").read_text(encoding="utf-8"))
            self.assertEqual(documento["status"], "error")
            self.assertTrue(documento["metadata"]["warnings"][0].startswith("error_llm:"))
            validacion = json.loads(
                (salida / "_validacion.json").read_text(encoding="utf-8")
            )
            self.assertFalse(validacion["P02"]["schema_ok"])

    def test_runner_no_falla_por_descartes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "oraciones.jsonl"
            escribir_oraciones(entrada)
            payload = payload_p01()
            # `distance_of` sin valor, unidad ni tipo de distancia: el
            # validador descarta la relación, pero el documento sigue siendo
            # válido y la ejecución no debe abortarse.
            payload["relations"][0]["predicate"] = "distance_of"
            guion = Path(tmp) / "guion.json"
            guion.write_text(
                json.dumps({"P01": json.dumps(payload, ensure_ascii=False)}),
                encoding="utf-8",
            )
            salida = Path(tmp) / "salida"
            codigo = runner_main(
                [
                    "--oraciones",
                    str(entrada),
                    "--salida",
                    str(salida),
                    "--proveedor",
                    "guion",
                    "--guion",
                    str(guion),
                    "--sin-cache",
                ]
            )
            self.assertEqual(codigo, 0)
            resumen = json.loads((salida / "_resumen.json").read_text(encoding="utf-8"))
            self.assertEqual(resumen["totales"]["invalidas"], 0)
            self.assertEqual(resumen["totales"]["con_descartes"], 1)
            self.assertEqual(resumen["totales"]["errores"], 0)
            validacion = json.loads(
                (salida / "_validacion.json").read_text(encoding="utf-8")
            )
            self.assertFalse(validacion["P01"]["schema_ok"])
            self.assertTrue(validacion["P01"]["descartes"])
            self.assertEqual(validacion["P01"]["errores"], [])

    def test_runner_few_shot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "oraciones.jsonl"
            escribir_oraciones(entrada, ORACIONES[:1])
            guion = Path(tmp) / "guion.json"
            guion.write_text(
                json.dumps({"P01": json.dumps(payload_p01(), ensure_ascii=False)}),
                encoding="utf-8",
            )
            salida = Path(tmp) / "salida"
            codigo = runner_main(
                [
                    "--oraciones",
                    str(entrada),
                    "--salida",
                    str(salida),
                    "--modo",
                    "few-shot",
                    "--proveedor",
                    "guion",
                    "--guion",
                    str(guion),
                    "--sin-cache",
                ]
            )
            self.assertEqual(codigo, 0)
            self.assertTrue((salida / "P01.json").exists())

    def test_runner_sin_oraciones_falla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            entrada = Path(tmp) / "vacio.jsonl"
            entrada.write_text("", encoding="utf-8")
            codigo = runner_main(
                [
                    "--oraciones",
                    str(entrada),
                    "--salida",
                    str(Path(tmp) / "s"),
                    "--proveedor",
                    "guion",
                    "--sin-cache",
                ]
            )
            self.assertEqual(codigo, 2)


if __name__ == "__main__":
    unittest.main()
