"""Pruebas de las herramientas de ampliación del corpus.

Cubren la asignación de particiones por grupo de fuga, la selección
provisional y la verificación de coherencia. Usan fixtures temporales y no
modifican el repositorio.
"""
from __future__ import annotations

import json
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
HERRAMIENTAS = RAIZ / "06_corpus" / "herramientas"
if str(HERRAMIENTAS) not in sys.path:
    sys.path.insert(0, str(HERRAMIENTAS))

import asignar_particiones as ap  # noqa: E402
import aplicar_revision as ar  # noqa: E402
import corpus_comun as comun  # noqa: E402
import extraer_candidatas_ampliacion as ec  # noqa: E402
import priorizar_revision as pr  # noqa: E402
import seleccionar_corpus as sc  # noqa: E402
import verificar_particiones as vp  # noqa: E402


def fuente(
    text_id: str,
    estrato: str = "S1",
    particion: str = "por_asignar",
    estado: str = "existente",
    grupo: str | None = None,
    hash_: str = "",
) -> dict:
    return {
        "text_id": text_id,
        "obra_id": text_id,
        "grupo_fuga": grupo or text_id,
        "titulo": text_id,
        "autor": "Autor",
        "anio": "",
        "genero": "geographic",
        "estrato": estrato,
        "marco_referencia": "absolute",
        "modo_espacial": "geographic",
        "licencia": "CC BY-SA 4.0",
        "url": "",
        "ruta": f"ampliacion/fuentes/{text_id}.txt",
        "estado": estado,
        "particion": particion,
        "hash": hash_,
        "fecha_descarga": "",
        "notas": "",
    }


def candidata(
    grupo: str,
    indice: int,
    texto: str,
    estrato: str = "S1",
    fenomeno: str = "direccion",
) -> dict:
    return {
        "text_id": grupo,
        "obra_id": grupo,
        "grupo_fuga": grupo,
        "estrato": estrato,
        "particion": "por_asignar",
        "indice_texto": indice,
        "oracion": texto,
        "palabras": len(texto.split()),
        "fenomeno": fenomeno,
        "contexto_antes": "",
        "contexto_despues": "",
    }


def cuotas_completas() -> dict[str, dict]:
    return {
        "S1": {"total": 150, "piloto": 15, "dev": 45, "test": 90, "doble": 30},
        "S2": {"total": 150, "piloto": 15, "dev": 45, "test": 90, "doble": 30},
        "S3": {"total": 100, "piloto": 10, "dev": 30, "test": 60, "doble": 20},
        "S4": {"total": 100, "piloto": 10, "dev": 30, "test": 60, "doble": 20},
    }


class PruebasAsignacion(unittest.TestCase):
    def test_agrupar_excluye_piloto_y_cuenta(self) -> None:
        fuentes = [
            fuente("p1", particion="piloto"),
            fuente("a"),
            fuente("b"),
        ]
        candidatas = [
            {"grupo_fuga": "p1"},
            {"grupo_fuga": "a"},
            {"grupo_fuga": "a"},
        ]
        grupos = ap.agrupar(fuentes, candidatas)
        self.assertNotIn("p1", grupos)
        self.assertEqual(grupos["a"]["n_candidatas"], 2)
        self.assertEqual(grupos["b"]["n_candidatas"], 0)

    def test_asignar_estrato_determinista_y_minimo_dos(self) -> None:
        fuentes = [fuente(f"g{i}") for i in range(8)]
        candidatas = [
            {"grupo_fuga": f"g{i}"} for i in range(8) for _ in range(10)
        ]
        grupos = list(ap.agrupar(fuentes, candidatas).values())
        reparto = ap.asignar_estrato(grupos, 30, 60)
        self.assertEqual(len(reparto), 8)
        cuentas = {p: sum(1 for v in reparto.values() if v == p) for p in ("dev", "test")}
        self.assertGreaterEqual(cuentas["dev"], 2)
        self.assertGreaterEqual(cuentas["test"], 2)

        # El orden de entrada no altera el reparto.
        reparto_inverso = ap.asignar_estrato(list(reversed(grupos)), 30, 60)
        self.assertEqual(reparto, reparto_inverso)

    def test_cuatro_grupos_garantizan_dos_por_particion(self) -> None:
        fuentes = [fuente(f"g{i}") for i in range(4)]
        candidatas = [{"grupo_fuga": f"g{i}"} for i in range(4)]
        grupos = list(ap.agrupar(fuentes, candidatas).values())
        reparto = ap.asignar_estrato(grupos, 45, 90)
        cuentas = {p: sum(1 for v in reparto.values() if v == p) for p in ("dev", "test")}
        self.assertEqual(cuentas, {"dev": 2, "test": 2})

    def test_resumen_marca_deficit(self) -> None:
        fuentes = [fuente("g1")]
        candidatas = [candidata("g1", 0, "El río nace en la laguna.")]
        grupos = ap.agrupar(fuentes, candidatas)
        reparto = {"g1": "dev"}
        resumen = ap.resumir(grupos, reparto, cuotas_completas())
        fila = next(f for f in resumen if f["estrato"] == "S1" and f["particion"] == "dev")
        self.assertEqual(fila["candidatas"], 1)
        self.assertLess(fila["candidatas"], fila["cuota"])


class PruebasSeleccion(unittest.TestCase):
    def test_deduplica_y_respeta_cuota(self) -> None:
        candidatas = [
            candidata("t1", 0, "El río nace en la laguna."),
            candidata("t1", 1, "El río nace en la laguna."),
            candidata("t2", 2, "El camino cruza el bosque."),
            candidata("t3", 3, "La torre se alza al este."),
        ]
        elegidas, avisos = sc.seleccionar(candidatas, 3, 1.0)
        self.assertEqual(len(elegidas), 3)
        self.assertEqual(len({f["oracion"] for f in elegidas}), 3)
        self.assertEqual(avisos, [])

    def test_round_robin_por_fenomeno(self) -> None:
        candidatas = [
            candidata("t1", 0, "Al norte del río.", fenomeno="direccion"),
            candidata("t1", 1, "Junto al puente.", fenomeno="topologia"),
            candidata("t2", 2, "Al sur de la torre.", fenomeno="direccion"),
            candidata("t2", 3, "Dentro del bosque.", fenomeno="topologia"),
        ]
        elegidas, _ = sc.seleccionar(candidatas, 4, 1.0)
        self.assertEqual(
            [f["fenomeno"] for f in elegidas],
            ["direccion", "topologia", "direccion", "topologia"],
        )

    def test_otro_solo_entra_como_relleno(self) -> None:
        candidatas = [
            candidata("t1", 0, "Al norte del río.", fenomeno="direccion"),
            candidata("t1", 1, "Junto al puente.", fenomeno="topologia"),
            candidata("t2", 2, "Al sur de la torre.", fenomeno="direccion"),
            candidata("t2", 3, "Sin clasificar del todo.", fenomeno="otro"),
        ]
        for fila in candidatas:
            fila["calidad"] = "fuerte"
            fila["anclaje"] = "concreto"
        elegidas, _ = sc.seleccionar(candidatas, 3, 1.0)
        self.assertEqual(
            [f["fenomeno"] for f in elegidas],
            ["direccion", "topologia", "direccion"],
        )

        elegidas, avisos = sc.seleccionar(candidatas, 4, 1.0)
        self.assertEqual(len(elegidas), 4)
        self.assertTrue(any("«otro»" in aviso for aviso in avisos))

    def test_tope_por_texto_se_relaja_si_falta_pool(self) -> None:
        candidatas = [
            candidata("t1", i, f"El río pasa por el punto {i}.") for i in range(6)
        ]
        elegidas, avisos = sc.seleccionar(candidatas, 5, 0.2)
        self.assertEqual(len(elegidas), 5)
        self.assertTrue(any("se relajó el tope" in aviso for aviso in avisos))

    def test_sin_candidatas_informa_deficit(self) -> None:
        elegidas, avisos = sc.seleccionar([], 10, 0.3)
        self.assertEqual(elegidas, [])
        self.assertTrue(any("solo hay 0 candidatas" in aviso for aviso in avisos))

    def test_prioriza_fuertes_con_anclaje(self) -> None:
        candidatas = [
            candidata("t1", 0, "El río nace en la laguna.", fenomeno="topologia"),
            candidata("t1", 1, "Junto al puente.", fenomeno="topologia"),
            candidata("t2", 2, "Al sur de la torre.", fenomeno="direccion"),
            candidata("t2", 3, "El afecto se extiende.", fenomeno="topologia"),
        ]
        candidatas[0]["calidad"] = "debil"
        candidatas[0]["anclaje"] = "concreto"
        candidatas[1]["calidad"] = "fuerte"
        candidatas[1]["anclaje"] = "sin_anclaje"
        candidatas[2]["calidad"] = "fuerte"
        candidatas[2]["anclaje"] = "concreto"
        candidatas[3]["calidad"] = "debil"
        candidatas[3]["anclaje"] = "sin_anclaje"
        elegidas, _ = sc.seleccionar(candidatas, 2, 1.0)
        self.assertEqual([f["oracion"] for f in elegidas], [
            "Al sur de la torre.", "Junto al puente.",
        ])

    def test_rellena_con_debiles_si_faltan_fuertes(self) -> None:
        candidatas = [
            candidata("t1", 0, "Al norte del río."),
            candidata("t2", 1, "Dentro del bosque."),
            candidata("t3", 2, "Junto al puente."),
            candidata("t4", 3, "Cerca de la torre."),
        ]
        candidatas[0]["calidad"] = "fuerte"
        candidatas[1]["calidad"] = "fuerte"
        candidatas[2]["calidad"] = "debil"
        candidatas[3]["calidad"] = "debil"
        for fila in candidatas:
            fila["anclaje"] = "concreto"
        elegidas, avisos = sc.seleccionar(candidatas, 4, 1.0)
        self.assertEqual(len(elegidas), 4)
        self.assertTrue(any("débiles como relleno" in aviso for aviso in avisos))

    def test_rellena_sin_anclaje_si_faltan_concretas(self) -> None:
        candidatas = [
            candidata("t1", 0, "Al norte del río."),
            candidata("t2", 1, "Al sur de la torre."),
            candidata("t3", 2, "Dentro del bosque."),
        ]
        candidatas[0]["calidad"] = "fuerte"
        candidatas[0]["anclaje"] = "concreto"
        candidatas[1]["calidad"] = "fuerte"
        candidatas[1]["anclaje"] = "sin_anclaje"
        candidatas[2]["calidad"] = "fuerte"
        candidatas[2]["anclaje"] = "sin_anclaje"
        elegidas, avisos = sc.seleccionar(candidatas, 2, 1.0)
        self.assertEqual(len(elegidas), 2)
        self.assertTrue(any("sin anclaje léxico" in aviso for aviso in avisos))


class PruebasAnclaje(unittest.TestCase):
    def test_anclaje_detecta_lugar(self) -> None:
        self.assertEqual(comun.anclaje("El río nace en la laguna."), "concreto")

    def test_anclaje_detecta_toponimo_con_preposicion(self) -> None:
        self.assertEqual(comun.anclaje("El viaje terminó cerca de Drobeta."), "concreto")

    def test_anclaje_no_cuenta_nombre_de_persona(self) -> None:
        self.assertEqual(comun.anclaje("Se sentó junto al señor Lorry."), "sin_anclaje")

    def test_ruido_descarta_referencias(self) -> None:
        self.assertTrue(ec.es_ruido("Anónima (Valera), pág. 158."))
        self.assertFalse(ec.es_ruido("El río nace en la laguna."))


class PruebasRevisionPrioritaria(unittest.TestCase):
    def _fila(self, doc_id: str, texto: str, estrato: str = "S2") -> dict:
        return {
            "doc_id": doc_id,
            "particion": "dev",
            "estrato": estrato,
            "text_id": "t1",
            "fenomeno": "topologia",
            "calidad": "fuerte",
            "anclaje": "concreto",
            "palabras": len(texto.split()),
            "texto": texto,
            "revisado": "no",
            "decision": "pendiente",
            "notas": "",
        }

    def test_lejos_de_es_prioridad_alta(self) -> None:
        filas = pr.priorizar([self._fila("D1", "Lejos de prevenir el daño, lo aumentó.")])
        self.assertEqual(filas[0]["prioridad"], "alta")
        self.assertIn("lejos_de", filas[0]["motivos"])

    def test_lejos_de_con_enclitico_es_prioridad_alta(self) -> None:
        filas = pr.priorizar([
            self._fila("D1", "Lejos de considerarme feliz, me sentía desgraciada.")
        ])
        self.assertEqual(filas[0]["prioridad"], "alta")
        self.assertIn("lejos_de", filas[0]["motivos"])

    def test_apellido_tras_cargo_es_prioridad_alta(self) -> None:
        filas = pr.priorizar([self._fila("D1", "Se sentó junto al señor Lorry.")])
        self.assertEqual(filas[0]["prioridad"], "alta")
        self.assertIn("apellido", filas[0]["motivos"])

    def test_abstracto_junto_a_marcador_es_prioridad_media(self) -> None:
        filas = pr.priorizar([self._fila("D1", "La barrera se alza frente al amor.")])
        self.assertEqual(filas[0]["prioridad"], "media")
        self.assertIn("abstracto", filas[0]["motivos"])

    def test_oracion_espacial_sin_marcas_es_baja(self) -> None:
        filas = pr.priorizar([self._fila("D1", "El río nace en la laguna.")])
        self.assertEqual(filas[0]["prioridad"], "baja")
        self.assertEqual(filas[0]["motivos"], "")

    def test_escribe_csv_y_markdown(self) -> None:
        filas = pr.priorizar([
            self._fila("D1", "Lejos de prevenir el daño, lo aumentó."),
            self._fila("D3", "La barrera se alza frente al amor."),
            self._fila("D2", "El río nace en la laguna."),
        ])
        with tempfile.TemporaryDirectory() as temporal:
            salida = Path(temporal)
            pr.escribir(filas, salida)
            csv_filas = comun.leer_csv(salida / "revision_prioritaria.csv")
            self.assertEqual([f["doc_id"] for f in csv_filas], ["D1", "D3", "D2"])
            self.assertEqual(csv_filas[0]["prioridad"], "alta")
            markdown = (salida / "revision_prioritaria.md").read_text(encoding="utf-8")
            self.assertIn("D1", markdown)
            self.assertIn("D3", markdown)
            self.assertIn("prioridad media", markdown)
            self.assertNotIn("D2", markdown)


class PruebasVerificacion(unittest.TestCase):
    def test_grupo_en_dos_particiones_es_error(self) -> None:
        particiones = [
            {"text_id": "a", "grupo_fuga": "g1", "estrato": "S1", "particion": "dev"},
            {"text_id": "b", "grupo_fuga": "g1", "estrato": "S1", "particion": "test"},
        ]
        informe = vp.Informe()
        vp.verificar_grupos(particiones, informe)
        self.assertTrue(any("más de una partición" in e for e in informe.errores))

    def test_piloto_reutilizado_es_error(self) -> None:
        fuentes = [
            fuente("p1", particion="piloto"),
            fuente("a"),
        ]
        particiones = [
            {"text_id": "p1", "grupo_fuga": "p1", "estrato": "S1", "particion": "dev", "hash": ""},
            {"text_id": "a", "grupo_fuga": "a", "estrato": "S1", "particion": "test", "hash": ""},
        ]
        informe = vp.Informe()
        vp.verificar_fuentes(fuentes, particiones, informe)
        self.assertTrue(any("piloto" in e for e in informe.errores))

    def test_texto_compartido_entre_piloto_y_seleccion(self) -> None:
        pilotos = [{"doc_id": "P01", "text_id": "x"}, {"doc_id": "P02", "text_id": "quilpue_mapa_propio"}]
        seleccion = [{"doc_id": "D001", "text_id": "x"}, {"doc_id": "D002", "text_id": "quilpue_mapa_propio"}]
        informe = vp.Informe()
        vp.verificar_textos_compartidos(pilotos, seleccion, informe)
        self.assertEqual(informe.errores, ["texto compartido entre piloto y selección: x"])
        self.assertTrue(any("quilpue_mapa_propio" in a for a in informe.avisos))

    def test_deficit_es_aviso_o_error_segun_estricto(self) -> None:
        particiones = [
            {"text_id": "a", "grupo_fuga": "a", "estrato": "S1", "particion": "dev"},
            {"text_id": "b", "grupo_fuga": "b", "estrato": "S1", "particion": "test"},
        ]
        candidatas = [
            {"estrato": "S1", "grupo_fuga": "a"},
            {"estrato": "S1", "grupo_fuga": "b"},
        ]
        tolerante = vp.Informe()
        vp.verificar_cuotas(particiones, candidatas, cuotas_completas(), False, tolerante)
        self.assertEqual(tolerante.errores, [])
        self.assertTrue(any("faltan" in a for a in tolerante.avisos))

        estricto = vp.Informe()
        vp.verificar_cuotas(particiones, candidatas, cuotas_completas(), True, estricto)
        self.assertTrue(any("faltan" in e for e in estricto.errores))

    def test_exceso_de_pool_no_es_aviso(self) -> None:
        particiones = [
            {"text_id": "a", "grupo_fuga": "a", "estrato": "S1", "particion": "dev"},
            {"text_id": "b", "grupo_fuga": "b", "estrato": "S1", "particion": "test"},
        ]
        candidatas = [
            {"estrato": "S1", "grupo_fuga": "a"} for _ in range(500)
        ] + [
            {"estrato": "S1", "grupo_fuga": "b"} for _ in range(500)
        ]
        informe = vp.Informe()
        cuotas = {e: {"dev": 0, "test": 0} for e in comun.ESTRATOS}
        cuotas["S1"] = {"dev": 45, "test": 90}
        vp.verificar_cuotas(particiones, candidatas, cuotas, True, informe)
        self.assertEqual(informe.errores, [])
        self.assertEqual(informe.avisos, [])

    def test_seleccion_duplicada_y_anotaciones(self) -> None:
        with tempfile.TemporaryDirectory() as temporal:
            salida = Path(temporal)
            (salida / "documentos").mkdir()
            (salida / "fichas").mkdir()
            texto = "El río nace en la laguna."
            seleccion = [
                {"doc_id": "D001", "oracion_id": "D001", "grupo_fuga": "g1",
                 "particion": "dev", "estrato": "S1", "texto": texto},
                {"doc_id": "D002", "oracion_id": "D002", "grupo_fuga": "g1",
                 "particion": "dev", "estrato": "S1", "texto": texto},
            ]
            for fila in seleccion:
                (salida / "documentos" / f"{fila['doc_id']}.txt").write_text(texto, encoding="utf-8")
                (salida / "fichas" / f"{fila['doc_id']}.md").write_text(texto, encoding="utf-8")
            comun.escribir_csv(
                salida / "revision.csv",
                [{"doc_id": f["doc_id"]} for f in seleccion],
                ["doc_id"],
            )
            (salida / "anotaciones").mkdir()
            (salida / "anotaciones" / "x.json").write_text("{}", encoding="utf-8")

            informe = vp.Informe()
            particiones = [
                {"text_id": "g1", "grupo_fuga": "g1", "estrato": "S1", "particion": "dev"}
            ]
            vp.verificar_seleccion(seleccion, particiones, [], informe, salida)
            self.assertTrue(any("repetida" in e for e in informe.errores))
            self.assertTrue(any("anotación" in e for e in informe.errores))


class PruebasExtremoAExtremo(unittest.TestCase):
    def test_flujo_completo_en_temporal(self) -> None:
        with tempfile.TemporaryDirectory() as temporal:
            base = Path(temporal)
            fuentes = [
                fuente("p1", particion="piloto", estado="pendiente"),
                fuente("a", estado="pendiente"),
                fuente("b", estado="pendiente"),
            ]
            comun.escribir_csv(base / "fuentes.csv", fuentes, comun.CAMPOS_FUENTES)
            comun.escribir_csv(
                base / "cuotas.csv",
                [
                    {"estrato": e, **cuotas_completas()[e]}
                    for e in comun.ESTRATOS
                ],
                ["estrato", "total", "piloto", "dev", "test", "doble"],
            )
            candidatas = [
                candidata("a", 0, "Al norte del río hay una torre."),
                candidata("a", 1, "El camino cruza el bosque.", fenomeno="ruta"),
                candidata("b", 2, "La laguna está junto al sendero.", fenomeno="topologia"),
                candidata("b", 3, "El pueblo queda al sur.", fenomeno="direccion"),
            ]
            comun.escribir_jsonl(base / "candidatas.jsonl", candidatas)
            comun.escribir_csv(
                base / "particiones.csv",
                [
                    {"text_id": "a", "obra_id": "a", "grupo_fuga": "a", "estrato": "S1",
                     "particion": "dev", "n_candidatas": 2, "n_candidatas_estimadas": 2,
                     "estado": "pendiente", "hash": ""},
                    {"text_id": "b", "obra_id": "b", "grupo_fuga": "b", "estrato": "S1",
                     "particion": "test", "n_candidatas": 2, "n_candidatas_estimadas": 2,
                     "estado": "pendiente", "hash": ""},
                ],
                ap.CAMPOS_SALIDA,
            )
            pilotos = [
                {"doc_id": "P01", "estrato": "S1", "text_id": "p1",
                 "texto": "El río nace en la laguna.", "palabras": 6},
            ]
            comun.escribir_csv(
                base / "pilotos.csv", pilotos,
                ["doc_id", "estrato", "text_id", "texto", "palabras"],
            )

            argv = sys.argv
            try:
                sys.argv = [
                    "seleccionar_corpus.py",
                    "--fuentes", str(base / "fuentes.csv"),
                    "--candidatas", str(base / "candidatas.jsonl"),
                    "--particiones", str(base / "particiones.csv"),
                    "--cuotas", str(base / "cuotas.csv"),
                    "--salida", str(base / "seleccion"),
                    "--pilotos", str(base / "pilotos.csv"),
                    "--limite", "2",
                ]
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(sc.main(), 0)
            finally:
                sys.argv = argv

            seleccion = comun.leer_csv(base / "seleccion" / "oraciones_ampliacion.csv")
            self.assertEqual(len(seleccion), 4)

            informe = vp.Informe()
            particiones = comun.leer_csv(base / "particiones.csv")
            vp.verificar_fuentes(fuentes, particiones, informe)
            vp.verificar_grupos(particiones, informe)
            vp.verificar_seleccion(seleccion, particiones, fuentes, informe, base / "seleccion")
            vp.verificar_corpus_500(seleccion, pilotos, informe, base / "seleccion")
            self.assertEqual(informe.errores, [])


class PruebasAplicarRevision(unittest.TestCase):
    def _escenario(self):
        fuentes = {text_id: fuente(text_id) for text_id in ("a", "b", "c")}
        candidatas = [
            candidata("a", 0, "El río nace en la laguna."),
            candidata("b", 1, "El camino cruza el bosque."),
            candidata("c", 2, "La torre se alza al este."),
        ]
        particiones = {"a": "dev", "b": "dev", "c": "dev"}
        seleccion = []
        for indice, fila in enumerate(candidatas[:2], start=1):
            copia = dict(fila)
            copia["particion"] = "dev"
            enriquecida = sc.enriquecer(copia, fuentes[fila["text_id"]])
            enriquecida["oracion_id"] = f"D{indice:03d}"
            enriquecida["doc_id"] = f"D{indice:03d}"
            seleccion.append(enriquecida)
        return fuentes, candidatas, particiones, seleccion

    @staticmethod
    def _revision(seleccion, decisiones):
        return [
            {
                "doc_id": fila["doc_id"],
                "particion": fila["particion"],
                "estrato": fila["estrato"],
                "text_id": fila["text_id"],
                "fenomeno": fila["fenomeno"],
                "calidad": fila["calidad"],
                "anclaje": fila["anclaje"],
                "palabras": fila["palabras"],
                "texto": fila["texto"],
                "revisado": "no" if decisiones[fila["doc_id"]] == "pendiente" else "si",
                "decision": decisiones[fila["doc_id"]],
                "notas": "",
            }
            for fila in seleccion
        ]

    def test_sustituir_conserva_ids_y_decisiones(self) -> None:
        fuentes, candidatas, particiones, seleccion = self._escenario()
        revision = self._revision(seleccion, {"D001": "anotar", "D002": "sustituir"})
        with tempfile.TemporaryDirectory() as temporal:
            salida = Path(temporal)
            (salida / "documentos").mkdir()
            (salida / "fichas").mkdir()
            for fila in seleccion:
                (salida / "documentos" / f"{fila['doc_id']}.txt").write_text(
                    fila["texto"], encoding="utf-8"
                )
                (salida / "fichas" / f"{fila['doc_id']}.md").write_text(
                    fila["texto"], encoding="utf-8"
                )
            filas, informe = ar.aplicar(
                seleccion, revision, candidatas, particiones, fuentes,
                cuotas_completas(), 0.30, salida,
            )
            self.assertEqual([f["doc_id"] for f in filas], ["D001", "D003"])
            self.assertEqual(filas[1]["texto"], "La torre se alza al este.")
            self.assertEqual(informe["sustituidas"], [("D002", "D003")])
            self.assertFalse((salida / "documentos" / "D002.txt").exists())
            self.assertTrue((salida / "documentos" / "D003.txt").exists())
            guardada = comun.leer_csv(salida / "revision.csv")
            self.assertEqual([f["doc_id"] for f in guardada], ["D001", "D003"])
            self.assertEqual(guardada[0]["decision"], "anotar")
            self.assertEqual(guardada[1]["decision"], "pendiente")

    def test_excluir_retira_sin_reemplazo(self) -> None:
        fuentes, candidatas, particiones, seleccion = self._escenario()
        revision = self._revision(seleccion, {"D001": "anotar", "D002": "excluir"})
        with tempfile.TemporaryDirectory() as temporal:
            salida = Path(temporal)
            filas, informe = ar.aplicar(
                seleccion, revision, candidatas, particiones, fuentes,
                cuotas_completas(), 0.30, salida,
            )
            self.assertEqual([f["doc_id"] for f in filas], ["D001"])
            self.assertEqual(informe["excluidas"], ["D002"])
            self.assertEqual(informe["sin_reemplazo"], [])

    def test_sin_candidatas_informa_deficit(self) -> None:
        fuentes, candidatas, particiones, seleccion = self._escenario()
        revision = self._revision(seleccion, {"D001": "anotar", "D002": "sustituir"})
        with tempfile.TemporaryDirectory() as temporal:
            filas, informe = ar.aplicar(
                seleccion, revision, candidatas[:2], particiones, fuentes,
                cuotas_completas(), 0.30, Path(temporal),
            )
            self.assertEqual([f["doc_id"] for f in filas], ["D001"])
            self.assertEqual(informe["sin_reemplazo"], ["D002"])

    def test_evita_reemplazos_de_prioridad_alta(self) -> None:
        fuentes = {text_id: fuente(text_id) for text_id in ("a", "b", "c", "d")}
        candidatas = [
            candidata("a", 0, "El río nace en la laguna.", fenomeno="distancia"),
            candidata("b", 1, "El camino cruza el bosque.", fenomeno="distancia"),
            candidata("c", 2, "Lejos de prevenir el daño, lo aumentó.",
                      fenomeno="distancia"),
            candidata("d", 3, "El puente queda al norte de la aldea.",
                      fenomeno="distancia"),
        ]
        particiones = {text_id: "dev" for text_id in fuentes}
        seleccion = []
        for indice, fila in enumerate(candidatas[:2], start=1):
            copia = dict(fila)
            copia["particion"] = "dev"
            enriquecida = sc.enriquecer(copia, fuentes[fila["text_id"]])
            enriquecida["oracion_id"] = f"D{indice:03d}"
            enriquecida["doc_id"] = f"D{indice:03d}"
            seleccion.append(enriquecida)
        revision = self._revision(seleccion, {"D001": "anotar", "D002": "sustituir"})
        filas, _ = ar.aplicar(
            seleccion, revision, candidatas, particiones, fuentes,
            cuotas_completas(), 0.30, None,
        )
        self.assertEqual(len(filas), 2)
        self.assertEqual(filas[1]["texto"], "El puente queda al norte de la aldea.")

    def test_decision_desconocida_es_error(self) -> None:
        fuentes, candidatas, particiones, seleccion = self._escenario()
        revision = self._revision(seleccion, {"D001": "anotar", "D002": "quizá"})
        with self.assertRaises(ar.ErrorRevision):
            ar.aplicar(
                seleccion, revision, candidatas, particiones, fuentes,
                cuotas_completas(), 0.30, None,
            )

    def test_revision_de_otra_seleccion_es_error(self) -> None:
        fuentes, candidatas, particiones, seleccion = self._escenario()
        revision = self._revision(seleccion, {"D001": "anotar", "D002": "anotar"})
        revision[1]["texto"] = "Otra oración distinta."
        with self.assertRaises(ar.ErrorRevision):
            ar.aplicar(
                seleccion, revision, candidatas, particiones, fuentes,
                cuotas_completas(), 0.30, None,
            )


if __name__ == "__main__":
    unittest.main()
