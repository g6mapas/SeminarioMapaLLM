"""Pruebas del segmentador de textos largos en ventanas de oraciones.

Cubren canonicalización, cortes de oración, detección de capítulos, ventanas
solapadas, offsets y verificación. El último bloque comprueba el resultado
sobre «El Principito» si el archivo está presente.
"""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
HERRAMIENTAS = RAIZ / "06_corpus" / "herramientas"
if str(HERRAMIENTAS) not in sys.path:
    sys.path.insert(0, str(HERRAMIENTAS))

import segmentar_ventanas as sv  # noqa: E402

LIBRO = RAIZ / "06_corpus" / "principito" / "fuentes" / "El_principito_texto_completo.txt"

TEXTO = """EL PRINCIPITO
Autor Ejemplo
(1900–1944)

A Alguien

Primera oración del relato. Segunda oración, más larga, con comas.
Tercera oración con «comillas».

I

El viajero llegó al pueblo. Vio el río Claro desde lejos. Cruzó el puente de piedra.
Siguió el sendero hacia el norte. Encontró una laguna. Después descansó un rato.
Al anochecer volvió a casa.

II

Otra escena breve. Con dos oraciones.
"""


def canon(texto: str = TEXTO) -> str:
    return sv.canonicalizar(texto)


class PruebasCanonicalizacion(unittest.TestCase):
    def test_une_espacios_y_saltos(self) -> None:
        texto = canon("Uno   dos\t tres.\r\n\r\n\r\nCuatro.\n")
        self.assertEqual(texto, "Uno dos tres.\n\nCuatro.\n")

    def test_elimina_bom_y_ancho_cero(self) -> None:
        texto = canon("\ufeffUno\u200b dos.\n")
        self.assertEqual(texto, "Uno dos.\n")

    def test_conserva_el_contenido(self) -> None:
        original = canon()
        self.assertEqual(
            "".join(original.split()), "".join(TEXTO.split())
        )


class PruebasCortes(unittest.TestCase):
    def test_abreviaturas_no_cortan(self) -> None:
        texto = "El Sr. Pérez llegó. Luego se fue."
        cortes = sv.cortes_de_oracion(texto)
        self.assertEqual(len(cortes), 2)

    def test_decimales_no_cortan(self) -> None:
        texto = "Cuesta 1.000 pesos. Es caro."
        self.assertEqual(len(sv.cortes_de_oracion(texto)), 2)

    def test_siglas_no_cortan(self) -> None:
        texto = "Viajó a los EE. UU. en avión. Volvió pronto."
        self.assertEqual(len(sv.cortes_de_oracion(texto)), 2)

    def test_acotacion_con_raya_no_corta(self) -> None:
        texto = "–¿Por qué? –me respondieron. Luego callaron."
        oraciones = sv.dividir_oraciones(texto, 0)
        self.assertEqual(len(oraciones), 2)
        self.assertIn("me respondieron", oraciones[0]["texto"])

    def test_turno_nuevo_con_raya_corta(self) -> None:
        texto = "–Buenos días. –Buenos días, dijo ella."
        oraciones = sv.dividir_oraciones(texto, 0)
        self.assertEqual(len(oraciones), 2)

    def test_punto_y_coma_no_corta(self) -> None:
        texto = "Compró pan; también queso. Luego volvió."
        self.assertEqual(len(sv.cortes_de_oracion(texto)), 2)

    def test_suspensivos_antes_de_interrogacion_no_cortan(self) -> None:
        texto = "Pregunté: –Pero… ¿qué haces tú aquí? Él no respondió."
        oraciones = sv.dividir_oraciones(texto, 0)
        self.assertEqual(len(oraciones), 2)
        self.assertIn("¿qué haces tú aquí?", oraciones[0]["texto"])

    def test_suspensivos_ante_exclamacion_mayuscula_cortan(self) -> None:
        texto = "Mi flor está allí… ¡Pero el cordero se la come!"
        self.assertEqual(len(sv.dividir_oraciones(texto, 0)), 2)


class PruebasBloques(unittest.TestCase):
    def test_detecta_capitulos_y_preliminar(self) -> None:
        bloques = sv.detectar_bloques(canon())
        self.assertEqual([b["nombre"] for b in bloques], ["Preliminar", "I", "II"])

    def test_sin_capitulos_es_un_bloque(self) -> None:
        bloques = sv.detectar_bloques(canon("Solo una oración. Y otra más.\n"))
        self.assertEqual(len(bloques), 1)
        self.assertEqual(bloques[0]["nombre"], "Texto")

    def test_preliminar_empieza_en_la_prosa(self) -> None:
        texto = canon()
        bloque = sv.detectar_bloques(texto)[0]
        inicio = sv.inicio_util(texto, bloque)
        self.assertTrue(texto[inicio:].startswith("Primera oración"))
        self.assertNotIn("EL PRINCIPITO", texto[inicio : bloque["fin"]])

    def test_capitulo_no_se_recorta(self) -> None:
        texto = canon()
        bloque = sv.detectar_bloques(texto)[1]
        self.assertEqual(sv.inicio_util(texto, bloque), bloque["inicio"])

    def test_descarta_fragmentos_sin_puntuacion(self) -> None:
        oraciones = sv.dividir_oraciones(
            "Una oración real.\n\nA León Werth\ncuando era niño\n", 0
        )
        self.assertEqual([o["texto"] for o in oraciones], ["Una oración real."])


class PruebasVentanas(unittest.TestCase):
    def test_cinco_con_solape_uno(self) -> None:
        self.assertEqual(
            sv.rangos_de_ventana(10, 5, 1),
            [(0, 5), (4, 9), (8, 10)],
        )

    def test_ventana_unica_si_es_corta(self) -> None:
        self.assertEqual(sv.rangos_de_ventana(3, 5, 1), [(0, 3)])

    def test_sin_solape(self) -> None:
        self.assertEqual(
            sv.rangos_de_ventana(11, 5, 0), [(0, 5), (5, 10), (10, 11)]
        )

    def test_parametros_invalidos(self) -> None:
        with self.assertRaises(ValueError):
            sv.rangos_de_ventana(10, 0, 0)
        with self.assertRaises(ValueError):
            sv.rangos_de_ventana(10, 5, 5)

    def test_ventanas_no_cruzan_bloques(self) -> None:
        texto = canon()
        filas, bloques = sv.construir_ventanas(texto, 5, 1, {"prefijo": "TXT"})
        self.assertEqual(len(filas), 4)
        for fila in filas:
            self.assertEqual(
                texto[fila["base_offset"] : fila["base_offset"] + len(fila["oracion"])],
                fila["oracion"],
            )
        capitulo_ii = next(f for f in filas if f["bloque"] == "II")
        self.assertNotIn("El viajero", capitulo_ii["oracion"])

    def test_solape_real_entre_ventanas(self) -> None:
        filas, _ = sv.construir_ventanas(canon(), 5, 1, {"prefijo": "TXT"})
        capitulo = [f for f in filas if f["bloque"] == "I"]
        self.assertEqual(len(capitulo), 2)
        self.assertEqual(capitulo[1]["solape_anterior"], 1)
        self.assertEqual(
            capitulo[0]["oraciones"][-1]["texto"],
            capitulo[1]["oraciones"][0]["texto"],
        )

    def test_identificadores_de_capitulo(self) -> None:
        filas, _ = sv.construir_ventanas(canon(), 5, 1, {"prefijo": "PRI"})
        ids = [f["doc_id"] for f in filas]
        self.assertEqual(
            ids, ["PRI-PRE-001", "PRI-C01-001", "PRI-C01-002", "PRI-C02-001"]
        )

    def test_contexto_y_metadatos(self) -> None:
        fuente = {
            "prefijo": "PRI",
            "text_id": "libro",
            "titulo": "Libro",
            "autor": "Autora",
            "anio": 1943,
            "licencia": "pendiente",
        }
        filas, _ = sv.construir_ventanas(canon(), 5, 1, fuente)
        fila = filas[1]
        self.assertEqual(fila["titulo"], "Libro")
        self.assertEqual(fila["anio"], 1943)
        self.assertEqual(fila["text_id"], "libro")
        self.assertIsNone(fila["contexto_antes"])
        self.assertIsNotNone(fila["contexto_despues"])

    def test_verificacion_detecta_offset_corrupto(self) -> None:
        texto = canon()
        bloques = sv.detectar_bloques(texto)
        filas, _ = sv.construir_ventanas(texto, 5, 1, {"prefijo": "TXT"})
        self.assertEqual(sv.verificar(texto, filas, 5, bloques), [])
        filas[0]["base_offset"] += 1
        self.assertTrue(sv.verificar(texto, filas, 5, bloques))


class PruebasCLI(unittest.TestCase):
    def test_extremo_a_extremo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            entrada = base / "libro.txt"
            entrada.write_text(TEXTO, encoding="utf-8")
            salida = base / "salida"
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                codigo = sv.main(
                    [
                        "--entrada",
                        str(entrada),
                        "--salida-dir",
                        str(salida),
                        "--ventana",
                        "5",
                        "--solape",
                        "1",
                        "--prefijo",
                        "PRI",
                        "--titulo",
                        "Prueba",
                        "--verificar",
                    ]
                )
            self.assertEqual(codigo, 0)
            self.assertIn("Verificación: 0 problemas", stdout.getvalue())
            for nombre in (
                "ventanas.jsonl",
                "ventanas.csv",
                "resumen.json",
                "libro_canonico.txt",
            ):
                self.assertTrue((salida / nombre).exists(), nombre)
            resumen = json.loads((salida / "resumen.json").read_text(encoding="utf-8"))
            self.assertEqual(resumen["ventanas_total"], 4)
            self.assertEqual(resumen["problemas_verificacion"], [])
            self.assertEqual(len(resumen["sha256_canonico"]), 64)
            filas = [
                json.loads(linea)
                for linea in (salida / "ventanas.jsonl")
                .read_text(encoding="utf-8")
                .splitlines()
                if linea.strip()
            ]
            self.assertEqual(len(filas), 4)
            self.assertEqual(filas[0]["n_oraciones"], 3)

    def test_salida_insuficiente_devuelve_uno(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            entrada = base / "libro.txt"
            entrada.write_text("Una sola oración.\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                codigo = sv.main(
                    ["--entrada", str(entrada), "--salida-dir", str(base / "s")]
                )
            self.assertEqual(codigo, 0)


@unittest.skipUnless(LIBRO.exists(), "falta El_principito_texto_completo.txt")
class PruebasLibro(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.texto = sv.canonicalizar(LIBRO.read_text(encoding="utf-8-sig"))
        cls.bloques = sv.detectar_bloques(cls.texto)
        cls.filas, cls.resumen_bloques = sv.construir_ventanas(
            cls.texto, 5, 1, {"prefijo": "PRI", "text_id": "principito"}
        )

    def test_veintiocho_bloques_y_veintisiete_capitulos(self) -> None:
        nombres = [b["nombre"] for b in self.bloques]
        self.assertEqual(len(nombres), 28)
        self.assertEqual(nombres[0], "Preliminar")
        self.assertEqual(nombres[1], "I")
        self.assertEqual(nombres[-1], "XXVII")

    def test_numero_de_ventanas_y_oraciones(self) -> None:
        self.assertEqual(len(self.filas), 305)
        self.assertEqual(sum(b["oraciones"] for b in self.resumen_bloques), 1206)

    def test_todos_los_offsets_cuadran(self) -> None:
        self.assertEqual(sv.verificar(self.texto, self.filas, 5, self.bloques), [])

    def test_ventanas_de_cinco_y_colas_cortas(self) -> None:
        tamanos = {f["n_oraciones"] for f in self.filas}
        self.assertTrue(tamanos <= {2, 3, 4, 5})
        self.assertGreaterEqual(
            sum(1 for f in self.filas if f["n_oraciones"] == 5), 280
        )

    def test_capitulos_identificados_de_uno_a_veintisiete(self) -> None:
        ids = {f["doc_id"].split("-")[1] for f in self.filas if f["bloque"] != "Preliminar"}
        esperados = {f"C{i:02d}" for i in range(1, 28)}
        self.assertEqual(ids, esperados)

    def test_ninguna_ventana_empieza_en_minuscula(self) -> None:
        for fila in self.filas:
            self.assertFalse(
                fila["oracion"][:1].islower(),
                f"{fila['doc_id']} empieza en minúscula",
            )


if __name__ == "__main__":
    unittest.main()
