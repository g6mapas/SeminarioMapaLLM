# 04 — Diseño de la representación espacial intermedia

> **Propósito:** especificar la representación espacial intermedia que conecta el texto con el mapa. Es el producto de la **etapa 2** del proyecto.
>
> **Estado:** referencia de diseño. La representación v0.2 está implementada en el esquema ejecutable y en los baselines; los ejemplos JSON de este documento conservan la forma de la v0.1.
>
> **Propuesta vigente:** `Propuesta_Extraccion_Robusta.md` redefine el alcance (extracción como núcleo, solver y mapa como fase secundaria) y extiende este esquema con deixis, genericidad, polaridad, modalidad y contrato del Crítico. Este README sigue siendo la referencia de la representación; la propuesta prevalece en lo relativo al plan de trabajo.
>
> **Documentos operativos:** `Esquema_Anotacion_v0.2.md` fija el contrato de datos y el JSON Schema; `Guia_Anotacion.md` define el protocolo para anotadores. La versión 0.2 reemplaza a la 0.1 descrita en este documento.
>
> **Ampliación del corpus:** `Plan_Ampliacion_Corpus.md` describe el paso del piloto de 50 oraciones al corpus de 500, con particiones por grupo de fuga y una selección provisional que no se anota hasta cerrar el piloto.
>
> **Alcance geográfico (borrador):** `Nota_Alcance_Geografico.md` define qué cuenta como lugar, a qué escala y con qué papel en el mapa. De ella derivan el borrador de esquema `06_corpus/esquema/spatial-annotation-0.3.json` —que añade `geographic_scope`, `map_role`, `mappable`, `sense` y `metadata.map_frame`— y el prototipo determinista `05_implementacion/extraccion/portero.py`. Ni la nota ni la v0.3 sustituyen a la v0.2: esta última sigue siendo la versión operativa hasta que se apruebe el alcance y se cierre el piloto.
>
> **Principio rector:** el LLM interpreta el lenguaje; el motor espacial calcula posiciones; la validación es determinista.

> **Nota sobre los ejemplos.** Los bloques JSON de este documento conservan la forma de la versión 0.1 (`name`, evidencia con `span`, `char_start` y `char_end`). En la versión 0.2 vigente, las entidades usan `spans` con `start` y `end` en code points Unicode; la evidencia es la mención o la cláusula mínima, no la oración completa; y el span de entidad incluye el determinante salvo que el artículo vaya fusionado con la preposición («del río» → «río»). Los ejemplos operativos actualizados están en `Esquema_Anotacion_v0.2.md`, `Guia_Anotacion.md` y `06_corpus/plantillas/ejemplo_relacion.json`.

---

## 1. Requisitos de la representación

La representación debe:

1. ser **independiente del visualizador** (no depender de Leaflet, QGIS ni ningún GIS concreto);
2. describir **espacios reales y ficticios** con la misma estructura;
3. conservar **evidencia textual** de cada elemento;
4. distinguir **información explícita** de **información inferida**;
5. propagar **incertidumbre** de forma explícita;
6. permitir **validación geométrica** externa al LLM;
7. serializarse a **GeoJSON** sin pérdida de información relevante.

---

## 2. Estructura de nivel superior

```json
{
  "schema_version": "0.1",
  "source": {
    "text_id": "string",
    "language": "es",
    "genre": "narrative | literary | historical | geographic | fictional",
    "reference_frame": "absolute | relative | intrinsic"
  },
  "entities": [],
  "relations": [],
  "routes": [],
  "events": [],
  "spatial_model": {
    "mode": "geographic | relative | mixed",
    "crs": "EPSG:4326 | local",
    "origin": null
  },
  "uncertainty": {},
  "metadata": {
    "extractor": "string",
    "model": "string",
    "timestamp": "ISO-8601",
    "warnings": []
  }
}
```

### 2.1. Campos

| Campo | Tipo | Descripción |
|---|---|---|
| `schema_version` | string | Versión del esquema |
| `source` | object | Metadatos del texto y del marco de referencia |
| `entities` | array | Entidades espaciales detectadas |
| `relations` | array | Relaciones espaciales entre entidades |
| `routes` | array | Trayectorias y secuencias de movimiento |
| `events` | array | Eventos con dimensión temporal |
| `spatial_model` | object | Modo de anclaje y sistema de coordenadas |
| `uncertainty` | object | Parámetros globales de incertidumbre |
| `metadata` | object | Trazabilidad del proceso |

---

## 3. Entidades

```json
{
  "id": "ent_001",
  "name": "castillo",
  "surface_forms": ["el castillo", "la fortaleza"],
  "type": "FACILITY",
  "subtype": "castle",
  "place_class": "real | historical | fictional | mixed | unknown",
  "mention_type": "literal | associative",
  "geometry_type": "point | line | polygon",
  "position": {
    "x": null,
    "y": null,
    "elevation": null,
    "crs": "local"
  },
  "confidence": 0.92,
  "evidence": [
    {
      "span": "El castillo estaba al norte del río.",
      "char_start": 0,
      "char_end": 40,
      "extraction_type": "explicit"
    }
  ],
  "attributes": {}
}
```

### 3.1. Vocabulario de tipos

| Tipo | Descripción | Ejemplos |
|---|---|---|
| `LOCATION` | Ubicación genérica | río, bosque, valle, mar |
| `GPE` | Entidad político-administrativa | país, ciudad, región, provincia |
| `FACILITY` | Construcción o institución | castillo, estación, universidad, torre |
| `LANDMARK` | Punto de referencia natural o cultural | montaña, faro, monumento |
| `ROUTE` | Elemento lineal | camino, ruta, sendero |
| `REGION` | Extensión territorial | territorio, reino, comarca |
| `UNKNOWN` | Tipo no determinado | — |

### 3.2. Vocabulario de clases de lugar

| Clase | Criterio | Estrategia de anclaje |
|---|---|---|
| `real` | Existe en gazetteer contemporáneo | Geocoding |
| `historical` | Existió o cambió de nombre/territorio | Gazetteer histórico + geocoding |
| `fictional` | No existe ni existió; el texto lo construye | Coordenadas relativas |
| `mixed` | Lugar real transformado por la ficción | Anclaje real + desplazamiento/incertidumbre |
| `unknown` | Sin evidencia suficiente | Se conserva sin coordenadas |

### 3.3. Tipo de mención

- `literal`: designa directamente el lugar y debe georreferenciarse.
- `associative`: metonimia, gentilicio o referencia institucional que **no** corresponde a una ubicación (taxonomía de Gritta et al., 2020).

---

## 4. Relaciones espaciales

```json
{
  "id": "rel_001",
  "source": "ent_001",
  "target": "ent_002",
  "type": "north_of",
  "category": "direction | topology | distance | orientation",
  "value": null,
  "unit": null,
  "frame": "absolute | relative | intrinsic",
  "explicit": true,
  "confidence": 0.9,
  "evidence": {
    "span": "El castillo estaba al norte del río.",
    "char_start": 0,
    "char_end": 40
  },
  "derived_from": []
}
```

### 4.1. Vocabulario de relaciones

| Categoría | Valores |
|---|---|
| Dirección cardinal | `north_of`, `south_of`, `east_of`, `west_of`, `northeast_of`, `northwest_of`, `southeast_of`, `southwest_of` |
| Dirección relativa | `left_of`, `right_of`, `in_front_of`, `behind`, `above`, `below` |
| Topología (RCC8) | `disconnected`, `externally_connected`, `partially_overlapping`, `equal`, `tangential_proper_part`, `non_tangential_proper_part` y sus inversas |
| Distancia | `near`, `far_from`, `distance_of` (con `value` y `unit`) |
| Conectividad | `connected_to`, `crosses`, `contains`, `adjacent_to`, `between` |

### 4.2. Relaciones derivadas

Las relaciones inferidas deben marcarse con `explicit: false` y poblar `derived_from` con los identificadores de las relaciones de origen:

```json
{
  "id": "rel_010",
  "source": "ent_001",
  "target": "ent_003",
  "type": "north_of",
  "explicit": false,
  "derived_from": ["rel_001", "rel_005"],
  "confidence": 0.75
}
```

**Regla:** una relación derivada nunca sobrescribe una relación explícita; si la contradice, se registra un conflicto.

---

## 5. Rutas y movimiento

```json
{
  "id": "route_001",
  "actor": "protagonista",
  "steps": [
    { "order": 1, "entity": "ent_001", "action": "depart", "evidence": "salió del castillo" },
    { "order": 2, "entity": "ent_003", "action": "cross", "evidence": "atravesó el bosque" },
    { "order": 3, "entity": "ent_004", "action": "arrive", "evidence": "llegó a una aldea" }
  ],
  "direction": null,
  "distance_total": null,
  "confidence": 0.85
}
```

Acciones admitidas: `depart`, `arrive`, `cross`, `pass_through`, `return`, `move_towards`, `stop`.

---

## 6. Eventos y temporalidad

```json
{
  "id": "evt_001",
  "description": "llegada a la aldea",
  "entity_refs": ["ent_004"],
  "time": {
    "type": "relative",
    "relation": "after",
    "reference": "evt_000"
  },
  "evidence": "llegó a una aldea"
}
```

La temporalidad se modela como orden relativo (`before`, `after`, `during`, `previously`), no como fecha absoluta, salvo que el texto la declare.

---

## 7. Anclaje espacial

### 7.1. Modos

| Modo | Uso | Sistema |
|---|---|---|
| `geographic` | Todos los lugares son reales | EPSG:4326 (lon, lat) |
| `relative` | Todos los lugares son ficticios | Plano local (x, y) |
| `mixed` | Coexisten ambos | Sistema local con anclas geográficas |

### 7.2. Reglas de anclaje

1. Si `place_class = real` o `historical`: geocoding secuencial (GeoNames → Nominatim → ArcGIS) y validación contra límites administrativos.
2. Si `place_class = fictional`: el sistema de coordenadas relativas se resuelve con un solver de restricciones a partir de las relaciones de dirección y distancia.
3. Si `place_class = mixed`: se ancla la base real y se aplica un desplazamiento relativo con incertidumbre.
4. Si `place_class = unknown`: la entidad se conserva sin posición y se marca como no resuelta.

### 7.3. Sistema relativo

```text
Origen (0,0): primera entidad ancla o entidad de mayor grado.
Unidad: distancia declarada si existe; si no, unidad abstracta.
Orientación: norte = +y; este = +x.
```

---

## 8. Modelo de incertidumbre

Cada posición y relación puede llevar incertidumbre explícita:

```json
{
  "position_uncertainty": {
    "type": "radius | interval | qualitative",
    "value": 5,
    "unit": "km",
    "source": "qualitative_distance"
  }
}
```

| Fuente | Ejemplo | Tratamiento |
|---|---|---|
| Distancia cualitativa | "cerca", "lejos" | Radio de incertidumbre |
| Dirección vaga | "al norte" | Intervalo angular |
| Ambigüedad de topónimo | varios candidatos | Distribución sobre candidatos |
| Información inferida | transitividad | Confianza reducida |
| Contradicción | ciclos | Conflicto registrado |

**Regla:** la incertidumbre se propaga; no se elimina para "limpiar" el mapa.

---

## 9. Validación de coherencia

La validación es determinista y externa al LLM. Reglas mínimas:

1. **Consistencia direccional:** un ciclo de relaciones de dirección no puede ser contradictorio (`A north_of B`, `B north_of C`, `C north_of A`).
2. **Consistencia topológica:** las relaciones RCC8 declaradas deben ser compatibles con las posiciones calculadas.
3. **Consistencia de distancia:** las distancias declaradas deben respetar las posiciones y las distancias derivadas.
4. **Duplicados:** dos entidades con el mismo nombre y posición compatible deben fusionarse o marcarse.
5. **Referencias sin resolver:** toda entidad usada en una relación debe existir.
6. **Plausibilidad geográfica:** para lugares reales, las coordenadas deben caer dentro de límites administrativos compatibles.

### 9.1. Salida de validación

```json
{
  "status": "valid | valid_with_warnings | inconsistent",
  "conflicts": [
    {
      "type": "direction_cycle",
      "entities": ["ent_001", "ent_002", "ent_003"],
      "relations": ["rel_001", "rel_005", "rel_009"],
      "action": "flagged | reextract | relax"
    }
  ]
}
```

### 9.2. Estrategia ante conflictos

1. Reintentar la extracción de la contradicción con el LLM.
2. Si persiste, conservar la incertidumbre y registrar el conflicto.
3. Si es irresoluble, marcar la posición como inconsistente; nunca inventar una solución.

---

## 10. Salida GeoJSON

| Elemento intermedio | Geometría GeoJSON |
|---|---|
| Entidad puntual | `Point` |
| Entidad lineal (río, camino) | `LineString` |
| Entidad areal (región, bosque) | `Polygon` |
| Ruta | `LineString` |
| Incertidumbre | `properties.uncertainty` |

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [-70.65, -33.45] },
  "properties": {
    "id": "ent_001",
    "name": "castillo",
    "place_class": "fictional",
    "confidence": 0.92,
    "uncertainty": { "type": "radius", "value": 5, "unit": "km" },
    "evidence": "El castillo estaba al norte del río."
  }
}
```

---

## 11. Decisiones abiertas

| Decisión | Opciones | Estado |
|---|---|---|
| Unidad del sistema relativo | abstracta vs. metros estimados | Abierta |
| Representación de la incertidumbre angular | intervalo vs. distribución | Abierta |
| Fusión de entidades duplicadas | automática vs. asistida | Abierta |
| Persistencia del grafo de evidencia | embebido vs. referencia externa | Abierta |
| Versión del esquema | 0.2 operativa; 0.3 en borrador | En revisión |
| Admisión de un lugar | léxico determinista vs. adjudicación humana | Abierta |

Estas decisiones deben resolverse antes de la implementación y registrarse aquí con su justificación.

---

## 12. Criterios de aceptación del diseño

- [ ] El esquema cubre entidades, relaciones, rutas, eventos, posiciones e incertidumbre.
- [ ] Real y ficticio comparten la misma estructura.
- [ ] Toda relación conserva evidencia textual.
- [ ] La validación puede ejecutarse sin el LLM.
- [ ] La serialización a GeoJSON no pierde información crítica.
- [ ] El esquema es versionable y extensible a 3D (`elevation` opcional).

---

## 13. Alcance geográfico (borrador v0.3)

Los resultados preliminares sobre «El Principito» mostraron que contar entidades no equivale a contar lugares: un mismo sustantivo puede designar un planeta, un territorio poseído, una porción de suelo o una clase genérica. La `Nota_Alcance_Geografico.md` fija la cadena de unidades —mención → entidad → lugar canónico → lugar mapeable—, una prueba de admisión y tres ejes ortogonales.

| Eje | Valores | Función |
|---|---|---|
| `geographic_scope` | `local`, `regional`, `national`, `continental`, `global`, `celestial`, `cosmological` | Extensión del referente |
| `map_role` | `marker`, `area`, `route`, `frame`, `container`, `none` | Papel en el mapa |
| `mappable` | booleano | Si admite geometría en `metadata.map_frame` |

`metadata.map_frame` (`world`, `regional`, `local`, `narrative`, `none`) hace relativa la mapeabilidad: un lugar ficticio nombrado puede ser mapeable en un marco narrativo y no en el mundo real. `sense` documenta la lectura léxica de lemas ambiguos como `tierra` (`planet`, `soil`, `territory`).

El borrador ejecutable es `06_corpus/esquema/spatial-annotation-0.3.json`, validado con `06_corpus/esquema/ejemplo_v0.3.json`. El prototipo `05_implementacion/extraccion/portero.py` aplica la prueba de admisión de forma determinista, registra cada rechazo con su motivo y filtra las relaciones y rutas que dependen de un no-lugar, sin modificar los documentos originales. La v0.3 no se conecta todavía al validador A000–A026 ni al paquete de anotación.
