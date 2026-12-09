"""Utilidades compartidas por los baselines y el harness.

Incluye carga de oraciones, construcción del documento base v0.2, limpieza de
respuestas JSON y normalización de payloads producidos por un LLM.
"""
from __future__ import annotations

import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[2]
ESQUEMA = RAIZ / "06_corpus" / "esquema" / "spatial-annotation-0.2.json"

TIPOS = {
    "LOCATION", "GPE", "FACILITY", "LANDMARK", "ROUTE", "REGION", "BOUNDARY", "UNKNOWN",
}
CLASES = {"real", "historical", "fictional", "mixed", "unknown"}
MENCIONES = {"literal", "associative", "deictic", "generic"}
GEOMETRIAS = {"point", "line", "polygon"}
CATEGORIAS = {"direction", "topology", "distance", "orientation", "connectivity"}
MARCOS = {"absolute", "relative", "intrinsic"}
POLARIDADES = {"positive", "negative"}
MODALIDADES = {"asserted", "hypothetical", "negated"}
PREDICADOS = {
    "north_of", "south_of", "east_of", "west_of",
    "northeast_of", "northwest_of", "southeast_of", "southwest_of",
    "left_of", "right_of", "in_front_of", "behind", "above", "below",
    "disconnected", "externally_connected", "partially_overlapping", "equal",
    "tangential_proper_part", "non_tangential_proper_part",
    "near", "far_from", "distance_of",
    "parallel_to", "aligned_with", "facing", "opposite", "upstream_of", "downstream_of",
    "connected_to", "crosses", "contains", "adjacent_to", "between", "surrounds",
}
ACCIONES = {
    "depart", "arrive", "cross", "pass_through", "return", "move_towards", "stop", "follow",
}
MEDIOS = {"walk", "horse", "ship", "vehicle", "unknown"}
DIRECCIONES = {
    "north", "south", "east", "west", "northeast", "northwest",
    "southeast", "southwest", "upstream", "downstream", "unknown",
}
GENEROS = {"geographic", "literary", "historical", "fictional", "mixed"}
MARCOS_REFERENCIA = {"absolute", "relative", "intrinsic", "mixed"}
MODOS = {"geographic", "relative", "mixed"}
ESTADOS = {"ok", "no_spatial_content", "error"}

CATEGORIA_DE = {
    "north_of": "direction", "south_of": "direction", "east_of": "direction",
    "west_of": "direction", "northeast_of": "direction", "northwest_of": "direction",
    "southeast_of": "direction", "southwest_of": "direction",
    "left_of": "direction", "right_of": "direction",
    "in_front_of": "orientation", "behind": "orientation", "above": "orientation",
    "below": "orientation", "parallel_to": "orientation", "aligned_with": "orientation",
    "facing": "orientation", "opposite": "orientation", "upstream_of": "orientation",
    "downstream_of": "orientation",
    "disconnected": "topology", "externally_connected": "topology",
    "partially_overlapping": "topology", "equal": "topology",
    "tangential_proper_part": "topology", "non_tangential_proper_part": "topology",
    "between": "topology", "surrounds": "topology",
    "near": "distance", "far_from": "distance", "distance_of": "distance",
    "connected_to": "connectivity", "crosses": "connectivity",
    "contains": "connectivity", "adjacent_to": "connectivity",
}

# Pistas léxicas para realinear la evidencia de una relación. Solo se usan
# cuando el fragmento declarado por el modelo no contiene ya la pista.
PISTAS_PREDICADO: dict[str, str] = {
    "north_of": r"(?:al\s+|del\s+|de\s+|en\s+|hacia\s+)?norte\b",
    "south_of": r"(?:al\s+|del\s+|de\s+|en\s+|hacia\s+)?sur\b",
    "east_of": r"(?:al\s+|del\s+|de\s+|en\s+|hacia\s+)?(?:este|oriente)\b",
    "west_of": r"(?:al\s+|del\s+|de\s+|en\s+|hacia\s+)?(?:oeste|poniente)\b",
    "northeast_of": r"(?:al\s+|del\s+|de\s+|en\s+)?(?:noreste|nororiente)\b",
    "northwest_of": r"(?:al\s+|del\s+|de\s+|en\s+)?(?:noroeste|noroccidente)\b",
    "southeast_of": r"(?:al\s+|del\s+|de\s+|en\s+)?(?:sureste|suroriente)\b",
    "southwest_of": r"(?:al\s+|del\s+|de\s+|en\s+)?(?:suroeste|surponiente)\b",
    "left_of": r"(?:a\s+la\s+)?izquierda\b",
    "right_of": r"(?:a\s+la\s+)?derecha\b",
    "in_front_of": r"(?:delante|enfrente|frente)\s+(?:de|a)\b",
    "behind": r"(?:detrás|atrás)\s+de\b",
    "above": r"(?:encima|sobre)\b",
    "below": r"(?:debajo|bajo)\b",
    "parallel_to": r"paralel[oa]\s+a\b",
    "aligned_with": r"alinead[oa]\s+con\b",
    "facing": r"(?:frente\s+a|mirando\s+hacia)\b",
    "opposite": r"(?:enfrente\s+de|opuesto\s+a|al\s+otro\s+lado)\b",
    "upstream_of": r"aguas\s+arriba\b",
    "downstream_of": r"aguas\s+abajo\b",
    "between": r"\bentre\b",
    "contains": r"(?:contiene|dentro\s+de|en\s+el\s+interior\s+de)\b",
    "surrounds": r"(?:rodea|alrededor\s+de)\b",
    "near": r"(?:cerca\s+de|junto\s+a|pr[oó]xim[oa]\s+a)\b",
    "far_from": r"lejos\s+de\b",
    "distance_of": r"\d+(?:[.,]\d+)?\s*(?:km|kil[oó]metros?|m|metros?|millas?|leguas?|horas?|d[ií]as?)\b",
    "crosses": r"(?:cruza|cruz[oó]|cruzan|atraviesa|atraves[oó]|atraviesan|pasa\s+por|pas[oó]\s+por)\b",
    "adjacent_to": r"(?:junto\s+a|al\s+lado\s+de(?:l)?\b|al\s+otro\s+lado\s+de(?:l)?\b|linda\s+con)\b",
    "connected_to": r"(?:conecta|conectad[oa]|une|unid[oa]|lleva\s+a|desemboca\s+en)\b",
    "partially_overlapping": r"(?:se\s+superpone|solapa)\b",
    "equal": r"(?:coincide|es\s+el\s+mismo)\b",
    "disconnected": r"(?:desconectad|separad)[oa]s?\b",
    "externally_connected": r"conectad[oa]\s+por\s+el\s+exterior\b",
    "tangential_proper_part": r"(?:parte\s+de|forma\s+parte)\b",
    "non_tangential_proper_part": r"(?:parte\s+de|forma\s+parte)\b",
}

# Pistas léxicas para realinear la evidencia de un paso de ruta.
PISTAS_ACCION: dict[str, str] = {
    "depart": r"(?:sali[oó]|parti[oó]|sale|parte)\s+de\b",
    "arrive": r"(?:lleg[oó]|llega|arrib[oó]|arriba|alcanz[oó])\s+a\b",
    "cross": r"(?:cruz[oó]|cruza|cruzan|atraves[oó]|atraviesa)\b",
    "pass_through": r"(?:pas[oó]|pasa)\s+por\b",
    "return": r"(?:volvi[oó]|vuelve|regres[oó]|regresa)\s+a\b",
    "move_towards": r"(?:se\s+dirigi[oó]|se\s+dirige|fue|va|corri[oó]|corre|camin[oó]|camina)\s+hacia\b|\bsigui[oó]\b|\bsigue\b",
    "stop": r"(?:se\s+detuvo|se\s+detiene|par[oó]|para)\b",
    "follow": r"(?:sigui[oó]|sigue|persigui[oó])\b",
}

DETERMINANTES = {
    "el", "la", "los", "las", "un", "una", "unos", "unas",
    "este", "esta", "estos", "estas", "aquel", "aquella", "aquellos", "aquellas",
}


# ---------------------------------------------------------------------------
# Entrada y salida
# ---------------------------------------------------------------------------


def cargar_json(ruta: Path) -> Any:
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def escribir_json(ruta: Path, datos: Any) -> None:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def cargar_oraciones(ruta: Path) -> list[dict]:
    """Carga oraciones desde JSONL o CSV y normaliza `oracion`/`texto`."""
    ruta = Path(ruta)
    if ruta.suffix.lower() == ".jsonl":
        filas = [
            json.loads(linea)
            for linea in ruta.read_text(encoding="utf-8").splitlines()
            if linea.strip()
        ]
    elif ruta.suffix.lower() == ".csv":
        with ruta.open(encoding="utf-8-sig", newline="") as archivo:
            filas = list(csv.DictReader(archivo))
    else:
        raise ValueError("las oraciones deben ser .jsonl o .csv")
    for fila in filas:
        if not fila.get("oracion") and fila.get("texto"):
            fila["oracion"] = fila["texto"]
        if not fila.get("texto") and fila.get("oracion"):
            fila["texto"] = fila["oracion"]
        if not fila.get("doc_id"):
            fila["doc_id"] = fila.get("oracion_id")
    return filas


def _entero(valor: Any) -> int | None:
    if valor in (None, "", "None"):
        return None
    try:
        return int(valor)
    except (TypeError, ValueError):
        return None


def _texto(valor: Any) -> str | None:
    return None if valor in (None, "") else str(valor)


def _enum(valor: Any, permitidos: set[str], defecto: str) -> str:
    return valor if valor in permitidos else defecto


def source_desde_fila(fila: dict, doc_id: str) -> dict:
    """Construye el bloque `source` a partir de una fila de oraciones."""
    existente = fila.get("source")
    if isinstance(existente, dict):
        base = dict(existente)
    else:
        base = {}
    base.setdefault("text_id", fila.get("text_id") or doc_id)
    base.setdefault("title", _texto(fila.get("titulo")))
    base.setdefault("author", _texto(fila.get("autor")))
    base.setdefault("year", _entero(fila.get("anio")))
    base.setdefault("language", "es")
    base.setdefault("genre", _enum(fila.get("genero"), GENEROS, "mixed"))
    base.setdefault(
        "reference_frame",
        _enum(fila.get("marco_referencia"), MARCOS_REFERENCIA, "absolute"),
    )
    base.setdefault(
        "spatial_mode", _enum(fila.get("modo_espacial"), MODOS, "geographic")
    )
    base.setdefault("license", _texto(fila.get("licencia")))
    base.setdefault("url", _texto(fila.get("url")))
    base["language"] = "es"
    return base


def documento_base(
    doc_id: str,
    source: dict,
    extractor: str,
    modelo: str | None = None,
) -> dict:
    ahora = (
        datetime.now(timezone.utc)
        .replace(microsecond=0)
        .isoformat()
        .replace("+00:00", "Z")
    )
    return {
        "schema_version": "0.2",
        "doc_id": doc_id,
        "source": source,
        "status": "no_spatial_content",
        "entities": [],
        "relations": [],
        "routes": [],
        "events": [],
        "uncertainty": {"level": "unknown", "sources": [], "notes": None},
        "metadata": {
            "annotator": extractor,
            "extractor": extractor,
            "model": modelo,
            "timestamp": ahora,
            "iteration": 0,
            "warnings": [],
            "history_ref": None,
        },
    }


def estado_documento(documento: dict) -> str:
    """Deriva el estado del documento a partir de su contenido.

    `error` es pegajoso: si el documento ya está marcado como error, se
    conserva, porque indica que la extracción falló y el contenido no es
    fiable. En los demás casos, el estado depende de si hay algún elemento
    espacial.
    """
    if documento.get("status") == "error":
        return "error"
    if (
        documento.get("entities")
        or documento.get("relations")
        or documento.get("routes")
    ):
        return "ok"
    return "no_spatial_content"


def finalizar_documento(documento: dict) -> dict:
    """Fija `status` según el contenido final del documento."""
    documento["status"] = estado_documento(documento)
    return documento


# ---------------------------------------------------------------------------
# Validación y limpieza de JSON
# ---------------------------------------------------------------------------


def cargar_validador(esquema: Path = ESQUEMA):
    from jsonschema import Draft202012Validator, FormatChecker

    return Draft202012Validator(
        cargar_json(esquema), format_checker=FormatChecker()
    )


def validar(documento_json: dict, validador=None) -> list[str]:
    validador = validador or cargar_validador()
    errores = sorted(validador.iter_errors(documento_json), key=lambda e: list(e.path))
    return [f"{e.json_path}: {e.message}" for e in errores]


def limpiar_json(texto: str) -> dict:
    """Extrae el primer objeto JSON de una respuesta, con o sin cercas Markdown."""
    limpio = texto.strip()
    if limpio.startswith("```"):
        lineas = limpio.splitlines()
        if lineas and lineas[0].strip().startswith("```"):
            lineas = lineas[1:]
        if lineas and lineas[-1].strip().startswith("```"):
            lineas = lineas[:-1]
        limpio = "\n".join(lineas).strip()
    inicio = limpio.find("{")
    if inicio == -1:
        raise ValueError("la respuesta no contiene un objeto JSON")
    profundidad = 0
    en_cadena = False
    escape = False
    for i in range(inicio, len(limpio)):
        caracter = limpio[i]
        if en_cadena:
            if escape:
                escape = False
            elif caracter == "\\":
                escape = True
            elif caracter == '"':
                en_cadena = False
        else:
            if caracter == '"':
                en_cadena = True
            elif caracter == "{":
                profundidad += 1
            elif caracter == "}":
                profundidad -= 1
                if profundidad == 0:
                    datos = json.loads(limpio[inicio : i + 1])
                    if not isinstance(datos, dict):
                        raise ValueError("el JSON no es un objeto")
                    return datos
    raise ValueError("el objeto JSON está incompleto")


# ---------------------------------------------------------------------------
# Normalización de payloads
# ---------------------------------------------------------------------------


def _clamp(valor: Any, defecto: float = 0.5) -> float:
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return defecto
    return max(0.0, min(1.0, numero))


def _buscar_mencion(
    texto: str, aguja: str, cerca_de: int | None = None
) -> tuple[int, int] | None:
    """Busca una mención literal y devuelve el span más cercano a `cerca_de`."""
    aguja = aguja.strip()
    if not aguja:
        return None
    posiciones: list[tuple[int, int]] = []
    inicio = 0
    while True:
        encontrado = texto.find(aguja, inicio)
        if encontrado < 0:
            break
        posiciones.append((encontrado, encontrado + len(aguja)))
        inicio = encontrado + 1
    if not posiciones:
        bajo = texto.casefold()
        aguja_baja = aguja.casefold()
        inicio = 0
        while True:
            encontrado = bajo.find(aguja_baja, inicio)
            if encontrado < 0:
                break
            posiciones.append((encontrado, encontrado + len(aguja)))
            inicio = encontrado + 1
    if not posiciones:
        return None
    if cerca_de is None:
        return posiciones[0]
    return min(posiciones, key=lambda pos: abs(pos[0] - cerca_de))


def _buscar_pista(
    texto: str, patron: str, cerca_de: int | None = None
) -> tuple[int, int] | None:
    """Busca la pista léxica de un predicado o acción y devuelve su span."""
    coincidencias = list(re.finditer(patron, texto, re.IGNORECASE))
    if not coincidencias:
        return None
    if cerca_de is None:
        elegida = coincidencias[0]
    else:
        elegida = min(coincidencias, key=lambda m: abs(m.start() - cerca_de))
    return elegida.start(), elegida.end()


def _ampliar_determinante(texto: str, inicio: int) -> int:
    """Incluye un determinante independiente inmediatamente anterior."""
    if inicio <= 0:
        return inicio
    coincidencia = re.search(r"(\w+)\s+$", texto[:inicio])
    if coincidencia and coincidencia.group(1).casefold() in DETERMINANTES:
        return coincidencia.start(1)
    return inicio


def _mencion_valida(fragmento: str, pistas: list[str]) -> bool:
    """Indica si el fragmento ya es una mención completa de alguna pista."""
    texto = fragmento.strip().casefold()
    for pista in pistas:
        pista = pista.strip().casefold()
        if not pista:
            continue
        if texto == pista:
            return True
        if any(texto == f"{det} {pista}" for det in DETERMINANTES):
            return True
    return False


def _mejor_mencion(
    texto: str, pistas: list[str], cerca_de: int | None = None
) -> tuple[int, int] | None:
    """Busca la pista más específica; ante empate, la más cercana al offset."""
    for pista in sorted(pistas, key=len, reverse=True):
        encontrado = _buscar_mencion(texto, pista, cerca_de=cerca_de)
        if encontrado:
            return encontrado
    return None


def _extender_hasta_ancla(
    texto: str, inicio: int, fin: int, ancla: tuple[int, int] | None
) -> tuple[int, int]:
    """Extiende la evidencia hasta el argumento ancla si el tramo es contiguo.

    Solo se extiende cuando el ancla empieza después de la evidencia, la
    separación es corta y no hay puntuación de cierre en medio. Así
    «Al este d» pasa a «Al este de la villa», pero no se arrastra una
    oración completa.
    """
    if not ancla:
        return inicio, fin
    inicio_ancla, fin_ancla = ancla
    separacion = inicio_ancla - fin
    if separacion < 0 or separacion > 30:
        return inicio, fin
    if re.search(r"[.;:!?]", texto[fin:inicio_ancla]):
        return inicio, fin
    return inicio, fin_ancla


def _completar_palabra(texto: str, inicio: int, fin: int) -> tuple[int, int]:
    """Extiende el final del span hasta el límite de la palabra truncada."""
    while fin < len(texto) and texto[fin].isalnum():
        fin += 1
    return inicio, fin


def _spans(
    bruto: Any,
    texto: str | None,
    avisos: list[str],
    *,
    pistas: list[str] | None = None,
    patron: str | None = None,
    ancla: tuple[int, int] | None = None,
) -> list[dict]:
    if not isinstance(bruto, list):
        return []
    spans: list[dict] = []
    for span in bruto:
        if not isinstance(span, dict):
            continue
        inicio, fin = span.get("start"), span.get("end")
        if not isinstance(inicio, int) or not isinstance(fin, int):
            avisos.append("span con offsets no enteros")
            continue
        if not (0 <= inicio < fin):
            avisos.append(f"span con offsets inválidos ({inicio}, {fin})")
            continue
        if texto is not None and fin > len(texto):
            avisos.append(f"span fuera del texto ({inicio}, {fin})")
            continue

        if texto is not None:
            fragmento = texto[inicio:fin]
            nuevo: tuple[int, int] | None = None

            if pistas:
                if not _mencion_valida(fragmento, pistas):
                    nuevo = _mejor_mencion(texto, pistas, cerca_de=inicio)
            elif patron:
                if not re.search(patron, fragmento, re.IGNORECASE):
                    nuevo = _buscar_pista(texto, patron, cerca_de=inicio)
                    if nuevo:
                        nuevo = _extender_hasta_ancla(texto, nuevo[0], nuevo[1], ancla)
                    elif ancla and fin < len(texto) and texto[fin].isalnum():
                        completo = _completar_palabra(texto, inicio, fin)
                        nuevo = _extender_hasta_ancla(texto, completo[0], completo[1], ancla)
                elif ancla:
                    extendido = _extender_hasta_ancla(texto, inicio, fin, ancla)
                    if extendido != (inicio, fin):
                        nuevo = extendido

            if nuevo:
                avisos.append(
                    f"span realineado de ({inicio}, {fin}) a ({nuevo[0]}, {nuevo[1]})"
                )
                inicio, fin = nuevo

            if pistas:
                ampliado = _ampliar_determinante(texto, inicio)
                if ampliado != inicio:
                    inicio = ampliado

        normalizado = {
            "start": inicio,
            "end": fin,
            "kind": _enum(span.get("kind"), {"direct", "supporting", "inferred"}, "direct"),
        }
        if texto is not None:
            fragmento = texto[inicio:fin]
            if span.get("text") not in (None, fragmento):
                avisos.append(f"texto del span corregido en ({inicio}, {fin})")
            normalizado["text"] = fragmento
        elif isinstance(span.get("text"), str):
            normalizado["text"] = span["text"]
        spans.append(normalizado)
    return spans


def _ids_entidades(
    entidades_brutas: list[Any], avisos: list[str]
) -> tuple[list[str], dict[str, str]]:
    """Asigna IDs `ent_NNN` únicos y devuelve el mapa de IDs originales."""
    usados: set[str] = set()
    asignados: list[str] = []
    mapa: dict[str, str] = {}
    siguiente = 1
    for bruto in entidades_brutas:
        original = str(bruto.get("id") or "") if isinstance(bruto, dict) else ""
        valido = bool(re.fullmatch(r"ent_[0-9]{3,}", original)) and original not in usados
        if valido:
            nuevo = original
        else:
            while f"ent_{siguiente:03d}" in usados:
                siguiente += 1
            nuevo = f"ent_{siguiente:03d}"
            if original:
                avisos.append(f"ID de entidad reasignado: {original} -> {nuevo}")
        usados.add(nuevo)
        asignados.append(nuevo)
        if original and original not in mapa:
            mapa[original] = nuevo
        siguiente += 1
    return asignados, mapa


def normalizar_payload(
    payload: dict,
    *,
    doc_id: str,
    source: dict,
    extractor: str,
    modelo: str | None = None,
    texto: str | None = None,
) -> tuple[dict, dict]:
    """Convierte un payload de LLM en un documento v0.2 válido.

    Devuelve `(documento, info)`. `info["schema_ok"]` es falso si hubo que
    descartar elementos estructurales (entidades, relaciones, rutas o pasos),
    aunque el documento final valide contra el esquema.
    """
    avisos: list[str] = []
    descartes: list[str] = []

    entidades_brutas = payload.get("entities", [])
    if not isinstance(entidades_brutas, list):
        entidades_brutas = []
        descartes.append("entities no es una lista")
    ids, mapa_ids = _ids_entidades(entidades_brutas, avisos)

    entidades: list[dict] = []
    for bruto, nuevo_id in zip(entidades_brutas, ids):
        if not isinstance(bruto, dict):
            descartes.append("entidad no es un objeto")
            continue
        pistas = [
            str(forma)
            for forma in bruto.get("surface_forms") or []
            if isinstance(forma, str)
        ]
        if isinstance(bruto.get("head"), str):
            pistas.append(bruto["head"])
        atributos = bruto.get("attributes")
        if isinstance(atributos, dict):
            for clave in ("name", "nombre"):
                valor = atributos.get(clave)
                if isinstance(valor, str) and valor.strip():
                    pistas.append(f"{bruto.get('head') or ''} {valor}".strip())
        spans = _spans(bruto.get("spans"), texto, avisos, pistas=pistas)
        if not spans:
            descartes.append(f"entidad {nuevo_id} sin spans válidos")
            continue
        head = str(bruto.get("head") or spans[0].get("text") or "entidad").strip()
        if not head:
            head = "entidad"
        entidades.append(
            {
                "id": nuevo_id,
                "spans": spans,
                "head": head,
                "surface_forms": [
                    s for s in bruto.get("surface_forms") or [] if isinstance(s, str)
                ]
                or [head],
                "type": _enum(bruto.get("type"), TIPOS, "UNKNOWN"),
                "subtype": _texto(bruto.get("subtype")),
                "place_class": _enum(bruto.get("place_class"), CLASES, "unknown"),
                "mention_type": _enum(bruto.get("mention_type"), MENCIONES, "literal"),
                "named": bool(bruto.get("named", head[:1].isupper())),
                "geometry_type": _enum(bruto.get("geometry_type"), GEOMETRIAS, "point"),
                "referent": _texto(bruto.get("referent")),
                "position": None,
                "attributes": bruto.get("attributes")
                if isinstance(bruto.get("attributes"), dict)
                else {},
                "confidence": _clamp(bruto.get("confidence")),
                "notes": _texto(bruto.get("notes")),
            }
        )
    ids_validos = {e["id"] for e in entidades}
    spans_por_id = {e["id"]: e["spans"] for e in entidades}

    relaciones_brutas = payload.get("relations", [])
    if not isinstance(relaciones_brutas, list):
        relaciones_brutas = []
        descartes.append("relations no es una lista")
    ids_relacion: list[str] = []
    usados_rel: set[str] = set()
    siguiente_rel = 1
    for bruto in relaciones_brutas:
        original = str(bruto.get("id") or "") if isinstance(bruto, dict) else ""
        if re.fullmatch(r"rel_[0-9]{3,}", original) and original not in usados_rel:
            nuevo = original
        else:
            while f"rel_{siguiente_rel:03d}" in usados_rel:
                siguiente_rel += 1
            nuevo = f"rel_{siguiente_rel:03d}"
        usados_rel.add(nuevo)
        ids_relacion.append(nuevo)
        siguiente_rel += 1

    relaciones: list[dict] = []
    for bruto, nuevo_id in zip(relaciones_brutas, ids_relacion):
        if not isinstance(bruto, dict):
            descartes.append("relación no es un objeto")
            continue
        source_id = mapa_ids.get(str(bruto.get("source") or ""))
        target_id = mapa_ids.get(str(bruto.get("target") or ""))
        if source_id not in ids_validos or target_id not in ids_validos:
            descartes.append(f"relación {nuevo_id} con entidad inexistente")
            continue
        predicado = _enum(bruto.get("predicate"), PREDICADOS, "")
        if not predicado:
            descartes.append(f"relación {nuevo_id} con predicado inválido")
            continue
        spans_target = spans_por_id.get(target_id) or []
        ancla = (
            (spans_target[0]["start"], spans_target[0]["end"])
            if spans_target
            else None
        )
        evidencia = _spans(
            bruto.get("evidence"),
            texto,
            avisos,
            patron=PISTAS_PREDICADO.get(predicado),
            ancla=ancla,
        )
        if not evidencia:
            descartes.append(f"relación {nuevo_id} sin evidencia")
            continue
        explicit = bool(bruto.get("explicit", True))
        derived = [
            str(x)
            for x in bruto.get("derived_from") or []
            if str(x) in usados_rel
        ]
        if not explicit and not derived:
            avisos.append(f"relación {nuevo_id} marcada como inferida sin premisas; se marca explícita")
            explicit = True
        distance_type = bruto.get("distance_type")
        if predicado == "distance_of":
            if (
                not isinstance(bruto.get("value"), (int, float))
                or not _texto(bruto.get("unit"))
                or distance_type not in {"metric", "travel_time"}
            ):
                descartes.append(f"relación {nuevo_id} distance_of incompleta")
                continue
        targets = []
        for objetivo in bruto.get("targets") or []:
            mapeado = mapa_ids.get(str(objetivo))
            if mapeado in ids_validos and mapeado not in targets:
                targets.append(mapeado)
        if predicado == "between" and not targets:
            descartes.append(f"relación {nuevo_id} between sin targets")
            continue
        relacion = {
            "id": nuevo_id,
            "source": source_id,
            "target": target_id,
            "predicate": predicado,
            "category": _enum(
                bruto.get("category"), CATEGORIAS, CATEGORIA_DE.get(predicado, "connectivity")
            ),
            "value": bruto.get("value") if isinstance(bruto.get("value"), (int, float)) else None,
            "unit": _texto(bruto.get("unit")),
            "distance_type": distance_type if distance_type in {"metric", "travel_time"} else None,
            "frame": _enum(bruto.get("frame"), MARCOS, "absolute"),
            "polarity": _enum(bruto.get("polarity"), POLARIDADES, "positive"),
            "modality": _enum(bruto.get("modality"), MODALIDADES, "asserted"),
            "explicit": explicit,
            "evidence": evidencia,
            "confidence": _clamp(bruto.get("confidence")),
            "notes": _texto(bruto.get("notes")),
        }
        if targets:
            relacion["targets"] = targets
        if derived:
            relacion["derived_from"] = derived
        relaciones.append(relacion)

    rutas_brutas = payload.get("routes", [])
    if not isinstance(rutas_brutas, list):
        rutas_brutas = []
        descartes.append("routes no es una lista")
    rutas: list[dict] = []
    for indice, bruto in enumerate(rutas_brutas, 1):
        if not isinstance(bruto, dict):
            descartes.append("ruta no es un objeto")
            continue
        pasos: list[dict] = []
        for paso in bruto.get("steps") or []:
            if not isinstance(paso, dict):
                descartes.append("paso de ruta no es un objeto")
                continue
            accion = _enum(paso.get("action"), ACCIONES, "")
            if not accion:
                descartes.append("paso de ruta con acción inválida")
                continue
            landmark = mapa_ids.get(str(paso.get("landmark") or ""))
            path = mapa_ids.get(str(paso.get("path") or ""))
            spans_ancla = spans_por_id.get(landmark or "") or spans_por_id.get(path or "")
            ancla = (
                (spans_ancla[0]["start"], spans_ancla[0]["end"])
                if spans_ancla
                else None
            )
            evidencia = _spans(
                paso.get("evidence"),
                texto,
                avisos,
                patron=PISTAS_ACCION.get(accion),
                ancla=ancla,
            )
            if not evidencia:
                descartes.append("paso de ruta sin evidencia")
                continue
            pasos.append(
                {
                    "order": len(pasos) + 1,
                    "action": accion,
                    "landmark": landmark if landmark in ids_validos else None,
                    "path": path if path in ids_validos else None,
                    "explicit": bool(paso.get("explicit", True)),
                    "evidence": evidencia,
                    "notes": _texto(paso.get("notes")),
                }
            )
        if not pasos:
            descartes.append(f"ruta {indice} sin pasos válidos")
            continue
        origin = mapa_ids.get(str(bruto.get("origin") or ""))
        destination = mapa_ids.get(str(bruto.get("destination") or ""))
        rutas.append(
            {
                "id": f"route_{indice:03d}",
                "actor": str(bruto.get("actor") or "protagonista"),
                "actor_entity": mapa_ids.get(str(bruto.get("actor_entity") or "")) or None,
                "steps": pasos,
                "origin": origin if origin in ids_validos else None,
                "destination": destination if destination in ids_validos else None,
                "direction": _enum(bruto.get("direction"), DIRECCIONES, "unknown")
                if bruto.get("direction") is not None
                else None,
                "distance_total": bruto.get("distance_total")
                if isinstance(bruto.get("distance_total"), (int, float))
                else None,
                "distance_unit": _texto(bruto.get("distance_unit")),
                "means": _enum(bruto.get("means"), MEDIOS, "unknown"),
                "confidence": _clamp(bruto.get("confidence")),
                "notes": _texto(bruto.get("notes")),
            }
        )

    if payload.get("events"):
        avisos.append("los eventos no se normalizan en esta versión; se descartan")

    documento_json = documento_base(doc_id, source, extractor, modelo)
    documento_json["entities"] = entidades
    documento_json["relations"] = relaciones
    documento_json["routes"] = rutas
    documento_json["metadata"]["warnings"] = avisos
    finalizar_documento(documento_json)

    errores = validar(documento_json)
    info = {
        "schema_ok": not errores and not descartes,
        "errores": errores,
        "descartes": descartes,
        "avisos": avisos,
        "entidades": len(entidades),
        "relaciones": len(relaciones),
        "rutas": len(rutas),
    }
    return documento_json, info
