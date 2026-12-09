"""Utilidades compartidas para la ampliación del corpus a 500 oraciones.

Concentra la lectura y escritura de CSV/JSONL, el cálculo de hashes, la lectura
de cuotas y la clasificación de fenómenos espaciales. Reutiliza la extracción de
oraciones de `extraer_candidatas.py` para no duplicar reglas.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from pathlib import Path

HERRAMIENTAS = Path(__file__).resolve().parent
if str(HERRAMIENTAS) not in sys.path:
    sys.path.insert(0, str(HERRAMIENTAS))

from extraer_candidatas import (  # noqa: E402
    SPATIAL,
    dividir_oraciones,
    limpiar,
    normalizar,
    palabras,
    recortar_gutenberg,
)

RAIZ = HERRAMIENTAS.parents[1]
CORPUS = RAIZ / "06_corpus"
AMPLIACION = CORPUS / "ampliacion"
PILOTO = CORPUS / "piloto"

ESTRATOS = ("S1", "S2", "S3", "S4")
PARTICIONES = ("piloto", "dev", "test")

CAMPOS_FUENTES = [
    "text_id", "obra_id", "grupo_fuga", "titulo", "autor", "anio", "genero",
    "estrato", "marco_referencia", "modo_espacial", "licencia", "url", "ruta",
    "estado", "particion", "hash", "fecha_descarga", "notas",
]
CAMPOS_PARTICIONES = [
    "text_id", "obra_id", "grupo_fuga", "estrato", "particion", "n_candidatas", "hash",
]
CAMPOS_ORACIONES = [
    "oracion_id", "doc_id", "text_id", "obra_id", "grupo_fuga", "particion",
    "estrato", "genero", "titulo", "autor", "anio", "licencia", "url", "texto",
    "contexto_antes", "contexto_despues", "palabras", "fenomeno",
]

SPATIAL_AMPLIADO = re.compile(
    r"\b("
    r"al norte|al sur|al este|al oeste|al noreste|al noroeste|al sureste|al suroeste|"
    r"a la izquierda|a la derecha|delante de(?:l)?|detr[aá]s de(?:l)?|junto a(?:l)?|a orillas|al borde|"
    r"cerca de(?:l)?|lejos de(?:l)?|frente a(?:l)?|enfrente de(?:l)?|dentro de(?:l)?|fuera de(?:l)?|encima de(?:l)?|debajo de(?:l)?|"
    r"sobre el|sobre la|bajo el|bajo la|entre .{1,80} y |"
    r"rodea|rodeaba|rodean|rodeaban|rodeado|rodeada|"
    r"se alza|se alzaba|se alzan|se alzaban|"
    r"se extiende|se extend[ií]a|se extienden|se extend[ií]an|"
    r"limita|limitaba|limitan|limitaban|"
    r"cruza|cruzaba|cruz[oó]|cruzan|cruzaban|cruzaron|"
    r"bordea|bordeaba|bordean|bordeaban|"
    r"asciende|ascend[ií]a|ascienden|"
    r"desciende|descend[ií]a|descienden|"
    r"se dirige|se dirig[ií]a|se dirigen|"
    r"atraviesa|atravesaba|atraves[oó]|atraviesan|atravesaban|atravesaron|"
    r"sale de(?:l)?|sal[ií]a de(?:l)?|sali[oó] de(?:l)?|salen de(?:l)?|sal[ií]an de(?:l)?|salieron de(?:l)?|"
    r"llega a(?:l)?|llegaba a(?:l)?|lleg[oó] a(?:l)?|llegan a(?:l)?|llegaban a(?:l)?|llegaron a(?:l)?|"
    r"parte de(?:l)?|part[ií]a de(?:l)?|parti[oó] de(?:l)?|parten de(?:l)?|partieron de(?:l)?|"
    r"recorre|recorr[ií]a|recorri[oó]|recorren|"
    r"une|un[ií]a|uni[oó]|unen|"
    r"separa|separaba|separan|separaban|"
    r"desemboca|desembocaba|desembocan|desembocaban|"
    r"nace|nac[ií]a|nacen|nac[ií]an|"
    r"se encuentra|se encontraba|se encuentran|se encontraban|"
    r"est[aá] situad|estaba situad|est[aá]n situad|estaban situad|"
    r"colinda|colindaba|colindan|"
    r"conecta|conectaba|conectan|"
    r"volvi[oó] a(?:l)?|volv[ií]a a(?:l)?|"
    r"regresa|regresaba|regres[oó]|"
    r"marcha|marchaba|march[oó]|"
    r"sigue|segu[ií]a|sigui[oó]|"
    r"avanza|avanzaba|avanz[oó]|"
    r"remonta|remontaba|remont[oó]|"
    r"flanquea|flanqueaba|flanquean|"
    r"circunda|circundaba|circundan|"
    r"abarca|abarcaba|abarcan|"
    r"r[ií]o arriba|r[ií]o abajo|desde .{1,80} hasta|"
    r"a \d+ (?:km|kil[oó]metros|leguas|d[ií]as|metros|millas)"
    r")\b",
    re.IGNORECASE,
)

# Patrones espaciales inequívocos. Se usan para priorizar la selección: una
# oración «fuerte» contiene una relación espacial explícita; una «débil» solo
# activa un patrón ambiguo del filtro ampliado. Se compila sin `re.X` para que
# los espacios de las expresiones de varias palabras cuenten.
_ALTERNATIVAS_FUERTES = (
    r"al norte", r"al sur", r"al este", r"al oeste", r"al noreste", r"al noroeste",
    r"al sureste", r"al suroeste", r"a la izquierda", r"a la derecha", r"delante de(?:l)?",
    r"detr[aá]s de(?:l)?", r"junto a(?:l)?", r"a orillas", r"al borde", r"cerca de(?:l)?", r"lejos de(?:l)?",
    r"frente a(?:l)?", r"enfrente de(?:l)?", r"dentro de(?:l)?", r"fuera de(?:l)?", r"encima de(?:l)?", r"debajo de(?:l)?",
    r"al pie de(?:l)?", r"en el centro de(?:l)?", r"en medio de(?:l)?", r"a mitad de(?:l)?", r"a lo largo de(?:l)?",
    r"al otro lado de(?:l)?", r"del otro lado de(?:l)?", r"m[aá]s all[aá] de(?:l)?",
    r"hacia (?:el|la|los|las) (?:norte|sur|este|oeste|noreste|noroeste|sureste|suroeste|mar|costa|interior|monta[nñ]a|valle|bosque|r[ií]o|laguna|ciudad|pueblo|aldea|puerto|oasis|desierto|isla|orilla|frontera|paso|cumbre)",
    r"rumbo a(?:l| la)? (?:norte|sur|este|oeste|mar|costa|puerto|isla)",
    r"rodea", r"rodeaba", r"rodean", r"rodeaban", r"rodeado", r"rodeada",
    r"rodeados", r"rodeadas",
    r"se alza", r"se alzaba", r"se alzan", r"se alzaban",
    r"se extiende", r"se extend[ií]a", r"se extienden", r"se extend[ií]an",
    r"limita", r"limitaba", r"limitan", r"limitaban", r"colinda", r"colindaba",
    r"colindan",
    r"cruza", r"cruzaba", r"cruz[oó]", r"cruzan", r"cruzaban", r"cruzaron",
    r"bordea", r"bordeaba", r"bordean", r"bordeaban",
    r"asciende", r"ascend[ií]a", r"ascienden", r"desciende", r"descend[ií]a",
    r"descienden",
    r"se dirige", r"se dirig[ií]a", r"se dirigen",
    r"atraviesa", r"atravesaba", r"atraves[oó]", r"atraviesan", r"atravesaban",
    r"atravesaron",
    r"sale de(?:l)?", r"sal[ií]a de(?:l)?", r"sali[oó] de(?:l)?", r"salen de(?:l)?", r"sal[ií]an de(?:l)?",
    r"salieron de(?:l)?",
    r"llega a(?:l)?", r"llegaba a(?:l)?", r"lleg[oó] a(?:l)?", r"llegan a(?:l)?", r"llegaban a(?:l)?",
    r"llegaron a(?:l)?",
    r"separa", r"separaba", r"separan", r"separaban", r"conecta", r"conectaba",
    r"conectan",
    r"desemboca", r"desembocaba", r"desembocan", r"desembocaban", r"nace",
    r"nac[ií]a", r"nacen", r"nac[ií]an",
    r"recorre", r"recorr[ií]a", r"recorri[oó]", r"recorren", r"une", r"un[ií]a",
    r"uni[oó]", r"unen",
    r"flanquea", r"flanqueaba", r"flanquean", r"circunda", r"circundaba",
    r"circundan",
    r"remonta", r"remontaba", r"remont[oó]",
    r"r[ií]o arriba", r"r[ií]o abajo", r"desde .{1,80} hasta",
    r"qued(?:a|aba|an|aban) (?:a|en|junto|frente|entre|sobre|bajo|al|del|detr[aá]s|al pie)",
    r"se (?:alza|alzaba|levanta|levantaba|eleva|elevaba) (?:sobre|en|junto|frente|al|del|entre)",
    r"(?:sube|sub[ií]a|baja|bajaba) (?:hasta|hacia|por|desde|al|del)",
    r"(?:contin[uú]a|continuaba|sigue|segu[ií]a) (?:hacia|por|hasta|junto|a lo largo)",
    r"(?:avanza|avanzaba|avanz[oó]|avanzaron) (?:hacia|por|hasta|al|del)",
    r"se (?:prolonga|prolongaba|intern[oó]|internaba|adentr[oó]|adentraba) (?:hacia|en|por|hasta)",
    r"(?:entra|entraba|entr[oó]) (?:en|por|hacia|al)",
    r"(?:termina|terminaba|termin[oó]) (?:en|junto|al|del|frente)",
    r"a \d+ (?:km|kil[oó]metros|leguas|d[ií]as|metros|millas)",
)
SPATIAL_FUERTE = re.compile(r"\b(?:" + "|".join(_ALTERNATIVAS_FUERTES) + r")\b", re.IGNORECASE)

# Anclaje léxico provisional. Una oración tiene anclaje `concreto` si nombra un
# lugar, un accidente geográfico o una infraestructura espacial, o si contiene
# un nombre propio. Sirve para ordenar la selección, no para decidir si una
# oración es anotable: esa decisión es humana.
SUSTANTIVOS_ESPACIALES = re.compile(
    r"\b(?:r[ií]o|mar|oc[eé]ano|costa|isla|islote|lago|laguna|monta[nñ]a|"
    r"cordillera|volc[aá]n|valle|bosque|selva|desierto|llanura|meseta|colina|"
    r"cerro|sierra|cabo|bah[ií]a|golfo|estrecho|canal|orilla|playa|puerto|"
    r"muelle|ciudad|pueblo|aldea|villa|torre|castillo|templo|muralla|puente|"
    r"camino|senda|sendero|calle|plaza|frontera|pa[ií]s|regi[oó]n|provincia|"
    r"comarca|tierra|territorio|continente|pen[ií]nsula|archipi[eé]lago|delta|"
    r"desembocadura|nacimiento|paso|desfiladero|garganta|acantilado|"
    r"promontorio|cala|ensenada|arroyo|quebrada|pozo|oasis)\b",
    re.IGNORECASE,
)

# Un nombre propio solo cuenta como anclaje si va precedido de una preposición
# locativa. Así se evitan nombres de personas («junto al señor Lorry») y se
# conservan topónimos («cerca de Drobeta», «salió del Cuzco»).
_PREPOSICIONES_LOCATIVAS = {
    "en", "de", "del", "desde", "hacia", "hasta", "por", "entre", "sobre",
    "bajo", "tras", "ante", "contra", "al", "a",
}
_PUNTUACION = ".,;:()[]\"«»¡!?"


def _tiene_toponimo(oracion: str) -> bool:
    palabras = oracion.split()
    for indice in range(1, len(palabras)):
        limpio = palabras[indice].strip(_PUNTUACION)
        if len(limpio) <= 2 or not limpio[:1].isupper():
            continue
        anterior = palabras[indice - 1].strip(_PUNTUACION).lower()
        if anterior in _PREPOSICIONES_LOCATIVAS:
            return True
    return False


def anclaje(oracion: str) -> str:
    """Devuelve `concreto` o `sin_anclaje` según el anclaje léxico."""
    if SUSTANTIVOS_ESPACIALES.search(oracion) or _tiene_toponimo(oracion):
        return "concreto"
    return "sin_anclaje"


PATRONES_FENOMENO = [
    ("direccion", re.compile(
        r"\b(al norte|al sur|al este|al oeste|al noreste|al noroeste|"
        r"al sureste|al suroeste)\b", re.IGNORECASE)),
    ("distancia", re.compile(
        r"\b(a \d+ (?:km|kil[oó]metros|leguas|d[ií]as)|cerca de(?:l)?|lejos de(?:l)?|"
        r"a \d+ (?:metros|millas))\b", re.IGNORECASE)),
    ("orientacion", re.compile(
        r"\b(a la izquierda|a la derecha|delante de(?:l)?|detr[aá]s de(?:l)?|frente a(?:l)?|"
        r"enfrente de(?:l)?)\b", re.IGNORECASE)),
    ("topologia", re.compile(
        r"\b(junto a(?:l)?|a orillas|a ambas orillas|al borde|dentro de(?:l)?|fuera de(?:l)?|"
        r"encima de(?:l)?|debajo de(?:l)?|sobre el|sobre la|bajo el|bajo la|entre .{1,80} y |"
        r"rodea|rodeaba|rodean|rodeaban|se alza|se alzaba|se alzan|se alzaban|"
        r"se extiende|se extend[ií]a|se extienden|se extend[ií]an)\b",
        re.IGNORECASE)),
    ("ruta", re.compile(
        r"\b(atraves|atraviesa|atravesaba|atraves[oó]|cruz[oó]|cruza|cruzaba|"
        r"cruzan|cruzaban|cruzaron|sale de(?:l)?|sal[ií]a de(?:l)?|sali[oó] de(?:l)?|salen de(?:l)?|"
        r"sal[ií]an de(?:l)?|salieron de(?:l)?|lleg[oó] a(?:l)?|llega a(?:l)?|llegaba a(?:l)?|llegan a(?:l)?|"
        r"llegaban a(?:l)?|llegaron a(?:l)?|parte de(?:l)?|part[ií]a de(?:l)?|parti[oó] de(?:l)?|parten de(?:l)?|"
        r"partieron de(?:l)?|se dirige|se dirig[ií]a|se dirigen|marcha|marchaba|"
        r"march[oó]|regresa|regresaba|regres[oó]|volvi[oó] a(?:l)?|volv[ií]a a(?:l)?|"
        r"sigue|segu[ií]a|sigui[oó]|avanza|avanzaba|avanz[oó]|remonta|"
        r"remontaba|remont[oó]|bordea|bordeaba|bordean|bordeaban|"
        r"asciende|ascend[ií]a|ascienden|desciende|descend[ií]a|descienden|"
        r"r[ií]o arriba|r[ií]o abajo|desde .{1,80} hasta)\b",
        re.IGNORECASE)),
    ("conectividad", re.compile(
        r"\b(se extiende|se extend[ií]a|se encuentra|se encontraba|se encuentran|"
        r"se encontraban|est[aá] situad|estaba situad|est[aá]n situad|"
        r"estaban situad|limita|limitaba|limitan|limitaban|colinda|colindaba|"
        r"colindan|desemboca|desembocaba|desembocan|desembocaban|nace|nac[ií]a|"
        r"nacen|nac[ií]an|recorre|recorr[ií]a|recorri[oó]|recorren|bordea|"
        r"bordeaba|bordean|bordeaban|rodea|rodeaba|rodean|rodeaban|une|un[ií]a|"
        r"uni[oó]|unen|separa|separaba|separan|separaban|conecta|conectaba|"
        r"conectan)\b", re.IGNORECASE)),
]


def leer_csv(ruta: Path) -> list[dict]:
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        return list(csv.DictReader(archivo))


def escribir_csv(ruta: Path, filas: list[dict], campos: list[str]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8-sig", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(filas)


def leer_jsonl(ruta: Path) -> list[dict]:
    return [
        json.loads(linea)
        for linea in ruta.read_text(encoding="utf-8").splitlines()
        if linea.strip()
    ]


def escribir_jsonl(ruta: Path, filas: list[dict]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8") as archivo:
        for fila in filas:
            archivo.write(json.dumps(fila, ensure_ascii=False) + "\n")


def sha256_archivo(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def leer_cuotas(ruta: Path | None = None) -> dict[str, dict[str, int]]:
    ruta = ruta or (AMPLIACION / "cuotas.csv")
    cuotas: dict[str, dict[str, int]] = {}
    for fila in leer_csv(ruta):
        estrato = fila["estrato"]
        cuotas[estrato] = {
            "total": int(fila["total"]),
            "piloto": int(fila["piloto"]),
            "dev": int(fila["dev"]),
            "test": int(fila["test"]),
            "doble": int(fila["doble"]),
        }
    faltantes = [e for e in ESTRATOS if e not in cuotas]
    if faltantes:
        raise ValueError(f"faltan estratos en las cuotas: {faltantes}")
    return cuotas


def fenomeno(oracion: str) -> str:
    """Clasifica la oración en un fenómeno espacial dominante."""
    for nombre, patron in PATRONES_FENOMENO:
        if patron.search(oracion):
            return nombre
    return "otro"


def ruta_fuente(fila: dict) -> Path:
    """Devuelve la ruta absoluta del archivo de una fuente registrada."""
    return CORPUS / fila["ruta"]


def texto_fuente(fila: dict) -> str:
    """Lee y limpia el texto de una fuente registrada."""
    texto = limpiar(ruta_fuente(fila).read_text(encoding="utf-8", errors="replace"))
    if "*** START OF" in texto:
        texto = recortar_gutenberg(texto)
    return texto
