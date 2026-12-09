# Esquema de anotación espacial v0.2

> **Propósito:** fijar el contrato de datos para la anotación, la extracción automática y la evaluación. Es la versión operativa del esquema de `04_diseno/README.md`, extendida según `Propuesta_Extraccion_Robusta.md`.
>
> **Estado:** borrador para calibración con el corpus piloto. Se congela como v1.0 después del piloto y del cálculo de acuerdo interanotador.
>
> **Compatibilidad:** reemplaza a la versión 0.1 descrita en `04_diseno/README.md`. Los cambios se detallan en la sección 12.
>
> **Autoridad:** este documento y el JSON Schema de la sección 11 son la referencia para la implementación. Ante una contradicción entre la prosa y el esquema, prevalece el esquema, y la contradicción se registra como incidencia.
>
> **Nota de transición (2026-11-18):** `Nota_Alcance_Geografico.md` propone una prueba de admisión y tres ejes adicionales —`geographic_scope`, `map_role`, `mappable`, relativos a `metadata.map_frame`— que se materializan en el borrador `06_corpus/esquema/spatial-annotation-0.3.json`. La v0.2 sigue siendo la versión operativa del piloto: no se añaden esos campos hasta que la nota se apruebe. Si se aprueba, la anotación del piloto deberá distinguir explícitamente entre lugar, marco, genérico y no-lugar.

---

## 1. Principios

1. **Una sola estructura para espacio real y ficticio.** La diferencia está en `place_class` y en la estrategia de anclaje, no en la forma del dato.
2. **Evidencia obligatoria.** Toda entidad, relación y paso de ruta debe poder rastrearse hasta un intervalo del texto.
3. **Explicito e inferido se separan.** `explicit = false` exige `derived_from` no vacío.
4. **La negación y la modalidad no se colapsan.** Una relación negada o hipotética no genera una restricción dura en el solver.
5. **La posición no se inventa.** `position` es opcional y queda en `null` durante la extracción; el anclaje es una etapa posterior.
6. **El esquema es versionado y estricto.** `additionalProperties: false`; los campos nuevos requieren una versión nueva.

---

## 2. Estructura del documento

```json
{
  "schema_version": "0.2",
  "doc_id": "doc_001",
  "source": { "...": "..." },
  "status": "ok",
  "entities": [],
  "relations": [],
  "routes": [],
  "events": [],
  "uncertainty": {},
  "metadata": {}
}
```

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `schema_version` | string | sí | Debe ser `"0.2"` |
| `doc_id` | string | sí | Identificador del documento anotado |
| `source` | object | sí | Metadatos del texto y del modo espacial |
| `status` | string | sí | Estado del resultado: `ok`, `no_spatial_content` o `error` |
| `entities` | array | sí | Entidades espaciales; puede estar vacío |
| `relations` | array | sí | Relaciones binarias o n-arias; puede estar vacío |
| `routes` | array | sí | Rutas y secuencias de movimiento; puede estar vacío |
| `events` | array | no | Eventos con dimensión temporal |
| `uncertainty` | object | no | Incertidumbre global del documento |
| `metadata` | object | sí | Anotador, versión, iteración y avisos |

### 2.1. Estado del documento

`status` distingue tres situaciones que antes eran indistinguibles:

| Valor | Significado | Restricción |
|---|---|---|
| `ok` | La extracción encontró al menos una entidad, relación o ruta | Al menos una lista no vacía |
| `no_spatial_content` | La extracción terminó sin hallazgos | Las tres listas vacías |
| `error` | La extracción falló y el documento no es fiable | Debe existir una advertencia `error_llm:*` |

El estado se **deriva del contenido** y no se anota a mano. Un documento con
`status = ok` y las tres listas vacías es inválido: así un fallo silencioso no
puede confundirse con una oración legítimamente sin contenido espacial.

---

## 3. Entidades

| Campo | Tipo | Obligatorio | Valores / restricción |
|---|---|---|---|
| `id` | string | sí | `^ent_[0-9]{3,}$`, único en el documento |
| `spans` | array | sí | Al menos un intervalo `{start, end}`; `start < end` |
| `head` | string | sí | Palabra núcleo de la mención |
| `surface_forms` | array | no | Variantes superficiales |
| `type` | enum | sí | `LOCATION`, `GPE`, `FACILITY`, `LANDMARK`, `ROUTE`, `REGION`, `BOUNDARY`, `UNKNOWN` |
| `subtype` | string/null | no | Vocabulario abierto controlado |
| `place_class` | enum | sí | `real`, `historical`, `fictional`, `mixed`, `unknown` |
| `mention_type` | enum | sí | `literal`, `associative`, `deictic`, `generic` |
| `named` | boolean | sí | Nombre propio o no |
| `geometry_type` | enum | sí | `point`, `line`, `polygon` |
| `referent` | string/null | no | Identificador de gazetteer o Wikidata |
| `position` | object/null | no | Coordenadas; `null` en extracción |
| `attributes` | object | no | Atributos adicionales |
| `confidence` | number | sí | \([0,1]\) |
| `notes` | string/null | no | Observaciones del anotador |

**Convención de spans.** Los offsets son índices de code points Unicode sobre el texto (`start` inclusivo, `end` exclusivo). El span de entidad incluye el determinante y los modificadores, pero no la preposición que lo introduce. Si el artículo va fusionado con la preposición («del», «al»), empieza en el sustantivo: en «al norte del río», la mención es «río».

### 3.1. Tipos de entidad

| Tipo | Uso | Ejemplos |
|---|---|---|
| `LOCATION` | Lugar físico no administrativo | río, bosque, valle, mar, lago |
| `GPE` | Entidad político-administrativa | país, ciudad, región, provincia, comuna |
| `FACILITY` | Construcción o institución | castillo, posada, puerto, estación, iglesia |
| `LANDMARK` | Punto de referencia natural o cultural | montaña, faro, monumento, cordillera |
| `ROUTE` | Elemento lineal de tránsito | camino, sendero, calle, ruta |
| `REGION` | Extensión territorial | reino, comarca, territorio, provincia histórica |
| `BOUNDARY` | Línea de separación o límite | frontera, costa, límite administrativo |
| `UNKNOWN` | Tipo no determinado | — |

**Regla:** si duda entre `LOCATION` y `LANDMARK`, use `LOCATION` para elementos naturales extensos y `LANDMARK` para puntos de referencia identificables. Si duda entre `GPE` y `REGION`, use `GPE` cuando exista una entidad administrativa reconocible y `REGION` para extensiones culturales o narrativas.

### 3.2. Clases de lugar

| Clase | Criterio | Ejemplo |
|---|---|---|
| `real` | Existe en un gazetteer contemporáneo | Santiago, río Biobío |
| `historical` | Existió o cambió de nombre, límites o estatus | Constantinopla, Basreh |
| `fictional` | No existe ni existió; el texto lo construye | Mordor, la Comarca |
| `mixed` | Lugar real transformado por la ficción | "el Santiago de 2050", "la España de Cervantes" |
| `unknown` | Sin evidencia suficiente | "la ciudad" sin antecedente |

**Regla de prudencia:** la ausencia en un gazetteer **no** basta para marcar `fictional`. Use `unknown` por defecto y reserve `fictional` para mundos inventados, geografía imposible o indicios textuales claros. La clase se revisa en la adjudicación.

### 3.3. Tipos de mención

| Tipo | Definición | Efecto |
|---|---|---|
| `literal` | Designa un lugar y debe anclarse | Candidata a geocodificación o solver |
| `associative` | Metonimia, gentilicio o institución; no es una ubicación | No se ancla |
| `deictic` | Depende de un antecedente discursivo ("allí", "más arriba") | Se enlaza al antecedente; si no se resuelve, `unknown` |
| `generic` | Clase de lugar sin referente específico en el discurso ("los ríos de la región", "cualquier montaña") | No se ancla; puede participar en relaciones |

---

## 4. Relaciones

| Campo | Tipo | Obligatorio | Valores / restricción |
|---|---|---|---|
| `id` | string | sí | `^rel_[0-9]{3,}$` |
| `source` | string | sí | ID de entidad |
| `target` | string | sí | ID de entidad (landmark principal) |
| `targets` | array | no | Landmarks adicionales para relaciones n-arias |
| `predicate` | enum | sí | Inventario de la sección 4.1 |
| `category` | enum | sí | `direction`, `topology`, `distance`, `orientation`, `connectivity` |
| `value` | number/null | no | Valor numérico de distancia |
| `unit` | string/null | no | Unidad declarada ("km", "leguas", "días de camino") |
| `distance_type` | enum/null | no | `metric`, `travel_time`, `qualitative` |
| `frame` | enum | sí | `absolute`, `relative`, `intrinsic` |
| `polarity` | enum | sí | `positive`, `negative` |
| `modality` | enum | sí | `asserted`, `hypothetical`, `negated` |
| `explicit` | boolean | sí | Verdadero si el texto la declara |
| `derived_from` | array | condicional | Obligatorio si `explicit = false` |
| `evidence` | array | sí | Al menos un intervalo |
| `confidence` | number | sí | \([0,1]\) |
| `notes` | string/null | no | Expresión original o aclaración |

### 4.1. Inventario de predicados

| Categoría | Predicados |
|---|---|
| Dirección cardinal | `north_of`, `south_of`, `east_of`, `west_of`, `northeast_of`, `northwest_of`, `southeast_of`, `southwest_of` |
| Dirección relativa | `left_of`, `right_of`, `in_front_of`, `behind`, `above`, `below` |
| Topología | `disconnected`, `externally_connected`, `partially_overlapping`, `equal`, `tangential_proper_part`, `non_tangential_proper_part` |
| Distancia | `near`, `far_from`, `distance_of` |
| Orientación | `parallel_to`, `aligned_with`, `facing`, `opposite`, `upstream_of`, `downstream_of` |
| Conectividad | `connected_to`, `crosses`, `contains`, `adjacent_to`, `between`, `surrounds` |

**Regla de canonicalización:** no se anotan predicados inversos. Si el texto dice "el río está al sur del castillo", se anota `source = río`, `target = castillo`, `predicate = south_of`. No se crea `north_of` con los argumentos invertidos.

**Regla de n-ariedad:** `between` usa `target` para el primer landmark y `targets` para los adicionales. El orden sigue el orden del texto. Ejemplo: "el pueblo está entre la montaña y el mar" → `source = pueblo`, `target = montaña`, `targets = [mar]`.

**Regla de RCC8:** úselo solo cuando la topología sea inequívoca. Para "junto a", "a orillas de" o "al borde de", use `adjacent_to`; para "dentro de", `contains`; para "separado de", `disconnected`. No fuerce una relación RCC8 si el texto no la sustenta.

### 4.2. Distancias

- `distance_of` exige `value`, `unit` y `distance_type`.
- `near` y `far_from` son cualitativas; no llevan `value` salvo que el texto indique un umbral explícito.
- No se convierten unidades en la anotación. "Tres leguas" se registra como `value = 3`, `unit = "leguas"`; la conversión es una decisión posterior y debe documentarse.
- "A dos días de camino" se registra como `distance_type = "travel_time"`, `value = 2`, `unit = "días de camino"`.
- "A un tiro de piedra" se registra como `near`, `distance_type = "qualitative"`, sin valor numérico.

### 4.3. Polaridad y modalidad

| Caso | `polarity` | `modality` | Efecto |
|---|---|---|---|
| "El castillo está al norte del río" | `positive` | `asserted` | Restricción dura |
| "El castillo no está al norte del río" | `negative` | `negated` | No genera restricción positiva |
| "Quizá esté al norte del río" | `positive` | `hypothetical` | Restricción blanda o nula |
| "No está lejos de la costa" | `negative` | `asserted` | No implica `near` automáticamente |

**Regla:** una relación con `polarity = negative` o `modality != asserted` se conserva en la anotación, pero el solver no la trata como restricción dura. El extractor debe predecir estos campos; no se eliminan.

---

## 5. Rutas

| Campo | Tipo | Obligatorio | Valores / restricción |
|---|---|---|---|
| `id` | string | sí | `^route_[0-9]{3,}$` |
| `actor` | string | sí | Descripción del actor ("protagonista", "el ejército") |
| `actor_entity` | string/null | no | ID de entidad si el actor está anotado |
| `steps` | array | sí | Al menos un paso |
| `origin` | string/null | no | ID de entidad |
| `destination` | string/null | no | ID de entidad |
| `direction` | enum/null | no | `north`, `south`, `east`, `west`, `northeast`, `northwest`, `southeast`, `southwest`, `upstream`, `downstream`, `unknown` |
| `distance_total` | number/null | no | Distancia total declarada |
| `distance_unit` | string/null | no | Unidad declarada |
| `means` | enum | sí | `walk`, `horse`, `ship`, `vehicle`, `unknown` |
| `confidence` | number | sí | \([0,1]\) |
| `notes` | string/null | no | Aclaraciones |

### 5.1. Pasos de ruta

| Campo | Tipo | Obligatorio | Valores / restricción |
|---|---|---|---|
| `order` | integer | sí | \(\geq 1\), consecutivo y único |
| `action` | enum | sí | `depart`, `arrive`, `cross`, `pass_through`, `return`, `move_towards`, `stop`, `follow` |
| `landmark` | string/null | no | ID de entidad |
| `path` | string/null | no | ID de entidad lineal |
| `explicit` | boolean | sí | Verdadero si el texto declara el paso |
| `evidence` | array | sí | Al menos un intervalo |
| `notes` | string/null | no | Aclaraciones |

### 5.2. Acciones

| Acción | Uso | Ejemplo |
|---|---|---|
| `depart` | Sale de un lugar | "salió de la aldea" |
| `arrive` | Llega a un lugar | "llegó al castillo" |
| `cross` | Atraviesa una línea o barrera | "cruzó el río", "cruzó la frontera" |
| `pass_through` | Atraviesa una entidad areal | "atravesó el bosque" |
| `return` | Regresa a un lugar previo | "volvió a la aldea" |
| `move_towards` | Se dirige sin llegar | "se dirigió hacia el puerto" |
| `stop` | Se detiene | "se detuvo en la posada" |
| `follow` | Sigue una entidad lineal | "siguió el camino", "remontó el río" |

**Regla:** sin actor no hay ruta. "El camino sube desde el valle hasta el puerto" describe un trayecto, pero no un desplazamiento de un actor; se anota como entidad `ROUTE` con relaciones `connected_to` a sus extremos, no como `route`.

**Regla:** los pasos implícitos se anotan con `explicit = false` y se justifican en `notes`. Ejemplo: "cruzó el bosque y llegó a la aldea" no declara la salida del bosque; no se inventa un paso `depart` salvo que sea necesario para la coherencia y se marque como inferido.

---

## 6. Eventos

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `id` | string | sí | `^evt_[0-9]{3,}$` |
| `description` | string | sí | Descripción breve |
| `entity_refs` | array | sí | IDs de entidades participantes |
| `time` | object/null | no | Tipo, relación y referencia temporal |
| `evidence` | array | sí | Al menos un intervalo |

La temporalidad se modela como orden relativo (`before`, `after`, `during`, `previously`, `simultaneous`) salvo que el texto declare una fecha absoluta.

---

## 7. Evidencia

Sobre la oración «El castillo estaba al norte del río», la evidencia de la relación `north_of` es:

```json
{
  "start": 19,
  "end": 35,
  "kind": "direct",
  "text": "al norte del río"
}
```

| Campo | Tipo | Obligatorio | Valores |
|---|---|---|---|
| `start` | integer | sí | \(\geq 0\) |
| `end` | integer | sí | \(> start\) |
| `kind` | enum | no | `direct`, `supporting`, `inferred` |
| `text` | string | no | Texto del intervalo, para auditoría |

**Reglas de evidencia:**

1. La evidencia de una entidad es la mención mínima, con determinante si lo hay, sin la preposición que la introduce. Si el artículo va fusionado con la preposición («del», «al»), el span empieza en el sustantivo: en «al norte del río», la mención es «río».
2. La evidencia de una relación incluye el predicado y el argumento contiguo; el otro argumento se enlaza mediante `source` o `target`. No se usa la oración completa si basta el predicado con su argumento. Si los argumentos están en oraciones distintas, se usan varias evidencias.
3. La evidencia de un paso de ruta es la cláusula mínima con el verbo y sus argumentos.
4. La evidencia inferida usa la premisa, no la conclusión, y se marca `kind = inferred`.
5. Un span fuera del texto o que no contenga la mención es un error `E001`.

---

## 8. Incertidumbre

```json
{
  "level": "medium",
  "sources": ["qualitative_distance", "ambiguous_toponym"],
  "notes": "La distancia 'cerca' no tiene referencia métrica."
}
```

| Campo | Tipo | Valores |
|---|---|---|
| `level` | enum | `low`, `medium`, `high`, `unknown` |
| `sources` | array | vocabulario controlado |
| `notes` | string/null | aclaración |

La incertidumbre global no reemplaza la confianza por elemento; la complementa.

---

## 9. Metadatos

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `annotator` | string | sí | Iniciales o identificador del anotador |
| `extractor` | string/null | no | Nombre del extractor si hubo preanotación |
| `model` | string/null | no | Modelo y versión |
| `timestamp` | string | sí | ISO-8601 |
| `iteration` | integer | sí | 0 para anotación humana; \(>0\) para rondas de reparación |
| `warnings` | array | no | Avisos de validación |
| `history_ref` | string/null | no | Referencia al registro de iteraciones |

---

## 10. Invariantes

El esquema JSON no puede expresar todas las restricciones; el validador de implementación debe comprobar:

1. **IDs únicos:** no se repiten dentro de `entities`, `relations`, `routes` ni `events`.
2. **Referencias existentes:** toda relación y todo paso de ruta apuntan a entidades existentes.
3. **Evidencia válida:** `0 <= start < end <= len(texto)`.
4. **Inferencia justificada:** `explicit = false` implica `derived_from` no vacío.
5. **Distancia completa:** `distance_of` implica `value`, `unit` y `distance_type`.
6. **N-ariedad:** `between` usa `targets` con al menos un landmark adicional.
7. **No reflexividad:** `source != target` salvo `predicate = equal`.
8. **Pasos ordenados:** `order` consecutivo desde 1, sin duplicados.
9. **Confianza:** todos los valores en \([0,1]\).
10. **Clase y anclaje:** `mention_type = associative` no debe recibir posición ni referente geográfico.
11. **Coherencia de ruta:** si `origin` y `destination` existen, deben aparecer en el primer y último paso (o justificarse en `notes`).
12. **Evidencia obligatoria:** entidades, relaciones y pasos de ruta tienen al menos una evidencia.
13. **Texto del span:** si `text` está presente, debe coincidir con el fragmento original.
14. **Head:** `head` debe aparecer en el span; si no, se emite una advertencia.
15. **Targets:** `targets` no repite el `target` principal ni contiene duplicados.
16. **Trazabilidad:** `doc_id` coincide con el nombre del archivo y `metadata.annotator` está identificado (advertencias).

La correspondencia con los códigos del validador es: A017 (IDs), A004/A018 (referencias), A009 (evidencia fuera del texto), A006 (inferencia), A012 (distancia), A013 (n-ariedad), A022 (reflexividad), A008 (orden), A014 (confianza), A015 (clase y anclaje), A016 (coherencia de ruta), A003/A021 (evidencia obligatoria), A019 (texto del span), A020 (`head`), A023 (`targets`), A024/A025 (trazabilidad), A026 (coherencia entre `status` y las advertencias). Los códigos A001, A002, A005, A007 y A010 cubren tipo, clase, predicado, actor y tripletas duplicadas; A011 (negación no marcada) requiere revisión manual. El Anexo B de `Guia_Anotacion.md` describe cada código.

---

## 11. JSON Schema

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://example.org/seminario-mapa-llm/spatial-annotation-0.2.json",
  "title": "Anotación espacial v0.2",
  "type": "object",
  "additionalProperties": false,
  "required": ["schema_version", "doc_id", "source", "status", "entities", "relations", "routes", "metadata"],
  "properties": {
    "schema_version": { "const": "0.2" },
    "doc_id": { "type": "string", "minLength": 1 },
    "source": { "$ref": "#/$defs/source" },
    "status": {
      "description": "Estado del resultado. `ok` si hay contenido espacial; `no_spatial_content` si la extracción terminó sin hallazgos; `error` si la extracción falló y el documento no es fiable.",
      "enum": ["ok", "no_spatial_content", "error"]
    },
    "entities": { "type": "array", "items": { "$ref": "#/$defs/entity" } },
    "relations": { "type": "array", "items": { "$ref": "#/$defs/relation" } },
    "routes": { "type": "array", "items": { "$ref": "#/$defs/route" } },
    "events": { "type": "array", "items": { "$ref": "#/$defs/event" } },
    "uncertainty": { "$ref": "#/$defs/uncertainty" },
    "metadata": { "$ref": "#/$defs/metadata" }
  },
  "allOf": [
    {
      "if": { "properties": { "status": { "const": "no_spatial_content" } }, "required": ["status"] },
      "then": {
        "properties": {
          "entities": { "maxItems": 0 },
          "relations": { "maxItems": 0 },
          "routes": { "maxItems": 0 }
        }
      }
    },
    {
      "if": { "properties": { "status": { "const": "ok" } }, "required": ["status"] },
      "then": {
        "anyOf": [
          { "properties": { "entities": { "minItems": 1 } } },
          { "properties": { "relations": { "minItems": 1 } } },
          { "properties": { "routes": { "minItems": 1 } } }
        ]
      }
    }
  ],
  "$defs": {
    "span": {
      "type": "object",
      "additionalProperties": false,
      "required": ["start", "end"],
      "properties": {
        "start": { "type": "integer", "minimum": 0 },
        "end": { "type": "integer", "minimum": 0 },
        "kind": { "enum": ["direct", "supporting", "inferred"] },
        "text": { "type": "string" }
      }
    },
    "position": {
      "type": "object",
      "additionalProperties": false,
      "required": ["x", "y", "crs"],
      "properties": {
        "x": { "type": ["number", "null"] },
        "y": { "type": ["number", "null"] },
        "elevation": { "type": ["number", "null"] },
        "crs": { "type": "string" }
      }
    },
    "source": {
      "type": "object",
      "additionalProperties": false,
      "required": ["text_id", "language", "genre", "reference_frame", "spatial_mode"],
      "properties": {
        "text_id": { "type": "string", "minLength": 1 },
        "title": { "type": ["string", "null"] },
        "author": { "type": ["string", "null"] },
        "year": { "type": ["integer", "null"] },
        "language": { "const": "es" },
        "genre": { "enum": ["geographic", "literary", "historical", "fictional", "mixed"] },
        "reference_frame": { "enum": ["absolute", "relative", "intrinsic", "mixed"] },
        "spatial_mode": { "enum": ["geographic", "relative", "mixed"] },
        "license": { "type": ["string", "null"] },
        "url": { "type": ["string", "null"] }
      }
    },
    "entity": {
      "type": "object",
      "additionalProperties": false,
      "required": ["id", "spans", "head", "type", "place_class", "mention_type", "named", "geometry_type", "confidence"],
      "properties": {
        "id": { "type": "string", "pattern": "^ent_[0-9]{3,}$" },
        "spans": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/span" } },
        "head": { "type": "string", "minLength": 1 },
        "surface_forms": { "type": "array", "items": { "type": "string" } },
        "type": { "enum": ["LOCATION", "GPE", "FACILITY", "LANDMARK", "ROUTE", "REGION", "BOUNDARY", "UNKNOWN"] },
        "subtype": { "type": ["string", "null"] },
        "place_class": { "enum": ["real", "historical", "fictional", "mixed", "unknown"] },
        "mention_type": { "enum": ["literal", "associative", "deictic", "generic"] },
        "named": { "type": "boolean" },
        "geometry_type": { "enum": ["point", "line", "polygon"] },
        "referent": { "type": ["string", "null"] },
        "position": { "oneOf": [{ "type": "null" }, { "$ref": "#/$defs/position" }] },
        "attributes": { "type": "object" },
        "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
        "notes": { "type": ["string", "null"] }
      }
    },
    "relation": {
      "type": "object",
      "additionalProperties": false,
      "required": ["id", "source", "target", "predicate", "category", "frame", "polarity", "modality", "explicit", "evidence", "confidence"],
      "properties": {
        "id": { "type": "string", "pattern": "^rel_[0-9]{3,}$" },
        "source": { "type": "string", "pattern": "^ent_[0-9]{3,}$" },
        "target": { "type": "string", "pattern": "^ent_[0-9]{3,}$" },
        "targets": { "type": "array", "minItems": 1, "items": { "type": "string", "pattern": "^ent_[0-9]{3,}$" } },
        "predicate": {
          "enum": [
            "north_of", "south_of", "east_of", "west_of",
            "northeast_of", "northwest_of", "southeast_of", "southwest_of",
            "left_of", "right_of", "in_front_of", "behind", "above", "below",
            "disconnected", "externally_connected", "partially_overlapping", "equal",
            "tangential_proper_part", "non_tangential_proper_part",
            "near", "far_from", "distance_of",
            "parallel_to", "aligned_with", "facing", "opposite", "upstream_of", "downstream_of",
            "connected_to", "crosses", "contains", "adjacent_to", "between", "surrounds"
          ]
        },
        "category": { "enum": ["direction", "topology", "distance", "orientation", "connectivity"] },
        "value": { "type": ["number", "null"] },
        "unit": { "type": ["string", "null"] },
        "distance_type": { "enum": ["metric", "travel_time", "qualitative", null] },
        "frame": { "enum": ["absolute", "relative", "intrinsic"] },
        "polarity": { "enum": ["positive", "negative"] },
        "modality": { "enum": ["asserted", "hypothetical", "negated"] },
        "explicit": { "type": "boolean" },
        "derived_from": { "type": "array", "items": { "type": "string", "pattern": "^rel_[0-9]{3,}$" } },
        "evidence": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/span" } },
        "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
        "notes": { "type": ["string", "null"] }
      },
      "allOf": [
        {
          "if": { "properties": { "explicit": { "const": false } }, "required": ["explicit"] },
          "then": {
            "required": ["derived_from"],
            "properties": { "derived_from": { "minItems": 1 } }
          }
        },
        {
          "if": { "properties": { "predicate": { "const": "distance_of" } }, "required": ["predicate"] },
          "then": {
            "required": ["value", "unit", "distance_type"],
            "properties": { "distance_type": { "enum": ["metric", "travel_time"] } }
          }
        }
      ]
    },
    "route_step": {
      "type": "object",
      "additionalProperties": false,
      "required": ["order", "action", "explicit", "evidence"],
      "properties": {
        "order": { "type": "integer", "minimum": 1 },
        "action": { "enum": ["depart", "arrive", "cross", "pass_through", "return", "move_towards", "stop", "follow"] },
        "landmark": { "type": ["string", "null"], "pattern": "^ent_[0-9]{3,}$" },
        "path": { "type": ["string", "null"], "pattern": "^ent_[0-9]{3,}$" },
        "explicit": { "type": "boolean" },
        "evidence": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/span" } },
        "notes": { "type": ["string", "null"] }
      }
    },
    "route": {
      "type": "object",
      "additionalProperties": false,
      "required": ["id", "actor", "steps", "means", "confidence"],
      "properties": {
        "id": { "type": "string", "pattern": "^route_[0-9]{3,}$" },
        "actor": { "type": "string", "minLength": 1 },
        "actor_entity": { "type": ["string", "null"], "pattern": "^ent_[0-9]{3,}$" },
        "steps": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/route_step" } },
        "origin": { "type": ["string", "null"], "pattern": "^ent_[0-9]{3,}$" },
        "destination": { "type": ["string", "null"], "pattern": "^ent_[0-9]{3,}$" },
        "direction": { "enum": ["north", "south", "east", "west", "northeast", "northwest", "southeast", "southwest", "upstream", "downstream", "unknown", null] },
        "distance_total": { "type": ["number", "null"] },
        "distance_unit": { "type": ["string", "null"] },
        "means": { "enum": ["walk", "horse", "ship", "vehicle", "unknown"] },
        "confidence": { "type": "number", "minimum": 0, "maximum": 1 },
        "notes": { "type": ["string", "null"] }
      }
    },
    "time": {
      "type": "object",
      "additionalProperties": false,
      "required": ["type"],
      "properties": {
        "type": { "enum": ["absolute", "relative"] },
        "relation": { "enum": ["before", "after", "during", "previously", "simultaneous"] },
        "reference": { "type": ["string", "null"] },
        "value": { "type": ["string", "null"] }
      }
    },
    "event": {
      "type": "object",
      "additionalProperties": false,
      "required": ["id", "description", "entity_refs", "evidence"],
      "properties": {
        "id": { "type": "string", "pattern": "^evt_[0-9]{3,}$" },
        "description": { "type": "string", "minLength": 1 },
        "entity_refs": { "type": "array", "items": { "type": "string", "pattern": "^ent_[0-9]{3,}$" } },
        "time": { "oneOf": [{ "type": "null" }, { "$ref": "#/$defs/time" }] },
        "evidence": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/span" } }
      }
    },
    "uncertainty": {
      "type": "object",
      "additionalProperties": false,
      "properties": {
        "level": { "enum": ["low", "medium", "high", "unknown"] },
        "sources": { "type": "array", "items": { "type": "string" } },
        "notes": { "type": ["string", "null"] }
      }
    },
    "metadata": {
      "type": "object",
      "additionalProperties": false,
      "required": ["annotator", "timestamp", "iteration"],
      "properties": {
        "annotator": { "type": "string", "minLength": 1 },
        "extractor": { "type": ["string", "null"] },
        "model": { "type": ["string", "null"] },
        "timestamp": { "type": "string", "format": "date-time" },
        "iteration": { "type": "integer", "minimum": 0 },
        "warnings": { "type": "array", "items": { "type": "string" } },
        "history_ref": { "type": ["string", "null"] }
      }
    }
  }
}
```

---

## 12. Cambios respecto de la versión 0.1

| Cambio | v0.1 | v0.2 | Motivo |
|---|---|---|---|
| Spans | un `span` y offsets sueltos | array `spans` con `start`/`end` | Menciones múltiples y evidencia uniforme |
| Tipos de mención | `literal`, `associative` | añade `deictic`, `generic` | Deixis y genéricos son frecuentes en español |
| Polaridad y modalidad | ausentes | `polarity`, `modality` | No convertir negaciones o hipótesis en restricciones duras |
| Relaciones n-arias | no previstas | `targets` | "entre A y B" no cabe en una relación binaria |
| Distancia | `value`/`unit` | añade `distance_type` | Distinguir metros, tiempo de viaje y cualitativo |
| Tipos de entidad | sin `BOUNDARY` | añade `BOUNDARY` | Fronteras y costas son lineales y no son rutas |
| Predicados | sin `opposite`, `upstream_of`, `downstream_of`, `surrounds` | añadidos | Fenómenos frecuentes en textos en español |
| Evidencia | objeto único | array con `kind` | Evidencia directa, de apoyo e inferida |
| Rutas | `direction`, `distance_total` parciales | `direction`, `distance_total`, `distance_unit`, `actor_entity` | Rutas sin destino explícito y unidades declaradas |
| Posición | obligatoria en la práctica | opcional y `null` en extracción | Separar extracción de anclaje |
| Validación | prosa | JSON Schema + invariantes | Contrato ejecutable |
| Estado del resultado | ausente | `status` (`ok`, `no_spatial_content`, `error`) | Distinguir un vacío legítimo de un fallo de extracción |
| Metadatos | básicos | `iteration`, `history_ref`, `warnings` | Trazabilidad del bucle Actor–Crítico |

---

## 13. Validación e implementación

### 13.1. Capas de validación

1. **Sintáctica:** JSON Schema 2020-12 con `jsonschema` o `Pydantic` en modo estricto.
2. **Semántica:** invariantes de la sección 10, implementadas como funciones puras.
3. **Cruzada:** referencias entre entidades, relaciones y rutas; evidencia dentro del texto.
4. **De dominio:** reglas del Crítico (`E001`–`E012`) descritas en la propuesta.

### 13.2. Pydantic (esquema de implementación)

```python
from pydantic import BaseModel, Field, field_validator
from typing import Literal

class Span(BaseModel):
    start: int = Field(ge=0)
    end: int = Field(gt=0)
    kind: Literal["direct", "supporting", "inferred"] = "direct"
    text: str | None = None

    @field_validator("end")
    @classmethod
    def end_after_start(cls, v, info):
        if v <= info.data.get("start", 0):
            raise ValueError("end debe ser mayor que start")
        return v

class Entity(BaseModel):
    id: str = Field(pattern=r"^ent_[0-9]{3,}$")
    spans: list[Span] = Field(min_length=1)
    head: str = Field(min_length=1)
    type: Literal["LOCATION", "GPE", "FACILITY", "LANDMARK", "ROUTE", "REGION", "BOUNDARY", "UNKNOWN"]
    place_class: Literal["real", "historical", "fictional", "mixed", "unknown"]
    mention_type: Literal["literal", "associative", "deictic", "generic"]
    named: bool
    geometry_type: Literal["point", "line", "polygon"]
    confidence: float = Field(ge=0, le=1)
```

La implementación completa debe generarse desde el JSON Schema para evitar divergencias. Pydantic se usa para validación en tiempo de ejecución y para serializar.

### 13.3. Exportación desde INCEpTION

| Capa de INCEpTION | Campo JSON |
|---|---|
| `entity` (span) | `entities[]` |
| `spatial_relation` (span) | `relations[]` |
| `role_source` (relación) | `relations[].source` |
| `role_target` (relación) | `relations[].target` |
| `role_target_2` (relación) | `relations[].targets[]` |
| `route` (span) | `routes[]` |
| `route_step` (span) | `routes[].steps[]` |
| `has_step` (relación) | vínculo ruta–paso |
| `step_landmark` (relación) | `steps[].landmark` |
| `step_path` (relación) | `steps[].path` |

Los offsets de INCEpTION se convierten a `start`/`end` en caracteres UTF-16 o code points, según la configuración del proyecto. **Decisión obligatoria:** usar code points Unicode y documentarlo; de lo contrario, los spans se desalinean con emojis o caracteres compuestos.

---

## 14. Decisiones abiertas

| Decisión | Opciones | Criterio |
|---|---|---|
| Representación de `between` | `targets` vs. relación n-aria explícita | simplicidad de exportación |
| RCC8 | obligatorio vs. opcional | acuerdo interanotador |
| Unidades | conservar la unidad original vs. normalizar | trazabilidad vs. comparabilidad |
| Eventos | incluidos vs. pospuestos | relevancia para rutas |
| `position` en el gold | siempre `null` vs. posición de referencia | separar extracción de anclaje |
| Codificación de offsets | code points vs. UTF-16 | compatibilidad con INCEpTION y Python |

Estas decisiones se resuelven al cerrar el piloto y se registran en el *change log* del esquema.
