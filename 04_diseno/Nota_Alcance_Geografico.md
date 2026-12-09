# Nota de alcance geográfico

> **Estado:** borrador para revisión. No congela el esquema, no modifica el corpus y no sustituye la propuesta vigente.
>
> **Fecha:** 2026-11-18.
>
> **Documentos relacionados:** `04_diseno/Propuesta_Extraccion_Robusta.md`, `04_diseno/Esquema_Anotacion_v0.2.md`, `04_diseno/Guia_Anotacion.md`, `06_corpus/esquema/spatial-annotation-0.3.json` (borrador), `05_implementacion/extraccion/portero.py` (prototipo).
>
> **Motivo:** la prueba sobre «El Principito» mostró que las cifras de entidades no equivalen a lugares. El esquema v0.2 registra bien la evidencia y la procedencia, pero no distingue con suficiente nitidez entre un lugar localizable, un marco espacial, una clase genérica y un no-lugar. Esta nota fija las definiciones que deben preceder a la anotación del piloto y a la implementación de la fusión.

---

## 1. Propósito

Definir qué cuenta como lugar geográfico en este proyecto, a qué escala, con qué papel en el mapa y con qué relación respecto de las menciones que lo designan. La nota resuelve tres problemas observados en los resultados preliminares:

1. **Repetición:** una misma mención aparece en ventanas solapadas y un mismo lugar reaparece en capítulos distintos.
2. **Mapeabilidad:** «Francia» y «China» son localizables; «Tierra», «mundo» y «planeta» son marcos o contenedores, no puntos del mapa.
3. **Admisión:** «un elefante dentro de una serpiente», «avión», «flor» o «caja» no son lugares, aunque el texto los use como contenedores o el modelo los etiquete como `FACILITY`.

Los tres problemas se resuelven en capas distintas y no deben confundirse con un problema de prompting.

---

## 2. Cadena de unidades

Se adopta una cadena explícita de cuatro unidades. Cada informe debe indicar cuál está contando.

| Unidad | Definición | Dónde se produce |
|---|---|---|
| **Mención** | Un span de texto que designa una entidad | Extracción por ventana |
| **Entidad** | Un objeto JSON con uno o más spans y un referente declarado | Documento extraído |
| **Lugar canónico** | Una entidad tras fusionar sus repeticiones y correferencias | Consolidación posterior |
| **Lugar mapeable** | Un lugar canónico que puede recibir geometría en el marco declarado | Filtro de mapeabilidad |

**Regla de redacción:** no se usa «lugar» sin calificativo. Se escribe «menciones», «entidades», «lugares canónicos» o «lugares mapeables». La cifra de 433 entidades de B4 sobre «El Principito» es una cifra de entidades, no de lugares.

---

## 3. Definición operativa de lugar geográfico

> Un **lugar geográfico** es una porción del espacio con extensión, natural o construida, que puede ser localizada y que responde a «¿dónde?» o «¿adónde?». No son lugares las personas, los animales, los vehículos, los objetos, las partes de un objeto o de un cuerpo, las plantas individuales, las sustancias ni los conceptos, aunque el texto los use como contenedores.

La definición es deliberadamente restrictiva. Su consecuencia práctica es que muchas expresiones espaciales del lenguaje natural quedan fuera de la anotación geográfica y pasan a un registro de descartes auditable.

### 3.1. Prueba de admisión

Un candidato se admite como lugar si cumple las tres condiciones:

1. **Extensión:** puede ocupar un área, una línea o un punto en un espacio.
2. **Localización:** puede ser el término de «¿dónde?» o «¿adónde?».
3. **Estabilidad:** no es un evento, un estado ni un objeto móvil que solo contiene o es contenido.

No basta con que el texto use «en» o «dentro de». «El elefante dentro de la serpiente» cumple la sintaxis de contención, pero no la prueba de lugar.

---

## 4. Tres ejes ortogonales

El esquema v0.2 mezcla en `place_class` y `type` tres informaciones distintas. La v0.3 las separa.

| Eje | Campo | Pregunta | Valores |
|---|---|---|---|
| Procedencia | `place_class` | ¿Existe el referente fuera del texto? | `real`, `historical`, `fictional`, `mixed`, `unknown` |
| Tipo | `type` | ¿Qué clase de objeto geográfico es? | `LOCATION`, `GPE`, `FACILITY`, `LANDMARK`, `ROUTE`, `REGION`, `BOUNDARY`, `UNKNOWN` |
| Escala | `geographic_scope` | ¿A qué escala se extiende? | `local`, `regional`, `national`, `continental`, `global`, `celestial`, `cosmological` |
| Papel | `map_role` | ¿Qué función cumple en el mapa? | `marker`, `area`, `route`, `frame`, `container`, `none` |
| Mapeabilidad | `mappable` | ¿Puede recibir geometría en el marco declarado? | booleano |

`geographic_scope`, `map_role` y `mappable` son nuevos en la v0.3. `place_class` y `type` conservan su semántica.

### 4.1. Marco declarado

`mappable` es relativo al marco. El documento declara `metadata.map_frame`:

| Marco | Uso | Consecuencia |
|---|---|---|
| `world` | Mapa mundial | Países, regiones, desiertos y océanos son mapeables; los planetas no |
| `regional` | Mapa de una región | Solo escalas local, regional y nacional |
| `local` | Mapa de detalle | Solo escalas local y regional |
| `narrative` | Mapa esquemático de un mundo ficticio | Los lugares ficticios pueden recibir posición relativa |
| `none` | Sin mapa | `mappable = false` en todas las entidades |

Sin marco declarado, `mappable` no tiene respuesta única. Por eso el campo es obligatorio en la v0.3 y el marco se registra en `metadata`.

### 4.2. Reglas de coherencia

- `map_role = frame`, `container` o `none` implica `mappable = false`.
- `geographic_scope = celestial` o `cosmological` implica `mappable = false` en un marco terrestre.
- `map_role = marker` exige una escala local, regional o nacional.
- `map_role = area` admite escalas local a continental.
- `map_role = route` exige `geometry_type = line`.
- Un lugar ficticio sin anclaje puede ser `lugar` y tener `mappable = false`; sigue siendo una entidad válida.
- Un no-lugar no se anota como entidad. Se registra, si interesa, en el sidecar del portero.

---

## 5. Tratamiento de los casos del libro

| Mención | Decisión | Fundamento |
|---|---|---|
| Francia, China, Sahara, Pacífico | `lugar` mapeable | Topónimos reales con extensión y localización |
| desierto, océano, montaña, isla, río | `lugar` mapeable | Objetos geográficos con extensión |
| castillo, casa, pozo, jardín, pueblo | `lugar` mapeable o anclable | Construcciones o asentamientos localizables |
| Tierra (planeta) | `marco` | Escala global; es el fondo del mapa, no un marcador |
| mundo, universo, cielo | `marco` o `container` | Contenedores; no se representan como puntos |
| planeta, pequeño planeta, asteroide | `marco` | Cuerpo celeste; fuera del mapa terrestre |
| estrellas, sol, luna | `marco` | Cuerpos celestes |
| la tierra = suelo | `no_lugar` | Sustancia o superficie, no lugar delimitado |
| mi tierra = lugar del narrador | `dudoso` | Requiere resolver el posesivo y el sentido |
| ciudades, planetas, montañas (plural genérico) | `generico` | Clase sin referente único |
| elefante, serpiente, ave marina | `no_lugar` | Seres vivos |
| principito, farolero | `no_lugar` | Personas |
| avión, tren | `no_lugar` | Vehículos |
| flor, rosas, baobab, ramita | `no_lugar` | Plantas individuales |
| arena, suelo, piedra | `no_lugar` | Sustancias u objetos |
| caja, ventana, tejado, trono, campana | `no_lugar` | Objetos o partes de objetos |
| muro, farol | `dudoso` | Pueden ser hitos o construcciones; requiere revisión |
| trigales, viña | `lugar` | Áreas de cultivo con extensión |
| lugar, parte, lado, que | `generico` | Expresiones vagas sin referente |
| aquí, allí | `dudoso` | Deícticos sin antecedente resuelto |

La tabla es normativa para la adjudicación, no una lista cerrada. Los casos nuevos se resuelven con la prueba de admisión y se registran en la guía.

---

## 6. Sentido y ambigüedad léxica

La admisión no puede basarse solo en la forma de la palabra. «Tierra» puede ser el planeta, el suelo o el lugar propio del narrador; «mundo» puede ser el planeta, la sociedad humana o un contenedor narrativo; «campo» puede ser una zona rural o un campo de trigo.

La v0.3 añade `sense` como campo opcional para registrar la lectura adoptada. Valores recomendados, no cerrados:

- `tierra`: `planet`, `soil`, `territory`, `unknown`.
- `mundo`: `planet`, `society`, `narrative_container`, `unknown`.
- `campo`: `rural_area`, `cultivated_field`, `unknown`.

El portero del prototipo no resuelve el sentido por sí solo: marca `dudoso` cuando la evidencia contextual no alcanza y registra el motivo. La adjudicación humana decide.

---

## 7. Relaciones: contención geográfica frente a contención de objetos

La relación `contains` se reserva para contención geográfica: un país contiene una ciudad, un desierto contiene un oasis, una región contiene un valle. La contención de objetos o de seres vivos —la serpiente que contiene al elefante, la caja que contiene el cordero— no es una relación geográfica y no se anota en la capa que consume el mapa.

Consecuencias:

- Una relación `contains` cuyo origen o destino sea un no-lugar se retira y se registra como descarte.
- Una ruta cuyo `landmark` sea un no-lugar se retira o se marca como inválida.
- Si el proyecto necesita conservar la contención de objetos por interés narrativo, se hace en una capa separada, fuera del esquema geográfico y fuera del mapa.

---

## 8. Fusión de repeticiones

La fusión se define como un postproceso determinista y conservador, separado del esquema de anotación.

1. **Deduplicación por span absoluto:** misma entidad y mismo `base_offset + start/end` en ventanas solapadas. Es un duplicado, no una correferencia.
2. **Agrupación por cabeza normalizada, tipo y clase compatibles.**
3. **Desambiguación de homónimos:** no se fusiona solo por cabeza. Si no hay vínculo anafórico ni continuidad de episodio, se mantienen separadas y se marca `fusion_ambiguous`.

La fusión produce un artefacto canónico con `canonical_id`, `mention_ids`, `spans`, `ventanas` y `n_menciones`. No reescribe los documentos extraídos. Las métricas por mención y por entidad canónica se reportan por separado.

La fusión no es requisito para el piloto de 50 oraciones, porque cada documento es una sola oración. Sí es requisito para el libro y para la aplicación final.

---

## 9. Consecuencias para el conteo y la evaluación

Todo informe debe separar cuatro cifras:

| Cifra | Qué mide | Ejemplo sobre B4 |
|---|---|---|
| Menciones | Spans extraídos | 440 |
| Entidades | Objetos JSON | 433 |
| Lugares canónicos | Entidades tras fusión | Pendiente de implementar |
| Lugares mapeables | Canónicos con `mappable = true` | Pendiente de implementar |

Además, el portero añade una quinta cifra: **candidatos rechazados** por no ser lugares. Esa cifra no es un error del extractor: es el resultado esperado de aplicar la prueba de admisión.

La evaluación distingue:

- **Calidad de extracción:** menciones y entidades contra gold, con métricas estrictas y relajadas.
- **Calidad de fusión:** agrupamiento de menciones en lugares canónicos, con medida de pares o B-CUBED sobre un conjunto anotado.
- **Calidad del portero:** precisión y recall de la decisión lugar/no-lugar, separadas de la extracción.
- **Mapeabilidad:** acuerdo entre la decisión humana y la regla derivada, no una métrica de extracción.

No se presenta ninguna de estas cifras como precisión global del sistema.

---

## 10. Decisiones propuestas

| ID | Decisión | Estado |
|---|---|---|
| D1 | Adoptar la cadena mención → entidad → lugar canónico → lugar mapeable | Propuesta |
| D2 | Marco principal `world`; capa narrativa separada para lugares ficticios | Propuesta |
| D3 | Adoptar la prueba de admisión de §3 | Propuesta |
| D4 | Añadir `geographic_scope`, `map_role`, `mappable` y `sense` en la v0.3 | Propuesta |
| D5 | Tratar planetas, mundo, universo y cielo como `frame` o `container`, no como marcadores | Propuesta |
| D6 | Reservar `contains` para contención geográfica | Propuesta |
| D7 | Rechazar no-lugares en un portero previo a la fusión | Propuesta |
| D8 | Fusionar por span, cabeza, tipo y contexto; no solo por cabeza | Propuesta |
| D9 | Reportar menciones, entidades, lugares canónicos y mapeables por separado | Propuesta |
| D10 | Mantener la fusión fuera del piloto de 50 oraciones | Propuesta |

### 10.1. Decisiones abiertas

- Si la capa narrativa forma parte del producto o solo de la demostración.
- Si `mappable` se registra o se deriva de `geographic_scope` y `map_role`.
- Si `sense` se limita a los tres lemas ambiguos documentados o se abre a cualquier entidad.
- Si el portero usa solo reglas o admite una verificación semántica acotada.
- Si los lugares ficticios con ancla real («un pueblo de Francia») se tratan como `mixed` o como `fictional` con `map_role = marker`.

Estas decisiones deben resolverse antes de congelar el esquema v1.0.

---

## 11. Impacto y artefactos

| Artefacto | Cambio |
|---|---|
| `06_corpus/esquema/spatial-annotation-0.3.json` | Borrador con los campos nuevos y las reglas de coherencia |
| `06_corpus/esquema/ejemplo_v0.3.json` | Ejemplo validado contra el borrador |
| `05_implementacion/extraccion/portero.py` | Prototipo determinista de admisión |
| `05_implementacion/extraccion/lexico_portero.json` | Léxico de no-lugares, marcos, ambiguos y vagos |
| `04_diseno/Guia_Anotacion.md` | Pendiente: añadir la prueba de admisión y los ejes nuevos |
| `04_diseno/Esquema_Anotacion_v0.2.md` | Pendiente: nota de transición a v0.3 |
| `05_implementacion/evaluacion/` | Pendiente: métricas por entidad canónica y por decisión del portero |

La v0.3 es un borrador: no se conecta todavía a los conversores, al validador A000–A026 ni al paquete de anotación. La v0.2 sigue siendo la versión operativa hasta que la nota se apruebe y el piloto se cierre.

---

## 12. Criterios de aceptación

- [ ] La nota distingue mención, entidad, lugar canónico y lugar mapeable.
- [ ] La prueba de admisión permite decidir los casos del libro sin ambigüedad residual no registrada.
- [ ] Los tres ejes nuevos son ortogonales y no duplican `place_class`.
- [ ] El marco `world` y la capa narrativa quedan separados.
- [ ] El portero no modifica los documentos originales y registra cada rechazo con un motivo.
- [ ] El informe puede citar las cuatro cifras sin mezclarlas.
- [ ] La fusión queda definida como postproceso y no como parte del esquema de anotación.
