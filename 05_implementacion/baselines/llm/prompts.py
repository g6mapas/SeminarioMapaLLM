"""Prompts para los baselines B1 (zero-shot) y B2 (few-shot)."""
from __future__ import annotations

import json
from pathlib import Path

EJEMPLOS = Path(__file__).with_name("ejemplos_fewshot.json")

TIPOS = "LOCATION, GPE, FACILITY, LANDMARK, ROUTE, REGION, BOUNDARY, UNKNOWN"
CLASES = "real, historical, fictional, mixed, unknown"
MENCIONES = "literal, associative, deictic, generic"
GEOMETRIAS = "point, line, polygon"
PREDICADOS = (
    "north_of, south_of, east_of, west_of, northeast_of, northwest_of, "
    "southeast_of, southwest_of, left_of, right_of, in_front_of, behind, "
    "above, below, disconnected, externally_connected, partially_overlapping, "
    "equal, tangential_proper_part, non_tangential_proper_part, near, far_from, "
    "distance_of, parallel_to, aligned_with, facing, opposite, upstream_of, "
    "downstream_of, connected_to, crosses, contains, adjacent_to, between, surrounds"
)
CATEGORIAS = "direction, topology, distance, orientation, connectivity"
ACCIONES = "depart, arrive, cross, pass_through, return, move_towards, stop, follow"
MEDIOS = "walk, horse, ship, vehicle, unknown"


SISTEMA = f"""Eres un anotador experto de información espacial en textos en español.
Tu tarea es extraer entidades espaciales, relaciones y rutas de una sola oración.

Reglas de anotación:
1. Anota solo lugares, construcciones, regiones, rutas y límites. No anotes
   personas, animales, objetos ni conceptos, aunque se muevan.
2. El span de una mención incluye el determinante y los modificadores, pero no
   la preposición que la introduce. Si el artículo va fusionado con la
   preposición ("del", "al"), el span empieza en el sustantivo: en "al norte
   del río", la mención es "río".
3. Los offsets son índices de code points Unicode sobre la oración objetivo:
   `start` es inclusivo y `end` es exclusivo. La oración empieza en 0.
4. Toda relación y todo paso de ruta necesita al menos un span de evidencia
   dentro de la oración. La evidencia es la expresión que expresa la relación
   ("al norte de", "cerca de", "cruzó") o el verbo de movimiento.
5. No inventes lugares que el texto no menciona. Si no hay contenido espacial,
   devuelve listas vacías.
6. `place_class` solo puede ser `fictional` si el texto da indicios claros de
   un mundo inventado. En caso de duda, usa `unknown`.
7. `mention_type` es `generic` solo para clases sin referente específico
   ("cualquier montaña", "los ríos de la región"). Un lugar concreto aunque no
   tenga nombre es `literal`.
8. `position` no se anota en esta fase: no lo incluyas.
9. Los IDs deben ser únicos: `ent_001`, `ent_002`, ...; `rel_001`, ...;
   `route_001`, ....
10. Para `between`, usa `target` para el primer lugar y `targets` para la lista
    de lugares coordinados. Para `distance_of`, incluye `value`, `unit` y
    `distance_type` (`metric` o `travel_time`).
11. Devuelve únicamente un objeto JSON válido, sin cercas Markdown ni texto
    adicional. No repitas la oración en la salida.

Contrato de salida:
{{
  "entities": [
    {{
      "id": "ent_001",
      "spans": [{{"start": 0, "end": 0}}],
      "head": "sustantivo",
      "type": "{TIPOS}",
      "subtype": null,
      "place_class": "{CLASES}",
      "mention_type": "{MENCIONES}",
      "named": false,
      "geometry_type": "{GEOMETRIAS}",
      "referent": null,
      "attributes": {{}},
      "confidence": 0.0,
      "notes": null
    }}
  ],
  "relations": [
    {{
      "id": "rel_001",
      "source": "ent_001",
      "target": "ent_002",
      "predicate": "{PREDICADOS}",
      "category": "{CATEGORIAS}",
      "value": null,
      "unit": null,
      "distance_type": null,
      "frame": "absolute",
      "polarity": "positive",
      "modality": "asserted",
      "explicit": true,
      "evidence": [{{"start": 0, "end": 0}}],
      "confidence": 0.0,
      "notes": null
    }}
  ],
  "routes": [
    {{
      "id": "route_001",
      "actor": "protagonista",
      "actor_entity": null,
      "steps": [
        {{
          "order": 1,
          "action": "{ACCIONES}",
          "landmark": "ent_001",
          "path": null,
          "explicit": true,
          "evidence": [{{"start": 0, "end": 0}}],
          "notes": null
        }}
      ],
      "origin": null,
      "destination": null,
      "direction": null,
      "distance_total": null,
      "distance_unit": null,
      "means": "{MEDIOS}",
      "confidence": 0.0,
      "notes": null
    }}
  ]
}}
"""


def cargar_ejemplos(ruta: Path = EJEMPLOS) -> list[dict]:
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    ejemplos = datos.get("ejemplos")
    if not isinstance(ejemplos, list):
        raise ValueError(f"{ruta}: falta la lista 'ejemplos'")
    return [e for e in ejemplos if isinstance(e, dict) and e.get("texto")]


def _formatear_ejemplo(ejemplo: dict) -> str:
    anotacion = json.dumps(ejemplo["anotacion"], ensure_ascii=False, indent=2)
    return f"Oración: {ejemplo['texto']}\nAnotación:\n{anotacion}"


def prompt_usuario(
    fila: dict,
    ejemplos: list[dict] | None = None,
    notas: list[str] | None = None,
) -> str:
    texto = str(fila.get("oracion") or fila.get("texto") or "")
    lineas = [
        "Anota la siguiente oración objetivo.",
        "",
        f"Oración objetivo: {texto}",
    ]
    antes = fila.get("contexto_antes")
    despues = fila.get("contexto_despues")
    if antes:
        lineas.append(f"Contexto anterior (solo para desambiguar): {antes}")
    if despues:
        lineas.append(f"Contexto posterior (solo para desambiguar): {despues}")
    if notas:
        lineas.extend(["", *notas])
    lineas.extend(
        [
            "",
            "Recuerda: los offsets se refieren solo a la oración objetivo.",
        ]
    )
    if ejemplos:
        lineas.extend(["", "Ejemplos:", ""])
        lineas.extend(_formatear_ejemplo(e) for e in ejemplos)
        lineas.extend(["", "Ahora anota la oración objetivo."])
    return "\n".join(lineas)


def sistema_para_modo(modo: str) -> str:
    if modo == "zero-shot":
        return SISTEMA
    if modo == "few-shot":
        return SISTEMA
    raise ValueError(f"modo desconocido: {modo}")
