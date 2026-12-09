# Guía detallada de anotación humana

> **Para quién:** anotadores A y B, adjudicador, coordinador y cualquier persona
> que necesite entender cómo se construye el *gold standard* del proyecto.
>
> **Qué es este documento:** una guía de aprendizaje y operación, pensada para
> alguien que **nunca ha anotado** y que necesita producir anotaciones válidas
> sin inventar reglas.
>
> **Relación con la guía normativa:** la referencia oficial sigue siendo
> [`04_diseno/Guia_Anotacion.md`](../04_diseno/Guia_Anotacion.md). Si este
> documento y la guía normativa difieren, **prevalece la guía normativa**. Este
> documento explica, ejemplifica y ordena el trabajo; no cambia el contrato.
>
> **Contrato ejecutable:** [`06_corpus/esquema/spatial-annotation-0.2.json`](../06_corpus/esquema/spatial-annotation-0.2.json).
> Si una anotación no valida contra ese esquema, está mal.
>
> **Atajo operativo:** [`06_corpus/plantillas/guia_rapida_anotador.md`](../06_corpus/plantillas/guia_rapida_anotador.md)
> contiene solo lo imprescindible para anotar. Esta guía es la versión extensa.

---

## Índice

1. [Qué vas a producir](#1-qué-vas-a-producir)
2. [Modelo mental en cinco ideas](#2-modelo-mental-en-cinco-ideas)
3. [Preparar INCEpTION paso a paso](#3-preparar-incepcion-paso-a-paso)
4. [Calibración y prueba de fontanería](#4-calibración-y-prueba-de-fontanería)
5. [Flujo de trabajo por documento](#5-flujo-de-trabajo-por-documento)
6. [Entidades](#6-entidades)
7. [Relaciones](#7-relaciones)
8. [Rutas](#8-rutas)
9. [Evidencia y offsets](#9-evidencia-y-offsets)
10. [Confianza](#10-confianza)
11. [25 ejemplos resueltos](#11-25-ejemplos-resueltos)
12. [Cinco ejemplos completos campo por campo](#12-cinco-ejemplos-completos-campo-por-campo)
13. [Errores frecuentes y códigos A000–A026](#13-errores-frecuentes-y-códigos-a000a026)
14. [Doble anotación y adjudicación](#14-doble-anotación-y-adjudicación)
15. [Exportar, convertir, validar y medir acuerdo](#15-exportar-convertir-validar-y-medir-acuerdo)
16. [Preguntas frecuentes](#16-preguntas-frecuentes)
17. [Lista de verificación](#17-lista-de-verificación)
18. [Glosario](#18-glosario)
19. [Anexo: hoja de campos](#19-anexo-hoja-de-campos)

---

## 1. Qué vas a producir

Vas a anotar **50 oraciones en español** del corpus piloto. Cada documento es
**una sola oración**. El resultado se llama **gold standard**: la referencia
humana contra la que se medirá el extractor automático.

No estás entrenando un modelo ni corrigiendo una salida de LLM. Estás creando
la verdad de referencia. Por eso:

- **No se inventa nada.** Si el texto no lo dice ni lo presupone, no se anota.
- **Todo se rastrea.** Cada entidad, relación y paso tiene un fragmento exacto
  que lo sustenta.
- **La duda se registra.** Si un caso no está cubierto, se elige la opción más
  conservadora, se escribe `notes` y se consulta al coordinador.
- **No se "completa" el texto.** No se agregan lugares, coordenadas ni
  relaciones que el texto no menciona, aunque el anotador sepa que existen.

### Qué recibes y qué entregas

| Recibes | Entregas |
|---|---|
| `06_corpus/piloto/documentos/P01.txt` … `P50.txt` (una oración cada uno) | Una anotación por documento |
| `06_corpus/piloto/fichas/P01.md` … `P50.md` (contexto) | Los TSV exportados desde INCEpTION |
| El esquema v0.2 y esta guía | Los JSON convertidos y validados |
| Los 10 casos de calibración | Tus respuestas de calibración |
| La asignación de doble anotación | Tu pasada independiente (si eres B) |

### Tiempo realista

| Actividad | Tiempo |
|---|---|
| Leer la guía y configurar INCEpTION | 1–2 horas |
| Resolver la calibración C1–C10 | 30–45 minutos |
| Prueba de 3 oraciones (ida y vuelta completa) | 30–45 minutos |
| Anotar una oración | 5–10 minutos |
| Anotar las 50 oraciones | 6–8 horas, en sesiones de 45–60 minutos |

La fatiga produce errores de offsets y de evidencia. Anota en bloques cortos,
con descansos, y revisa al final de cada bloque.

---

## 2. Modelo mental en cinco ideas

Antes de tocar la interfaz, entiende estas cinco ideas. Resuelven la mayoría de
las dudas.

### Idea 1: el texto manda, no el mundo

Solo se anota **lo que el texto dice o presupone de forma clara**. Si el texto
dice «el castillo estaba al norte del río», se anota esa relación, aunque en la
realidad el castillo esté al sur. Si el texto no dice dónde está el castillo,
no se anota ninguna posición.

### Idea 2: entidad, relación y ruta son tres cosas distintas

| Elemento | Pregunta que responde | Ejemplo |
|---|---|---|
| **Entidad** | ¿Qué lugar se menciona? | «el castillo», «el río Biobío» |
| **Relación** | ¿Cómo se ubican dos o más lugares entre sí? | «el castillo está al norte del río» |
| **Ruta** | ¿Quién se mueve, en qué orden y por dónde? | «salió de la aldea, cruzó el bosque y llegó al castillo» |

Una oración puede tener las tres cosas, dos o ninguna. No se fuerza una para
"completar" otra.

### Idea 3: sin actor no hay ruta

«El camino sube del valle al puerto» describe un trayecto, pero no a nadie que
se desplace. Eso se anota como **entidad `ROUTE`** conectada a sus extremos, no
como ruta. Una ruta necesita un actor que cambie de posición.

### Idea 4: la evidencia es el fragmento mínimo, no la oración

La evidencia de «el castillo» es `el castillo`, no toda la oración. La evidencia
de «al norte del río» es el predicado con su argumento contiguo. Los offsets
deben coincidir **carácter por carácter** con el texto original.

### Idea 5: el esquema es el árbitro final

Si dudas entre dos campos, mira el esquema y la guía normativa. Si la duda
persiste, elige la opción más conservadora, escribe la razón en `notes` y avisa
al coordinador. **No inventes un valor nuevo** ni cambies el tag set.

---

## 3. Preparar INCEpTION paso a paso

INCEpTION es la herramienta de anotación. Es opcional para ejecutar el código,
pero **obligatoria** para producir el gold. Si nunca la has usado, sigue esta
secuencia sin saltarte pasos.

### 3.1. Comprobar Java

INCEpTION necesita Java 21 o superior:

```powershell
java -version
```

Debe mostrar `21` o más. Si no, instala un JDK 21+ (por ejemplo, Eclipse Temurin
desde <https://adoptium.net/>) y vuelve a comprobar.

### 3.2. Descargar y arrancar INCEpTION

1. Entra a <https://inception-project.github.io/>.
2. Descarga el **standalone JAR** de la versión 42.3 o superior.
3. Guárdalo **fuera del repositorio**, por ejemplo en
   `%USERPROFILE%\Downloads\incepcion\`.
4. Ejecútalo:

```powershell
cd "$env:USERPROFILE\Downloads\incepcion"
java -Xmx4g -jar .\inception-app-webapp-42.3-standalone.jar
```

5. Abre <http://localhost:8080>.
6. La primera vez se crea el usuario `admin`. Define una contraseña y anótala:
   no hay recuperación automática.
7. Los datos quedan en `%USERPROFILE%\.inception` (Windows) o `~/.inception`
   (macOS/Linux). **No borres esa carpeta** si quieres conservar los proyectos.
8. Para detenerlo, `Ctrl+C` en la terminal.

### 3.3. Crear el proyecto

1. **Projects → Create new project**.
2. Nombre: `SeminarioMapaLLM-Piloto`.
3. No uses una plantilla de entidades predefinida: las capas se crean a mano.
4. En **Settings → Users**, agrega al anotador A, al anotador B y al
   adjudicador con sus permisos.
5. Importa los documentos:
   - **Format:** Plain Text.
   - **Files:** `06_corpus/piloto/documentos/P01.txt` … `P50.txt`.
   - Cada archivo contiene una sola oración.
6. **No importes** las fichas `Pxx.md` ni los CSV como documentos. La ficha es
   contexto de lectura; los spans siempre se refieren al texto de `Pxx.txt`.

### 3.4. Crear capas y features

Sigue al detalle
[`06_corpus/plantillas/configuracion_incepcion.md`](../06_corpus/plantillas/configuracion_incepcion.md).
Resumen:

**Capas de span**

| Capa | Uso |
|---|---|
| `entity` | menciones de lugares |
| `spatial_relation` | expresión que indica la relación |
| `route` | tramo que describe el desplazamiento |
| `route_step` | cláusula de un paso |

**Capas de relación**

| Capa | Une |
|---|---|
| `role_source` | `spatial_relation` → entidad origen |
| `role_target` | `spatial_relation` → entidad destino principal |
| `role_target_2` | `spatial_relation` → segundo landmark (`between`) |
| `has_step` | `route` → `route_step` |
| `step_landmark` | `route_step` → entidad de referencia |
| `step_path` | `route_step` → entidad lineal recorrida |

**Features por capa**

| Capa | Features |
|---|---|
| `entity` | `type`, `subtype`, `place_class`, `mention_type`, `named`, `geometry_type`, `referent`, `head`, `confidence`, `notes` |
| `spatial_relation` | `predicate`, `category`, `frame`, `polarity`, `modality`, `explicit`, `value`, `unit`, `distance_type`, `confidence`, `notes` |
| `route` | `actor`, `actor_entity`, `origin`, `destination`, `direction`, `distance_total`, `distance_unit`, `means`, `confidence`, `notes` |
| `route_step` | `order`, `action`, `explicit`, `confidence`, `notes` |

### 3.5. Importar los 13 tag sets

En **Settings → Tagsets → Import**, importa todos los archivos de
`06_corpus/plantillas/tagsets/`:

```text
Entidad_tipo.tsv          Lugar_clase.tsv
Mencion_tipo.tsv          Geometria.tsv
Relacion_predicado.tsv    Relacion_categoria.tsv
Marco_referencia.tsv      Polaridad.tsv
Modalidad.tsv             Distancia_tipo.tsv
Ruta_accion.tsv           Ruta_medio.tsv
Ruta_direccion.tsv
```

Después asigna cada tag set al feature correspondiente en **Settings → Layers**.
Si un tag set falta, el feature queda como texto libre y el conversor puede
rechazar valores no previstos.

> **Regla de interfaz:** los IDs (`ent_NNN`, `rel_NNN`, `route_NNN`) **no se
> escriben a mano**. Los genera el conversor al exportar. Tú solo marcas spans
> y eliges valores de los tag sets.

### 3.6. Comprobar que la configuración funciona

Antes de anotar en serio, haz la prueba de 3 oraciones de la §4. Si esa prueba
falla, el problema es de configuración, no de anotación.

---

## 4. Calibración y prueba de fontanería

### 4.1. Resolver C1–C10

Antes de anotar el corpus, cada anotador resuelve **sin ver las respuestas del
otro** los diez casos de `06_corpus/piloto/calibracion.csv` y registra sus
decisiones en `06_corpus/piloto/calibracion_respuestas.csv`.

| # | Texto | Punto de decisión |
|---|---|---|
| C1 | «El castillo estaba al norte del río.» | ¿`unknown` o `fictional`? |
| C2 | «La ciudad se encuentra a orillas del río Biobío.» | ¿`adjacent_to` o `externally_connected`? |
| C3 | «El camino sube desde el valle hasta el puerto.» | ¿Ruta o conexiones? |
| C4 | «El protagonista cruzó el bosque.» | ¿`cross` o `pass_through`? |
| C5 | «No está lejos de la costa.» | ¿Se infiere `near`? |
| C6 | «Quizá al norte del bosque.» | ¿Restricción dura o blanda? |
| C7 | «La taberna estaba frente a la iglesia.» | ¿`opposite`, `in_front_of` o `facing`? |
| C8 | «La comarca se extiende desde la costa hasta la cordillera.» | ¿`between` o dos `adjacent_to`? |
| C9 | «A tres días de camino de la capital.» | ¿`distance_of` con `travel_time`? |
| C10 | «El sol se ponía por el oeste.» | ¿Se anota algo? |

**Criterio de calibración:** si dos anotadores difieren en más de dos casos, se
revisa la guía antes de continuar. Las diferencias se discuten **después** de
que ambos hayan respondido, nunca durante.

Orientación de respuestas (no las memorices: razónalas con la guía):

| # | Decisión esperada | Por qué |
|---|---|---|
| C1 | `unknown` | No hay indicios textuales de ficción |
| C2 | `adjacent_to` | «a orillas de» indica contigüidad |
| C3 | Entidad `ROUTE` + `connected_to` | No hay actor que se desplace |
| C4 | `pass_through` | Un bosque es área, no barrera lineal |
| C5 | No inferir `near` | Se anota `far_from` negativo |
| C6 | Blanda (`hypothetical`) | No es una afirmación |
| C7 | `opposite` | «frente a» = enfrente de |
| C8 | Dos `adjacent_to` | La comarca limita con ambos extremos |
| C9 | `distance_of` + `travel_time` | Tres días es tiempo de viaje |
| C10 | No se anota | No hay relación entre lugares |

### 4.2. Prueba de 3 oraciones

La prueba usa P01, P31 y P41 del paquete
[`06_corpus/piloto/prueba_anotacion/`](../06_corpus/piloto/prueba_anotacion/README.md).
Su objetivo es comprobar el flujo completo:

```text
INCEpTION → TSV → JSON → validación → acuerdo
```

**Esta prueba no produce gold.** Sus anotaciones son un ensayo de fontanería y
no deben mezclarse con `anotaciones/json/A` ni `.../B`.

Criterios de aceptación:

- Los 3 documentos se importaron sin errores.
- A y B exportaron 3 TSV cada uno.
- El conversor produjo 3 JSON por anotador.
- El validador devolvió 0 errores en A y 0 en B.
- `acuerdo.py` se ejecutó y generó `acuerdo_prueba.json`.
- Se identificó al menos una duda de guía o un error frecuente.

Si algo falla, corrige la configuración **antes** de empezar las 50 oraciones.

---

## 5. Flujo de trabajo por documento

Sigue siempre el mismo orden. Cambiar el orden produce omisiones.

```text
Pxx.txt + ficha Pxx.md
        │
   [1] Leer la oración completa y el contexto
        │
   [2] Revisar los metadatos de la fuente
        │
   [3] Marcar entidades
        │
   [4] Marcar relaciones
        │
   [5] Marcar rutas y pasos
        │
   [6] Revisar evidencia, offsets y confianza
        │
   [7] Marcar el documento como Finished
        │
   [8] Exportar WebAnno TSV 3.3
```

### Paso 1 — Leer

Abre `06_corpus/piloto/documentos/Pxx.txt` y `06_corpus/piloto/fichas/Pxx.md`.
Lee la oración completa **antes** de marcar nada. La ficha da contexto para
resolver pronombres y deícticos, pero **los spans se refieren solo al texto de
`Pxx.txt`**.

### Paso 2 — Metadatos

Los metadatos de `source` vienen del corpus (`oraciones_piloto.jsonl`). No los
cambies salvo que el coordinador lo indique. En INCEpTION normalmente no se
editan a mano: el conversor los toma de la oración.

### Paso 3 — Entidades

Marca solo lugares, construcciones, regiones, rutas y límites. **No** marques
personas, animales, objetos ni conceptos, aunque se muevan. Detalle en §6.

### Paso 4 — Relaciones

Marca la expresión que indica la relación y enlaza las entidades. **No** crees
una relación por cada par de lugares: solo si el texto expresa una relación
espacial. Detalle en §7.

### Paso 5 — Rutas

Marca el tramo de la ruta, el actor y los pasos ordenados. Sin actor no hay
ruta. Detalle en §8.

### Paso 6 — Revisar

- Toda entidad, relación y paso tiene evidencia dentro del texto.
- Los offsets no se editan a mano.
- No hay relaciones con entidades inexistentes.
- No hay tripletas duplicadas.
- Las negaciones e hipótesis están marcadas.
- `position` queda vacío.
- Las notas explican los casos `unknown` o ambiguos.

### Paso 7 — Cerrar

Marca el documento como **Finished** en INCEpTION. No lo marques si te quedan
dudas sin registrar.

### Paso 8 — Exportar

Exporta **WebAnno TSV 3.3** a:

```text
06_corpus/piloto/anotaciones/tsv/A/     (anotador A)
06_corpus/piloto/anotaciones/tsv/B/     (anotador B)
```

El nombre del archivo debe conservar el `doc_id`: `P01.tsv`, `P02.tsv`, etc.

---

## 6. Entidades

Una entidad es un **lugar, construcción, región, ruta o límite** mencionado en
el texto. Es el elemento más importante: sin entidad no hay relación ni ruta.

### 6.1. ¿Es una entidad?

```text
¿El texto menciona un lugar, una construcción, una región, una ruta o un límite?
├── No → no se anota
└── Sí → ¿Designa un lugar?
    ├── Sí → entidad literal
    ├── Es un gentilicio, una institución o una metonimia → entidad asociativa
    ├── Depende de un antecedente («allí», «más arriba») → entidad deíctica
    └── Es una clase sin referente único («un río», «la montaña») → entidad genérica
```

**No se anotan** personas, objetos, animales ni conceptos, aunque se muevan. El
actor de una ruta se registra en `route.actor`, no como entidad, salvo que sea
un lugar personificado.

| Texto | ¿Entidad? | Por qué |
|---|---|---|
| «el río Biobío» | Sí, `LOCATION` | lugar |
| «la ciudad de Alderán» | Sí, `GPE` | lugar |
| «la torre de Obsidiana» | Sí, `FACILITY` | construcción |
| «el bosque de Ceniza» | Sí, `LOCATION` | lugar |
| «los viajeros» | No | persona; va en `route.actor` |
| «el sol» | No | astro; no es lugar narrativo |
| «el camino de Vardhal» | Sí, `ROUTE` | ruta |

### 6.2. Campo `type`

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

**Desempates:**

- Un **puerto** es `FACILITY` si se refiere a la instalación; `LOCATION` si se
  refiere a la ciudad portuaria.
- Una **cordillera** es `LANDMARK` si se usa como punto de referencia y
  `REGION` si se describe como extensión territorial.
- En duda, elige la opción **más específica** y justifica en `notes`.

### 6.3. Campo `place_class`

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

**Regla de prudencia:** la ausencia en un gazetteer **no basta** para
`fictional`. Si no hay evidencia textual de ficción, usa `unknown`.

| Mención | Clase | Motivo |
|---|---|---|
| Santiago | `real` | Ciudad existente |
| Constantinopla | `historical` | Nombre histórico de Estambul |
| Mordor | `fictional` | Mundo inventado |
| «el Santiago de 2050» | `mixed` | Lugar real transformado |
| «la ciudad» sin antecedente | `unknown` | No se puede resolver |
| «Alderán» en un cuento | `unknown` | Nombre inventado, pero sin más indicios |

> No marques `fictional` solo porque el texto sea narrativo. Hacen falta
> indicios claros: nombres inventados, geografía imposible, mundo secundario.

### 6.4. Campo `mention_type`

| Tipo | Cuándo | Ejemplo |
|---|---|---|
| `literal` | Designa un lugar | «el castillo», «Santiago» |
| `associative` | Metonimia o institución; no es una ubicación | «la mesa de Santiago» (institución) |
| `deictic` | Depende de un antecedente | «allí», «más arriba», «al otro lado» |
| `generic` | Clase sin referente específico en el discurso | «los ríos de la región», «cualquier montaña» |

Un lugar narrativo concreto pero sin nombre es `literal`, **no** `generic`.

**Coreferencia:** si «allí» remite a «el castillo», usa el mismo `id` de la
entidad castillo y añade el span de «allí». Si el antecedente no se puede
resolver, crea una entidad `deictic` con `place_class = unknown` y una nota.

### 6.5. Campo `named`

- `true` si es un nombre propio: «Santiago», «río Biobío», «Mordor».
- `false` si es una descripción: «el castillo», «la ciudad», «el bosque».

### 6.6. Campo `geometry_type`

| Tipo de entidad | Geometría esperada |
|---|---|
| Ciudad, castillo, posada, montaña | `point` |
| Río, camino, frontera, costa | `line` |
| Bosque, valle, región, reino, mar | `polygon` |

La geometría es una **expectativa**, no una posición. No se inventan
coordenadas. `position` queda en `null`.

### 6.7. Campo `head`

El `head` es el sustantivo cabeza de la mención:

| Mención | `head` |
|---|---|
| «la laguna Galletué» | `laguna` |
| «el río Biobío» | `río` |
| «la torre de Obsidiana» | `torre` |
| «el camino de Vardhal» | `camino` |

El `head` debe aparecer dentro del span. Si no aparece, el validador emite la
advertencia `A020`.

### 6.8. Reglas de span para entidades

| Caso | Regla | Ejemplo |
|---|---|---|
| Determinante separado | Inclúyelo | «la laguna Galletué» |
| Preposición separada | **No** la incluyas | «cerca **de** la laguna» → `la laguna` |
| Artículo fusionado | Empieza en el sustantivo | «al norte **del** río» → `río` |
| Nombre propio | Incluye el nombre completo | «río Biobío» |
| Aposición | No la incluyas salvo que identifique | «la ciudad, capital de la región» → `la ciudad` |
| Mención elíptica | Marca solo lo que hay | «el río y el bosque» → dos spans |

El span debe contener la mención mínima que identifica el lugar. No incluyas
toda la oración ni el predicado completo.

---

## 7. Relaciones

Una relación espacial une **dos o más entidades** mediante un predicado
espacial explícito o claramente presupuesto.

### 7.1. ¿Hay relación?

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

- El predicado es metafórico («estar al norte de sus posibilidades»).
- El predicado es temporal («antes de», «después de») y no describe
  desplazamiento.
- El predicado es de visibilidad («se ve desde») y no implica ubicación.
- Falta uno de los argumentos y no es recuperable del contexto.
- La relación es puramente imaginada por el anotador.

### 7.2. Predicado y categoría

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

**Canonicalización:** no se usan predicados inversos. Si el texto dice «el río
está al sur del castillo», se anota `source = río`, `target = castillo`,
`predicate = south_of`.

**RCC8:** úsalo solo cuando la topología sea inequívoca. Para la mayoría de los
textos bastan `adjacent_to`, `contains`, `disconnected` y `crosses`.

### 7.3. Marco de referencia (`frame`)

| Marco | Definición | Ejemplo |
|---|---|---|
| `absolute` | Norte, sur, este, oeste | «al norte del río» |
| `relative` | Izquierda, derecha, delante, detrás respecto de un observador | «a la izquierda del camino» |
| `intrinsic` | Respecto de la orientación propia del objeto | «la fachada frontal del castillo» |

Si el texto no permite decidir, usa `absolute` para cardinales y `relative`
para izquierda/derecha; justifica en `notes`.

### 7.4. Polaridad y modalidad

| Texto | `polarity` | `modality` | Acción |
|---|---|---|---|
| «está al norte» | `positive` | `asserted` | Anotar relación |
| «no está al norte» | `negative` | `negated` | Anotar; no usar como restricción dura |
| «quizá esté al norte» | `positive` | `hypothetical` | Anotar; no usar como restricción dura |
| «no está lejos» | `negative` | `asserted` | Anotar `far_from` negativo; no inferir `near` |

### 7.5. Relaciones n-arias (`between`)

«El pueblo está entre la montaña y el mar»:

- `source = pueblo`
- `target = montaña`
- `targets = [mar]`
- `predicate = between`
- `category = connectivity`

El orden de `targets` sigue el orden del texto. Si hay más de dos landmarks, se
añaden a `targets`. Nunca repitas el `target` dentro de `targets` (error
`A023`).

### 7.6. Relaciones inferidas

Una relación inferida se anota solo si la inferencia es directa y justificable:

- «A está al norte de B» y «B está al norte de C» → «A está al norte de C» es
  transitiva, pero **no se anota** salvo que el proyecto lo requiera; el solver
  puede derivarla.
- «El castillo está al norte del río» y «el bosque está al este del castillo» →
  «el bosque está al noreste del río» es una composición; **no se anota** como
  relación explícita. Si se anota, `explicit = false` y
  `derived_from = [rel_001, rel_002]`.

**Regla:** el gold prioriza relaciones explícitas. Las inferidas se anotan solo
cuando son necesarias para una ruta o cuando el texto las presupone de forma
clara, y siempre con `derived_from`.

### 7.7. Evidencia de una relación

| Situación | Evidencia |
|---|---|
| Argumentos contiguos | Predicado + argumento: «al norte del río» |
| Argumentos separados | Predicado + evidencia del argumento no contiguo |
| Relación inferida | Premisas, no la conclusión |

La evidencia debe contener el predicado o el argumento que lo sustenta. Nunca
uses la oración completa si basta el fragmento.

---

## 8. Rutas

Una ruta es una **secuencia ordenada de pasos de un actor** que cambia de
posición.

### 8.1. ¿Hay ruta?

```text
¿Hay un actor que cambia de posición?
├── No → no se anota ruta
└── Sí → ¿El texto describe salida, tránsito, llegada o regreso?
    ├── Sí → anotar ruta con pasos
    └── No → no se anota ruta
```

**Sin actor no hay ruta.** «El camino sube desde el valle hasta el puerto»
describe un trayecto, pero no un desplazamiento; se anota como entidad `ROUTE`
con relaciones `connected_to` a sus extremos.

### 8.2. Acciones

| Acción | Expresión típica | Nota |
|---|---|---|
| `depart` | «salió de», «partió de» | Origen |
| `arrive` | «llegó a», «arribó a» | Destino |
| `cross` | «cruzó el río», «cruzó la frontera» | Línea o barrera |
| `pass_through` | «atravesó el bosque», «pasó por la ciudad» | Área |
| `return` | «volvió a», «regresó a» | Destino previo |
| `move_towards` | «se dirigió hacia», «marchó hacia» | Sin llegada |
| `stop` | «se detuvo en» | Pausa |
| `follow` | «siguió el camino», «remontó el río» | Entidad lineal |

### 8.3. Orden (`order`)

- Los pasos se ordenan en el **orden narrativo**.
- Si hay un flashback, se usa el orden narrativo y se registra la relación
  temporal en `notes`.
- Si dos pasos ocurren simultáneamente, `order` sigue siendo único y
  consecutivo: elige un orden de presentación y acláralo en `notes`.

### 8.4. Rutas implícitas

- «Cruzó el bosque y llegó a la aldea» no declara la salida del bosque. No se
  inventa un `depart`; se anotan `pass_through` y `arrive`.
- Si el texto dice «salió de la aldea y llegó al castillo» sin mencionar el
  trayecto, se anotan `depart` y `arrive`; no se inventan pasos intermedios.
- Los pasos inferidos se marcan `explicit = false` y se justifican en `notes`.

### 8.5. Actor

- Si el actor es un pronombre («salió»), se resuelve con el antecedente y se
  registra en `actor` como descripción («el protagonista»).
- Si no se puede resolver, `actor = "implícito"` y nota.
- El actor no se anota como entidad espacial, salvo que sea un lugar
  personificado.

### 8.6. Origen, destino, dirección y medio

| Campo | Regla |
|---|---|
| `origin` | Solo si el primer paso es `depart` y coincide con su landmark |
| `destination` | Solo si el último paso es `arrive` o `return` y coincide |
| `direction` | Solo si el texto la declara; si no, `null` |
| `distance_total` / `distance_unit` | Solo si el texto da una cifra; no conviertas unidades |
| `means` | `walk`, `horse`, `ship`, `vehicle` o `unknown` |

Si la ruta continúa, el extremo queda indeterminado (`null`). No rellenes
`destination` por suposición.

---

## 9. Evidencia y offsets

### 9.1. Qué es un offset

Un offset es un par `start`/`end` que indica dónde empieza y termina un
fragmento dentro del texto:

- `start` es **inclusivo**.
- `end` es **exclusivo**.
- La unidad del JSON es el **code point Unicode**.
- La unidad del TSV de INCEpTION/WebAnno es **UTF-16**.
- El conversor traduce en ambos sentidos. **No edites offsets a mano.**

Ejemplo:

```json
{
  "start": 19,
  "end": 35,
  "kind": "direct",
  "text": "al norte del río"
}
```

En `"El castillo estaba al norte del río."`, el fragmento `al norte del río`
ocupa los caracteres 19–35.

### 9.2. Reglas por elemento

| Elemento | Span mínimo | Ejemplo |
|---|---|---|
| Entidad | Mención con determinante, sin preposición | «el castillo», «la laguna Galletué» |
| Entidad con artículo fusionado | Empieza en el sustantivo | «del río» → `río` |
| Relación | Predicado y argumento contiguo | «al norte del río» |
| Relación con argumentos separados | Predicado + evidencia del otro argumento | «al norte» + «el río» |
| Paso de ruta | Verbo y argumentos | «cruzó el bosque» |
| Inferencia | Premisa, no conclusión | «A está al norte de B» |

### 9.3. Verificación

El validador comprueba:

1. `0 <= start < end <= len(texto)`.
2. Que el texto del span coincide exactamente con el original.

Si el texto no coincide, la anotación se rechaza (`A019`). Si el `head` no
aparece en el span, se emite una advertencia (`A020`).

### 9.4. Errores típicos de offsets

| Error | Corrección |
|---|---|
| Incluir la preposición | Empieza en el determinante o el sustantivo |
| Incluir toda la oración | Usa la mención o el predicado mínimo |
| Usar offsets de bytes | Usa code points (lo hace el conversor) |
| Espacio final invisible | Revisa el span en INCEpTION |
| Copiar el texto de la ficha | El texto debe ser el de `Pxx.txt` |

---

## 10. Confianza

| Nivel | Rango | Criterio |
|---|---|---|
| Alta | 0.90–1.00 | Explícito, sin ambigüedad |
| Media-alta | 0.70–0.89 | Explícito con ambigüedad menor |
| Media | 0.40–0.69 | Inferible con apoyo textual |
| Baja | 0.10–0.39 | Débil o muy ambiguo |
| Nula | 0.00 | Sin evidencia; no se anota |

**Regla:** la confianza no reemplaza la evidencia. Una confianza alta sin span
válido es un error. Si dudas entre dos valores, elige el menor y explica en
`notes`.

---

## 11. 25 ejemplos resueltos

Las tablas resumen los campos principales. La anotación completa debe incluir
**todos** los campos obligatorios del esquema v0.2 (`frame`, `polarity`,
`modality`, `explicit`, `confidence`, etc.). Los dos primeros se desarrollan
completos en §12.

| # | Texto | Entidades (tipo / clase / mención / geometría) | Relaciones | Rutas | Notas |
|---|---|---|---|---|---|
| 1 | «El castillo estaba al norte del río.» | castillo (`FACILITY` / `unknown` / literal / point); río (`LOCATION` / `unknown` / literal / line) | castillo `north_of` río | — | Sin indicios de ficción: `unknown`, no `fictional` |
| 2 | «Santiago está al norte de Talca.» | Santiago (`GPE` / `real` / literal / point); Talca (`GPE` / `real` / literal / point) | Santiago `north_of` Talca | — | Relación explícita, marco absoluto |
| 3 | «La ciudad se encuentra a orillas del río Biobío.» | ciudad (`GPE` / `unknown` / deictic / point); río Biobío (`LOCATION` / `real` / literal / line) | ciudad `adjacent_to` río Biobío | — | «A orillas de» = `adjacent_to`; si «la ciudad» tiene antecedente, se enlaza |
| 4 | «El camino sube desde el valle hasta el puerto.» | camino (`ROUTE` / `unknown` / literal / line); valle (`LOCATION` / `unknown` / literal / polygon); puerto (`FACILITY` / `unknown` / literal / point) | camino `connected_to` valle; camino `connected_to` puerto | — | Sin actor no hay ruta; se anota el trayecto como conexiones |
| 5 | «El protagonista salió de la aldea, cruzó el bosque y llegó al castillo.» | aldea (`LOCATION` / `unknown` / literal / point); bosque (`LOCATION` / `unknown` / literal / polygon); castillo (`FACILITY` / `unknown` / literal / point) | — | actor protagonista: `depart` aldea → `pass_through` bosque → `arrive` castillo | «Cruzó el bosque» es área: `pass_through`, no `cross` |
| 6 | «Caminó tres leguas hacia el poniente.» | — | — | actor implícito: `move_towards` sin landmark; `direction = west`; `distance_total = 3`; `distance_unit = "leguas"` | No convertir leguas a km |
| 7 | «El pueblo está entre la montaña y el mar.» | pueblo (`GPE`/`LOCATION` / `unknown` / literal / point); montaña (`LANDMARK` / `unknown` / literal / point); mar (`LOCATION` / `unknown` / literal / polygon) | pueblo `between` montaña, `targets = [mar]` | — | Relación n-aria; orden del texto |
| 8 | «No está lejos de la costa.» | costa (`BOUNDARY` / `unknown` / literal / line) | sujeto `far_from` costa, `polarity = negative`, `modality = negated` | — | No inferir `near`; el sujeto debe ser recuperable |
| 9 | «Quizá al norte del bosque.» | bosque (`LOCATION` / `unknown` / literal / polygon) | sujeto `north_of` bosque, `modality = hypothetical` | — | No usar como restricción dura |
| 10 | «La taberna estaba frente a la iglesia.» | taberna (`FACILITY` / `unknown` / literal / point); iglesia (`FACILITY` / `unknown` / literal / point) | taberna `opposite` iglesia | — | «Frente a» = enfrente de |
| 11 | «El río atraviesa la ciudad.» | río (`LOCATION` / `unknown` / literal / line); ciudad (`GPE` / `unknown` / literal / polygon) | río `crosses` ciudad | — | Si se interpreta como cruce; si no, `pass_through` en ruta |
| 12 | «Mordor está al este de la Comarca.» | Mordor (`REGION` / `fictional` / literal / polygon); Comarca (`REGION` / `fictional` / literal / polygon) | Mordor `east_of` Comarca | — | Mundo inventado: `fictional` |
| 13 | «La comarca se extiende desde la costa hasta la cordillera.» | comarca (`REGION` / `unknown` / literal / polygon); costa (`BOUNDARY` / `unknown` / literal / line); cordillera (`LANDMARK` / `unknown` / literal / line) | comarca `adjacent_to` costa; comarca `adjacent_to` cordillera | — | Extensión sin actor; no es ruta |
| 14 | «El ejército marchó río arriba.» | río (`LOCATION` / `unknown` / literal / line) | — | actor ejército: `follow` río; `direction = upstream` | «Río arriba» es dirección de la ruta |
| 15 | «Junto al puente hay una posada.» | puente (`FACILITY`/`LANDMARK` / `unknown` / literal / point); posada (`FACILITY` / `unknown` / literal / point) | posada `adjacent_to` puente | — | «Junto a» = `adjacent_to` |
| 16 | «El bosque rodea la aldea.» | bosque (`LOCATION` / `unknown` / literal / polygon); aldea (`LOCATION` / `unknown` / literal / point) | bosque `surrounds` aldea | — | Topología de rodeo |
| 17 | «La frontera separa los dos reinos.» | frontera (`BOUNDARY` / `unknown` / literal / line); reino A (`REGION` / `unknown` / literal / polygon); reino B (`REGION` / `unknown` / literal / polygon) | frontera `between` reino A, `targets = [reino B]` | — | «Separa» se modela como `between`; nota con la expresión original |
| 18 | «El sol se ponía por el oeste.» | — | — | — | No es una relación entre lugares; no se anota |
| 19 | «La aldea, que quedaba más arriba, era invisible desde el río.» | aldea (`LOCATION` / `unknown` / literal / point); río (`LOCATION` / `unknown` / literal / line) | aldea `above` río, confianza 0.4 | — | Ambigüedad entre elevación y «río arriba»; nota obligatoria |
| 20 | «A tres días de camino de la capital.» | capital (`GPE` / `unknown` / literal / point) | sujeto `distance_of` capital, `value = 3`, `unit = "días de camino"`, `distance_type = travel_time` | — | No convertir a km; el sujeto debe ser recuperable |
| 21 | «El castillo domina el valle.» | castillo (`FACILITY` / `unknown` / literal / point); valle (`LOCATION` / `unknown` / literal / polygon) | — | — | «Domina» no es un predicado inequívoco; no se anota salvo que diga «está sobre» o «más alto» |
| 22 | «La posada está a un tiro de piedra del puente.» | posada (`FACILITY` / `unknown` / literal / point); puente (`FACILITY` / `unknown` / literal / point) | posada `near` puente, `distance_type = qualitative` | — | Sin valor numérico |
| 23 | «El camino bordea el lago.» | camino (`ROUTE` / `unknown` / literal / line); lago (`LOCATION` / `unknown` / literal / polygon) | camino `adjacent_to` lago | — | «Bordea» = discurre junto al borde |
| 24 | «Desde la torre se ve el mar.» | torre (`FACILITY` / `unknown` / literal / point); mar (`LOCATION` / `unknown` / literal / polygon) | — | — | Visibilidad, no ubicación; no se anota relación |
| 25 | «El río nace en la cordillera y desemboca en el mar.» | río (`LOCATION` / `unknown` / literal / line); cordillera (`LANDMARK` / `unknown` / literal / line); mar (`LOCATION` / `unknown` / literal / polygon) | río `connected_to` cordillera; río `connected_to` mar | — | «Nacimiento» y «desembocadura» no tienen predicado específico |

### 11.1. Por qué estos casos son trampa

- **#1 y #12:** el mismo tipo de oración puede ser `unknown` o `fictional`
  según los indicios del texto. No decidas por el género.
- **#3:** «la ciudad» es deíctica. Si el antecedente está en el párrafo, se
  enlaza; si no, queda `unknown`.
- **#4 y #5:** la diferencia entre trayecto y desplazamiento es el actor.
- **#8:** una negación no se convierte en su contraria. `far_from` negativo no
  es `near`.
- **#11:** `crosses` describe una línea que cruza un área. Si el sujeto es un
  actor, es un paso de ruta (`cross` o `pass_through`).
- **#21 y #24:** «domina» y «se ve desde» no son relaciones espaciales
  inequívocas.
- **#22:** una expresión cualitativa no lleva `value` numérico.

---

## 12. Cinco ejemplos completos campo por campo

### 12.1. Ejemplo A — «El castillo estaba al norte del río.»

Archivo de referencia:
[`06_corpus/plantillas/ejemplo_relacion.json`](../06_corpus/plantillas/ejemplo_relacion.json).

Texto y offsets:

```text
El castillo estaba al norte del río.
0          1         2         3
012345678901234567890123456789012345
```

| Elemento | Valor |
|---|---|
| `doc_id` | `ejemplo_relacion` |
| `status` | `ok` |
| Entidad 1 | `ent_001`, span `[0, 11)` = `El castillo` |
| `head` | `castillo` |
| `type` | `FACILITY` |
| `place_class` | `unknown` |
| `mention_type` | `literal` |
| `named` | `false` |
| `geometry_type` | `point` |
| `confidence` | `0.9` |
| Entidad 2 | `ent_002`, span `[32, 35)` = `río` |
| `head` | `río` |
| `type` | `LOCATION` |
| `place_class` | `unknown` |
| `geometry_type` | `line` |
| `confidence` | `0.9` |
| Relación | `rel_001`: `ent_001` `north_of` `ent_002` |
| `category` | `direction` |
| `frame` | `absolute` |
| `polarity` / `modality` | `positive` / `asserted` |
| `explicit` | `true` |
| `evidence` | `[19, 35)` = `al norte del río` |
| `confidence` | `0.95` |

**Por qué el span del río empieza en 32:** el artículo está fusionado en
«del». El span de la entidad es `río`, no `del río`. La evidencia de la
relación, en cambio, sí incluye «del».

### 12.2. Ejemplo B — ruta completa

Archivo de referencia:
[`06_corpus/plantillas/ejemplo_ruta.json`](../06_corpus/plantillas/ejemplo_ruta.json).

Texto: «El protagonista salió de la aldea, cruzó el bosque y llegó al castillo.»

| Elemento | Valor |
|---|---|
| `doc_id` | `ejemplo_ruta` |
| `status` | `ok` |
| `ent_001` | `[25, 33)` = `la aldea`, `LOCATION`, `point` |
| `ent_002` | `[41, 50)` = `el bosque`, `LOCATION`, `polygon` |
| `ent_003` | `[62, 70)` = `castillo`, `FACILITY`, `point` |
| `route_001.actor` | `protagonista` |
| `route_001.means` | `walk` |
| `route_001.origin` | `ent_001` |
| `route_001.destination` | `ent_003` |
| Paso 1 | `order = 1`, `depart`, landmark `ent_001`, evidencia `[16, 33)` = `salió de la aldea` |
| Paso 2 | `order = 2`, `pass_through`, landmark `ent_002`, evidencia `[35, 50)` = `cruzó el bosque`, nota: «Cruzó un área: se usa pass_through, no cross» |
| Paso 3 | `order = 3`, `arrive`, landmark `ent_003`, evidencia `[53, 70)` = `llegó al castillo` |
| `confidence` | `0.9` |

**Por qué `origin` y `destination` son válidos:** el primer paso es `depart` y
su landmark es `ent_001`; el último es `arrive` y su landmark es `ent_003`.

### 12.3. Ejemplo C — relación n-aria

Texto: «El pueblo está entre la montaña y el mar.»

| Campo | Valor |
|---|---|
| Entidades | `pueblo` (`GPE`/`LOCATION`, `point`), `montaña` (`LANDMARK`, `point`), `mar` (`LOCATION`, `polygon`) |
| `predicate` | `between` |
| `category` | `connectivity` |
| `source` | `pueblo` |
| `target` | `montaña` |
| `targets` | `[mar]` |
| `frame` | `absolute` |
| `polarity` / `modality` | `positive` / `asserted` |
| `explicit` | `true` |
| `evidence` | `entre la montaña y el mar` |

**Error típico:** poner `mar` en `target` y dejar `targets` vacío (`A013`), o
repetir `mar` en `targets` (`A023`).

### 12.4. Ejemplo D — negación e hipótesis

Texto: «Quizá el castillo no esté lejos de la costa.»

| Campo | Relación 1 |
|---|---|
| `source` | `castillo` |
| `target` | `costa` |
| `predicate` | `far_from` |
| `polarity` | `negative` |
| `modality` | `hypothetical` |
| `explicit` | `true` |
| `evidence` | `no esté lejos de la costa` |

**Por qué no se anota `near`:** la negación de `far_from` no autoriza a
afirmar `near`. Se conserva la polaridad negativa y la modalidad hipotética.

### 12.5. Ejemplo E — documento sin contenido espacial

Texto: «Aquel día el viento soplaba con fuerza.»

| Campo | Valor |
|---|---|
| `status` | `no_spatial_content` |
| `entities` | `[]` |
| `relations` | `[]` |
| `routes` | `[]` |
| `confidence` | no aplica |

**Regla:** si no hay contenido espacial, no se inventan anotaciones para
«completar». El esquema exige que las tres listas estén vacías cuando
`status = "no_spatial_content"`.

---

## 13. Errores frecuentes y códigos A000–A026

### 13.1. Los diez errores más comunes

| Error | Corrección |
|---|---|
| Incluir la preposición en el span de la entidad | Empieza en el determinante si es palabra aparte («la laguna») o en el sustantivo si va fusionado («del río» → `río`) |
| Anotar toda la oración como evidencia | Usa el predicado o la mención mínima |
| Usar `generic` para un lugar concreto sin nombre | Usa `literal` |
| Marcar `fictional` sin indicios | Usa `unknown` y justifica en `notes` |
| Crear relaciones sin evidencia | No anotes la relación |
| Duplicar tripletas | Una sola relación por fuente, destino y predicado |
| Declarar origen/destino sin `depart`/`arrive` | Deja el extremo en `null` |
| No marcar negación o hipótesis | Revisa `polarity` y `modality` |
| Rellenar `position` | Déjalo `null`; el anclaje es otra fase |
| Cambiar offsets a mano | Usa el conversor |

### 13.2. Códigos de validación

| Código | Error | Corrección |
|---|---|---|
| `A000` | Error de JSON Schema | Corregir el JSON; no se asigna a mano |
| `A001` | Entidad sin tipo | Asignar `type` |
| `A002` | Entidad sin clase de lugar | Asignar `place_class` o `unknown` |
| `A003` | Mención sin evidencia | Añadir span |
| `A004` | Relación con entidad inexistente | Crear la entidad o corregir el ID |
| `A005` | Relación sin predicado válido | Usar el inventario |
| `A006` | Relación inferida sin `derived_from` | Añadir premisas o marcar explícita |
| `A007` | Ruta sin actor | Añadir actor o eliminar la ruta |
| `A008` | Pasos desordenados | Corregir `order` |
| `A009` | Evidencia fuera del texto | Corregir offsets |
| `A010` | Triplete duplicado | Fusionar y conservar evidencias |
| `A011` | Negación no marcada | Revisar `polarity`/`modality` (manual) |
| `A012` | Distancia sin unidad | Añadir `unit` o cambiar a `near`/`far_from` |
| `A013` | `between` sin `targets` | Añadir el segundo landmark |
| `A014` | Confianza fuera de rango | Corregir a `[0, 1]` |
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
| `A026` | `status` de error incoherente con las advertencias | Corregir `status` o añadir `error_llm:*` |

`A011` requiere revisión semántica: el validador no puede detectar todas las
negaciones. Revisa a mano las oraciones con «no», «nunca», «quizá», «tal vez»,
«podría».

---

## 14. Doble anotación y adjudicación

### 14.1. Quién anota qué

| Rol | Responsabilidad |
|---|---|
| Anotador A | Anotación completa de las 50 oraciones |
| Anotador B | Segunda pasada independiente en el 20 % asignado |
| Adjudicador | Resuelve desacuerdos y congela el gold |
| Coordinador | Mantiene la guía, el *change log* y la validación |

La asignación concreta de B está en
`06_corpus/piloto/asignacion_doble_anotacion.md`.

### 14.2. Regla de independencia

- B **no ve** la anotación de A.
- B **no ve** una preanotación automática.
- La comparación se hace **después** de que ambas pasadas estén cerradas.
- No se comentan casos concretos durante la anotación; solo se consulta la guía.

Si se rompe la independencia, el acuerdo deja de ser una medida válida.

### 14.3. Adjudicación

1. El adjudicador recibe ambas anotaciones y la lista de desacuerdos.
2. Resuelve caso por caso con la guía y el texto.
3. Registra la decisión y el motivo en `06_corpus/registros/change_log.md`.
4. La versión adjudicada es el gold.
5. Si el desacuerdo revela una regla faltante, se actualiza la guía y se aplica
   a todo el corpus.

**No se «ajusta» el resultado para alcanzar un umbral.** Si el acuerdo es bajo,
se revisa la guía y se reanota la muestra.

### 14.4. Umbrales de acuerdo

| Medida | Qué evalúa | Umbral |
|---|---|---|
| Kappa de Cohen (tipo de entidad) | Acuerdo categórico | ≥ 0,70 |
| Kappa de Cohen (clase de lugar) | Acuerdo categórico | ≥ 0,70 |
| Kappa de Cohen (predicado) | Acuerdo categórico | ≥ 0,60 |
| F1 de spans | Solapamiento exacto de menciones | ≥ 0,80 |
| Acuerdo en rutas | Acciones y orden | ≥ 0,60 |

---

## 15. Exportar, convertir, validar y medir acuerdo

Todos los comandos se ejecutan desde la raíz del repositorio. En Windows usa
`python -X utf8`.

### 15.1. Exportar desde INCEpTION

1. Abre el proyecto.
2. **Documents → Export**.
3. Formato: **WebAnno TSV 3.3**.
4. Guarda en `06_corpus/piloto/anotaciones/tsv/A/` o `.../B/`.
5. Comprueba que hay un `.tsv` por documento y que el nombre conserva el
   `doc_id` (`P01.tsv` … `P50.tsv`).

### 15.2. Convertir TSV a JSON

```powershell
python -X utf8 06_corpus/herramientas/convertir_incepcion.py tsv-a-json `
  --entrada 06_corpus/piloto/anotaciones/tsv/A `
  --salida 06_corpus/piloto/anotaciones/json/A `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --anotador A
```

Para B, cambia `A` por `B` en las tres rutas y en `--anotador`.

El conversor:

- Traduce UTF-16 ↔ code points.
- Genera los IDs (`ent_NNN`, `rel_NNN`, `route_NNN`).
- Deriva `status` del contenido.
- Avisa de pasos sin evidencia o valores fuera del tag set.

### 15.3. Validar

```powershell
python -X utf8 06_corpus/herramientas/validar_anotaciones.py `
  --anotaciones 06_corpus/piloto/anotaciones/json/A `
  --textos 06_corpus/piloto/documentos
```

Devuelve `0` si no hay errores y `1` si hay alguno. Las advertencias `A020`,
`A024`, `A025` y el caso de advertencia de `A026` no bloquean, pero deben
resolverse antes de congelar el corpus.

**No edites el JSON a mano** salvo para `notes`, `events` o `uncertainty`.
Corrige en INCEpTION y vuelve a exportar.

### 15.4. Calcular acuerdo

Solo cuando existan A y B:

```powershell
python -X utf8 06_corpus/herramientas/acuerdo.py `
  --a 06_corpus/piloto/anotaciones/json/A `
  --b 06_corpus/piloto/anotaciones/json/B `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --json 06_corpus/registros/acuerdo_piloto.json
```

El informe separa spans exactos y relajados, kappa por dimensión, F1 de
relaciones, similitud de rutas e intervalos bootstrap. El código de salida es
`0` solo si se cumplen **todos** los umbrales de §14.4; `1` indica que alguno no
se alcanzó.

### 15.5. Verificar el paquete de anotación

```powershell
python -X utf8 06_corpus/herramientas/verificar_paquete.py
python -X utf8 06_corpus/herramientas/verificar_ejemplos_diseno.py
```

Ambos trabajan en directorios temporales y no modifican el repositorio.

---

## 16. Preguntas frecuentes

**¿Anoto una entidad por cada mención o una por cada lugar?**
Una por cada lugar, con un `id` estable. Si el mismo lugar aparece varias
veces, añade los spans al mismo `id` (coreferencia). Si no puedes resolver la
coreferencia, crea una entidad aparte y explica en `notes`.

**¿Qué hago si el texto dice «el río» sin nombre?**
Es `literal`, no `generic`, si se refiere a un río concreto del relato. Es
`generic` solo si es una clase sin referente único («los ríos de la región»).

**¿Puedo usar conocimiento externo para decidir `place_class`?**
Solo para verificar si un lugar existe hoy. Si el texto no da indicios de
ficción, usa `unknown`. No completes la geografía del relato con mapas
externos.

**¿Se anotan las coordenadas?**
No. `position` queda `null`. El anclaje geográfico es otra fase del proyecto.

**¿Qué hago con una metáfora espacial?**
No se anota. «Estar al norte de sus posibilidades» no es una relación espacial.

**¿Y con «se ve desde»?**
No se anota como relación: es visibilidad, no ubicación.

**¿Qué hago si faltan argumentos?**
Si no son recuperables del contexto, no se anota la relación. Si son
recuperables, se enlazan y se baja la confianza.

**¿Cómo distingo `cross` de `pass_through`?**
`cross` cruza una línea o barrera (un río, una frontera). `pass_through`
atraviesa un área (un bosque, una ciudad).

**¿Qué hago con una ruta sin llegada?**
Deja `destination = null`. No inventes un destino. Usa `move_towards` si el
texto solo indica dirección.

**¿Qué hago con dos pasos simultáneos?**
`order` es único y consecutivo. Elige un orden de presentación y aclara en
`notes`.

**¿Puedo cambiar la guía si encuentro un caso nuevo?**
No por tu cuenta. Anota la duda en `notes`, aplica la opción más conservadora y
avisa al coordinador. Todo cambio se registra en el *change log*.

**¿Qué hago si el validador falla y no entiendo por qué?**
Lee el código (`A0xx`) en §13.2, corrige en INCEpTION y vuelve a exportar. Si
persiste, adjunta el mensaje completo, el `doc_id` y el fragmento al
coordinador.

**¿Puedo anotar en varias sesiones?**
Sí, pero cierra cada documento antes de pasar al siguiente y revisa el bloque
completo al final. La fatiga produce errores de offsets.

---

## 17. Lista de verificación

Antes de marcar un documento como **Finished**:

- [ ] Leí la oración y la ficha completas.
- [ ] El documento está en el proyecto correcto (piloto, no prueba).
- [ ] Completé `source` (género, marco, modo espacial).
- [ ] Cada entidad tiene `type`, `place_class`, `mention_type`, `named`,
      `geometry_type`, `head` y `confidence`.
- [ ] Cada entidad tiene al menos un span que coincide con el texto.
- [ ] El span no incluye preposiciones; el artículo fusionado quedó fuera.
- [ ] Cada relación tiene `source`, `target`, `predicate`, `category`, `frame`,
      `polarity`, `modality`, `explicit`, `evidence` y `confidence`.
- [ ] Cada ruta tiene `actor`, `steps`, `means` y `confidence`.
- [ ] Los pasos tienen `order` consecutivo y `action` válida.
- [ ] Toda evidencia está dentro del texto y contiene la mención.
- [ ] No hay referencias a entidades inexistentes.
- [ ] No hay tripletas duplicadas.
- [ ] Las relaciones inferidas tienen `derived_from`.
- [ ] Las negaciones e hipótesis están marcadas.
- [ ] `position` está vacío.
- [ ] Las notas explican los casos `unknown` o ambiguos.
- [ ] El validador no reporta errores.
- [ ] Exporté el TSV a la carpeta correcta.

Antes de cerrar la pasada completa:

- [ ] Los 50 documentos están anotados y exportados.
- [ ] El conversor generó 50 JSON.
- [ ] El validador dio 0 errores.
- [ ] Las advertencias están revisadas o justificadas.
- [ ] El acuerdo se calculó (si hay A y B).
- [ ] Las dudas y decisiones están en el *change log*.

---

## 18. Glosario

| Término | Definición |
|---|---|
| **Entidad** | Lugar, construcción, región, ruta o límite mencionado en el texto |
| **Mención** | Fragmento de texto que designa una entidad |
| **Trajector / origen** | Entidad que se ubica o se mueve |
| **Landmark / destino** | Entidad de referencia |
| **Predicado** | Relación espacial entre dos o más entidades |
| **Marco de referencia** | Sistema absoluto, relativo o intrínseco |
| **Deíctico** | Mención que depende del contexto («allí», «más arriba») |
| **Genérico** | Clase de lugar sin referente específico; un lugar narrativo concreto, aunque no tenga nombre, es `literal` |
| **Asociativo** | Mención que no denota una ubicación (metonimia, institución) |
| **RCC8** | Álgebra de relaciones topológicas entre regiones |
| **Ruta** | Secuencia ordenada de pasos de un actor |
| **Paso** | Acción de movimiento en una ruta |
| **Evidencia** | Intervalo de texto que sustenta una anotación |
| **Inferido** | Elemento no declarado explícitamente, derivado de premisas |
| **Gold standard** | Versión adjudicada y congelada de la anotación |
| **Offset** | Par `start`/`end` que delimita un fragmento |
| **Code point** | Unidad de los offsets del JSON |
| **UTF-16** | Unidad de los offsets del TSV de INCEpTION |
| **Kappa** | Medida de acuerdo entre anotadores, corregida por azar |
| **Adjudicación** | Resolución razonada de un desacuerdo |

---

## 19. Anexo: hoja de campos

### Entidad

| Campo | Obligatorio | Valores |
|---|---|---|
| `id` | sí | `ent_NNN` (lo genera el conversor) |
| `spans` | sí | al menos un span |
| `head` | sí | sustantivo cabeza |
| `type` | sí | `LOCATION`, `GPE`, `FACILITY`, `LANDMARK`, `ROUTE`, `REGION`, `BOUNDARY`, `UNKNOWN` |
| `place_class` | sí | `real`, `historical`, `fictional`, `mixed`, `unknown` |
| `mention_type` | sí | `literal`, `associative`, `deictic`, `generic` |
| `named` | sí | `true` / `false` |
| `geometry_type` | sí | `point`, `line`, `polygon` |
| `confidence` | sí | `0.0`–`1.0` |
| `subtype`, `referent`, `position`, `attributes`, `notes` | no | — |

### Relación

| Campo | Obligatorio | Valores |
|---|---|---|
| `id` | sí | `rel_NNN` |
| `source` | sí | `ent_NNN` |
| `target` | sí | `ent_NNN` |
| `predicate` | sí | inventario de §7.2 |
| `category` | sí | `direction`, `topology`, `distance`, `orientation`, `connectivity` |
| `frame` | sí | `absolute`, `relative`, `intrinsic` |
| `polarity` | sí | `positive`, `negative` |
| `modality` | sí | `asserted`, `hypothetical`, `negated` |
| `explicit` | sí | `true` / `false` |
| `evidence` | sí | al menos un span |
| `confidence` | sí | `0.0`–`1.0` |
| `targets` | si `between` | `ent_NNN` adicionales |
| `derived_from` | si `explicit = false` | `rel_NNN` |
| `value`, `unit`, `distance_type` | si `distance_of` | número, unidad, `metric`/`travel_time` |

### Ruta

| Campo | Obligatorio | Valores |
|---|---|---|
| `id` | sí | `route_NNN` |
| `actor` | sí | descripción del actor |
| `steps` | sí | al menos un paso |
| `means` | sí | `walk`, `horse`, `ship`, `vehicle`, `unknown` |
| `confidence` | sí | `0.0`–`1.0` |
| `origin`, `destination` | no | `ent_NNN` o `null` |
| `direction` | no | cardinal, `upstream`, `downstream`, `unknown` o `null` |
| `distance_total`, `distance_unit` | no | número y unidad |
| `actor_entity`, `notes` | no | — |

### Paso de ruta

| Campo | Obligatorio | Valores |
|---|---|---|
| `order` | sí | entero ≥ 1, consecutivo |
| `action` | sí | `depart`, `arrive`, `cross`, `pass_through`, `return`, `move_towards`, `stop`, `follow` |
| `explicit` | sí | `true` / `false` |
| `evidence` | sí | al menos un span |
| `landmark`, `path`, `notes` | no | `ent_NNN` o `null` |

---

> **Si has llegado hasta aquí:** ya tienes todo lo necesario para anotar. Empieza
> por la calibración, haz la prueba de 3 oraciones y no empieces las 50 hasta
> que el flujo completo funcione. Si una decisión no está cubierta, escribe la
> duda en `notes`; no inventes una regla.
