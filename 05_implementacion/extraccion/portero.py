"""Portero determinista de admisión de lugares geográficos.

El portero lee documentos extraídos (v0.2 o v0.3), decide para cada entidad si
es ``lugar``, ``marco``, ``generico``, ``no_lugar`` o ``dudoso``, y filtra las
relaciones y rutas que dependen de un no-lugar. No modifica los documentos
originales: escribe un informe agregado en JSON y Markdown.

La decisión es una propuesta de admisión, no una anotación de gold. El portero
aplica la prueba de admisión de ``04_diseno/Nota_Alcance_Geografico.md``.
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

VERSION = "0.1"
DECISIONES = ("lugar", "marco", "generico", "no_lugar", "dudoso")
TIPOS_GEOGRAFICOS = frozenset(
    {"LOCATION", "GPE", "FACILITY", "LANDMARK", "REGION", "BOUNDARY", "ROUTE"}
)
ARTICULOS = frozenset({"el", "la", "los", "las", "un", "una", "unos", "unas", "lo"})
POSE_TIERRA = re.compile(
    r"\b(mi|tu|su|nuestro|nuestra|vuestro|vuestra)\s+tierra\b", re.IGNORECASE
)

CONTINENTES = frozenset(
    {"áfrica", "europa", "américa", "américa del sur", "américa del norte", "asia", "oceanía"}
)
PAISES = frozenset(
    {
        "francia", "china", "estados unidos", "nueva zelanda", "australia",
        "siberia", "rusia", "india", "reino",
    }
)
REGIONES = frozenset(
    {
        "sahara", "arizona", "desierto", "montaña", "selva virgen", "jungla",
        "río", "valle", "mar", "trigales", "viña", "campos de trigo", "campo de trigo",
    }
)
GLOBALES = frozenset({"pacífico", "polo norte", "polo sur", "océano"})
LOCALES = frozenset(
    {
        "casa", "casa antigua", "pozo", "pozos", "jardín", "fuente", "despacho",
        "plaza", "calle", "morada", "madriguera", "caseta", "caseta del guardavías",
        "iglesia", "iglesias", "pueblo", "poblado", "duna", "abismo", "cima",
        "isla", "aldea",
    }
)
RUTAS = frozenset({"camino", "caminos", "calle", "calles", "ruta", "rutas"})
CONSTRUIDOS = frozenset(
    {
        "casa", "casa antigua", "pozo", "pozos", "jardín", "fuente", "despacho",
        "plaza", "calle", "morada", "madriguera", "caseta", "caseta del guardavías",
        "iglesia", "iglesias", "pueblo", "poblado", "duna", "abismo", "cima",
        "isla", "aldea",
    }
)


@dataclass(frozen=True)
class Lexico:
    """Léxico normalizado del portero."""

    version: str
    no_lugar: dict[str, frozenset[str]]
    marco: frozenset[str]
    generico: frozenset[str]
    deictico: frozenset[str]
    vago: frozenset[str]
    ambiguo: frozenset[str]
    lugar: frozenset[str]
    contexto: dict[str, tuple[str, ...]]

    @property
    def no_lugar_plano(self) -> frozenset[str]:
        if not self.no_lugar:
            return frozenset()
        return frozenset().union(*self.no_lugar.values())

    def categoria_no_lugar(self, cabeza: str) -> str | None:
        for categoria, valores in self.no_lugar.items():
            if cabeza in valores:
                return categoria
        return None


def normalizar_cabeza(cabeza: str) -> str:
    """Normaliza una cabeza: NFC, minúsculas, espacios y artículo inicial."""
    texto = unicodedata.normalize("NFC", cabeza or "")
    texto = re.sub(r"\s+", " ", texto).strip().lower()
    texto = texto.strip(" .,;:!?¡¿\"'()[]")
    palabras = texto.split()
    if len(palabras) > 1:
        while palabras and palabras[0] in ARTICULOS:
            palabras.pop(0)
    return " ".join(palabras)


def _normalizar_lista(valor: Any, etiqueta: str, ruta: Path) -> frozenset[str]:
    if not isinstance(valor, list) or not all(isinstance(x, str) for x in valor):
        raise ValueError(f"{ruta}: {etiqueta} debe ser una lista de cadenas")
    return frozenset(normalizar_cabeza(x) for x in valor if x.strip())


def _lista(datos: dict[str, Any], clave: str, ruta: Path) -> frozenset[str]:
    return _normalizar_lista(datos.get(clave, []), f"'{clave}'", ruta)


def cargar_lexico(ruta: str | Path | None = None) -> Lexico:
    """Carga y valida el léxico del portero."""
    ruta = Path(ruta) if ruta else Path(__file__).with_name("lexico_portero.json")
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    if not isinstance(datos, dict):
        raise ValueError(f"{ruta}: el léxico debe ser un objeto JSON")
    no_lugar_bruto = datos.get("no_lugar", {})
    if not isinstance(no_lugar_bruto, dict):
        raise ValueError(f"{ruta}: 'no_lugar' debe ser un objeto por categorías")
    no_lugar = {
        categoria: _normalizar_lista(valores, f"'no_lugar.{categoria}'", ruta)
        for categoria, valores in no_lugar_bruto.items()
    }
    contexto_bruto = datos.get("contexto", {})
    if not isinstance(contexto_bruto, dict):
        raise ValueError(f"{ruta}: 'contexto' debe ser un objeto")
    for clave, valores in contexto_bruto.items():
        if not isinstance(valores, list) or not all(isinstance(x, str) for x in valores):
            raise ValueError(f"{ruta}: 'contexto.{clave}' debe ser una lista de cadenas")
    contexto = {
        clave: tuple(x.lower() for x in valores)
        for clave, valores in contexto_bruto.items()
    }
    return Lexico(
        version=str(datos.get("version", "desconocida")),
        no_lugar=no_lugar,
        marco=_lista(datos, "marco", ruta),
        generico=_lista(datos, "generico", ruta),
        deictico=_lista(datos, "deictico", ruta),
        vago=_lista(datos, "vago", ruta),
        ambiguo=_lista(datos, "ambiguo", ruta),
        lugar=_lista(datos, "lugar", ruta),
        contexto=contexto,
    )


def cargar_ventanas(ruta: str | Path) -> dict[str, str]:
    """Carga un JSONL de ventanas y devuelve ``doc_id -> texto``."""
    mapa: dict[str, str] = {}
    for numero, linea in enumerate(Path(ruta).read_text(encoding="utf-8").splitlines(), 1):
        if not linea.strip():
            continue
        try:
            fila = json.loads(linea)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{ruta}:{numero}: JSON inválido: {exc}") from exc
        doc_id = fila.get("doc_id")
        texto = fila.get("oracion") or fila.get("texto") or ""
        if doc_id:
            mapa[str(doc_id)] = texto
    return mapa


def _span_principal(entidad: dict[str, Any]) -> dict[str, Any]:
    spans = entidad.get("spans") or []
    if spans and isinstance(spans[0], dict):
        return spans[0]
    return {}


def _texto_span(entidad: dict[str, Any]) -> str:
    return str(_span_principal(entidad).get("text") or "")


def _contexto_local(contexto: str, entidad: dict[str, Any], radio: int = 140) -> str:
    if not contexto:
        return ""
    span = _span_principal(entidad)
    try:
        inicio = max(0, int(span.get("start", 0)) - radio)
        fin = min(len(contexto), int(span.get("end", 0)) + radio)
    except (TypeError, ValueError):
        return contexto
    return contexto[inicio:fin]


def _contiene(texto: str, frases: Iterable[str]) -> bool:
    bajo = texto.lower()
    return any(frase.lower() in bajo for frase in frases)


def _regla_contexto(
    cabeza: str, texto_span: str, local: str, lexico: Lexico
) -> tuple[str, str] | None:
    """Reglas que dependen del contexto y vencen al léxico plano."""
    if cabeza == "planeta tierra" or "planeta tierra" in cabeza:
        return ("marco", "tierra_planeta")
    if cabeza == "tierra de granito":
        return ("no_lugar", "tierra_material")
    if cabeza == "tierra":
        if _contiene(local, lexico.contexto.get("tierra_suelo", ())):
            return ("no_lugar", "tierra_suelo")
        if POSE_TIERRA.search(texto_span) or POSE_TIERRA.search(local):
            return ("dudoso", "tierra_posesiva")
        if "Tierra" in texto_span:
            return ("marco", "tierra_planeta")
        if _contiene(local, lexico.contexto.get("tierra_planeta", ())):
            return ("marco", "tierra_planeta")
        return ("dudoso", "tierra_ambigua")
    if cabeza in {"mundo", "mundos"}:
        local_bajo = local.lower()
        if (
            _contiene(local, lexico.contexto.get("mundo_idioma", ()))
            and "por todo el mundo" not in local_bajo
        ):
            return ("generico", "mundo_idioma")
        return ("marco", "mundo")
    if "asteroides" in cabeza or cabeza.startswith("región de los asteroides"):
        return ("marco", "region_asteroides")
    if cabeza == "banco" and _contiene(local, lexico.contexto.get("banco_arena", ())):
        return ("lugar", "banco_arena")
    if cabeza in {"muro", "farol", "campo", "país de las lágrimas"}:
        return ("dudoso", "ambiguo_contexto")
    return None


def _sentido(cabeza: str, decision: str, motivo: str) -> str | None:
    if cabeza == "tierra":
        if decision == "marco":
            return "planet"
        if motivo in {"tierra_suelo", "tierra_material"}:
            return "soil"
        if motivo == "tierra_posesiva":
            return "territory"
        return "unknown"
    if cabeza in {"mundo", "mundos"}:
        if decision == "generico":
            return "society"
        return "narrative_container"
    if cabeza == "campo":
        return "unknown"
    return None


def _sugerir_scope(cabeza: str, entidad: dict[str, Any]) -> str:
    tipo = str(entidad.get("type") or "UNKNOWN")
    named = bool(entidad.get("named"))
    if cabeza in CONTINENTES:
        return "continental"
    if cabeza in PAISES:
        return "national"
    if cabeza in GLOBALES:
        return "global"
    if cabeza in REGIONES:
        return "regional"
    if cabeza in LOCALES:
        return "local"
    if tipo == "GPE":
        return "national" if named else "local"
    if tipo in {"REGION", "LOCATION", "LANDMARK", "BOUNDARY"}:
        return "regional"
    if tipo == "FACILITY":
        return "local"
    return "local"


def _sugerir_role(
    cabeza: str, entidad: dict[str, Any], scope: str
) -> str:
    tipo = str(entidad.get("type") or "UNKNOWN")
    if tipo == "ROUTE" or cabeza in RUTAS:
        return "route" if entidad.get("geometry_type") == "line" else "area"
    if cabeza in CONSTRUIDOS:
        return "marker"
    if scope in {"national", "continental", "global"} or cabeza in REGIONES:
        return "area"
    return "marker"


def _sugerir_mapeable(
    entidad: dict[str, Any], scope: str, role: str, marco: str
) -> bool:
    if role in {"frame", "container", "none"}:
        return False
    if scope in {"celestial", "cosmological"}:
        return False
    if marco == "none":
        return False
    clase = str(entidad.get("place_class") or "unknown")
    if marco == "world":
        return clase != "fictional"
    if marco == "narrative":
        return bool(entidad.get("named")) or clase != "fictional"
    if marco == "regional":
        return scope in {"local", "regional", "national"}
    if marco == "local":
        return scope in {"local", "regional"}
    return False


def _sugerir(
    entidad: dict[str, Any], decision: str, cabeza: str, motivo: str, marco: str
) -> dict[str, Any]:
    if decision == "marco":
        if cabeza in {"universo", "universos"}:
            scope, role = "cosmological", "frame"
        elif cabeza in {"mundo", "mundos"}:
            scope, role = "global", "container"
        elif cabeza in {"cielo", "cielos"}:
            scope, role = "celestial", "container"
        elif (
            cabeza in {"planeta", "planetas", "planeta tierra", "pequeño planeta", "otro planeta"}
            or "asteroide" in cabeza
            or "estrella" in cabeza
            or cabeza in {"sol", "luna", "lunas"}
        ):
            scope, role = "celestial", "frame"
        elif cabeza == "tierra":
            scope, role = "global", "frame"
        else:
            scope, role = "global", "container"
        return {
            "geographic_scope": scope,
            "map_role": role,
            "mappable": False,
            "sense": _sentido(cabeza, decision, motivo),
        }
    if decision != "lugar":
        return {
            "geographic_scope": None,
            "map_role": "none",
            "mappable": False,
            "sense": _sentido(cabeza, decision, motivo),
        }
    scope = _sugerir_scope(cabeza, entidad)
    role = _sugerir_role(cabeza, entidad, scope)
    return {
        "geographic_scope": scope,
        "map_role": role,
        "mappable": _sugerir_mapeable(entidad, scope, role, marco),
        "sense": _sentido(cabeza, decision, motivo),
    }


def decidir_entidad(
    entidad: dict[str, Any],
    *,
    contexto: str = "",
    lexico: Lexico | None = None,
    marco: str = "world",
) -> dict[str, Any]:
    """Decide la admisión de una entidad y registra el motivo."""
    lexico = lexico or cargar_lexico()
    cabeza = normalizar_cabeza(str(entidad.get("head") or _texto_span(entidad)))
    texto_span = _texto_span(entidad)
    local = _contexto_local(contexto, entidad)
    reglas: list[str] = []

    contexto_dec = _regla_contexto(cabeza, texto_span, local, lexico)
    if contexto_dec:
        decision, motivo = contexto_dec
        reglas.append("contexto")
    elif cabeza in lexico.marco:
        decision, motivo = "marco", "marco"
        reglas.append("lexico:marco")
    elif cabeza in lexico.no_lugar_plano:
        categoria = lexico.categoria_no_lugar(cabeza) or "otro"
        decision, motivo = "no_lugar", f"no_lugar:{categoria}"
        reglas.append(f"lexico:no_lugar:{categoria}")
    elif cabeza in lexico.generico:
        decision, motivo = "generico", "generico"
        reglas.append("lexico:generico")
    elif cabeza in lexico.vago:
        decision, motivo = "generico", "vago"
        reglas.append("lexico:vago")
    elif cabeza in lexico.deictico:
        decision, motivo = "dudoso", "deictico_sin_antecedente"
        reglas.append("lexico:deictico")
    elif cabeza in lexico.ambiguo:
        decision, motivo = "dudoso", "ambiguo"
        reglas.append("lexico:ambiguo")
    elif cabeza in lexico.lugar:
        decision, motivo = "lugar", "lugar"
        reglas.append("lexico:lugar")
    else:
        tipo = str(entidad.get("type") or "UNKNOWN")
        if tipo in TIPOS_GEOGRAFICOS:
            decision, motivo = "lugar", "tipo_geografico"
            reglas.append(f"tipo:{tipo}")
        else:
            decision, motivo = "dudoso", "tipo_no_geografico"
            reglas.append(f"tipo:{tipo}")

    sugerencia = _sugerir(entidad, decision, cabeza, motivo, marco)
    return {
        "entity_id": str(entidad.get("id") or ""),
        "head": str(entidad.get("head") or ""),
        "cabeza_normalizada": cabeza,
        "span_text": texto_span,
        "spans": entidad.get("spans") or [],
        "tipo": entidad.get("type"),
        "place_class": entidad.get("place_class"),
        "named": entidad.get("named"),
        "decision": decision,
        "motivo": motivo,
        "reglas": reglas,
        "sugerencia": sugerencia,
    }


def _decision_de(decisiones: dict[str, dict[str, Any]], entidad_id: str) -> str | None:
    dato = decisiones.get(entidad_id)
    return dato.get("decision") if dato else None


def _evaluar_relacion(
    relacion: dict[str, Any], decisiones: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    rel_id = str(relacion.get("id") or "")
    fuente = str(relacion.get("source") or "")
    destino = str(relacion.get("target") or "")
    targets = [str(x) for x in (relacion.get("targets") or [])]
    ids = [fuente, destino] + targets
    faltantes = [x for x in ids if x not in decisiones]
    dec_fuente = _decision_de(decisiones, fuente)
    dec_destino = _decision_de(decisiones, destino)
    decs = [_decision_de(decisiones, x) for x in ids]
    base = {
        "doc_id": None,
        "id": rel_id,
        "predicate": relacion.get("predicate"),
        "source": fuente,
        "target": destino,
        "decision_source": dec_fuente,
        "decision_target": dec_destino,
        "motivo": "",
        "revision": False,
        "targets_conservados": targets,
    }
    if faltantes:
        base["motivo"] = "referencia_inexistente"
        return {"conservada": False, **base}
    if any(d in {"no_lugar", "generico"} for d in decs):
        base["motivo"] = "extremo_no_lugar"
        return {"conservada": False, **base}
    if relacion.get("predicate") == "contains":
        if dec_fuente not in {"lugar", "marco"} or dec_destino != "lugar":
            base["motivo"] = "contains_no_geografico"
            return {"conservada": False, **base}
    if any(d == "dudoso" for d in decs):
        base["revision"] = True
        base["motivo"] = "extremo_dudoso"
    conservados = [x for x in targets if _decision_de(decisiones, x) not in {"no_lugar", "generico"}]
    base["targets_conservados"] = conservados
    return {"conservada": True, **base}


def _evaluar_ruta(
    ruta: dict[str, Any], decisiones: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    ruta_id = str(ruta.get("id") or "")
    origen = str(ruta.get("origin") or "") or None
    destino = str(ruta.get("destination") or "") or None
    base = {
        "doc_id": None,
        "id": ruta_id,
        "origin": origen,
        "destination": destino,
        "decision_origin": _decision_de(decisiones, origen) if origen else None,
        "decision_destination": _decision_de(decisiones, destino) if destino else None,
        "motivo": "",
        "revision": False,
        "pasos_conservados": 0,
        "pasos_descartados": 0,
    }
    if origen and base["decision_origin"] in {"no_lugar", "generico"}:
        base["motivo"] = "origen_no_lugar"
        return {"conservada": False, **base}
    if destino and base["decision_destination"] in {"no_lugar", "generico"}:
        base["motivo"] = "destino_no_lugar"
        return {"conservada": False, **base}

    pasos_conservados: list[dict[str, Any]] = []
    pasos_descartados: list[dict[str, Any]] = []
    revision = False
    for paso in ruta.get("steps") or []:
        referencias = [paso.get("landmark"), paso.get("path")]
        decisiones_paso = [
            _decision_de(decisiones, str(ref)) for ref in referencias if ref
        ]
        if any(d in {"no_lugar", "generico"} for d in decisiones_paso):
            pasos_descartados.append(paso)
            continue
        if any(d == "dudoso" for d in decisiones_paso):
            revision = True
        pasos_conservados.append(paso)
    base["pasos_conservados"] = len(pasos_conservados)
    base["pasos_descartados"] = len(pasos_descartados)
    base["revision"] = revision
    if not pasos_conservados:
        base["motivo"] = "todos_los_pasos_no_lugar"
        return {"conservada": False, **base}
    if pasos_descartados:
        base["motivo"] = "pasos_descartados"
    elif revision:
        base["motivo"] = "paso_dudoso"
    return {"conservada": True, **base}


def procesar_documento(
    documento: dict[str, Any],
    *,
    contexto: str = "",
    lexico: Lexico | None = None,
    marco: str = "world",
) -> dict[str, Any]:
    """Procesa un documento y devuelve decisiones y filtros, sin modificarlo."""
    lexico = lexico or cargar_lexico()
    doc_id = str(documento.get("doc_id") or "")
    decisiones_lista = [
        decidir_entidad(entidad, contexto=contexto, lexico=lexico, marco=marco)
        for entidad in documento.get("entities") or []
    ]
    decisiones = {d["entity_id"]: d for d in decisiones_lista if d["entity_id"]}
    relaciones_conservadas: list[dict[str, Any]] = []
    relaciones_descartadas: list[dict[str, Any]] = []
    for relacion in documento.get("relations") or []:
        resultado = _evaluar_relacion(relacion, decisiones)
        resultado["doc_id"] = doc_id
        if resultado.pop("conservada"):
            relaciones_conservadas.append(resultado)
        else:
            relaciones_descartadas.append(resultado)
    rutas_conservadas: list[dict[str, Any]] = []
    rutas_descartadas: list[dict[str, Any]] = []
    for ruta in documento.get("routes") or []:
        resultado = _evaluar_ruta(ruta, decisiones)
        resultado["doc_id"] = doc_id
        if resultado.pop("conservada"):
            rutas_conservadas.append(resultado)
        else:
            rutas_descartadas.append(resultado)
    conteo = Counter(d["decision"] for d in decisiones_lista)
    return {
        "doc_id": doc_id,
        "status": documento.get("status"),
        "n_entidades": len(decisiones_lista),
        "conteo": {decision: conteo.get(decision, 0) for decision in DECISIONES},
        "entidades": decisiones_lista,
        "relaciones_conservadas": relaciones_conservadas,
        "relaciones_descartadas": relaciones_descartadas,
        "rutas_conservadas": rutas_conservadas,
        "rutas_descartadas": rutas_descartadas,
    }


def _resumen_documento(doc: dict[str, Any]) -> dict[str, Any]:
    return {
        "doc_id": doc["doc_id"],
        "status": doc.get("status"),
        "n_entidades": doc["n_entidades"],
        "conteo": doc["conteo"],
        "relaciones_conservadas": len(doc["relaciones_conservadas"]),
        "relaciones_descartadas": len(doc["relaciones_descartadas"]),
        "rutas_conservadas": len(doc["rutas_conservadas"]),
        "rutas_descartadas": len(doc["rutas_descartadas"]),
    }


def construir_reporte(
    documentos: list[dict[str, Any]],
    *,
    sistema: str | None = None,
    marco: str = "world",
    entrada: str | None = None,
) -> dict[str, Any]:
    """Agrega los resultados por documento en un informe único."""
    conteo = Counter()
    por_cabeza: Counter[tuple[str, str, str]] = Counter()
    ejemplos: dict[tuple[str, str, str], dict[str, Any]] = {}
    descartes: list[dict[str, Any]] = []
    dudosos: list[dict[str, Any]] = []
    relaciones_conservadas: list[dict[str, Any]] = []
    relaciones_descartadas: list[dict[str, Any]] = []
    rutas_conservadas: list[dict[str, Any]] = []
    rutas_descartadas: list[dict[str, Any]] = []

    for doc in documentos:
        for entidad in doc["entidades"]:
            clave = (entidad["cabeza_normalizada"], entidad["decision"], entidad["motivo"])
            conteo[entidad["decision"]] += 1
            por_cabeza[clave] += 1
            ejemplos.setdefault(
                clave,
                {
                    "doc_id": doc["doc_id"],
                    "entity_id": entidad["entity_id"],
                    "span_text": entidad["span_text"],
                    "tipo": entidad["tipo"],
                },
            )
            fila = {
                "doc_id": doc["doc_id"],
                "entity_id": entidad["entity_id"],
                "head": entidad["head"],
                "span_text": entidad["span_text"],
                "decision": entidad["decision"],
                "motivo": entidad["motivo"],
                "tipo": entidad["tipo"],
            }
            if entidad["decision"] in {"no_lugar", "generico"}:
                descartes.append(fila)
            elif entidad["decision"] == "dudoso":
                dudosos.append(fila)
        relaciones_conservadas.extend(doc["relaciones_conservadas"])
        relaciones_descartadas.extend(doc["relaciones_descartadas"])
        rutas_conservadas.extend(doc["rutas_conservadas"])
        rutas_descartadas.extend(doc["rutas_descartadas"])

    total_entidades = sum(conteo.values())
    cabezas = [
        {
            "cabeza": cabeza,
            "decision": decision,
            "motivo": motivo,
            "n": n,
            "ejemplo": ejemplos[(cabeza, decision, motivo)],
        }
        for (cabeza, decision, motivo), n in sorted(
            por_cabeza.items(), key=lambda x: (-x[1], x[0])
        )
    ]
    return {
        "version": VERSION,
        "sistema": sistema,
        "marco": marco,
        "entrada": entrada,
        "resumen": {
            "documentos": len(documentos),
            "documentos_con_entidades": sum(1 for d in documentos if d["n_entidades"]),
            "entidades": total_entidades,
            "relaciones": len(relaciones_conservadas) + len(relaciones_descartadas),
            "relaciones_conservadas": len(relaciones_conservadas),
            "relaciones_descartadas": len(relaciones_descartadas),
            "rutas": len(rutas_conservadas) + len(rutas_descartadas),
            "rutas_conservadas": len(rutas_conservadas),
            "rutas_descartadas": len(rutas_descartadas),
        },
        "decisiones": {decision: conteo.get(decision, 0) for decision in DECISIONES},
        "por_cabeza": cabezas,
        "descartes": descartes,
        "dudosos": dudosos,
        "relaciones_conservadas": relaciones_conservadas,
        "relaciones_descartadas": relaciones_descartadas,
        "rutas_conservadas": rutas_conservadas,
        "rutas_descartadas": rutas_descartadas,
        "documentos": [_resumen_documento(doc) for doc in documentos],
        "nota": (
            "El portero es un prototipo determinista de admisión. No modifica los "
            "documentos extraídos y no mide precisión: no hay gold. Sus decisiones "
            "son propuestas que la adjudicación humana debe revisar."
        ),
    }


def _md(texto: Any) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").strip()


def _tabla(lineas: list[str], cabecera: list[str], filas: list[list[Any]]) -> None:
    lineas.append("| " + " | ".join(cabecera) + " |")
    lineas.append("|" + "|".join(["---"] * len(cabecera)) + "|")
    for fila in filas:
        lineas.append("| " + " | ".join(_md(x) for x in fila) + " |")
    lineas.append("")


def render_markdown(reporte: dict[str, Any]) -> str:
    """Genera el informe Markdown a partir del reporte agregado."""
    resumen = reporte["resumen"]
    sistema = reporte.get("sistema") or "sin etiqueta"
    lineas: list[str] = [
        f"# Portero de admisión geográfica — {sistema}",
        "",
        "> **Estado:** prototipo determinista. No modifica los documentos originales, "
        "no produce gold y no mide precisión.",
        "",
        f"**Marco declarado:** `{reporte.get('marco')}`. "
        f"**Entrada:** `{reporte.get('entrada') or '—'}`.",
        "",
        "## 1. Resumen",
        "",
    ]
    _tabla(
        lineas,
        ["Métrica", "Valor"],
        [
            ["Documentos", resumen["documentos"]],
            ["Documentos con entidades", resumen["documentos_con_entidades"]],
            ["Entidades", resumen["entidades"]],
            ["Relaciones conservadas", resumen["relaciones_conservadas"]],
            ["Relaciones descartadas", resumen["relaciones_descartadas"]],
            ["Rutas conservadas", resumen["rutas_conservadas"]],
            ["Rutas descartadas", resumen["rutas_descartadas"]],
        ],
    )
    total = resumen["entidades"] or 1
    _tabla(
        lineas,
        ["Decisión", "Entidades", "%"],
        [
            [decision, n, f"{100 * n / total:.1f}%"]
            for decision, n in reporte["decisiones"].items()
        ],
    )

    lineas.extend(["## 2. Cabezas más frecuentes", ""])
    filas = [
        [
            item["cabeza"],
            item["decision"],
            item["motivo"],
            item["n"],
            item["ejemplo"]["span_text"],
            item["ejemplo"]["doc_id"],
        ]
        for item in reporte["por_cabeza"][:25]
    ]
    _tabla(lineas, ["Cabeza", "Decisión", "Motivo", "N", "Ejemplo", "Documento"], filas)

    lineas.extend(["## 3. Descartes", ""])
    if reporte["descartes"]:
        _tabla(
            lineas,
            ["Documento", "Span", "Decisión", "Motivo", "Tipo"],
            [
                [d["doc_id"], d["span_text"], d["decision"], d["motivo"], d["tipo"]]
                for d in reporte["descartes"][:40]
            ],
        )
        if len(reporte["descartes"]) > 40:
            lineas.append(
                f"Se muestran 40 de {len(reporte['descartes'])} descartes; "
                "el JSON contiene la lista completa.\n"
            )
    else:
        lineas.extend(["No se registraron descartes.", ""])

    lineas.extend(["## 4. Casos dudosos", ""])
    if reporte["dudosos"]:
        _tabla(
            lineas,
            ["Documento", "Span", "Motivo", "Tipo"],
            [
                [d["doc_id"], d["span_text"], d["motivo"], d["tipo"]]
                for d in reporte["dudosos"][:30]
            ],
        )
        if len(reporte["dudosos"]) > 30:
            lineas.append(
                f"Se muestran 30 de {len(reporte['dudosos'])} casos dudosos; "
                "el JSON contiene la lista completa.\n"
            )
    else:
        lineas.extend(["No se registraron casos dudosos.", ""])

    lineas.extend(["## 5. Relaciones y rutas filtradas", ""])
    if reporte["relaciones_descartadas"]:
        _tabla(
            lineas,
            ["Documento", "Relación", "Predicado", "Origen", "Destino", "Motivo"],
            [
                [
                    r["doc_id"],
                    r["id"],
                    r["predicate"],
                    r["decision_source"],
                    r["decision_target"],
                    r["motivo"],
                ]
                for r in reporte["relaciones_descartadas"][:30]
            ],
        )
    else:
        lineas.extend(["No se descartaron relaciones.", ""])
    if reporte["rutas_descartadas"]:
        _tabla(
            lineas,
            ["Documento", "Ruta", "Origen", "Destino", "Motivo", "Pasos conservados"],
            [
                [
                    r["doc_id"],
                    r["id"],
                    r["decision_origin"],
                    r["decision_destination"],
                    r["motivo"],
                    r["pasos_conservados"],
                ]
                for r in reporte["rutas_descartadas"][:30]
            ],
        )
    else:
        lineas.extend(["No se descartaron rutas.", ""])

    lineas.extend(["## 6. Documentos", ""])
    _tabla(
        lineas,
        ["Documento", "Estado", "Entidades", "Lugar", "Marco", "Genérico", "No-lugar", "Dudoso"],
        [
            [
                d["doc_id"],
                d["status"],
                d["n_entidades"],
                d["conteo"].get("lugar", 0),
                d["conteo"].get("marco", 0),
                d["conteo"].get("generico", 0),
                d["conteo"].get("no_lugar", 0),
                d["conteo"].get("dudoso", 0),
            ]
            for d in reporte["documentos"][:40]
        ],
    )
    if len(reporte["documentos"]) > 40:
        lineas.append(
            f"Se muestran 40 de {len(reporte['documentos'])} documentos; "
            "el JSON contiene la lista completa.\n"
        )

    lineas.extend(
        [
            "## 7. Lectura",
            "",
            "- `lugar` es una propuesta de admisión, no una posición en el mapa.",
            "- `marco` y `generico` no se descartan por error: no son marcadores mapeables.",
            "- `no_lugar` recoge personas, animales, plantas, vehículos, objetos, sustancias y abstractos.",
            "- `dudoso` exige adjudicación humana; el portero no resuelve la ambigüedad léxica por sí solo.",
            "- Una relación o una ruta se descarta cuando depende de un no-lugar; el documento original no se altera.",
            "",
            "## 8. Reproducción",
            "",
            "```powershell",
            "python -X utf8 -m extraccion.portero --entrada <carpeta> --ventanas <ventanas.jsonl> --salida <carpeta>",
            "```",
            "",
            "El informe JSON conserva la lista completa de decisiones, descartes y filtros. "
            "El Markdown muestra solo las primeras filas de cada tabla.",
            "",
        ]
    )
    return "\n".join(lineas)


def procesar_directorio(
    entrada: str | Path,
    *,
    ventanas: dict[str, str] | None = None,
    lexico: Lexico | None = None,
    marco: str = "world",
    sistema: str | None = None,
) -> dict[str, Any]:
    """Procesa un archivo o una carpeta de documentos JSON."""
    ruta = Path(entrada)
    lexico = lexico or cargar_lexico()
    if ruta.is_file():
        archivos = [ruta]
    else:
        archivos = sorted(ruta.glob("*.json"))
    documentos: list[dict[str, Any]] = []
    etiqueta = sistema
    for archivo in archivos:
        if archivo.name.startswith("_"):
            continue
        documento = json.loads(archivo.read_text(encoding="utf-8"))
        if etiqueta is None:
            etiqueta = (documento.get("metadata") or {}).get("extractor")
        doc_id = str(documento.get("doc_id") or archivo.stem)
        contexto = (ventanas or {}).get(doc_id, "")
        documentos.append(
            procesar_documento(
                documento, contexto=contexto, lexico=lexico, marco=marco
            )
        )
    return construir_reporte(
        documentos, sistema=etiqueta, marco=marco, entrada=str(entrada)
    )


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada de línea de comandos."""
    parser = argparse.ArgumentParser(
        description="Portero determinista de admisión de lugares geográficos."
    )
    parser.add_argument("--entrada", required=True, help="Documento o carpeta de documentos JSON.")
    parser.add_argument("--ventanas", default=None, help="JSONL con doc_id y texto de la ventana.")
    parser.add_argument("--salida", default="datos/reportes", help="Carpeta de informes.")
    parser.add_argument(
        "--lexico",
        default=str(Path(__file__).with_name("lexico_portero.json")),
        help="Ruta del léxico JSON.",
    )
    parser.add_argument("--json", default="portero.json", help="Nombre del informe JSON.")
    parser.add_argument("--md", default="portero.md", help="Nombre del informe Markdown.")
    parser.add_argument(
        "--marco",
        choices=["world", "regional", "local", "narrative", "none"],
        default="world",
        help="Marco de referencia para la sugerencia de mapeabilidad.",
    )
    parser.add_argument("--sistema", default=None, help="Etiqueta del sistema evaluado.")
    args = parser.parse_args(argv)

    lexico = cargar_lexico(args.lexico)
    ventanas = cargar_ventanas(args.ventanas) if args.ventanas else {}
    reporte = procesar_directorio(
        args.entrada,
        ventanas=ventanas,
        lexico=lexico,
        marco=args.marco,
        sistema=args.sistema,
    )
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    ruta_json = salida / args.json
    ruta_md = salida / args.md
    ruta_json.write_text(
        json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    ruta_md.write_text(render_markdown(reporte), encoding="utf-8")
    resumen = reporte["resumen"]
    print(
        f"Portero: {resumen['documentos']} documentos, {resumen['entidades']} entidades, "
        f"{resumen['relaciones_descartadas']} relaciones descartadas, "
        f"{resumen['rutas_descartadas']} rutas descartadas."
    )
    print(f"Decisiones: {reporte['decisiones']}")
    print(f"Informes: {ruta_json} y {ruta_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
