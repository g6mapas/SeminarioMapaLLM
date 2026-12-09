"""Prioriza la revisión humana de la selección provisional de la ampliación.

No modifica la selección ni la hoja de revisión: lee `revision.csv`, calcula
motivos de sospecha con reglas léxicas y escribe dos archivos de apoyo en
`06_corpus/ampliacion/seleccion/`:

  - `revision_prioritaria.csv`: todas las filas con `prioridad` y `motivos`.
  - `revision_prioritaria.md`: las filas de prioridad alta y media, agrupadas
    por prioridad y estrato, para revisarlas primero.

Los motivos son heurísticas, no veredictos: una oración marcada puede ser
perfectamente anotable y una no marcada puede seguir siendo una metáfora. La
decisión final es humana y se registra en `revision.csv`.

Uso:
  python priorizar_revision.py [--seleccion RUTA]
"""
from __future__ import annotations

import argparse
import re
import unicodedata
from pathlib import Path

import corpus_comun as comun

SELECCION = comun.AMPLIACION / "seleccion"

# Sustantivos abstractos que suelen aparecer en usos figurados de expresiones
# espaciales («frente a la muerte», «el afecto se extiende»).
ABSTRACTOS = re.compile(
    r"\b(?:muerte|amor|odio|vida|alma|coraz[oó]n|tiempo|recuerdo|memoria|"
    r"sue[nñ]o|destino|fortuna|gloria|honor|dolor|miedo|pasi[oó]n|esperanza|"
    r"olvido|soledad|infancia|juventud|vejez|pensamiento|idea|verdad|mentira|"
    r"raz[oó]n|deber|poder|libertad|felicidad|tristeza|alegr[ií]a|"
    r"conciencia|voluntad|car[aá]cter|condici[oó]n|situaci[oó]n|"
    r"cuesti[oó]n|asunto|tema|discurso|relato|historia|obra|libro|texto)\b",
    re.IGNORECASE,
)

# «lejos de prevenir», «lejos de considerarme»: preposición de distancia con
# infinitivo, casi siempre figurada. Se aceptan pronombres enclíticos
# («considerarme», «darle») y se excluyen «haber» y otros auxiliares.
INFINITIVO = re.compile(
    r"\blejos de\s+(?!haber\b|ser\b|estar\b|tener\b)"
    r"\w+(?:ar|er|ir)(?:me|te|se|nos|os|le|les|lo|la|los|las)?\b",
    re.IGNORECASE,
)

# Cargos y tratamientos que suelen preceder a un apellido, no a un topónimo.
# Se excluyen los términos ambiguos («padre», «san», «hermano»), que también
# funcionan como nombres comunes o topónimos.
CARGOS = {
    "señor", "señora", "señorita", "don", "doña", "fray", "rey", "reina",
    "príncipe", "princesa", "conde", "condesa", "duque", "duquesa",
    "marqués", "marquesa", "capitán", "general", "coronel", "teniente",
    "sargento", "doctor", "doctora", "licenciado", "maestro", "maestra",
    "obispo", "cardenal", "emperador", "emperatriz", "gobernador", "alcalde",
}

PUNTUACION = ".,;:()[]\"«»¡!?¿"
VENTANA = 45


def _sin_tildes(texto: str) -> str:
    descompuesto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c))


_CARGOS_NORM = {_sin_tildes(cargo) for cargo in CARGOS}


def _abstracto_cerca_de_marcador(oracion: str) -> bool:
    """Indica si hay un sustantivo abstracto junto a una relación espacial."""
    for marcador in comun.SPATIAL_FUERTE.finditer(oracion):
        inicio = max(0, marcador.start() - VENTANA)
        fin = min(len(oracion), marcador.end() + VENTANA)
        if ABSTRACTOS.search(oracion[inicio:fin]):
            return True
    return False


def _motivos(oracion: str) -> list[str]:
    motivos: list[str] = []
    if _abstracto_cerca_de_marcador(oracion):
        motivos.append("abstracto")
    if INFINITIVO.search(oracion):
        motivos.append("lejos_de")
    palabras = oracion.split()
    for indice in range(1, len(palabras)):
        limpio = palabras[indice].strip(PUNTUACION)
        if len(limpio) <= 2 or not limpio[:1].isupper():
            continue
        anterior = _sin_tildes(palabras[indice - 1].strip(PUNTUACION)).lower()
        if anterior in _CARGOS_NORM:
            motivos.append("apellido")
            break
    return motivos


def priorizar(filas: list[dict]) -> list[dict]:
    """Añade `prioridad` y `motivos` a cada fila de revisión."""
    priorizadas: list[dict] = []
    for fila in filas:
        motivos = _motivos(fila["texto"])
        if "apellido" in motivos or "lejos_de" in motivos:
            prioridad = "alta"
        elif motivos:
            prioridad = "media"
        else:
            prioridad = "baja"
        priorizadas.append(
            {
                **fila,
                "prioridad": prioridad,
                "motivos": ",".join(motivos),
            }
        )
    return priorizadas


def escribir(filas: list[dict], salida: Path = SELECCION) -> None:
    campos = [
        "doc_id", "particion", "estrato", "text_id", "fenomeno", "calidad",
        "anclaje", "palabras", "prioridad", "motivos", "texto",
    ]
    comun.escribir_csv(salida / "revision_prioritaria.csv", filas, campos)

    altas = [f for f in filas if f["prioridad"] == "alta"]
    medias = [f for f in filas if f["prioridad"] == "media"]
    lineas = [
        "# Revisión prioritaria de la selección",
        "",
        "Lista de apoyo para la revisión humana de `revision.csv`. Los motivos son",
        "heurísticas léxicas: marcan oraciones que pueden ser metáforas, usos",
        "figurados o apellidos tomados por topónimos. No son veredictos.",
        "",
        f"- Prioridad alta: {len(altas)} oraciones",
        f"- Prioridad media: {len(medias)} oraciones",
        f"- Sin marcar: {len(filas) - len(altas) - len(medias)} oraciones",
        "",
    ]
    for prioridad in ("alta", "media"):
        grupo_prioridad = [f for f in filas if f["prioridad"] == prioridad]
        for estrato in comun.ESTRATOS:
            grupo = [f for f in grupo_prioridad if f["estrato"] == estrato]
            if not grupo:
                continue
            lineas += [
                f"## {estrato} — prioridad {prioridad} ({len(grupo)})",
                "",
                "| doc_id | fenómeno | motivos | texto |",
                "|---|---|---|---|",
            ]
            for fila in grupo:
                texto = fila["texto"].replace("|", "\\|")
                lineas.append(
                    f"| {fila['doc_id']} | {fila['fenomeno']} | {fila['motivos']} | {texto} |"
                )
            lineas.append("")
    (salida / "revision_prioritaria.md").write_text(
        "\n".join(lineas) + "\n", encoding="utf-8"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Prioriza la revisión de la selección")
    parser.add_argument(
        "--seleccion", type=Path, default=SELECCION / "revision.csv"
    )
    args = parser.parse_args()

    filas = comun.leer_csv(args.seleccion)
    priorizadas = priorizar(filas)
    escribir(priorizadas)

    altas = sum(1 for f in priorizadas if f["prioridad"] == "alta")
    medias = sum(1 for f in priorizadas if f["prioridad"] == "media")
    print(f"revisadas: {len(priorizadas)} -> {SELECCION}")
    print(f"  prioridad alta: {altas}")
    print(f"  prioridad media: {medias}")
    print(f"  sin marcar: {len(priorizadas) - altas - medias}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
