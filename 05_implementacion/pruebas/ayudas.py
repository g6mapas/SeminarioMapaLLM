"""Fixtures sintéticos compartidos por las pruebas del harness."""
from __future__ import annotations

from baselines.comun import documento_base, finalizar_documento, source_desde_fila


def entidad(
    id_: str,
    start: int,
    end: int,
    *,
    tipo: str = "LOCATION",
    clase: str = "real",
    mencion: str = "literal",
    named: bool = True,
    geometria: str = "point",
    texto: str | None = None,
    confianza: float = 0.9,
) -> dict:
    span = {"start": start, "end": end}
    if texto is not None:
        span["text"] = texto[start:end]
    return {
        "id": id_,
        "spans": [span],
        "head": "entidad",
        "surface_forms": ["entidad"],
        "type": tipo,
        "subtype": None,
        "place_class": clase,
        "mention_type": mencion,
        "named": named,
        "geometry_type": geometria,
        "referent": None,
        "position": None,
        "attributes": {},
        "confidence": confianza,
        "notes": None,
    }


def relacion(
    id_: str,
    source: str,
    target: str,
    *,
    predicado: str = "north_of",
    categoria: str = "direction",
    evidencia: tuple[int, int] = (0, 3),
    polaridad: str = "positive",
    modalidad: str = "asserted",
    explicit: bool = True,
    targets: list[str] | None = None,
    confianza: float = 0.9,
) -> dict:
    datos = {
        "id": id_,
        "source": source,
        "target": target,
        "predicate": predicado,
        "category": categoria,
        "value": None,
        "unit": None,
        "distance_type": None,
        "frame": "absolute",
        "polarity": polaridad,
        "modality": modalidad,
        "explicit": explicit,
        "evidence": [{"start": evidencia[0], "end": evidencia[1]}],
        "confidence": confianza,
        "notes": None,
    }
    if targets is not None:
        datos["targets"] = targets
    return datos


def ruta(
    id_: str,
    actor: str,
    pasos: list[tuple[str, str | None]],
    *,
    origen: str | None = None,
    destino: str | None = None,
    medio: str = "walk",
    confianza: float = 0.9,
) -> dict:
    return {
        "id": id_,
        "actor": actor,
        "actor_entity": None,
        "steps": [
            {
                "order": numero + 1,
                "action": accion,
                "landmark": landmark,
                "path": None,
                "explicit": True,
                "evidence": [{"start": 0, "end": 3}],
                "notes": None,
            }
            for numero, (accion, landmark) in enumerate(pasos)
        ],
        "origin": origen,
        "destination": destino,
        "direction": None,
        "distance_total": None,
        "distance_unit": None,
        "means": medio,
        "confidence": confianza,
        "notes": None,
    }


def documento(
    doc_id: str,
    *,
    entidades: list[dict] | None = None,
    relaciones: list[dict] | None = None,
    rutas: list[dict] | None = None,
    fuente: dict | None = None,
    extractor: str = "prueba",
) -> dict:
    doc = documento_base(
        doc_id, source_desde_fila(fuente or {}, doc_id), extractor
    )
    doc["entities"] = entidades or []
    doc["relations"] = relaciones or []
    doc["routes"] = rutas or []
    return finalizar_documento(doc)
