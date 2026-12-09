# Guía de anotación espacial en español

> **Propósito:** convertir el esquema v0.2 en instrucciones operativas para anotadores. Define qué anotar, qué no anotar, cómo resolver casos límite y cómo garantizar acuerdo entre anotadores.
>
> **Documento base:** `04_diseno/Esquema_Anotacion_v0.2.md`. Ante cualquier duda, el esquema prevalece.
>
> **Estado:** borrador para el piloto de 50 oraciones. Se congela como v1.0 después de la calibración.
>
> **Público:** anotadores, adjudicador y desarrolladores del extractor.
>
> **Versión operativa:** `06_corpus/plantillas/guia_rapida_anotador.md`. El kit de inicio, la lista de verificación y la prueba de 3 oraciones están en `06_corpus/plantillas/` y `06_corpus/piloto/prueba_anotacion/`.
>
> **Guía de aprendizaje:** `docs/guia_anotacion_detallada.md` explica el mismo protocolo paso a paso, con ejemplos completos y solución de dudas para anotadores nuevos. Si hay contradicción, prevalece este documento.
>
> **Nota de transición (2026-11-18):** la `Nota_Alcance_Geografico.md` añade una prueba de admisión que distingue lugar, marco, genérico y no-lugar. Mientras la v0.2 sea la versión operativa, el anotador sigue sus campos actuales; la diferencia se resuelve en la adjudicación y, si la nota se aprueba, se incorpora como v0.3 antes de congelar.

---

## 1. Principio general

La anotación registra **lo que el texto dice sobre el espacio**, no lo que el anotador sabe del mundo. Si el texto no lo declara ni lo presupone de forma clara, no se anota. La precisión y la trazabilidad importan más que la cobertura.

**Tres preguntas guía:**

1. ¿El texto menciona un lugar o una relación espacial?
2. ¿Puedo señalar el fragmento exacto que lo sustenta?
3. ¿La relación es explícita o inferida? Si es inferida, ¿puedo indicar de qué premisas se deriva?

Si alguna respuesta es "no", no se anota o se marca como `unknown` con una nota.

---

## 2. Roles y flujo de trabajo

| Rol | Responsabilidad |
|---|---|
| Anotador A | Anotación completa de los documentos asignados |
| Anotador B | Segunda pasada independiente en el 20 % de doble anotación |
| Adjudicador | Resuelve desacuerdos y congela la versión de referencia |
| Coordinador | Mantiene la guía, el *change log* y la validación del corpus |

**Flujo:**

```text
Documento
  ↓
[1] Lectura completa del documento y del párrafo
  ↓
[2] Metadatos de la fuente (source)
  ↓
[3] Entidades (entities)
  ↓
[4] Relaciones (relations)
  ↓
[5] Rutas (routes)
  ↓
[6] Evidencia y confianza
  ↓
[7] Validación automática
  ↓
[8] Envío / adjudicación
```

**Regla de independencia:** en la doble anotación, el anotador B no ve la anotación de A ni la preanotación automática. La comparación se hace después de ambas pasadas.

---

## 3. Configuración en INCEpTION

### 3.1. Capas

| Capa | Tipo | Uso |
|---|---|---|
| `entity` | span | Menciones de entidades espaciales |
| `spatial_relation` | span | Expresión que indica la relación ("al norte de", "junto a") |
| `role_source` | relation | De `spatial_relation` a la entidad origen |
| `role_target` | relation | De `spatial_relation` a la entidad destino principal |
| `role_target_2` | relation | De `spatial_relation` al segundo landmark (para `between`) |
| `route` | span | Tramo de texto que describe la ruta |
| `route_step` | span | Cláusula que describe un paso |
| `has_step` | relation | De `route` a `route_step` |
| `step_landmark` | relation | De `route_step` a la entidad de referencia |
| `step_path` | relation | De `route_step` a la entidad lineal recorrida |

### 3.2. Features

| Capa | Features |
|---|---|
| `entity` | `type`, `subtype`, `place_class`, `mention_type`, `named`, `geometry_type`, `referent`, `head`, `confidence`, `notes` |
| `spatial_relation` | `predicate`, `category`, `frame`, `polarity`, `modality`, `explicit`, `value`, `unit`, `distance_type`, `confidence`, `notes` |
| `route` | `actor`, `actor_entity`, `origin`, `destination`, `direction`, `distance_total`, `distance_unit`, `means`, `confidence`, `notes` |
| `route_step` | `order`, `action`, `explicit`, `confidence`, `notes` |

### 3.3. Reglas de interfaz

- Los IDs se generan automáticamente al exportar; no se escriben a mano en INCEpTION.
- La confianza se registra como número entre 0 y 1.
- Las notas son obligatorias cuando se elige `unknown`, cuando hay ambigüedad o cuando se aplica una regla especial.
- No se usan capas auxiliares fuera de las definidas; si se necesita una, se propone al coordinador.

---

## 4. Unidad de anotación

- **Unidad primaria:** la oración, con el párrafo visible para resolver coreferencia y deixis.
- **Unidad de ruta:** el tramo completo que describe el desplazamiento, aunque abarque varias oraciones.
- **Unidad de documento:** metadatos de fuente y modo espacial.
- **Frontera:** una relación se anota en la oración donde aparece el predicado. Si los argumentos están en oraciones distintas, se anota en la oración del predicado y se enlazan las menciones antecedentes.

**Documento sin contenido espacial:** dejar `entities`, `relations` y `routes` vacíos y fijar `status = "no_spatial_content"`. No se inventan anotaciones para "completar". El campo `status` lo deriva el conversor del contenido; no se edita a mano en INCEpTION.

---

## 5. Paso 1: entidades

### 5.1. ¿Es una entidad espacial?

```text
¿El texto menciona un lugar, una construcción, una región, una ruta o un límite?
├── No → no se anota
└── Sí → ¿Designa un lugar?
    ├── Sí → entidad literal
    ├── Es un gentilicio, una institución o una metonimia → entidad asociativa (no se ancla)
    ├── Depende de un antecedente ("allí", "más arriba") → entidad deíctica
    └── Es una clase sin referente único ("un río", "la montaña") → entidad genérica
```

**No se anotan** personas, objetos, animales ni conceptos, aunque se muevan por el espacio. El actor de una ruta se registra en `route.actor`, no como entidad, salvo que sea un lugar personificado.

### 5.2. Tipo

| Pregunta | Tipo |
|---|---|
| ¿Es un río, bosque, valle, mar, lago, desierto? | `LOCATION` |
| ¿Es un país, ciudad, región administrativa, provincia, comuna? | `GPE` |
| ¿Es un castillo, posada, puerto, estación, iglesia, torre? | `FACILITY` |
| ¿Es una montaña, cordillera, faro, monumento aislado? | `LANDMARK` |
| ¿Es un camino, sendero, calle, ruta? | `ROUTE` |
| ¿Es un reino, comarca, territorio, provincia histórica? | `REGION` |
| ¿Es una frontera, costa, límite? | `BOUNDARY` |
| ¿No se puede determinar? | `UNKNOWN` |

**Desempate:** un puerto es `FACILITY` si se refiere a la instalación; `LOCATION` si se refiere a la ciudad portuaria. Una cordillera es `LANDMARK` si se usa como punto de referencia y `REGION` si se describe como extensión territorial. En caso de duda, anotar la opción más específica y justificar en `notes`.

### 5.3. Clase de lugar

```text
¿Existe hoy en un gazetteer?
├── Sí → real
└── No → ¿Existió o cambió de nombre/límites?
    ├── Sí → historical
    └── No → ¿El texto construye un mundo inventado o una geografía imposible?
        ├── Sí → fictional
        └── No → ¿Es un lugar real transformado por la ficción?
            ├── Sí → mixed
            └── No → unknown
```

**Regla de prudencia:** la ausencia en un gazetteer no basta para `fictional`. Si no hay evidencia textual de ficción, usar `unknown`. La clase se revisa en adjudicación.

**Ejemplos:**

| Mención | Clase | Motivo |
|---|---|---|
| Santiago | `real` | Ciudad existente |
| Constantinopla | `historical` | Nombre histórico de Estambul |
| Mordor | `fictional` | Mundo inventado |
| "el Santiago de 2050" | `mixed` | Lugar real transformado |
| "la ciudad" sin antecedente | `unknown` | No se puede resolver |

### 5.4. Tipo de mención

| Tipo | Cuándo | Ejemplo |
|---|---|---|
| `literal` | Designa un lugar | "el castillo", "Santiago" |
| `associative` | Metonimia o institución; no es una ubicación | "la mesa de Santiago" (institución) |
| `deictic` | Depende de un antecedente | "allí", "más arriba", "al otro lado" |
| `generic` | Clase de lugar sin referente específico en el discurso | "los ríos de la región", "cualquier montaña" |

**Coreferencia:** si "allí" remite a "el castillo", se usa el mismo `id` de la entidad castillo y se añade el span de "allí". Si el antecedente no se puede resolver, se crea una entidad `deictic` con `place_class = unknown` y una nota.

### 5.5. Geometría

| Tipo de entidad | Geometría esperada |
|---|---|
| Ciudad, castillo, posada, montaña | `point` |
| Río, camino, frontera, costa | `line` |
| Bosque, valle, región, reino, mar | `polygon` |

La geometría es una expectativa, no una posición. No se inventan coordenadas.

---

## 6. Paso 2: relaciones

### 6.1. ¿Hay relación?

```text
¿Hay dos entidades y un predicado espacial entre ellas?
├── No → no se anota
└── Sí → ¿El predicado es espacial o metafórico?
    ├── Metafórico → no se anota
    └── Espacial → ¿Es movimiento o ubicación?
        ├── Movimiento con actor → paso de ruta
        └── Ubicación → relación espacial
```

**No se anota una relación si:**

- El predicado es metafórico ("estar al norte de sus posibilidades").
- El predicado es temporal ("antes de", "después de") y no describe desplazamiento.
- El predicado es de visibilidad ("se ve desde") y no implica ubicación.
- Falta uno de los argumentos y no es recuperable del contexto.
- La relación es puramente imaginada por el anotador.

### 6.2. Predicado

| Expresión | Predicado | Categoría |
|---|---|---|
| al norte de | `north_of` | direction |
| al sur de | `south_of` | direction |
| al este de | `east_of` | direction |
| al oeste de | `west_of` | direction |
| al noreste de | `northeast_of` | direction |
| al noroeste de | `northwest_of` | direction |
| al sureste de | `southeast_of` | direction |
| al suroeste de | `southwest_of` | direction |
| a la izquierda de | `left_of` | direction |
| a la derecha de | `right_of` | direction |
| delante de / frente a | `in_front_of` | direction |
| detrás de | `behind` | direction |
| sobre / encima de | `above` | direction |
| bajo / debajo de | `below` | direction |
| junto a / a orillas de / al borde de / linda con | `adjacent_to` | connectivity |
| dentro de / en el interior de | `contains` | connectivity |
| fuera de / separado de | `disconnected` | topology |
| atraviesa / cruza | `crosses` | connectivity |
| conecta / une / desemboca en | `connected_to` | connectivity |
| entre A y B | `between` | connectivity |
| rodea | `surrounds` | connectivity |
| cerca de | `near` | distance |
| lejos de | `far_from` | distance |
| a X km / leguas / días de camino | `distance_of` | distance |
| paralelo a | `parallel_to` | orientation |
| alineado con | `aligned_with` | orientation |
| frente a / enfrente de | `opposite` | orientation |
| río arriba de | `upstream_of` | orientation |
| río abajo de | `downstream_of` | orientation |

**Regla de canonicalización:** no se usan predicados inversos. Si el texto dice "el río está al sur del castillo", se anota `source = río`, `target = castillo`, `predicate = south_of`.

**Regla de RCC8:** usar solo cuando la topología sea inequívoca. Para la mayoría de los textos, `adjacent_to`, `contains`, `disconnected` y `crosses` son suficientes. No se fuerza una relación RCC8 si el texto no la sustenta.

### 6.3. Marco de referencia

| Marco | Definición | Ejemplo |
|---|---|---|
| `absolute` | Norte, sur, este, oeste | "al norte del río" |
| `relative` | Izquierda, derecha, delante, detrás respecto de un observador | "a la izquierda del camino" |
| `intrinsic` | Respecto de la orientación propia del objeto | "la fachada frontal del castillo" |

Si el texto no permite decidir, usar `absolute` para cardinales y `relative` para izquierda/derecha; justificar en `notes`.

### 6.4. Polaridad y modalidad

| Texto | `polarity` | `modality` | Acción |
|---|---|---|---|
| "está al norte" | `positive` | `asserted` | Anotar relación |
| "no está al norte" | `negative` | `negated` | Anotar; no usar como restricción dura |
| "quizá esté al norte" | `positive` | `hypothetical` | Anotar; no usar como restricción dura |
| "no está lejos" | `negative` | `asserted` | Anotar `far_from` negativo; no inferir `near` |

### 6.5. Relaciones n-arias

"El pueblo está entre la montaña y el mar":

- `source = pueblo`
- `target = montaña`
- `targets = [mar]`
- `predicate = between`

El orden de `targets` sigue el orden del texto. Si hay más de dos landmarks, se añaden a `targets`.

### 6.6. Relaciones inferidas

Una relación inferida se anota solo si la inferencia es directa y justificable:

- "A está al norte de B" y "B está al norte de C" → "A está al norte de C" es transitiva, pero **no se anota** salvo que el proyecto lo requiera; el solver puede derivarla.
- "El castillo está al norte del río" y "el bosque está al este del castillo" → "el bosque está al noreste del río" es una composición; **no se anota** como relación explícita. Si se anota, `explicit = false`, `derived_from = [rel_001, rel_002]`.

**Regla:** el gold standard prioriza relaciones explícitas. Las inferidas se anotan solo cuando son necesarias para una ruta o cuando el texto las presupone de forma clara, y siempre con `derived_from`.

---

## 7. Paso 3: rutas

### 7.1. ¿Hay ruta?

```text
¿Hay un actor que cambia de posición?
├── No → no se anota ruta
└── Sí → ¿El texto describe salida, tránsito, llegada o regreso?
    ├── Sí → anotar ruta con pasos
    └── No → no se anota ruta
```

**Sin actor no hay ruta.** "El camino sube desde el valle hasta el puerto" describe un trayecto, pero no un desplazamiento; se anota como entidad `ROUTE` con relaciones `connected_to` a sus extremos.

### 7.2. Acciones

| Acción | Expresión típica | Nota |
|---|---|---|
| `depart` | "salió de", "partió de" | Origen |
| `arrive` | "llegó a", "arribó a" | Destino |
| `cross` | "cruzó el río", "cruzó la frontera" | Línea o barrera |
| `pass_through` | "atravesó el bosque", "pasó por la ciudad" | Área |
| `return` | "volvió a", "regresó a" | Destino previo |
| `move_towards` | "se dirigió hacia", "marchó hacia" | Sin llegada |
| `stop` | "se detuvo en" | Pausa |
| `follow` | "siguió el camino", "remontó el río" | Entidad lineal |

### 7.3. Orden

- Los pasos se ordenan en el orden narrativo.
- Si hay un flashback, se usa el orden narrativo y se registra la relación temporal en `notes` o en un evento.
- Si dos pasos ocurren simultáneamente, se asigna el mismo `order`? **No:** `order` es único y consecutivo. Se elige un orden de presentación y se aclara en `notes`.

### 7.4. Rutas implícitas

- "Cruzó el bosque y llegó a la aldea" no declara la salida del bosque. No se inventa un `depart`; se anotan `pass_through` y `arrive`.
- Si el texto dice "salió de la aldea y llegó al castillo" sin mencionar el trayecto, se anotan `depart` y `arrive`; no se inventan pasos intermedios.
- Los pasos inferidos se marcan `explicit = false` y se justifican.

### 7.5. Actor

- Si el actor es un pronombre ("salió"), se resuelve con el antecedente y se registra en `actor` como descripción ("el protagonista").
- Si no se puede resolver, `actor = "implícito"` y nota.
- El actor no se anota como entidad espacial, salvo que sea un lugar personificado.

---

## 8. Paso 4: evidencia

### 8.1. Reglas por elemento

| Elemento | Span mínimo | Ejemplo |
|---|---|---|
| Entidad | Mención con determinante, sin la preposición que la introduce. Si el artículo va fusionado («del», «al»), el span empieza en el sustantivo | "el castillo", "la laguna Galletué", "del río" → "río" |
| Relación | Predicado y el argumento contiguo; el otro argumento se enlaza como `source` o `target` | "al norte del río" |
| Relación con argumentos separados | Predicado + evidencia del argumento no contiguo | "al norte" + "el río" |
| Paso de ruta | Verbo y argumentos | "cruzó el bosque" |
| Inferencia | Premisa, no conclusión | "A está al norte de B" |

### 8.2. Errores frecuentes

- Incluir toda la oración cuando basta la mención.
- Excluir el determinante y dejar un span que no identifica la mención.
- Usar la conclusión inferida como evidencia.
- Seleccionar un span que no contiene la mención.
- Usar offsets de bytes en lugar de caracteres.

### 8.3. Verificación

El validador comprueba que `0 <= start < end <= len(texto)` y que el texto del span coincide con el texto original. Si no coincide, se rechaza la anotación.

---

## 9. Paso 5: confianza

| Nivel | Rango | Criterio |
|---|---|---|
| Alta | 0.90–1.00 | Explícito, sin ambigüedad |
| Media-alta | 0.70–0.89 | Explícito con ambigüedad menor |
| Media | 0.40–0.69 | Inferible con apoyo textual |
| Baja | 0.10–0.39 | Débil o muy ambiguo |
| Nula | 0.00 | Sin evidencia; no se anota |

**Regla:** la confianza no reemplaza la evidencia. Una confianza alta sin span válido es un error.

---

## 10. Qué no se anota

1. **Metáforas espaciales:** "está al norte de sus posibilidades".
2. **Tiempo sin desplazamiento:** "antes de la guerra", "después de la cena".
3. **Visibilidad:** "desde la torre se ve el mar" (no implica ubicación).
4. **Posesión:** "la casa de Juan".
5. **Direcciones sin landmark:** "hacia el norte" sin destino ni actor.
6. **Coordenadas inventadas:** no se añaden posiciones que el texto no declara.
7. **Conocimiento externo:** no se añaden lugares que el texto no menciona.
8. **Ficcionalidad por ausencia en gazetteer:** usar `unknown`, no `fictional`.
9. **Relaciones entre entidades no anotadas:** primero se anota la entidad.
10. **Duplicados:** una misma tripleta se anota una vez, con múltiples evidencias si se repite.

---

## 11. Ejemplos resueltos

Las tablas resumen los campos principales para facilitar la lectura; la anotación completa debe incluir **todos** los campos obligatorios del esquema v0.2 (`frame`, `polarity`, `modality`, `explicit`, `confidence`, etc.).

| # | Texto | Entidades | Relaciones | Rutas | Notas |
|---|---|---|---|---|---|
| 1 | "El castillo estaba al norte del río." | castillo (`FACILITY`, `unknown`, literal, point); río (`LOCATION`, `unknown`, literal, line) | castillo `north_of` río | — | Si no hay indicios de ficción, `unknown`, no `fictional` |
| 2 | "Santiago está al norte de Talca." | Santiago (`GPE`, real, literal, point); Talca (`GPE`, real, literal, point) | Santiago `north_of` Talca | — | Relación explícita, marco absoluto |
| 3 | "La ciudad se encuentra a orillas del río Biobío." | ciudad (`GPE`, unknown, deictic, point); río Biobío (`LOCATION`, real, literal, line) | ciudad `adjacent_to` río Biobío | — | "A orillas de" = `adjacent_to`; si "la ciudad" tiene antecedente, se enlaza |
| 4 | "El camino sube desde el valle hasta el puerto." | camino (`ROUTE`, unknown, literal, line); valle (`LOCATION`, unknown, literal, polygon); puerto (`FACILITY`, unknown, literal, point) | camino `connected_to` valle; camino `connected_to` puerto | — | Sin actor no hay ruta; se anota el trayecto como conexiones |
| 5 | "El protagonista salió de la aldea, cruzó el bosque y llegó al castillo." | aldea (`LOCATION`, unknown, literal, point); bosque (`LOCATION`, unknown, literal, polygon); castillo (`FACILITY`, unknown, literal, point) | — | actor protagonista: `depart` aldea → `pass_through` bosque → `arrive` castillo | "Cruzó el bosque" es área, no barrera: `pass_through` |
| 6 | "Caminó tres leguas hacia el poniente." | — | — | actor implícito: `move_towards` sin landmark; `direction = west`; `distance_total = 3`; `distance_unit = "leguas"` | No convertir leguas a km |
| 7 | "El pueblo está entre la montaña y el mar." | pueblo (`GPE`/`LOCATION`, unknown, literal, point); montaña (`LANDMARK`, unknown, literal, point); mar (`LOCATION`, unknown, literal, polygon) | pueblo `between` montaña, `targets = [mar]` | — | Relación n-aria; orden del texto |
| 8 | "No está lejos de la costa." | costa (`BOUNDARY`, unknown, literal, line) | sujeto `far_from` costa, `polarity = negative`, `modality = negated` | — | No inferir `near`; el sujeto debe ser recuperable |
| 9 | "Quizá al norte del bosque." | bosque (`LOCATION`, unknown, literal, polygon) | sujeto `north_of` bosque, `modality = hypothetical` | — | No usar como restricción dura |
| 10 | "La taberna estaba frente a la iglesia." | taberna (`FACILITY`, unknown, literal, point); iglesia (`FACILITY`, unknown, literal, point) | taberna `opposite` iglesia | — | "Frente a" = enfrente de, no `in_front_of` necesariamente |
| 11 | "El río atraviesa la ciudad." | río (`LOCATION`, unknown, literal, line); ciudad (`GPE`, unknown, literal, polygon) | río `crosses` ciudad | — | Atraviesa un área: `crosses` si se interpreta como cruce; si no, `pass_through` en ruta |
| 12 | "Mordor está al este de la Comarca." | Mordor (`REGION`, fictional, literal, polygon); Comarca (`REGION`, fictional, literal, polygon) | Mordor `east_of` Comarca | — | Mundo inventado: `fictional` |
| 13 | "La comarca se extiende desde la costa hasta la cordillera." | comarca (`REGION`, unknown, literal, polygon); costa (`BOUNDARY`, unknown, literal, line); cordillera (`LANDMARK`, unknown, literal, line) | comarca `adjacent_to` costa; comarca `adjacent_to` cordillera | — | Extensión sin actor; no es ruta |
| 14 | "El ejército marchó río arriba." | río (`LOCATION`, unknown, literal, line) | — | actor ejército: `follow` río; `direction = upstream` | "Río arriba" es dirección de la ruta |
| 15 | "Junto al puente hay una posada." | puente (`FACILITY`/`LANDMARK`, unknown, literal, point); posada (`FACILITY`, unknown, literal, point) | posada `adjacent_to` puente | — | "Junto a" = `adjacent_to` |
| 16 | "El bosque rodea la aldea." | bosque (`LOCATION`, unknown, literal, polygon); aldea (`LOCATION`, unknown, literal, point) | bosque `surrounds` aldea | — | Topología de rodeo |
| 17 | "La frontera separa los dos reinos." | frontera (`BOUNDARY`, unknown, literal, line); reino A (`REGION`, unknown, literal, polygon); reino B (`REGION`, unknown, literal, polygon) | frontera `between` reino A, `targets = [reino B]` | — | "Separa" se modela como `between`; nota con la expresión original |
| 18 | "El sol se ponía por el oeste." | — | — | — | No es una relación entre lugares; no se anota |
| 19 | "La aldea, que quedaba más arriba, era invisible desde el río." | aldea (`LOCATION`, unknown, literal, point); río (`LOCATION`, unknown, literal, line) | aldea `above` río, confianza 0.4 | — | Ambigüedad entre elevación y "río arriba"; nota obligatoria |
| 20 | "A tres días de camino de la capital." | capital (`GPE`, unknown, literal, point) | sujeto `distance_of` capital, `value = 3`, `unit = "días de camino"`, `distance_type = travel_time` | — | No convertir a km; el sujeto debe ser recuperable |
| 21 | "El castillo domina el valle." | castillo (`FACILITY`, unknown, literal, point); valle (`LOCATION`, unknown, literal, polygon) | — | — | "Domina" no es un predicado espacial inequívoco; no se anota salvo que el texto diga "está sobre" o "más alto" |
| 22 | "La posada está a un tiro de piedra del puente." | posada (`FACILITY`, unknown, literal, point); puente (`FACILITY`, unknown, literal, point) | posada `near` puente, `distance_type = qualitative` | — | Sin valor numérico |
| 23 | "El camino bordea el lago." | camino (`ROUTE`, unknown, literal, line); lago (`LOCATION`, unknown, literal, polygon) | camino `adjacent_to` lago | — | "Bordea" = discurre junto al borde |
| 24 | "Desde la torre se ve el mar." | torre (`FACILITY`, unknown, literal, point); mar (`LOCATION`, unknown, literal, polygon) | — | — | Visibilidad, no ubicación; no se anota relación |
| 25 | "El río nace en la cordillera y desemboca en el mar." | río (`LOCATION`, unknown, literal, line); cordillera (`LANDMARK`, unknown, literal, line); mar (`LOCATION`, unknown, literal, polygon) | río `connected_to` cordillera; río `connected_to` mar | — | Notas: "nacimiento" y "desembocadura"; no hay predicado específico en el inventario |

---

## 12. Conjunto de calibración

Antes de anotar el corpus, cada anotador resuelve estos diez casos sin ver la solución. Luego se comparan y discuten las diferencias. El objetivo es detectar interpretaciones divergentes antes de fijar la guía.

| # | Texto | Punto de decisión |
|---|---|---|
| C1 | "El castillo estaba al norte del río." | ¿`unknown` o `fictional`? |
| C2 | "La ciudad se encuentra a orillas del río Biobío." | ¿`adjacent_to` o `externally_connected`? |
| C3 | "El camino sube desde el valle hasta el puerto." | ¿Ruta o conexiones? |
| C4 | "El protagonista cruzó el bosque." | ¿`cross` o `pass_through`? |
| C5 | "No está lejos de la costa." | ¿Se infiere `near`? |
| C6 | "Quizá al norte del bosque." | ¿Restricción dura o blanda? |
| C7 | "La taberna estaba frente a la iglesia." | ¿`opposite`, `in_front_of` o `facing`? |
| C8 | "La comarca se extiende desde la costa hasta la cordillera." | ¿`between` o dos `adjacent_to`? |
| C9 | "A tres días de camino de la capital." | ¿`distance_of` con `travel_time`? |
| C10 | "El sol se ponía por el oeste." | ¿Se anota algo? |

**Criterio de calibración:** si dos anotadores difieren en más de dos casos, se revisa la guía antes de continuar. Las decisiones se registran en el *change log*.

---

## 13. Acuerdo interanotador

### 13.1. Medidas

| Medida | Qué evalúa | Umbral |
|---|---|---|
| Kappa de Cohen (tipo de entidad) | Acuerdo categórico | \(\geq 0.70\) |
| Kappa de Cohen (clase de lugar) | Acuerdo categórico | \(\geq 0.70\) |
| Kappa de Cohen (predicado) | Acuerdo categórico | \(\geq 0.60\) |
| F1 de spans | Solapamiento exacto de menciones | \(\geq 0.80\) |
| Acuerdo en rutas | Acciones y orden | \(\geq 0.60\) |

Si no se alcanza el umbral, no se "ajusta" el resultado: se revisa la guía, se reanota la muestra y se reporta el nuevo acuerdo.

### 13.2. Adjudicación

1. El adjudicador recibe las dos anotaciones y los desacuerdos.
2. Resuelve caso por caso con la guía y el texto.
3. Registra la decisión y el motivo en el *change log*.
4. La versión adjudicada es el gold standard.
5. Si el desacuerdo revela una regla faltante, se actualiza la guía y se aplica a todo el corpus.

### 13.3. Cambios de guía

- Todo cambio se registra con fecha, versión y motivo.
- Los documentos ya anotados se revisan si el cambio afecta su interpretación.
- No se cambia la guía durante la anotación del test sin documentarlo.

### 13.4. Cálculo automatizado

```bash
python 06_corpus/herramientas/acuerdo.py \
  --a 06_corpus/piloto/anotaciones/json/A \
  --b 06_corpus/piloto/anotaciones/json/B \
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl \
  --json 06_corpus/registros/acuerdo_piloto.json
```

El informe separa spans exactos y relajados, kappa por dimensión, F1 de
relaciones, similitud de rutas e intervalos bootstrap. El código de salida es 0
solo si se cumplen todos los umbrales de la tabla §13.1; un código 1 indica que
algún umbral no se alcanzó y obliga a revisar la guía antes de continuar.

---

## 14. Lista de verificación

Antes de enviar un documento:

- [ ] Leí el documento completo y el párrafo de cada oración.
- [ ] Completé `source` (género, marco, modo espacial).
- [ ] Cada entidad tiene `type`, `place_class`, `mention_type`, `named`, `geometry_type` y `confidence`.
- [ ] Cada relación tiene `source`, `target`, `predicate`, `category`, `frame`, `polarity`, `modality`, `explicit`, `evidence` y `confidence`.
- [ ] Cada ruta tiene `actor`, `steps`, `means` y `confidence`.
- [ ] Los pasos tienen `order` consecutivo y `action` válida.
- [ ] Toda evidencia está dentro del texto y contiene la mención.
- [ ] No hay relaciones con entidades inexistentes.
- [ ] No hay tripletas duplicadas.
- [ ] Las relaciones inferidas tienen `derived_from`.
- [ ] Las negaciones y hipótesis están marcadas.
- [ ] Las notas explican los casos `unknown` y ambiguos.
- [ ] El validador no reporta errores.

---

## 15. Exportación y validación

1. Exportar cada documento desde INCEpTION como **WebAnno TSV 3.3**.
2. Guardar los TSV en `06_corpus/piloto/anotaciones/tsv/A/` (o `/B/`).
3. Convertir a JSON con el conversor del repositorio:

```powershell
python -X utf8 06_corpus/herramientas/convertir_incepcion.py tsv-a-json `
  --entrada 06_corpus/piloto/anotaciones/tsv/A `
  --salida 06_corpus/piloto/anotaciones/json/A `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --anotador A
```

4. Ejecutar el validador:

```powershell
python -X utf8 06_corpus/herramientas/validar_anotaciones.py `
  --anotaciones 06_corpus/piloto/anotaciones/json/A `
  --textos 06_corpus/piloto/documentos
```

5. Corregir los errores en INCEpTION y volver a exportar; no silenciarlos ni editar offsets a mano.
6. Guardar la versión con `doc_id`, `annotator` y `timestamp`.
7. Registrar el resultado en el *change log* del corpus.

**Codificación de offsets:** el JSON usa code points Unicode; INCEpTION/WebAnno TSV usa UTF-16. El conversor traduce en ambos sentidos. No se editan offsets a mano.

---

## 16. Glosario

| Término | Definición |
|---|---|
| **Entidad** | Lugar, construcción, región, ruta o límite mencionado en el texto |
| **Mención** | Fragmento de texto que designa una entidad |
| **Trajector / origen** | Entidad que se ubica o se mueve |
| **Landmark / destino** | Entidad de referencia |
| **Predicado** | Relación espacial entre dos o más entidades |
| **Marco de referencia** | Sistema absoluto, relativo o intrínseco |
| **Deíctico** | Mención que depende del contexto ("allí", "más arriba") |
| **Genérico** | Clase de lugar sin referente específico en el discurso ("los ríos de la región"); un lugar narrativo concreto, aunque no tenga nombre propio, es `literal` |
| **Asociativo** | Mención que no denota una ubicación (metonimia, institución) |
| **RCC8** | Álgebra de relaciones topológicas entre regiones |
| **Ruta** | Secuencia ordenada de pasos de un actor |
| **Paso** | Acción de movimiento en una ruta |
| **Evidencia** | Intervalo de texto que sustenta una anotación |
| **Inferido** | Elemento no declarado explícitamente, derivado de premisas |
| **Gold standard** | Versión adjudicada y congelada de la anotación |

---

## Anexo A. Referencia rápida de predicados

| Expresión | Predicado | Categoría |
|---|---|---|
| al norte de | `north_of` | direction |
| al sur de | `south_of` | direction |
| al este de | `east_of` | direction |
| al oeste de | `west_of` | direction |
| al noreste de | `northeast_of` | direction |
| al noroeste de | `northwest_of` | direction |
| al sureste de | `southeast_of` | direction |
| al suroeste de | `southwest_of` | direction |
| a la izquierda de | `left_of` | direction |
| a la derecha de | `right_of` | direction |
| delante de | `in_front_of` | direction |
| detrás de | `behind` | direction |
| sobre / encima de | `above` | direction |
| bajo / debajo de | `below` | direction |
| junto a / a orillas de | `adjacent_to` | connectivity |
| dentro de | `contains` | connectivity |
| fuera de / separado de | `disconnected` | topology |
| atraviesa / cruza | `crosses` | connectivity |
| conecta / une | `connected_to` | connectivity |
| entre A y B | `between` | connectivity |
| rodea | `surrounds` | connectivity |
| cerca de | `near` | distance |
| lejos de | `far_from` | distance |
| a X unidades | `distance_of` | distance |
| paralelo a | `parallel_to` | orientation |
| alineado con | `aligned_with` | orientation |
| frente a / enfrente de | `opposite` | orientation |
| río arriba de | `upstream_of` | orientation |
| río abajo de | `downstream_of` | orientation |

---

## Anexo B. Códigos de error de anotación

| Código | Error | Corrección |
|---|---|---|
| `A001` | Entidad sin tipo | Asignar tipo |
| `A002` | Entidad sin clase de lugar | Asignar clase o `unknown` |
| `A003` | Mención sin evidencia | Añadir span |
| `A004` | Relación con entidad inexistente | Crear la entidad o corregir el ID |
| `A005` | Relación sin predicado válido | Usar el inventario |
| `A006` | Relación inferida sin `derived_from` | Añadir premisas o marcar explícita |
| `A007` | Ruta sin actor | Añadir actor o eliminar la ruta |
| `A008` | Pasos desordenados | Corregir `order` |
| `A009` | Evidencia fuera del texto | Corregir offsets |
| `A010` | Triplete duplicado | Fusionar y conservar evidencias |
| `A011` | Negación no marcada | Añadir `polarity`/`modality` |
| `A012` | Distancia sin unidad | Añadir `unit` o cambiar a `near`/`far_from` |
| `A013` | `between` sin `targets` | Añadir el segundo landmark |
| `A014` | Confianza fuera de rango | Corregir a \([0,1]\) |
| `A015` | Entidad asociativa con posición | Quitar la posición |
| `A016` | `origin`/`destination` no coinciden con el primer/último paso | Alinear la ruta o justificar en `notes` |
| `A017` | ID duplicado | Renumerar de forma única |
| `A018` | Referencia colgante | Crear la entidad o corregir el ID |
| `A019` | El texto del span no coincide con el original | Corregir offsets o texto |
| `A020` | El `head` no aparece en el span | Revisar el segmento (advertencia) |
| `A021` | Relación o paso sin evidencia | Añadir el span de evidencia |
| `A022` | Relación reflexiva sin `predicate=equal` | Usar `equal` o corregir el destino |
| `A023` | `targets` repite el target o contiene duplicados | Eliminar el destino redundante |
| `A024` | `doc_id` no coincide con el nombre del archivo | Renombrar el archivo (advertencia) |
| `A025` | Anotador sin identificar | Completar `metadata.annotator` (advertencia) |
| `A026` | `status` de error incoherente con las advertencias | Corregir `status` o añadir la advertencia `error_llm:*` |

`A000` corresponde a un error de JSON Schema y no se asigna manualmente. Las advertencias `A020`, `A024`, `A025` y el caso de advertencia de `A026` no bloquean la validación, pero deben resolverse antes de congelar el corpus. El validador `06_corpus/herramientas/validar_anotaciones.py` implementa todos los códigos salvo `A011`, que requiere revisión semántica del anotador o del adjudicador.
