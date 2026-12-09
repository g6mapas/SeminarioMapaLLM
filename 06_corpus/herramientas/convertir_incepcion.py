"""Convierte entre WebAnno TSV 3.3 (exportado por INCEpTION) y el JSON del esquema v0.2.

Subcomandos:
  tsv-a-json   Lee los .tsv exportados por INCEpTION y escribe un .json por documento.
  json-a-tsv   Genera un .tsv importable en INCEpTION a partir de un .json y su texto.

Puntos clave del formato WebAnno TSV 3.3 (ver documentación de INCEpTION):
  - Cabeceras: #FORMAT, #T_SP (capas de span), #T_RL (capas de relación).
  - Cuerpo: #Text=... y filas `oracion-token<TAB>inicio-fin<TAB>texto<TAB>columnas...`.
  - Los offsets del TSV están en unidades UTF-16; el JSON usa code points Unicode.
  - Un `_` en una columna significa "sin anotación"; un `*` significa "anotación sin valor".
  - Las anotaciones apiladas se separan con `|` y llevan un ID de desambiguación `[N]`.
  - Las anotaciones de span que cubren varios tokens llevan siempre un ID de desambiguación.
  - Las relaciones se escriben en la fila de la anotación destino y la columna BT_
    contiene la unidad de la anotación origen, con la forma `unidad[origen_destino]`.
  - Los caracteres reservados se escapan con barra invertida: \\ [ ] | _ -> ; * y los
    controles \\t \\n.

Uso:
  python convertir_incepcion.py tsv-a-json --entrada DIR --salida DIR \
      --oraciones 06_corpus/piloto/oraciones_piloto.jsonl --anotador A
  python convertir_incepcion.py json-a-tsv --entrada DIR --salida DIR \
      --textos 06_corpus/piloto/documentos
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

PREFIJO = "webanno.custom."

# Orden de features por capa. Debe coincidir con `configuracion_incepcion.md`.
CAPAS_SPAN: dict[str, list[str]] = {
    "entity": [
        "type", "subtype", "place_class", "mention_type", "named",
        "geometry_type", "referent", "head", "confidence", "notes",
    ],
    "spatial_relation": [
        "predicate", "category", "frame", "polarity", "modality", "explicit",
        "value", "unit", "distance_type", "confidence", "notes",
    ],
    "route": [
        "actor", "actor_entity", "origin", "destination", "direction",
        "distance_total", "distance_unit", "means", "confidence", "notes",
    ],
    "route_step": ["order", "action", "explicit", "confidence", "notes"],
}

# capa de relación -> (capa origen, capa destino)
CAPAS_REL: dict[str, tuple[str, str]] = {
    "role_source": ("spatial_relation", "entity"),
    "role_target": ("spatial_relation", "entity"),
    "role_target_2": ("spatial_relation", "entity"),
    "has_step": ("route", "route_step"),
    "step_landmark": ("route_step", "entity"),
    "step_path": ("route_step", "entity"),
}

TIPOS_ENTIDAD = {"LOCATION", "GPE", "FACILITY", "LANDMARK", "ROUTE", "REGION", "BOUNDARY", "UNKNOWN"}
CLASES_LUGAR = {"real", "historical", "fictional", "mixed", "unknown"}
TIPOS_MENCION = {"literal", "associative", "deictic", "generic"}
GEOMETRIAS = {"point", "line", "polygon"}
CATEGORIAS = {"direction", "topology", "distance", "orientation", "connectivity"}
MARCOS = {"absolute", "relative", "intrinsic"}
POLARIDADES = {"positive", "negative"}
MODALIDADES = {"asserted", "hypothetical", "negated"}
TIPOS_DISTANCIA = {"metric", "travel_time", "qualitative"}
ACCIONES = {"depart", "arrive", "cross", "pass_through", "return", "move_towards", "stop", "follow"}
MEDIOS = {"walk", "horse", "ship", "vehicle", "unknown"}
DIRECCIONES = {
    "north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest",
    "upstream", "downstream", "unknown",
}

RESERVADOS_ESCAPE = {
    "\\": "\\\\", "[": "\\[", "]": "\\]", "|": "\\|", "_": "\\_",
    "->": "\\->", ";": "\\;", "\t": "\\t", "\n": "\\n", "*": "\\*",
}
ESCAPE_RE = re.compile(r"\\|\[|\]|\||_|->|;|\t|\n|\*")
UNESCAPE_RE = re.compile(r"\\\\|\\\[|\\\]|\\\||\\_|\\->|\\;|\\t|\\n|\\\*")
UNESCAPE_MAP = {
    "\\\\": "\\", "\\[": "[", "\\]": "]", "\\|": "|", "\\_": "_",
    "\\->": "->", "\\;": ";", "\\t": "\t", "\\n": "\n", "\\*": "*",
}

TEXTO_UNESCAPE_RE = re.compile(r"\\(.)", re.S)


# ---------------------------------------------------------------------------
# Escapado
# ---------------------------------------------------------------------------

def escapar_valor(valor: str) -> str:
    return ESCAPE_RE.sub(lambda m: RESERVADOS_ESCAPE[m.group(0)], valor)


def desescapar_valor(valor: str) -> str:
    return UNESCAPE_RE.sub(lambda m: UNESCAPE_MAP[m.group(0)], valor)


def escapar_texto(texto: str) -> str:
    def rep(m: re.Match) -> str:
        c = m.group(1)
        return {
            "\t": "\\t", "\n": "\\n", "\f": "\\f", "\r": "\\r", "\b": "\\b", "\\": "\\\\",
        }.get(c, "\\" + c)

    return re.sub(r"[\x00-\x08\x0e-\x1f\t\n\f\r\b\\]", rep, texto)


def desescapar_texto(texto: str) -> str:
    def rep(m: re.Match) -> str:
        c = m.group(1)
        if c == "t":
            return "\t"
        if c == "n":
            return "\n"
        if c == "f":
            return "\f"
        if c == "r":
            return "\r"
        if c == "b":
            return "\b"
        if c == "\\":
            return "\\"
        if 0 <= ord(c) <= 7 or 14 <= ord(c) <= 31:
            return c
        return "\\" + c

    return TEXTO_UNESCAPE_RE.sub(rep, texto)


# ---------------------------------------------------------------------------
# Offsets UTF-16 / code points
# ---------------------------------------------------------------------------

def longitud_utf16(texto: str) -> int:
    return sum(2 if ord(c) > 0xFFFF else 1 for c in texto)


def u16_a_cp(texto: str, offset: int) -> int:
    """Convierte un offset UTF-16 en offset de code points."""
    acumulado = 0
    for i, c in enumerate(texto):
        if acumulado == offset:
            return i
        acumulado += 2 if ord(c) > 0xFFFF else 1
        if acumulado > offset:
            raise ValueError(f"offset UTF-16 {offset} cae dentro de un par sustituto")
    if acumulado == offset:
        return len(texto)
    raise ValueError(f"offset UTF-16 {offset} fuera del texto ({acumulado})")


def cp_a_u16(texto: str, offset: int) -> int:
    return longitud_utf16(texto[:offset])


# ---------------------------------------------------------------------------
# Celdas
# ---------------------------------------------------------------------------

def dividir_no_escapado(cadena: str, separador: str) -> list[str]:
    partes: list[str] = []
    actual: list[str] = []
    i = 0
    while i < len(cadena):
        c = cadena[i]
        if c == "\\" and i + 1 < len(cadena):
            actual.append(cadena[i:i + 2])
            i += 2
            continue
        if c == separador:
            partes.append("".join(actual))
            actual = []
            i += 1
            continue
        actual.append(c)
        i += 1
    partes.append("".join(actual))
    return partes


def parsear_item(item: str) -> tuple[str | None, int | None]:
    """Devuelve (valor, id_desambiguacion). `*` se traduce a valor None."""
    desambiguacion = None
    coincidencia = re.search(r"(?<!\\)\[(\d+)\]$", item)
    if coincidencia:
        desambiguacion = int(coincidencia.group(1))
        item = item[:coincidencia.start()]
    if item == "*":
        return None, desambiguacion
    return desescapar_valor(item), desambiguacion


def parsear_celda(celda: str) -> list[tuple[str | None, int | None]]:
    if celda == "_":
        return []
    return [parsear_item(x) for x in dividir_no_escapado(celda, "|")]


# ---------------------------------------------------------------------------
# Lectura del TSV
# ---------------------------------------------------------------------------

class Capa:
    def __init__(self, nombre: str, tipo: str, features: list[str], base: str | None = None,
                 columnas: list[tuple[str, str | None]] | None = None) -> None:
        self.nombre = nombre
        self.tipo = tipo  # "span" | "relation"
        self.features = features
        self.base = base
        # Cada columna es ("feature", nombre) o ("bt", None), en el orden del TSV.
        self.columnas = columnas or [("feature", f) for f in features]

    @property
    def corto(self) -> str:
        return self.nombre[len(PREFIJO):] if self.nombre.startswith(PREFIJO) else self.nombre


def leer_cabecera(lineas: Iterable[str]) -> list[Capa]:
    capas: list[Capa] = []
    for linea in lineas:
        if linea.startswith("#T_SP="):
            partes = linea[len("#T_SP="):].split("|")
            capas.append(Capa(partes[0], "span", partes[1:]))
        elif linea.startswith("#T_RL="):
            partes = linea[len("#T_RL="):].split("|")
            entradas = partes[1:]
            base = None
            features: list[str] = []
            columnas: list[tuple[str, str | None]] = []
            for entrada in entradas:
                if entrada.startswith("BT_"):
                    base = entrada[3:]
                    columnas.append(("bt", None))
                else:
                    features.append(entrada)
                    columnas.append(("feature", entrada))
            capas.append(Capa(partes[0], "relation", features, base, columnas))
        elif linea.startswith("#T_CH="):
            raise ValueError("las capas de cadena (#T_CH) no están soportadas")
    return capas


def columnas_planas(capas: list[Capa]) -> list[tuple[Capa, str]]:
    columnas: list[tuple[Capa, str]] = []
    for capa in capas:
        for tipo_col, nombre in capa.columnas:
            columnas.append((capa, "__bt__" if tipo_col == "bt" else (nombre or "")))
    return columnas


class Fila:
    def __init__(self, id_unidad: str, inicio_u16: int, fin_u16: int, texto: str, celdas: list[str]) -> None:
        self.id = id_unidad
        self.inicio_u16 = inicio_u16
        self.fin_u16 = fin_u16
        self.texto = texto
        self.celdas = celdas


class Oracion:
    def __init__(self) -> None:
        self.lineas_texto: list[str] = []
        self.filas: list[Fila] = []

    @property
    def texto(self) -> str:
        return "\n".join(self.lineas_texto)


def leer_tsv(ruta: Path) -> tuple[list[Capa], list[Oracion]]:
    capas: list[Capa] = []
    oraciones: list[Oracion] = []
    actual: Oracion | None = None
    cabecera_leida = False

    for numero, linea in enumerate(ruta.read_text(encoding="utf-8").splitlines(), 1):
        if not linea.strip():
            continue
        if linea.startswith("#FORMAT="):
            version = linea.split("=", 1)[1].strip()
            if not version.startswith("WebAnno TSV 3"):
                raise ValueError(f"{ruta}: versión no soportada: {version}")
            cabecera_leida = True
            continue
        if linea.startswith("#T_SP=") or linea.startswith("#T_RL=") or linea.startswith("#T_CH="):
            capas.extend(leer_cabecera([linea]))
            continue
        if linea.startswith("#Sentence.id="):
            if actual is not None and actual.filas:
                actual = None
            continue
        if linea.startswith("#Text="):
            if actual is None or actual.filas:
                actual = Oracion()
                oraciones.append(actual)
            actual.lineas_texto.append(desescapar_texto(linea[len("#Text="):]))
            continue
        if linea.startswith("#"):
            continue
        if actual is None:
            raise ValueError(f"{ruta}:{numero}: fila de token sin #Text previo")
        campos = linea.split("\t")
        if len(campos) < 3:
            raise ValueError(f"{ruta}:{numero}: fila con menos de 3 columnas")
        id_unidad = campos[0]
        try:
            inicio_s, fin_s = campos[1].split("-", 1)
            inicio, fin = int(inicio_s), int(fin_s)
        except ValueError as exc:
            raise ValueError(f"{ruta}:{numero}: offsets inválidos {campos[1]!r}") from exc
        actual.filas.append(Fila(id_unidad, inicio, fin, campos[2], campos[3:]))

    if not cabecera_leida:
        raise ValueError(f"{ruta}: falta la cabecera #FORMAT")
    if not oraciones:
        raise ValueError(f"{ruta}: no contiene oraciones")
    return capas, oraciones


def construir_texto(oraciones: list[Oracion]) -> str:
    """Reconstruye el texto del documento a partir de los bloques #Text."""
    partes: list[str] = []
    pos_u16 = 0
    for oracion in oraciones:
        if not oracion.filas:
            continue
        inicio = oracion.filas[0].inicio_u16
        if inicio < pos_u16:
            raise ValueError(
                f"la oración que empieza en {inicio} se solapa con la anterior ({pos_u16})"
            )
        if inicio > pos_u16:
            partes.append(" " * (inicio - pos_u16))
        partes.append(oracion.texto)
        pos_u16 = inicio + longitud_utf16(oracion.texto)
    return "".join(partes)


# ---------------------------------------------------------------------------
# Reconstrucción de anotaciones
# ---------------------------------------------------------------------------

class Anotacion:
    def __init__(self, capa: Capa, inicio_u16: int, fin_u16: int, valores: dict[str, Any]) -> None:
        self.capa = capa
        self.inicio_u16 = inicio_u16
        self.fin_u16 = fin_u16
        self.valores = valores
        self.inicio = 0
        self.fin = 0
        self.id_json: str | None = None
        self.primera_unidad: str | None = None
        self.desambiguacion: int | None = None


def reconstruir_spans(capas: list[Capa], oraciones: list[Oracion]) -> dict[str, list[Anotacion]]:
    """Reconstruye las anotaciones de span agrupando por ID de desambiguación."""
    columnas = columnas_planas(capas)
    indice: dict[str, dict[str, int]] = {}
    for i, (capa, feature) in enumerate(columnas):
        indice.setdefault(capa.nombre, {})[feature] = i

    resultado: dict[str, list[Anotacion]] = {c.nombre: [] for c in capas if c.tipo == "span"}

    for oracion in oraciones:
        for capa in capas:
            if capa.tipo != "span":
                continue
            cols = indice[capa.nombre]
            grupos: dict[tuple, dict[str, Any]] = {}
            orden: list[tuple] = []
            for fila in oracion.filas:
                celdas_por_feature = [
                    parsear_celda(fila.celdas[cols[f]] if cols[f] < len(fila.celdas) else "_")
                    for f in capa.features
                ]
                if not capa.features:
                    continue
                n_items = max((len(c) for c in celdas_por_feature), default=0)
                for item_idx in range(n_items):
                    items = []
                    for c in celdas_por_feature:
                        items.append(c[item_idx] if item_idx < len(c) else (None, None))
                    desambiguaciones = {d for _, d in items if d is not None}
                    if len(desambiguaciones) > 1:
                        # Los IDs deben coincidir entre features de la misma anotación.
                        raise ValueError(
                            f"{capa.nombre}: IDs de desambiguación incoherentes en la fila "
                            f"{fila.id}: {sorted(desambiguaciones)}"
                        )
                    desambiguacion = next(iter(desambiguaciones), None)
                    if desambiguacion is not None:
                        clave: tuple = ("id", desambiguacion)
                    else:
                        clave = ("fila", id(fila), item_idx)
                    if clave not in grupos:
                        grupos[clave] = {
                            "inicio_u16": fila.inicio_u16,
                            "fin_u16": fila.fin_u16,
                            "valores": {},
                            "primera_unidad": fila.id,
                            "desambiguacion": desambiguacion,
                            "filas": [],
                        }
                        orden.append(clave)
                    grupo = grupos[clave]
                    grupo["inicio_u16"] = min(grupo["inicio_u16"], fila.inicio_u16)
                    grupo["fin_u16"] = max(grupo["fin_u16"], fila.fin_u16)
                    grupo["filas"].append(fila.id)
                    for feature, (valor, _) in zip(capa.features, items):
                        if valor is not None or feature not in grupo["valores"]:
                            grupo["valores"][feature] = valor

            for clave in orden:
                grupo = grupos[clave]
                anotacion = Anotacion(
                    capa, grupo["inicio_u16"], grupo["fin_u16"], grupo["valores"]
                )
                anotacion.primera_unidad = grupo["primera_unidad"]
                anotacion.desambiguacion = grupo["desambiguacion"]
                resultado[capa.nombre].append(anotacion)

    return resultado


def resolver_referencia(
    ref: str,
    capa: Capa,
    anotaciones: list[Anotacion],
    indice_unidad: dict[tuple[str, str], list[Anotacion]],
) -> Anotacion | None:
    """Resuelve una referencia `unidad[origen_destino]` a una anotación de la capa."""
    desambiguacion = None
    coincidencia = re.search(r"(?<!\\)\[(\d+)_(\d+)\]$", ref)
    if coincidencia:
        desambiguacion = int(coincidencia.group(1))
        ref = ref[:coincidencia.start()]
    ref = desescapar_valor(ref)

    if desambiguacion and desambiguacion > 0:
        for anotacion in anotaciones:
            if anotacion.desambiguacion == desambiguacion:
                return anotacion
        return None

    candidatas = indice_unidad.get((capa.nombre, ref), [])
    if candidatas:
        return candidatas[0]
    if "." in ref:
        candidatas = indice_unidad.get((capa.nombre, ref.split(".", 1)[0]), [])
        if candidatas:
            return candidatas[0]
    return None


# ---------------------------------------------------------------------------
# TSV -> JSON
# ---------------------------------------------------------------------------

def cargar_fuentes(ruta: Path | None) -> dict[str, dict]:
    if ruta is None:
        return {}
    if not ruta.exists():
        raise FileNotFoundError(f"no existe el archivo de oraciones: {ruta}")
    if ruta.suffix.lower() == ".jsonl":
        filas = [
            json.loads(linea)
            for linea in ruta.read_text(encoding="utf-8").splitlines()
            if linea.strip()
        ]
    elif ruta.suffix.lower() == ".csv":
        with ruta.open(encoding="utf-8-sig", newline="") as f:
            filas = list(csv.DictReader(f))
    else:
        raise ValueError(f"formato de oraciones no soportado: {ruta.suffix}")
    return {f["doc_id"]: f for f in filas if f.get("doc_id")}


def fuente_para(doc_id: str, fuentes: dict[str, dict]) -> dict:
    fila = fuentes.get(doc_id)
    if fila is None:
        return {
            "text_id": doc_id,
            "title": None,
            "author": None,
            "year": None,
            "language": "es",
            "genre": "mixed",
            "reference_frame": "mixed",
            "spatial_mode": "mixed",
            "license": None,
            "url": None,
        }
    anio = fila.get("anio")
    if anio in ("", None):
        anio = None
    else:
        try:
            anio = int(anio)
        except (TypeError, ValueError):
            anio = None
    return {
        "text_id": fila.get("text_id") or doc_id,
        "title": fila.get("titulo") or None,
        "author": fila.get("autor") or None,
        "year": anio,
        "language": "es",
        "genre": fila.get("genero") or "mixed",
        "reference_frame": fila.get("marco_referencia") or "mixed",
        "spatial_mode": fila.get("modo_espacial") or "mixed",
        "license": fila.get("licencia") or None,
        "url": fila.get("url") or None,
    }


def a_bool(valor: Any, por_defecto: bool = False) -> bool:
    if isinstance(valor, bool):
        return valor
    if valor is None:
        return por_defecto
    return str(valor).strip().lower() in {"true", "1", "si", "sí", "yes", "y"}


def a_float(valor: Any, por_defecto: float | None = None) -> float | None:
    if valor is None or valor == "":
        return por_defecto
    try:
        return float(valor)
    except (TypeError, ValueError):
        return por_defecto


def a_entero(valor: Any, por_defecto: int = 1) -> int:
    try:
        return int(str(valor).strip())
    except (TypeError, ValueError):
        return por_defecto


def a_enum(valor: Any, permitidos: set[str], por_defecto: str, avisos: list[str], campo: str) -> str:
    if valor in permitidos:
        return valor
    avisos.append(f"{campo}={valor!r} no es válido; se usa {por_defecto!r}")
    return por_defecto


def convertir_documento(
    ruta: Path,
    doc_id: str,
    fuente: dict,
    anotador: str,
) -> tuple[dict, list[str]]:
    capas, oraciones = leer_tsv(ruta)
    texto = construir_texto(oraciones)
    avisos: list[str] = []

    spans = reconstruir_spans(capas, oraciones)
    for anotaciones in spans.values():
        for anotacion in anotaciones:
            anotacion.inicio = u16_a_cp(texto, anotacion.inicio_u16)
            anotacion.fin = u16_a_cp(texto, anotacion.fin_u16)
            if texto[anotacion.inicio:anotacion.fin] != "" and not texto[anotacion.inicio:anotacion.fin].strip():
                avisos.append(
                    f"anotación de {anotacion.capa.corto} sobre espacio en blanco "
                    f"[{anotacion.inicio}:{anotacion.fin}]"
                )

    # Índice de unidad que define cada anotación (primera fila).
    indice_unidad: dict[tuple[str, str], list[Anotacion]] = {}
    for nombre, anotaciones in spans.items():
        for anotacion in anotaciones:
            if anotacion.primera_unidad:
                indice_unidad.setdefault((nombre, anotacion.primera_unidad), []).append(anotacion)

    # --- Entidades ---
    entidades = sorted(spans.get(PREFIJO + "entity", []), key=lambda a: (a.inicio, a.fin))
    entidad_json: list[dict] = []
    for i, anotacion in enumerate(entidades, 1):
        anotacion.id_json = f"ent_{i:03d}"
        valores = anotacion.valores
        fragmento = texto[anotacion.inicio:anotacion.fin]
        tipo = a_enum(valores.get("type"), TIPOS_ENTIDAD, "UNKNOWN", avisos, "entity.type")
        clase = a_enum(valores.get("place_class"), CLASES_LUGAR, "unknown", avisos, "entity.place_class")
        mencion = a_enum(valores.get("mention_type"), TIPOS_MENCION, "literal", avisos, "entity.mention_type")
        geometria = a_enum(valores.get("geometry_type"), GEOMETRIAS, "point", avisos, "entity.geometry_type")
        head = valores.get("head") or fragmento
        entidad_json.append(
            {
                "id": anotacion.id_json,
                "spans": [
                    {
                        "start": anotacion.inicio,
                        "end": anotacion.fin,
                        "kind": "direct",
                        "text": fragmento,
                    }
                ],
                "head": head,
                "surface_forms": [fragmento],
                "type": tipo,
                "subtype": valores.get("subtype") or None,
                "place_class": clase,
                "mention_type": mencion,
                "named": a_bool(valores.get("named"), False),
                "geometry_type": geometria,
                "referent": valores.get("referent") or None,
                "position": None,
                "attributes": {},
                "confidence": a_float(valores.get("confidence"), 0.9) or 0.0,
                "notes": valores.get("notes") or None,
            }
        )

    # --- Relaciones espaciales ---
    rel_annos = sorted(spans.get(PREFIJO + "spatial_relation", []), key=lambda a: (a.inicio, a.fin))
    for i, anotacion in enumerate(rel_annos, 1):
        anotacion.id_json = f"rel_{i:03d}"

    roles: dict[str, dict[str, list[Anotacion]]] = {}
    for capa in capas:
        if capa.tipo != "relation" or capa.corto not in CAPAS_REL:
            continue
        origen_nombre, destino_nombre = CAPAS_REL[capa.corto]
        origen = next((c for c in capas if c.corto == origen_nombre and c.tipo == "span"), None)
        destino = next((c for c in capas if c.corto == destino_nombre and c.tipo == "span"), None)
        if origen is None or destino is None:
            avisos.append(f"capa de relación {capa.corto}: falta la capa origen o destino")
            continue
        col_valor = next((i for i, (c, f) in enumerate(columnas_planas(capas)) if c is capa and f != "__bt__"), None)
        col_bt = next((i for i, (c, f) in enumerate(columnas_planas(capas)) if c is capa and f == "__bt__"), None)
        if col_valor is None or col_bt is None:
            avisos.append(f"capa de relación {capa.corto}: columnas incompletas")
            continue

        for oracion in oraciones:
            for fila in oracion.filas:
                if col_bt >= len(fila.celdas):
                    continue
                refs = parsear_celda(fila.celdas[col_bt])
                if not refs:
                    continue
                destinos_en_fila = indice_unidad.get((destino.nombre, fila.id), [])
                origenes_en_fila = indice_unidad.get((origen.nombre, fila.id), [])
                for ref, _ in refs:
                    if ref is None:
                        continue
                    if destinos_en_fila:
                        destino_anot = destinos_en_fila[0]
                        origen_anot = resolver_referencia(ref, origen, spans.get(origen.nombre, []), indice_unidad)
                    elif origenes_en_fila:
                        origen_anot = origenes_en_fila[0]
                        destino_anot = resolver_referencia(ref, destino, spans.get(destino.nombre, []), indice_unidad)
                    else:
                        avisos.append(
                            f"{capa.corto}: la fila {fila.id} no contiene ni origen ni destino"
                        )
                        continue
                    if origen_anot is None or destino_anot is None:
                        avisos.append(
                            f"{capa.corto}: referencia no resuelta en la fila {fila.id}: {ref!r}"
                        )
                        continue
                    roles.setdefault(capa.corto, {}).setdefault(
                        str(id(origen_anot)), []
                    ).append(destino_anot)

    def destinos(capa_corta: str, anotacion: Anotacion) -> list[Anotacion]:
        return roles.get(capa_corta, {}).get(str(id(anotacion)), [])

    relaciones_json: list[dict] = []
    for anotacion in rel_annos:
        valores = anotacion.valores
        fuentes = destinos("role_source", anotacion)
        objetivos = destinos("role_target", anotacion)
        extra = destinos("role_target_2", anotacion)
        if not fuentes or not objetivos:
            avisos.append(
                f"relación en [{anotacion.inicio}:{anotacion.fin}]: faltan role_source o role_target; se omite"
            )
            continue
        predicado = valores.get("predicate")
        if not predicado:
            avisos.append(f"relación en [{anotacion.inicio}:{anotacion.fin}]: sin predicado; se omite")
            continue
        explicita = a_bool(valores.get("explicit"), True)
        if not explicita:
            avisos.append(
                f"relación {anotacion.id_json}: explicit=false sin derived_from; "
                "el validador la marcará como A006"
            )
        relacion = {
            "id": anotacion.id_json,
            "source": fuentes[0].id_json,
            "target": objetivos[0].id_json,
            "predicate": predicado,
            "category": a_enum(valores.get("category"), CATEGORIAS, "topology", avisos, "relation.category"),
            "value": a_float(valores.get("value"), None),
            "unit": valores.get("unit") or None,
            "distance_type": valores.get("distance_type") or None,
            "frame": a_enum(valores.get("frame"), MARCOS, "absolute", avisos, "relation.frame"),
            "polarity": a_enum(valores.get("polarity"), POLARIDADES, "positive", avisos, "relation.polarity"),
            "modality": a_enum(valores.get("modality"), MODALIDADES, "asserted", avisos, "relation.modality"),
            "explicit": explicita,
            "evidence": [
                {
                    "start": anotacion.inicio,
                    "end": anotacion.fin,
                    "kind": "direct",
                    "text": texto[anotacion.inicio:anotacion.fin],
                }
            ],
            "confidence": a_float(valores.get("confidence"), 0.9) or 0.0,
            "notes": valores.get("notes") or None,
        }
        if extra:
            relacion["targets"] = [e.id_json for e in extra if e.id_json]
        relaciones_json.append(relacion)

    # --- Rutas y pasos ---
    paso_annos = sorted(spans.get(PREFIJO + "route_step", []), key=lambda a: (a.inicio, a.fin))
    for i, anotacion in enumerate(paso_annos, 1):
        anotacion.id_json = f"step_{i:03d}"

    ruta_annos = sorted(spans.get(PREFIJO + "route", []), key=lambda a: (a.inicio, a.fin))
    for i, anotacion in enumerate(ruta_annos, 1):
        anotacion.id_json = f"route_{i:03d}"

    pasos_de_ruta: dict[str, list[Anotacion]] = {}
    for ruta in ruta_annos:
        pasos_de_ruta[str(id(ruta))] = destinos("has_step", ruta)

    rutas_json: list[dict] = []
    pasos_usados: set[str] = set()
    for ruta in ruta_annos:
        valores = ruta.valores
        pasos = sorted(pasos_de_ruta.get(str(id(ruta)), []), key=lambda a: (a.inicio, a.fin))
        if not pasos:
            avisos.append(f"ruta {ruta.id_json}: sin pasos; se omite")
            continue
        pasos_json = []
        for paso in pasos:
            pasos_usados.add(str(id(paso)))
            marcas = destinos("step_landmark", paso)
            caminos = destinos("step_path", paso)
            paso_valores = paso.valores
            pasos_json.append(
                {
                    "order": a_entero(paso_valores.get("order"), len(pasos_json) + 1),
                    "action": a_enum(
                        paso_valores.get("action"), ACCIONES, "move_towards", avisos, "route_step.action"
                    ),
                    "landmark": marcas[0].id_json if marcas and marcas[0].id_json else None,
                    "path": caminos[0].id_json if caminos and caminos[0].id_json else None,
                    "explicit": a_bool(paso_valores.get("explicit"), True),
                    "evidence": [
                        {
                            "start": paso.inicio,
                            "end": paso.fin,
                            "kind": "direct",
                            "text": texto[paso.inicio:paso.fin],
                        }
                    ],
                    "notes": paso_valores.get("notes") or None,
                }
            )
        pasos_json.sort(key=lambda p: p["order"])
        direccion = valores.get("direction") or None
        if direccion is not None and direccion not in DIRECCIONES:
            avisos.append(f"route.direction={direccion!r} no es válido; se usa null")
            direccion = None
        rutas_json.append(
            {
                "id": ruta.id_json,
                "actor": valores.get("actor") or "desconocido",
                "actor_entity": valores.get("actor_entity") or None,
                "steps": pasos_json,
                "origin": valores.get("origin") or None,
                "destination": valores.get("destination") or None,
                "direction": direccion,
                "distance_total": a_float(valores.get("distance_total"), None),
                "distance_unit": valores.get("distance_unit") or None,
                "means": a_enum(valores.get("means"), MEDIOS, "unknown", avisos, "route.means"),
                "confidence": a_float(valores.get("confidence"), 0.9) or 0.0,
                "notes": valores.get("notes") or None,
            }
        )

    for paso in paso_annos:
        if str(id(paso)) not in pasos_usados:
            avisos.append(f"paso de ruta en [{paso.inicio}:{paso.fin}] sin ruta que lo contenga")

    documento = {
        "schema_version": "0.2",
        "doc_id": doc_id,
        "source": fuente,
        "status": "ok" if (entidad_json or relaciones_json or rutas_json) else "no_spatial_content",
        "entities": entidad_json,
        "relations": relaciones_json,
        "routes": rutas_json,
        "events": [],
        "uncertainty": {"level": "unknown", "sources": [], "notes": None},
        "metadata": {
            "annotator": anotador,
            "extractor": "convertir_incepcion.py",
            "model": None,
            "timestamp": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "iteration": 0,
            "warnings": avisos,
            "history_ref": None,
        },
    }
    return documento, avisos


def comando_tsv_a_json(args: argparse.Namespace) -> int:
    entrada: Path = args.entrada
    salida: Path = args.salida
    archivos = sorted(entrada.rglob("*.tsv")) if entrada.is_dir() else [entrada]
    if not archivos:
        print(f"no se encontraron .tsv en {entrada}", file=sys.stderr)
        return 2
    fuentes = cargar_fuentes(args.oraciones)
    salida.mkdir(parents=True, exist_ok=True)

    total_avisos = 0
    for archivo in archivos:
        doc_id = archivo.stem
        documento, avisos = convertir_documento(archivo, doc_id, fuente_para(doc_id, fuentes), args.anotador)
        destino = salida / f"{doc_id}.json"
        destino.write_text(json.dumps(documento, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total_avisos += len(avisos)
        estado = "OK" if not avisos else f"{len(avisos)} avisos"
        print(f"[{estado}] {archivo.name} -> {destino.name}")
        for aviso in avisos:
            print(f"  aviso: {aviso}")
    print(f"documentos: {len(archivos)}, avisos: {total_avisos}")
    return 0


# ---------------------------------------------------------------------------
# JSON -> TSV
# ---------------------------------------------------------------------------

TOKEN_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def tokenizar(texto: str) -> list[tuple[int, int]]:
    return [(m.start(), m.end()) for m in TOKEN_RE.finditer(texto)]


def ajustar_span(texto: str, inicio: int, fin: int, avisos: list[str], etiqueta: str) -> tuple[int, int]:
    original = (inicio, fin)
    while inicio < fin and texto[inicio].isspace():
        inicio += 1
    while fin > inicio and texto[fin - 1].isspace():
        fin -= 1
    if (inicio, fin) != original:
        avisos.append(f"{etiqueta}: span ajustado de {original} a {(inicio, fin)}")
    return inicio, fin


def partir_tokens(tokens: list[tuple[int, int]], cortes: set[int]) -> list[tuple[int, int]]:
    resultado: list[tuple[int, int]] = []
    for inicio, fin in tokens:
        puntos = sorted({inicio, fin} | {c for c in cortes if inicio < c < fin})
        for a, b in zip(puntos, puntos[1:]):
            if b > a:
                resultado.append((a, b))
    return resultado


class AnotacionTSV:
    def __init__(self, capa: str, inicio: int, fin: int, valores: dict[str, str | None]) -> None:
        self.capa = capa
        self.inicio = inicio
        self.fin = fin
        self.valores = valores
        self.id: int | None = None
        self.primera_fila: int | None = None
        self.ultima_fila: int | None = None


def construir_tsv(documento: dict, texto: str) -> tuple[str, list[str]]:
    avisos: list[str] = []
    texto = texto.rstrip("\r\n")
    cortes: set[int] = set()

    def registrar(inicio: int, fin: int) -> tuple[int, int]:
        inicio, fin = ajustar_span(texto, inicio, fin, avisos, "span")
        cortes.add(inicio)
        cortes.add(fin)
        return inicio, fin

    # Reunir anotaciones de span
    span_annos: list[AnotacionTSV] = []
    entidad_por_id: dict[str, AnotacionTSV] = {}
    for entidad in documento.get("entities", []):
        spans = entidad.get("spans") or []
        if not spans:
            avisos.append(f"{entidad.get('id')}: sin spans; se omite")
            continue
        if len(spans) > 1:
            avisos.append(f"{entidad.get('id')}: varios spans; solo se usa el primero")
        span = spans[0]
        inicio, fin = registrar(int(span["start"]), int(span["end"]))
        valores = {
            "type": entidad.get("type"),
            "subtype": entidad.get("subtype"),
            "place_class": entidad.get("place_class"),
            "mention_type": entidad.get("mention_type"),
            "named": "true" if entidad.get("named") else "false",
            "geometry_type": entidad.get("geometry_type"),
            "referent": entidad.get("referent"),
            "head": entidad.get("head"),
            "confidence": str(entidad.get("confidence", 0.9)),
            "notes": entidad.get("notes"),
        }
        anotacion = AnotacionTSV(PREFIJO + "entity", inicio, fin, valores)
        span_annos.append(anotacion)
        entidad_por_id[entidad["id"]] = anotacion

    relacion_por_id: dict[str, AnotacionTSV] = {}
    for relacion in documento.get("relations", []):
        evidencia = relacion.get("evidence") or []
        if not evidencia:
            avisos.append(f"{relacion.get('id')}: sin evidencia; se omite")
            continue
        span = evidencia[0]
        inicio, fin = registrar(int(span["start"]), int(span["end"]))
        valores = {
            "predicate": relacion.get("predicate"),
            "category": relacion.get("category"),
            "frame": relacion.get("frame"),
            "polarity": relacion.get("polarity"),
            "modality": relacion.get("modality"),
            "explicit": "true" if relacion.get("explicit", True) else "false",
            "value": None if relacion.get("value") is None else str(relacion["value"]),
            "unit": relacion.get("unit"),
            "distance_type": relacion.get("distance_type"),
            "confidence": str(relacion.get("confidence", 0.9)),
            "notes": relacion.get("notes"),
        }
        anotacion = AnotacionTSV(PREFIJO + "spatial_relation", inicio, fin, valores)
        span_annos.append(anotacion)
        relacion_por_id[relacion["id"]] = anotacion

    paso_por_id: dict[str, AnotacionTSV] = {}
    for ruta in documento.get("routes", []):
        for paso in ruta.get("steps", []):
            evidencia = paso.get("evidence") or []
            if not evidencia:
                avisos.append(f"{ruta.get('id')}/{paso.get('order')}: paso sin evidencia")
                continue
            span = evidencia[0]
            inicio, fin = registrar(int(span["start"]), int(span["end"]))
            valores = {
                "order": str(paso.get("order")),
                "action": paso.get("action"),
                "explicit": "true" if paso.get("explicit", True) else "false",
                "confidence": str(paso.get("confidence", 0.9)),
                "notes": paso.get("notes"),
            }
            clave = f"{ruta['id']}::{paso.get('order')}"
            anotacion = AnotacionTSV(PREFIJO + "route_step", inicio, fin, valores)
            span_annos.append(anotacion)
            paso_por_id[clave] = anotacion

    ruta_por_id: dict[str, AnotacionTSV] = {}
    for ruta in documento.get("routes", []):
        pasos = [paso_por_id.get(f"{ruta['id']}::{p.get('order')}") for p in ruta.get("steps", [])]
        pasos = [p for p in pasos if p is not None]
        if not pasos:
            avisos.append(f"{ruta.get('id')}: sin pasos; se omite")
            continue
        inicio = min(p.inicio for p in pasos)
        fin = max(p.fin for p in pasos)
        inicio, fin = registrar(inicio, fin)
        valores = {
            "actor": ruta.get("actor"),
            "actor_entity": ruta.get("actor_entity"),
            "origin": ruta.get("origin"),
            "destination": ruta.get("destination"),
            "direction": ruta.get("direction"),
            "distance_total": None if ruta.get("distance_total") is None else str(ruta["distance_total"]),
            "distance_unit": ruta.get("distance_unit"),
            "means": ruta.get("means"),
            "confidence": str(ruta.get("confidence", 0.9)),
            "notes": ruta.get("notes"),
        }
        anotacion = AnotacionTSV(PREFIJO + "route", inicio, fin, valores)
        span_annos.append(anotacion)
        ruta_por_id[ruta["id"]] = anotacion

    # Tokens
    tokens = partir_tokens(tokenizar(texto), cortes)
    if not tokens:
        raise ValueError("el texto no contiene tokens")
    if tokens[0][0] != 0:
        avisos.append("el texto empieza con espacios; el primer token no empieza en 0")

    # Asignar filas
    inicio_a_fila = {inicio: i for i, (inicio, _) in enumerate(tokens)}
    fin_a_fila = {fin: i for i, (_, fin) in enumerate(tokens)}
    for anotacion in span_annos:
        if anotacion.inicio not in inicio_a_fila or anotacion.fin not in fin_a_fila:
            raise ValueError(
                f"el span [{anotacion.inicio}:{anotacion.fin}] no se alinea con tokens "
                f"({texto[anotacion.inicio:anotacion.fin]!r})"
            )
        anotacion.primera_fila = inicio_a_fila[anotacion.inicio]
        anotacion.ultima_fila = fin_a_fila[anotacion.fin]

    # ID de desambiguación: multi-token o apiladas
    por_capa_fila: dict[tuple[str, int], list[AnotacionTSV]] = {}
    for anotacion in span_annos:
        for fila in range(anotacion.primera_fila, anotacion.ultima_fila + 1):
            por_capa_fila.setdefault((anotacion.capa, fila), []).append(anotacion)
    siguiente_id = 1
    for anotacion in sorted(span_annos, key=lambda a: (a.primera_fila, a.capa, a.inicio)):
        multi = anotacion.primera_fila != anotacion.ultima_fila
        apilada = any(
            len(por_capa_fila[(anotacion.capa, fila)]) > 1
            for fila in range(anotacion.primera_fila, anotacion.ultima_fila + 1)
        )
        if multi or apilada:
            anotacion.id = siguiente_id
            siguiente_id += 1

    # Relaciones de capa
    relaciones_capa: list[tuple[str, AnotacionTSV, AnotacionTSV]] = []
    for relacion in documento.get("relations", []):
        anotacion = relacion_por_id.get(relacion["id"])
        if anotacion is None:
            continue
        origen = entidad_por_id.get(relacion.get("source"))
        destino = entidad_por_id.get(relacion.get("target"))
        if origen is None or destino is None:
            avisos.append(f"{relacion['id']}: source o target inexistente; se omite la relación de capa")
        else:
            relaciones_capa.append((PREFIJO + "role_source", anotacion, origen))
            relaciones_capa.append((PREFIJO + "role_target", anotacion, destino))
        for extra in relacion.get("targets", []) or []:
            objetivo = entidad_por_id.get(extra)
            if objetivo is not None:
                relaciones_capa.append((PREFIJO + "role_target_2", anotacion, objetivo))

    for ruta in documento.get("routes", []):
        anotacion_ruta = ruta_por_id.get(ruta["id"])
        if anotacion_ruta is None:
            continue
        for paso in ruta.get("steps", []):
            anotacion_paso = paso_por_id.get(f"{ruta['id']}::{paso.get('order')}")
            if anotacion_paso is None:
                continue
            relaciones_capa.append((PREFIJO + "has_step", anotacion_ruta, anotacion_paso))
            if paso.get("landmark"):
                entidad = entidad_por_id.get(paso["landmark"])
                if entidad is not None:
                    relaciones_capa.append((PREFIJO + "step_landmark", anotacion_paso, entidad))
            if paso.get("path"):
                entidad = entidad_por_id.get(paso["path"])
                if entidad is not None:
                    relaciones_capa.append((PREFIJO + "step_path", anotacion_paso, entidad))

    # Cabecera
    lineas: list[str] = ["#FORMAT=WebAnno TSV 3.3"]
    for nombre, features in CAPAS_SPAN.items():
        lineas.append(f"#T_SP={PREFIJO}{nombre}|" + "|".join(features))
    for nombre, (origen, _destino) in CAPAS_REL.items():
        lineas.append(f"#T_RL={PREFIJO}{nombre}|value|BT_{PREFIJO}{origen}")
    lineas.append("")

    # #Text y filas
    lineas.append("#Text=" + escapar_texto(texto))
    n_tokens = len(tokens)
    for i, (inicio, fin) in enumerate(tokens, 1):
        celdas: list[str] = []
        for capa, features in CAPAS_SPAN.items():
            nombre_capa = PREFIJO + capa
            anotaciones = [
                a for a in por_capa_fila.get((nombre_capa, i - 1), [])
            ]
            anotaciones.sort(key=lambda a: (a.inicio, a.fin))
            for feature in features:
                if not anotaciones:
                    celdas.append("_")
                    continue
                items = []
                for anotacion in anotaciones:
                    valor = anotacion.valores.get(feature)
                    if valor is None or valor == "":
                        celda = "*"
                    else:
                        celda = escapar_valor(str(valor))
                    if anotacion.id is not None:
                        celda += f"[{anotacion.id}]"
                    items.append(celda)
                celdas.append("|".join(items))

        for nombre, (_origen, _destino) in CAPAS_REL.items():
            nombre_capa = PREFIJO + nombre
            en_fila = [
                (origen, destino)
                for (capa_rel, origen, destino) in relaciones_capa
                if capa_rel == nombre_capa and destino.primera_fila == i - 1
            ]
            if not en_fila:
                celdas.append("_")  # value
                celdas.append("_")  # BT_
                continue
            en_fila.sort(key=lambda par: (par[0].inicio, par[1].inicio))
            valores = []
            refs = []
            for origen, destino in en_fila:
                valores.append("*")
                ref = f"1-{origen.primera_fila + 1}"
                if origen.id is not None or destino.id is not None:
                    ref += f"[{origen.id or 0}_{destino.id or 0}]"
                refs.append(ref)
            celdas.append("|".join(valores))
            celdas.append("|".join(refs))

        inicio_u16 = cp_a_u16(texto, inicio)
        fin_u16 = cp_a_u16(texto, fin)
        fila = f"1-{i}\t{inicio_u16}-{fin_u16}\t{texto[inicio:fin]}\t" + "\t".join(celdas)
        lineas.append(fila)

    return "\n".join(lineas) + "\n", avisos


def comando_json_a_tsv(args: argparse.Namespace) -> int:
    entrada: Path = args.entrada
    salida: Path = args.salida
    archivos = sorted(entrada.rglob("*.json")) if entrada.is_dir() else [entrada]
    if not archivos:
        print(f"no se encontraron .json en {entrada}", file=sys.stderr)
        return 2
    salida.mkdir(parents=True, exist_ok=True)

    total_avisos = 0
    for archivo in archivos:
        documento = json.loads(archivo.read_text(encoding="utf-8"))
        doc_id = documento.get("doc_id") or archivo.stem
        ruta_texto = args.textos / f"{doc_id}.txt"
        if not ruta_texto.exists():
            print(f"falta el texto {ruta_texto}; se omite {archivo.name}", file=sys.stderr)
            total_avisos += 1
            continue
        texto = ruta_texto.read_text(encoding="utf-8")
        contenido, avisos = construir_tsv(documento, texto)
        destino = salida / f"{doc_id}.tsv"
        destino.write_text(contenido, encoding="utf-8")
        total_avisos += len(avisos)
        estado = "OK" if not avisos else f"{len(avisos)} avisos"
        print(f"[{estado}] {archivo.name} -> {destino.name}")
        for aviso in avisos:
            print(f"  aviso: {aviso}")
    print(f"documentos: {len(archivos)}, avisos: {total_avisos}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Conversor INCEpTION WebAnno TSV 3.3 <-> JSON v0.2")
    subparsers = parser.add_subparsers(dest="comando", required=True)

    p_tsv = subparsers.add_parser("tsv-a-json", help="convierte TSV exportados por INCEpTION a JSON")
    p_tsv.add_argument("--entrada", required=True, type=Path, help="archivo .tsv o directorio")
    p_tsv.add_argument("--salida", required=True, type=Path, help="directorio de salida")
    p_tsv.add_argument("--oraciones", type=Path, default=None, help="oraciones_piloto.jsonl o .csv")
    p_tsv.add_argument("--anotador", default="ANON", help="identificador del anotador")
    p_tsv.set_defaults(func=comando_tsv_a_json)

    p_json = subparsers.add_parser("json-a-tsv", help="genera TSV importables en INCEpTION desde JSON")
    p_json.add_argument("--entrada", required=True, type=Path, help="archivo .json o directorio")
    p_json.add_argument("--salida", required=True, type=Path, help="directorio de salida")
    p_json.add_argument("--textos", required=True, type=Path, help="directorio con P01.txt, ...")
    p_json.set_defaults(func=comando_json_a_tsv)

    args = parser.parse_args()
    try:
        return args.func(args)
    except (ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
