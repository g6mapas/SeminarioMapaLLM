"""Baseline B0: reglas deterministas, expresiones regulares y gazetteer.

B0 es la cota inferior del protocolo. No usa modelos de lenguaje: detecta
menciones con un gazetteer curado y con patrones de sustantivos espaciales, y
extrae relaciones y rutas con patrones léxicos. Su propósito es medir cuánto
aporta un extractor aprendido, no competir con él.

Uso:
  python -m baselines.b0_reglas \
      --oraciones 06_corpus/piloto/oraciones_piloto.jsonl \
      --salida 05_implementacion/datos/salidas/b0
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:  # permite ejecutar como módulo y como script
    from .comun import (
        cargar_oraciones,
        documento_base,
        escribir_json,
        finalizar_documento,
        source_desde_fila,
        validar,
    )
except ImportError:  # pragma: no cover
    from comun import (  # type: ignore
        cargar_oraciones,
        documento_base,
        escribir_json,
        finalizar_documento,
        source_desde_fila,
        validar,
    )

RAIZ = Path(__file__).resolve().parents[2]
GAZETTEER = Path(__file__).with_name("gazetteer.json")

# ---------------------------------------------------------------------------
# Tipología de sustantivos espaciales
# ---------------------------------------------------------------------------

TIPO_CABEZA = {
    "río": "LOCATION",
    "laguna": "LOCATION",
    "lago": "LOCATION",
    "mar": "LOCATION",
    "océano": "LOCATION",
    "valle": "LOCATION",
    "bosque": "LOCATION",
    "isla": "LOCATION",
    "península": "LOCATION",
    "desierto": "LOCATION",
    "delta": "LOCATION",
    "estrecho": "LOCATION",
    "paso": "LOCATION",
    "reserva": "LOCATION",
    "parque": "LOCATION",
    "planicie": "LOCATION",
    "pradera": "LOCATION",
    "bahía": "LOCATION",
    "isleta": "LOCATION",
    "encrucijada": "LOCATION",
    "cruce": "LOCATION",
    "barrio": "LOCATION",
    "montaña": "LANDMARK",
    "sierra": "LANDMARK",
    "cordillera": "LANDMARK",
    "peña": "LANDMARK",
    "montañuela": "LANDMARK",
    "ciudad": "GPE",
    "aldea": "GPE",
    "pueblo": "GPE",
    "villa": "GPE",
    "capital": "GPE",
    "país": "GPE",
    "poblado": "GPE",
    "localidad": "GPE",
    "puerto": "FACILITY",
    "castillo": "FACILITY",
    "torre": "FACILITY",
    "muralla": "FACILITY",
    "posada": "FACILITY",
    "venta": "FACILITY",
    "puente": "FACILITY",
    "jardín": "FACILITY",
    "palacio": "FACILITY",
    "camino": "ROUTE",
    "sendero": "ROUTE",
    "ruta": "ROUTE",
    "calzada": "ROUTE",
    "reino": "REGION",
    "región": "REGION",
    "provincia": "REGION",
    "comarca": "REGION",
    "territorio": "REGION",
    "continente": "REGION",
    "subcontinente": "REGION",
    "frontera": "BOUNDARY",
    "costa": "BOUNDARY",
    "límite": "BOUNDARY",
    "ribera": "BOUNDARY",
    "orilla": "BOUNDARY",
}

GEOMETRIA_CABEZA = {
    "río": "line",
    "camino": "line",
    "sendero": "line",
    "ruta": "line",
    "calzada": "line",
    "cordillera": "line",
    "sierra": "line",
    "frontera": "line",
    "costa": "line",
    "límite": "line",
    "muralla": "line",
    "estrecho": "line",
    "región": "polygon",
    "reino": "polygon",
    "provincia": "polygon",
    "comarca": "polygon",
    "territorio": "polygon",
    "país": "polygon",
    "desierto": "polygon",
    "bosque": "polygon",
    "valle": "polygon",
    "isla": "polygon",
    "península": "polygon",
    "continente": "polygon",
    "subcontinente": "polygon",
    "océano": "polygon",
    "mar": "polygon",
    "lago": "polygon",
    "laguna": "polygon",
    "bahía": "polygon",
    "isleta": "polygon",
    "reserva": "polygon",
    "parque": "polygon",
}

DETERMINANTES = (
    r"(?:[Ee]l|[Ll]a|[Ll]os|[Ll]as|[Uu]n|[Uu]na|[Uu]nos|[Uu]nas|[Dd]el|[Aa]l)"
)
CABEZAS = (
    r"(?:ríos?|lagunas?|lagos?|mares?|océanos?|valles?|bosques?|montañas?|"
    r"sierras?|cordilleras?|islas?|isletas?|penínsulas?|desiertos?|ciudad(?:es)?|"
    r"aldeas?|pueblos?|villas?|puertos?|castillos?|torres?|murallas?|posadas?|"
    r"ventas?|caminos?|senderos?|rutas?|calzadas?|puentes?|jardín(?:es)?|"
    r"barrios?|palacios?|reinos?|región(?:es)?|provincias?|comarcas?|"
    r"territorios?|fronteras?|costas?|deltas?|estrechos?|pasos?|reservas?|"
    r"parques?|planicies?|praderas?|peñas?|montañuelas?|encrucijadas?|"
    r"cruces?|capital(?:es)?|país(?:es)?|continentes?|subcontinentes?|"
    r"riberas?|orillas?|límites?|bah[íì]as?|poblados?|localidad(?:es)?)"
)

PALABRAS_FUNCIONALES = (
    r"(?!(?:de|del|al|en|con|por|para|hasta|desde|entre|hacia|sin|sobre|"
    r"tras|según|como|que|y|o|e|u|ni|pero|sino|cuando|donde|mientras)\s)"
)
MODIFICADOR = (
    PALABRAS_FUNCIONALES
    + r"(?!(?:[a-záéíóúñü]+(?:aba|aban|abas|ábamos|aron|amos|emos|imos|ía|ían|"
    r"ías|ió|ieron|iera|iesen|ando|iendo|ó)\s))"
    r"[a-záéíóúñü]+\s+"
)

PATRON_CABEZA = re.compile(
    rf"(?<![\wáéíóúñü])(?P<det>{DETERMINANTES})\s+"
    rf"(?:{MODIFICADOR}){{0,4}}(?P<head>{CABEZAS})\b",
    re.IGNORECASE,
)

PATRON_NOMBRE = re.compile(
    r"\s+(?:de\s+)?(?P<nombre>[A-ZÁÉÍÓÚÑ][\wáéíóúñü]*"
    r"(?:\s+(?:(?:de|del|la|las|los|el)\s+)?[A-ZÁÉÍÓÚÑ][\wáéíóúñü]*)*)"
)


def _lema(cabeza: str) -> str:
    """Reduce un sustantivo plural a la clave singular del diccionario."""
    cabeza = cabeza.lower()
    if cabeza.endswith("es") and cabeza[:-2] in TIPO_CABEZA:
        return cabeza[:-2]
    if cabeza.endswith("s") and cabeza[:-1] in TIPO_CABEZA:
        return cabeza[:-1]
    return cabeza


def cargar_gazetteer(ruta: Path = GAZETTEER) -> list[dict]:
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    lugares = datos.get("lugares")
    if not isinstance(lugares, list):
        raise ValueError(f"{ruta}: falta la lista 'lugares'")
    return [lugar for lugar in lugares if isinstance(lugar, dict) and lugar.get("nombre")]


def _expandir_izquierda(texto: str, inicio: int) -> int:
    """Incluye el determinante y, si existen, hasta dos modificadores.

    No atraviesa preposiciones ni conjunciones: en «del sur de Chile» el span
    empieza en «Chile», no en «del».
    """
    prefijo = re.search(
        rf"(?:{DETERMINANTES})\s+"
        rf"(?:(?:{PALABRAS_FUNCIONALES}[a-záéíóúñü]+\s+){{0,2}})?$",
        texto[:inicio],
        re.IGNORECASE,
    )
    return prefijo.start() if prefijo else inicio


def _quitar_determinante_fusionado(texto: str, inicio: int) -> int:
    """Excluye «del»/«al» del span: el artículo va fusionado con la preposición."""
    for prefijo in ("del ", "al "):
        if texto[inicio : inicio + len(prefijo)].lower() == prefijo:
            return inicio + len(prefijo)
    return inicio


def _candidatos_gazetteer(texto: str, gazetteer: list[dict]) -> list[dict]:
    candidatos: list[dict] = []
    for lugar in gazetteer:
        alias = [a for a in lugar.get("alias") or [] if isinstance(a, str) and a]
        alias.append(str(lugar["nombre"]))
        for forma in sorted(set(alias), key=len, reverse=True):
            patron = re.compile(
                rf"(?<![\wáéíóúñü]){re.escape(forma)}(?![\wáéíóúñü])",
                re.IGNORECASE,
            )
            for coincidencia in patron.finditer(texto):
                inicio = _expandir_izquierda(texto, coincidencia.start())
                inicio = _quitar_determinante_fusionado(texto, inicio)
                candidatos.append(
                    {
                        "start": inicio,
                        "end": coincidencia.end(),
                        "head": coincidencia.group(0),
                        "type": lugar.get("tipo") or "UNKNOWN",
                        "place_class": lugar.get("clase") or "unknown",
                        "geometry_type": lugar.get("geometria") or "point",
                        "named": True,
                        "origen": "gazetteer",
                    }
                )
    return candidatos


def _candidatos_cabeza(texto: str) -> list[dict]:
    candidatos: list[dict] = []
    for coincidencia in PATRON_CABEZA.finditer(texto):
        inicio = _quitar_determinante_fusionado(texto, coincidencia.start())
        fin = coincidencia.end()
        cabeza = coincidencia.group("head")
        nombre = PATRON_NOMBRE.match(texto, fin)
        if nombre:
            fin = nombre.end()
        lema = _lema(cabeza)
        candidatos.append(
            {
                "start": inicio,
                "end": fin,
                "head": cabeza.lower(),
                "type": TIPO_CABEZA.get(lema, "UNKNOWN"),
                "place_class": "unknown",
                "geometry_type": GEOMETRIA_CABEZA.get(lema, "point"),
                "named": bool(nombre),
                "origen": "patron",
            }
        )
    return candidatos


def _seleccionar(candidatos: list[dict]) -> list[dict]:
    """Elimina solapamientos priorizando la mención más larga."""
    ordenados = sorted(
        candidatos, key=lambda c: (-(c["end"] - c["start"]), c["start"])
    )
    aceptados: list[dict] = []
    for candidato in ordenados:
        solapa = any(
            not (
                candidato["end"] <= aceptado["start"]
                or candidato["start"] >= aceptado["end"]
            )
            for aceptado in aceptados
        )
        if not solapa:
            aceptados.append(candidato)
    return sorted(aceptados, key=lambda c: c["start"])


def detectar_entidades(texto: str, gazetteer: list[dict]) -> list[dict]:
    candidatos = _candidatos_gazetteer(texto, gazetteer)
    candidatos.extend(_candidatos_cabeza(texto))
    entidades = _seleccionar(candidatos)
    for indice, entidad in enumerate(entidades, 1):
        fragmento = texto[entidad["start"] : entidad["end"]]
        entidad["id"] = f"ent_{indice:03d}"
        entidad["text"] = fragmento
        entidad["head"] = entidad["head"].strip() or fragmento
        entidad["surface_forms"] = [fragmento]
    return entidades


# ---------------------------------------------------------------------------
# Relaciones espaciales
# ---------------------------------------------------------------------------

PREDICADO_DIRECCION = {
    "norte": "north_of",
    "sur": "south_of",
    "este": "east_of",
    "oriente": "east_of",
    "oeste": "west_of",
    "poniente": "west_of",
    "noreste": "northeast_of",
    "nororiente": "northeast_of",
    "noroeste": "northwest_of",
    "norponiente": "northwest_of",
    "sureste": "southeast_of",
    "sudeste": "southeast_of",
    "suroeste": "southwest_of",
    "sudoeste": "southwest_of",
}

PATRON_DIRECCION = re.compile(
    r"\b(?:al|en\s+el|hacia\s+el|hasta\s+el)\s+"
    r"(?P<dir>norte|sur|este|oriente|oeste|poniente|noreste|nororiente|"
    r"noroeste|norponiente|sureste|sudeste|suroeste|sudoeste)\s+"
    r"(?:de|del|con)\s+",
    re.IGNORECASE,
)

NUMEROS = {
    "un": 1,
    "una": 1,
    "dos": 2,
    "tres": 3,
    "cuatro": 4,
    "cinco": 5,
    "seis": 6,
    "siete": 7,
    "ocho": 8,
    "nueve": 9,
    "diez": 10,
}

PATRON_DISTANCIA = re.compile(
    r"\ba\s+(?P<valor>\d+(?:[.,]\d+)?|un|una|dos|tres|cuatro|cinco|seis|"
    r"siete|ocho|nueve|diez)\s+"
    r"(?P<unidad>kilómetros?|kilometros?|km|millas?|leguas?|días?|dias?)\s+"
    r"(?:de\s+camino\s+)?(?:de|del)\s+",
    re.IGNORECASE,
)

PATRONES_SIMPLES = [
    (re.compile(r"\bcerca\s+de\s+", re.IGNORECASE), "near", "distance"),
    (re.compile(r"\blejos\s+de\s+", re.IGNORECASE), "far_from", "distance"),
    (re.compile(r"\bjunto\s+(?:a|al)\s+", re.IGNORECASE), "adjacent_to", "connectivity"),
    (re.compile(r"\bfrente\s+a\s+", re.IGNORECASE), "facing", "orientation"),
    (re.compile(r"\bdetr[áa]s\s+de\s+", re.IGNORECASE), "behind", "orientation"),
    (re.compile(r"\bdelante\s+de\s+", re.IGNORECASE), "in_front_of", "orientation"),
    (re.compile(r"\bal\s+otro\s+lado\s+(?:de|del)\s+", re.IGNORECASE), "opposite", "orientation"),
    (re.compile(r"\ba\s+orillas?\s+(?:de|del)\s+", re.IGNORECASE), "adjacent_to", "connectivity"),
    (re.compile(r"\bal\s+pie\s+de\s+", re.IGNORECASE), "adjacent_to", "connectivity"),
    (re.compile(r"\ba\s+ambas\s+orillas\s+(?:de|del)\s+", re.IGNORECASE), "adjacent_to", "connectivity"),
    (re.compile(r"\ba\s+lo\s+largo\s+de\s+", re.IGNORECASE), "adjacent_to", "connectivity"),
]

PATRONES_VERBO = [
    (
        re.compile(
            r"\b(?:nace|desemboca|llega|llegó|llegamos|sale|salió|salimos|"
            r"entra|entró|parte|partió|partimos)\s+"
            r"(?:en|a|de|desde|hacia|al|del)\s+",
            re.IGNORECASE,
        ),
        "connected_to",
        "connectivity",
    ),
    (
        re.compile(
            r"\b(?:cruza|cruzaba|cruzó|cruzaron|cruzamos|atraviesa|atravesaba|"
            r"atravesó|atravesaron)\s+",
            re.IGNORECASE,
        ),
        "crosses",
        "connectivity",
    ),
    (
        re.compile(r"\b(?:rodea|rodeaba|rodeó|rodeaban)\s+", re.IGNORECASE),
        "surrounds",
        "topology",
    ),
    (
        re.compile(r"\b(?:bordeaba|bordeó|bordea)\s+", re.IGNORECASE),
        "adjacent_to",
        "connectivity",
    ),
    (
        re.compile(r"\blimita(?:ba|n)?\s+con\s+", re.IGNORECASE),
        "adjacent_to",
        "connectivity",
    ),
]

PATRON_ENTRE = re.compile(r"\bentre\s+", re.IGNORECASE)
PATRON_Y = re.compile(r"\by\b", re.IGNORECASE)


def _antes(entidades: list[dict], posicion: int, ventana: int = 100) -> dict | None:
    candidatos = [
        e
        for e in entidades
        if e["end"] <= posicion and posicion - e["end"] <= ventana
    ]
    return max(candidatos, key=lambda e: e["end"]) if candidatos else None


def _despues(
    entidades: list[dict],
    posicion: int,
    ventana: int = 45,
    tolerancia: int = 0,
) -> dict | None:
    candidatos = [
        e
        for e in entidades
        if e["start"] >= posicion - tolerancia
        and e["start"] - posicion <= ventana
    ]
    if not candidatos:
        return None
    posteriores = [e for e in candidatos if e["start"] >= posicion]
    if posteriores:
        return min(posteriores, key=lambda e: e["start"])
    return max(candidatos, key=lambda e: e["start"])


def _polaridad(texto: str, inicio: int) -> tuple[str, str]:
    ventana = texto[max(0, inicio - 35) : inicio]
    if re.search(r"\b(?:no|nunca|jam[áa]s|sin)\b", ventana, re.IGNORECASE):
        return "negative", "negated"
    return "positive", "asserted"


def _evidencia(texto: str, inicio: int, fin: int) -> dict:
    return {"start": inicio, "end": fin, "text": texto[inicio:fin]}


def _agregar_relacion(
    relaciones: list[dict],
    texto: str,
    fuente: dict,
    objetivo: dict,
    predicado: str,
    categoria: str,
    inicio: int,
    fin: int,
    *,
    valor: float | None = None,
    unidad: str | None = None,
    tipo_distancia: str | None = None,
    objetivos: list[dict] | None = None,
) -> None:
    if fuente["id"] == objetivo["id"]:
        return
    clave = (fuente["id"], objetivo["id"], predicado)
    if any(
        (r["source"], r["target"], r["predicate"]) == clave for r in relaciones
    ):
        return
    polaridad, modalidad = _polaridad(texto, inicio)
    relacion = {
        "id": "",
        "source": fuente["id"],
        "target": objetivo["id"],
        "predicate": predicado,
        "category": categoria,
        "value": valor,
        "unit": unidad,
        "distance_type": tipo_distancia,
        "frame": "absolute",
        "polarity": polaridad,
        "modality": modalidad,
        "explicit": True,
        "evidence": [_evidencia(texto, inicio, fin)],
        "confidence": 0.55,
        "notes": None,
    }
    if objetivos:
        extras = [o["id"] for o in objetivos if o["id"] != objetivo["id"]]
        if extras:
            relacion["targets"] = extras
    relaciones.append(relacion)


def detectar_relaciones(texto: str, entidades: list[dict]) -> list[dict]:
    relaciones: list[dict] = []

    for coincidencia in PATRON_DIRECCION.finditer(texto):
        predicado = PREDICADO_DIRECCION[coincidencia.group("dir").lower()]
        objetivo = _despues(entidades, coincidencia.end(), tolerancia=8)
        if objetivo is None:
            continue
        fuente = _antes(entidades, coincidencia.start())
        if fuente is None:
            fuente = _despues(entidades, objetivo["end"], 90)
        if fuente is None:
            continue
        _agregar_relacion(
            relaciones,
            texto,
            fuente,
            objetivo,
            predicado,
            "direction",
            coincidencia.start(),
            coincidencia.end(),
        )

    for patron, predicado, categoria in PATRONES_SIMPLES:
        for coincidencia in patron.finditer(texto):
            objetivo = _despues(entidades, coincidencia.end(), tolerancia=8)
            if objetivo is None:
                continue
            fuente = _antes(entidades, coincidencia.start())
            if fuente is None:
                continue
            _agregar_relacion(
                relaciones,
                texto,
                fuente,
                objetivo,
                predicado,
                categoria,
                coincidencia.start(),
                coincidencia.end(),
            )

    for coincidencia in PATRON_DISTANCIA.finditer(texto):
        objetivo = _despues(entidades, coincidencia.end(), tolerancia=8)
        if objetivo is None:
            continue
        fuente = _antes(entidades, coincidencia.start())
        if fuente is None:
            continue
        bruto = coincidencia.group("valor").replace(",", ".")
        valor = float(bruto) if re.fullmatch(r"\d+(?:\.\d+)?", bruto) else float(
            NUMEROS[bruto.lower()]
        )
        unidad = coincidencia.group("unidad").lower()
        if unidad.startswith("d"):
            tipo = "travel_time"
        else:
            tipo = "metric"
        _agregar_relacion(
            relaciones,
            texto,
            fuente,
            objetivo,
            "distance_of",
            "distance",
            coincidencia.start(),
            coincidencia.end(),
            valor=valor,
            unidad=unidad,
            tipo_distancia=tipo,
        )

    for patron, predicado, categoria in PATRONES_VERBO:
        for coincidencia in patron.finditer(texto):
            objetivo = _despues(entidades, coincidencia.end(), tolerancia=8)
            if objetivo is None:
                continue
            fuente = _antes(entidades, coincidencia.start())
            if fuente is None:
                continue
            _agregar_relacion(
                relaciones,
                texto,
                fuente,
                objetivo,
                predicado,
                categoria,
                coincidencia.start(),
                coincidencia.end(),
            )

    for coincidencia in PATRON_ENTRE.finditer(texto):
        primero = _despues(entidades, coincidencia.end(), tolerancia=8)
        if primero is None:
            continue
        resto = texto[primero["end"] :]
        enlace = PATRON_Y.search(resto)
        if enlace is None:
            continue
        segundo = _despues(
            entidades, primero["end"] + enlace.end(), tolerancia=8
        )
        if segundo is None or segundo["id"] == primero["id"]:
            continue
        fuente = _antes(entidades, coincidencia.start())
        if fuente is None:
            fuente = _despues(entidades, segundo["end"], 90)
        if fuente is None:
            continue
        _agregar_relacion(
            relaciones,
            texto,
            fuente,
            primero,
            "between",
            "topology",
            coincidencia.start(),
            segundo["end"],
            objetivos=[primero, segundo],
        )

    return relaciones


# ---------------------------------------------------------------------------
# Rutas
# ---------------------------------------------------------------------------

ACCIONES_RUTA = [
    (
        "pass_through",
        re.compile(
            r"\b(?:pasó|pasaron|pasamos|pasa|pasaba|pasaban)\s+por\b",
            re.IGNORECASE,
        ),
    ),
    (
        "depart",
        re.compile(
            r"\b(?:salió|salieron|salimos|sale|salía|salían|partió|partieron|"
            r"partimos|parte|partía|partían|zarpa|zarpó)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "arrive",
        re.compile(
            r"\b(?:llegó|llegaron|llegamos|llega|llegaba|llegaban|arribó|"
            r"arribaron|arribamos|arriba)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "cross",
        re.compile(
            r"\b(?:cruzó|cruzaron|cruzamos|cruza|cruzaba|cruzaban|atravesó|"
            r"atravesaron|atravesamos|atraviesa|atravesaba)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "return",
        re.compile(
            r"\b(?:volvió|volvieron|volvimos|volvía|volvían|regresó|regresaron|"
            r"regresamos|regresaba|regresaban)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "move_towards",
        re.compile(
            r"\b(?:se\s+dirigió|se\s+dirigieron|se\s+dirigía|se\s+dirigían|"
            r"se\s+encaminó|se\s+encaminaron|se\s+encaminaba|se\s+encaminaban|"
            r"avanzó|avanzaron|avanzaba|avanzaban|ascendía|ascendían|ascendió|"
            r"subió|subieron|subía|subían|descendió|descendieron|descendía|"
            r"descendían)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "stop",
        re.compile(
            r"\b(?:se\s+detuvo|se\s+detuvieron|se\s+detenía|se\s+detenían|"
            r"detuvo|detuvieron|se\s+apearon|apearon|se\s+apeó)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "follow",
        re.compile(
            r"\b(?:siguió|siguieron|seguía|seguían)\b", re.IGNORECASE
        ),
    ),
]

PALABRAS_NO_ACTOR = {
    "el",
    "la",
    "los",
    "las",
    "un",
    "una",
    "unos",
    "unas",
    "y",
    "pero",
    "que",
    "cuando",
    "mientras",
    "tras",
    "desde",
    "hasta",
    "en",
    "con",
    "por",
    "para",
    "al",
    "del",
    "como",
    "donde",
    "luego",
    "despues",
    "después",
    "entonces",
    "finalmente",
    "otro",
    "otra",
    "este",
    "esta",
    "estos",
    "estas",
    "aquel",
    "aquella",
    "todo",
    "todos",
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
}

VERBOS_INFINITIVOS = re.compile(
    r"(?:ar|er|ir|ando|iendo|ado|ido|se|ó|ieron|amos|emos|imos)$", re.IGNORECASE
)


def _actor(texto: str, posicion: int, verbo: str, entidades: list[dict]) -> str:
    if re.search(r"(?:mos|amos|emos|imos)\b", verbo, re.IGNORECASE):
        return "protagonista"
    previo = texto[:posicion]
    for coincidencia in re.finditer(
        r"\b[A-ZÁÉÍÓÚÑ][\wáéíóúñü]*(?:\s+[A-ZÁÉÍÓÚÑ][\wáéíóúñü]*)*", previo
    ):
        fragmento = coincidencia.group(0)
        if fragmento.lower() in PALABRAS_NO_ACTOR:
            continue
        if VERBOS_INFINITIVOS.search(fragmento):
            continue
        if any(
            not (
                coincidencia.end() <= entidad["start"]
                or coincidencia.start() >= entidad["end"]
            )
            for entidad in entidades
        ):
            continue
        return fragmento
    for coincidencia in re.finditer(
        r"\b(?:El|La|Los|Las)\s+[a-záéíóúñü]+", previo
    ):
        fragmento = coincidencia.group(0)
        if any(
            not (
                coincidencia.end() <= entidad["start"]
                or coincidencia.start() >= entidad["end"]
            )
            for entidad in entidades
        ):
            continue
        return fragmento
    return "protagonista"


def _medio(texto: str) -> str:
    if re.search(r"\b(?:a\s+pie|andando|caminando)\b", texto, re.IGNORECASE):
        return "walk"
    if re.search(
        r"\b(?:caballo|cabalgando|rocín|rocinante|jumento|asno|mula|bestia)\b",
        texto,
        re.IGNORECASE,
    ):
        return "horse"
    if re.search(
        r"\b(?:navío|navio|barco|vela|nave|barca|embarcación)\b",
        texto,
        re.IGNORECASE,
    ):
        return "ship"
    if re.search(r"\b(?:carro|carreta|coche|vehículo)\b", texto, re.IGNORECASE):
        return "vehicle"
    return "unknown"


def _direccion(texto: str) -> str | None:
    coincidencia = re.search(
        r"\b(norte|sur|este|oeste|oriente|poniente|noreste|noroeste|sureste|"
        r"suroeste|sudeste|sudoeste|nororiente|norponiente)\b",
        texto,
        re.IGNORECASE,
    )
    if not coincidencia:
        return None
    palabra = coincidencia.group(1).lower()
    equivalencias = {
        "norte": "north",
        "sur": "south",
        "este": "east",
        "oeste": "west",
        "oriente": "east",
        "poniente": "west",
        "noreste": "northeast",
        "nororiente": "northeast",
        "noroeste": "northwest",
        "norponiente": "northwest",
        "sureste": "southeast",
        "sudeste": "southeast",
        "suroeste": "southwest",
        "sudoeste": "southwest",
    }
    return equivalencias.get(palabra)


def detectar_rutas(texto: str, entidades: list[dict]) -> list[dict]:
    pasos: list[dict] = []
    vistos: set[tuple[int, int]] = set()
    for accion, patron in ACCIONES_RUTA:
        for coincidencia in patron.finditer(texto):
            clave = (coincidencia.start(), coincidencia.end())
            if clave in vistos:
                continue
            vistos.add(clave)
            objetivo = _despues(entidades, coincidencia.end(), 70)
            if objetivo is None:
                objetivo = _antes(entidades, coincidencia.start(), 45)
            pasos.append(
                {
                    "order": 0,
                    "action": accion,
                    "landmark": objetivo["id"] if objetivo else None,
                    "path": objetivo["id"]
                    if objetivo and objetivo.get("type") == "ROUTE"
                    else None,
                    "explicit": True,
                    "evidence": [
                        _evidencia(texto, coincidencia.start(), coincidencia.end())
                    ],
                    "notes": None,
                    "_inicio": coincidencia.start(),
                    "_verbo": coincidencia.group(0),
                }
            )
    if not pasos:
        return []
    pasos.sort(key=lambda p: p["_inicio"])
    for orden, paso in enumerate(pasos, 1):
        paso["order"] = orden

    primer_verbo = pasos[0]["_verbo"]
    actor = _actor(texto, pasos[0]["_inicio"], primer_verbo, entidades)
    # El origen y el destino deben coincidir con los extremos de la secuencia
    # (invariante A016). Solo se declaran cuando el primer paso es una salida y
    # el último una llegada; si la ruta continúa, el extremo queda indeterminado.
    origen = pasos[0]["landmark"] if pasos[0]["action"] == "depart" else None
    destino = pasos[-1]["landmark"] if pasos[-1]["action"] == "arrive" else None
    for paso in pasos:
        paso.pop("_inicio", None)
        paso.pop("_verbo", None)
    return [
        {
            "id": "route_001",
            "actor": actor,
            "actor_entity": None,
            "steps": pasos,
            "origin": origen,
            "destination": destino,
            "direction": _direccion(texto),
            "distance_total": None,
            "distance_unit": None,
            "means": _medio(texto),
            "confidence": 0.5,
            "notes": None,
        }
    ]


# ---------------------------------------------------------------------------
# Ensamblado del documento v0.2
# ---------------------------------------------------------------------------


def _entidad_schema(entidad: dict) -> dict:
    confianza = 0.8 if entidad.get("origen") == "gazetteer" else 0.6
    return {
        "id": entidad["id"],
        "spans": [
            {
                "start": entidad["start"],
                "end": entidad["end"],
                "kind": "direct",
                "text": entidad["text"],
            }
        ],
        "head": entidad["head"],
        "surface_forms": entidad.get("surface_forms") or [entidad["text"]],
        "type": entidad["type"],
        "subtype": None,
        "place_class": entidad["place_class"],
        "mention_type": "literal",
        "named": bool(entidad["named"]),
        "geometry_type": entidad["geometry_type"],
        "referent": None,
        "position": None,
        "attributes": {},
        "confidence": confianza,
        "notes": None,
    }


def anotar_oracion(fila: dict, gazetteer: list[dict]) -> tuple[dict, dict]:
    doc_id = str(fila.get("doc_id") or fila.get("oracion_id") or "")
    if not doc_id:
        raise ValueError("la oración no tiene doc_id")
    texto = str(fila.get("oracion") or fila.get("texto") or "")

    entidades = detectar_entidades(texto, gazetteer)
    for indice, entidad in enumerate(entidades, 1):
        entidad["id"] = f"ent_{indice:03d}"

    relaciones = detectar_relaciones(texto, entidades)
    for indice, relacion in enumerate(relaciones, 1):
        relacion["id"] = f"rel_{indice:03d}"

    rutas = detectar_rutas(texto, entidades)

    source = source_desde_fila(fila, doc_id)
    documento_json = documento_base(doc_id, source, "b0_reglas")
    documento_json["entities"] = [_entidad_schema(e) for e in entidades]
    documento_json["relations"] = relaciones
    documento_json["routes"] = rutas
    finalizar_documento(documento_json)

    errores = validar(documento_json)
    info = {
        "schema_ok": not errores,
        "errores": errores,
        "entidades": len(entidades),
        "relaciones": len(relaciones),
        "rutas": len(rutas),
        "avisos": [],
    }
    return documento_json, info


def _nombre_archivo(doc_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", doc_id) + ".json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Baseline B0: reglas deterministas y gazetteer"
    )
    parser.add_argument(
        "--oraciones",
        required=True,
        type=Path,
        help="JSONL o CSV con las oraciones de entrada",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=RAIZ / "05_implementacion" / "datos" / "salidas" / "b0",
        help="directorio de salida",
    )
    parser.add_argument(
        "--gazetteer", type=Path, default=GAZETTEER, help="gazetteer de B0"
    )
    parser.add_argument("--limite", type=int, default=None, help="máximo de oraciones")
    parser.add_argument(
        "--sistema", default="b0_reglas", help="nombre del sistema en el resumen"
    )
    args = parser.parse_args(argv)

    filas = cargar_oraciones(args.oraciones)
    if args.limite is not None:
        filas = filas[: args.limite]
    if not filas:
        print("No hay oraciones para anotar.", file=sys.stderr)
        return 2

    gazetteer = cargar_gazetteer(args.gazetteer)
    validacion: dict[str, dict] = {}
    totales = {"entidades": 0, "relaciones": 0, "rutas": 0, "invalidos": 0}

    for fila in filas:
        documento_json, info = anotar_oracion(fila, gazetteer)
        doc_id = documento_json["doc_id"]
        escribir_json(args.salida / _nombre_archivo(doc_id), documento_json)
        validacion[doc_id] = info
        totales["entidades"] += info["entidades"]
        totales["relaciones"] += info["relaciones"]
        totales["rutas"] += info["rutas"]
        if not info["schema_ok"]:
            totales["invalidos"] += 1

    escribir_json(args.salida / "_validacion.json", validacion)
    escribir_json(
        args.salida / "_resumen.json",
        {
            "sistema": args.sistema,
            "oraciones": len(filas),
            "gazetteer": str(args.gazetteer),
            "totales": totales,
            "schema_ok": totales["invalidos"] == 0,
        },
    )

    print(f"Oraciones anotadas: {len(filas)}")
    print(
        "Entidades: {entidades}  Relaciones: {relaciones}  Rutas: {rutas}".format(
            **totales
        )
    )
    print(f"Documentos inválidos: {totales['invalidos']}")
    print(f"Salida: {args.salida}")
    return 0 if totales["invalidos"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())


