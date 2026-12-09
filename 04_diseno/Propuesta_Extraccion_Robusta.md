# Propuesta de extracción robusta de información espacial

> **Propósito:** definir el alcance revisado del proyecto, la arquitectura del extractor, el esquema de anotación, el corpus, los baselines, las métricas y el cronograma para la etapa que resta. Este documento es la fuente de verdad para actualizar `00_Contexto_y_alcance.md`, `03_Estado_del_arte_y_marco_teorico.md`, `05_implementacion/README.md` y el informe de avance.
>
> **Estado:** propuesta para revisión del profesor guía. No reemplaza todavía a los documentos canónicos; una vez aprobada, sus decisiones se incorporan a ellos.
>
> **Fecha:** noviembre de 2026.
>
> **Relación con la retroalimentación:** responde a los seis puntos de `03_informe_actual/Retroalimentacion_Avance.md`. La trazabilidad punto por punto está en la sección 15.

---

## 1. Resumen ejecutivo

El proyecto se reorganiza en torno a un problema central: **extraer información espacial de textos en español de forma robusta, trazable y evaluable**. El motor determinista, el solver de restricciones y la representación cartográfica no se eliminan, pero pasan a una fase secundaria de demostración mínima de extremo a extremo.

La propuesta parte de tres constataciones:

1. **La extracción es el cuello de botella real.** Un error en una entidad, en una relación o en la evidencia textual se propaga a la geocodificación, al solver y al mapa. Mejorar el solver no corrige una relación invertida ni una entidad inventada.
2. **La literatura muestra que los LLM no se auto-corrigen de forma fiable sin retroalimentación externa.** Por lo tanto, el bucle de refinamiento no puede depender solo de otro LLM: debe apoyarse en validadores deterministas (esquema, gazetteers, reglas de consistencia, evidencia obligatoria).
3. **No se identificó un corpus estándar en español equivalente a SpRL o SpaceEval.** La evaluación rigurosa exige construir un corpus anotado propio, con guías explícitas, doble anotación y acuerdo interanotador reportado.

La contribución técnica propuesta es un **extractor iterativo Actor–Crítico** implementado sobre LangGraph, donde el Actor propone una anotación estructurada y el Crítico la audita combinando reglas deterministas y verificación semántica acotada. La contribución empírica es un **protocolo de evaluación reproducible** con baselines, ablaciones, métricas estrictas y relajadas, análisis de errores y un corpus piloto anotado en español.

**Resultado esperado:** un extractor que supere de forma medible a un pipeline lineal y a un LLM zero-shot en F1 de entidades y relaciones, con evidencia textual verificable y una tasa de errores no soportados significativamente menor.

### 1.1. Hallazgos de la investigación y su implicación

| Hallazgo | Fuente | Implicación para el diseño |
|---|---|---|
| LangGraph permite grafos de estado con aristas condicionales, checkpointing e interrupciones para revisión humana | Documentación de LangGraph | Es viable como orquestador del bucle; no es una contribución científica por sí mismo |
| El patrón *evaluator–optimizer* funciona cuando existen criterios de evaluación claros | Anthropic (2024) | El Crítico necesita criterios explícitos, no una instrucción genérica de "mejorar" |
| Los LLM no se auto-corrigen de forma fiable sin retroalimentación externa y pueden empeorar | Huang et al. (2024) | El bucle debe incluir validadores deterministas y evidencia textual |
| Los métodos que sí mejoran incorporan verificación, herramientas o feedback | Self-Refine, Reflexion, CoVe, CRITIC | La crítica debe ser acotada y verificable, no crítica libre |
| La salida estructurada garantiza validez sintáctica, no corrección semántica | OpenAI Structured Outputs; decodificación restringida | Se necesitan métricas semánticas y adjudicación humana |
| No se identificó un corpus estándar en español de SpRL/SpaceEval | Búsqueda bibliográfica | Es necesario anotar un corpus propio o adaptar uno existente |
| La evaluación de geoparsing distingue mención literal y asociativa, y mide la resolución por separado | Gritta et al. (2020) | El esquema debe separar detección, tipado y anclaje |
| Los corpus literarios de geoparsing existentes son en inglés o francés | LitLong, CLDW, ATLANTIS | No son directamente reutilizables para evaluar español |

**Conclusión de la investigación:** el enfoque es viable, pero solo si se cumplen tres condiciones: (a) el Crítico incluye verificación externa al LLM, (b) existe un corpus anotado con protocolo y acuerdo, y (c) la evaluación mide la extracción por etapa y no solo el mapa final. Sin ellas, el proyecto se reduce a *prompt engineering* y no resiste una revisión metodológica.

---

## 2. Alcance revisado

### 2.1. Qué se conserva

| Elemento | Rol en el nuevo alcance |
|---|---|
| Representación espacial intermedia | Producto central del extractor; contrato entre texto, evaluación y mapa |
| Esquema de entidades, relaciones, rutas y evidencia | Núcleo del diseño y de la anotación |
| Validadores deterministas | Componente del Crítico; garantizan consistencia y trazabilidad |
| Geocodificación de lugares reales | Fase secundaria; se evalúa con Accuracy@161 km y error medio/mediano |
| Solver de restricciones para lugares ficticios | Fase secundaria; se formaliza y se prueba sobre un conjunto reducido |
| Salida GeoJSON y visualización | Demostración mínima de extremo a extremo, no el foco de la evaluación |
| Corpus de 19 papers | Se mantiene la numeración 01–19 y la síntesis existente |

### 2.2. Qué pasa a segundo plano

- La reconstrucción cartográfica completa de obras extensas.
- La optimización del solver y el ajuste fino de la visualización.
- La evaluación cartográfica a gran escala.
- La integración con QGIS más allá de verificar que el GeoJSON es válido y legible.

Estos elementos se conservan como **demostración de viabilidad**: un conjunto pequeño de documentos (10–20) que recorre el pipeline completo y produce un mapa, sin pretender exactitud cartográfica global.

### 2.3. No alcance

- Entrenar un LLM desde cero.
- Construir un SIG completo o un motor de renderizado propio.
- Resolver todos los fenómenos de deixis, coreferencia o ambigüedad histórica.
- Garantizar mapas correctos para cualquier mundo ficticio.
- Evaluar la calidad estética o la usabilidad final del mapa con usuarios reales.
- Sustituir la anotación humana por evaluación automática con LLM como *juez único*.

### 2.4. Riesgo de alcance y mitigación

El riesgo principal es que, al hacer secundario el solver, se debilite la brecha original: **una representación intermedia común para espacios reales y ficticios**. La mitigación es explícita:

1. El esquema sigue siendo único para ambos tipos de espacio; la diferencia está en la estrategia de anclaje, no en la estructura.
2. La demostración de extremo a extremo incluye al menos un texto real, uno histórico y uno ficticio.
3. El informe conserva la formalización del solver en el marco teórico, aunque su evaluación sea reducida.
4. La discusión final distingue con claridad qué se validó (extracción) y qué se demostró (anclaje y mapa).

### 2.5. Ajuste propuesto de los objetivos específicos

Para que el informe refleje el nuevo énfasis, se propone reescribir los objetivos específicos sin aumentar su número:

| Objetivo | Redacción propuesta |
|---|---|
| OE1 | Confeccionar el estado del arte y el marco teórico sobre extracción de información espacial, anotación semántica espacial y limitaciones de los LLM en razonamiento espacial. |
| OE2 | Diseñar e implementar un extractor robusto de entidades, relaciones, rutas y evidencia espacial, con un esquema versionado, validadores deterministas y un mecanismo de refinamiento iterativo. |
| OE3 | Construir un corpus anotado en español y evaluar el extractor con métricas de precisión, recall, F1, validez de evidencia y análisis de errores, incluyendo una demostración de extremo a extremo sobre un conjunto reducido de textos reales y ficticios. |

**Justificación:** el OE3 original ("validar el sistema mediante la comparación...") no tenía plan concreto. La nueva redacción lo compromete con un corpus, unas métricas y un protocolo, que son exactamente los elementos que la retroalimentación exige. La demostración cartográfica se conserva dentro del OE3, pero subordinada a la evaluación de la extracción.

---

## 3. Diagnóstico: por qué la extracción es el cuello de botella

### 3.1. Propagación de errores

El pipeline puede describirse como una composición de funciones:

```text
texto → detección de menciones → tipado → relaciones → rutas → anclaje → validación → mapa
```

Cada etapa consume la salida de la anterior. Un fallo en la detección de una entidad elimina todas las relaciones que la usan; una relación invertida produce una restricción contradictoria en el solver; una evidencia mal alineada impide auditar el resultado. La evaluación del mapa final, por tanto, **no permite atribuir el error a su causa**. De ahí la necesidad de evaluar por etapa y de conservar evidencia en cada elemento.

### 3.2. Evidencia de la literatura

- Los benchmarks de razonamiento espacial muestran degradación al componer relaciones multi-hop (Rizvi et al., 2024; Yang et al., 2025).
- Los estudios de auto-corrección muestran que un LLM no corrige de forma fiable sus propios errores de razonamiento sin retroalimentación externa, y que puede empeorar la respuesta (Huang et al., 2024). Los trabajos que sí mejoran —Self-Refine, Reflexion, Chain-of-Verification, CRITIC— incorporan feedback, verificación o herramientas externas.
- Los esquemas de anotación espacial existentes (SpRL, SpaceEval/ISO-Space) demuestran que la tarea requiere un inventario controlado de roles y relaciones, no solo prompting libre.
- La evaluación de geoparsing exige distinguir mención literal de mención asociativa y medir la resolución de topónimos por separado (Gritta et al., 2020).

### 3.3. Consecuencia para el diseño

El extractor debe cumplir cuatro propiedades:

1. **Estructurado:** salida conforme a un esquema versionado, no texto libre.
2. **Trazable:** cada entidad, relación y paso de ruta conserva el fragmento que lo sustenta.
3. **Auditable:** un componente externo al LLM puede verificar consistencia y evidencia.
4. **Evaluable por etapa:** métricas independientes para detección, tipado, relaciones, rutas y evidencia.

---

## 4. Definición formal de la tarea

### 4.1. Entrada y salida

Sea un texto \(T = (w_1, \dots, w_n)\). La tarea consiste en aprender una función

\[
f_\theta : T \rightarrow G = (E, R, M, V)
\]

donde:

- \(E = \{e_1, \dots, e_k\}\) es el conjunto de entidades espaciales. Cada \(e_i\) tiene un identificador, una o más menciones con intervalo de caracteres \([a_i, b_i)\), un tipo \(t_i\), una clase de lugar \(c_i\) y una geometría esperada \(g_i\).
- \(R = \{(e_s, p, e_o)\}\) es el conjunto de relaciones espaciales, con predicado \(p\) de un inventario cerrado, marco de referencia \(f\), valor y unidad cuando corresponde, y evidencia textual.
- \(M = \{m_1, \dots, m_r\}\) es el conjunto de rutas o secuencias de movimiento, cada una con un actor, pasos ordenados y evidencia por paso.
- \(V\) es la función de evidencia que asigna a cada elemento de \(E \cup R \cup M\) al menos un intervalo del texto.

Cada elemento lleva además:

- `explicit`: verdadero si el texto lo declara; falso si es una inferencia.
- `confidence`: confianza calibrada o, al menos, ordinal.
- `derived_from`: identificadores de las relaciones que sustentan una inferencia.

### 4.2. Descomposición

La función se descompone en subproblemas evaluables por separado:

| Subproblema | Función | Salida |
|---|---|---|
| Detección de menciones | \(f_{det}: T \to \{(a_i,b_i)\}\) | spans de entidades |
| Tipado y clase | \(f_{type}: (T, \text{span}) \to (t_i, c_i)\) | tipo y clase de lugar |
| Extracción de relaciones | \(f_{rel}: (T, E) \to R\) | tripletas con predicado |
| Rutas y movimiento | \(f_{route}: (T, E, R) \to M\) | secuencias ordenadas |
| Alineación de evidencia | \(f_{evid}: (T, E \cup R \cup M) \to V\) | spans de soporte |
| Normalización | \(f_{norm}: G \to G'\) | nombres canónicos y referencias |

Esta descomposición permite reportar errores de detección, de tipado y de relación por separado, y evita atribuir al solver fallos que ocurren antes.

### 4.3. Criterios de corrección

Una anotación predicha se considera correcta según dos regímenes:

- **Estricta:** coinciden los límites del span, el tipo y, en relaciones, ambos argumentos y el predicado exacto.
- **Relajada:** el span se solapa con el de referencia (IoU de tokens \(\geq 0.5\)), el tipo es igual o compatible en la jerarquía, y el predicado pertenece a la misma clase semántica (por ejemplo, dirección cardinal).

Se reportan ambos regímenes porque la coincidencia estricta penaliza variaciones de tokenización que no afectan el significado espacial, mientras que la relajada puede ocultar errores de frontera.

---

## 5. Esquema de anotación en español

El esquema extiende `04_diseno/README.md` y se alinea con la tradición SpRL/SpaceEval, adaptada al español. La guía completa de anotación es un entregable separado (D2); aquí se fija su estructura mínima.

### 5.1. Unidad de anotación

- **Unidad primaria:** la oración, con acceso al párrafo completo para resolver coreferencia y deixis.
- **Unidad documental:** metadatos de género, época, variedad del español, marco de referencia predominante y modo espacial (`geographic`, `relative`, `mixed`).
- **Regla de frontera:** una relación se anota en la oración donde aparece el predicado espacial; si los argumentos están en oraciones distintas, se anota en la oración del predicado y se enlaza la mención antecedente.
- **Convención de offsets:** índices de code points Unicode sobre el texto de la oración; `start` es inclusivo y `end` es exclusivo. INCEpTION exporta UTF-16 y el conversor traduce.

### 5.2. Entidades

| Campo | Valores | Obligatorio |
|---|---|---|
| `id` | identificador único | sí |
| `spans` | lista de intervalos \([a,b)\) | sí |
| `head` | palabra núcleo de la mención | sí |
| `type` | `LOCATION`, `GPE`, `FACILITY`, `LANDMARK`, `ROUTE`, `REGION`, `UNKNOWN` | sí |
| `subtype` | vocabulario abierto controlado (río, bosque, castillo, aldea, camino, montaña, mar, reino) | no |
| `place_class` | `real`, `historical`, `fictional`, `mixed`, `unknown` | sí |
| `mention_type` | `literal`, `associative`, `deictic`, `generic` | sí |
| `named` | verdadero si es nombre propio | sí |
| `geometry_type` | `point`, `line`, `polygon` | sí |
| `referent` | identificador de gazetteer si existe | no |
| `confidence` | \([0,1]\) | sí |
| `notes` | observaciones del anotador | no |

**Distinciones críticas:**

- `literal` designa un lugar y debe anclarse; `associative` es metonimia o gentilicio y no produce coordenada; `deictic` remite a un antecedente discursivo ("allí", "más arriba"); `generic` es una clase de lugar sin referente único ("un río", "la montaña").
- Un nombre propio ficticio ("Mordor") y un nombre común ("el castillo") reciben el mismo tratamiento estructural; cambia la clase de lugar y la estrategia de anclaje.
- Las mayúsculas no son señal suficiente en español: "El río estaba seco" puede iniciar oración con un nombre común.
- **Convención de spans:** el span de entidad incluye el determinante y los modificadores, pero no la preposición que lo introduce. Si el artículo va fusionado («del», «al»), empieza en el sustantivo: en «al norte del río», la mención es «río».

### 5.3. Relaciones

| Campo | Valores | Obligatorio |
|---|---|---|
| `id` | identificador único | sí |
| `source`, `target` | identificadores de entidades | sí |
| `predicate` | inventario cerrado | sí |
| `category` | `direction`, `topology`, `distance`, `orientation`, `connectivity` | sí |
| `value`, `unit` | distancia numérica y unidad | no |
| `frame` | `absolute`, `relative`, `intrinsic` | sí |
| `polarity` | `positive`, `negative` | sí |
| `modality` | `asserted`, `hypothetical`, `negated` | sí |
| `explicit` | verdadero si el texto la declara | sí |
| `derived_from` | relaciones de origen si es inferida | no |
| `evidence` | span del predicado y de los argumentos | sí |
| `confidence` | \([0,1]\) | sí |

**Inventario de predicados (versión 1):**

| Categoría | Predicados |
|---|---|
| Dirección cardinal | `north_of`, `south_of`, `east_of`, `west_of`, `northeast_of`, `northwest_of`, `southeast_of`, `southwest_of` |
| Dirección relativa | `left_of`, `right_of`, `in_front_of`, `behind`, `above`, `below` |
| Topología (RCC8) | `disconnected`, `externally_connected`, `partially_overlapping`, `equal`, `tangential_proper_part`, `non_tangential_proper_part` y sus inversas |
| Distancia | `near`, `far_from`, `distance_of` |
| Conectividad | `connected_to`, `crosses`, `contains`, `adjacent_to`, `between` |
| Orientación | `parallel_to`, `aligned_with`, `facing` |

**Reglas:**

1. Una relación inferida nunca sobrescribe una explícita; si la contradice, se registra un conflicto.
2. La negación no se ignora: "no está al norte" se anota con `polarity = negative` y no genera una restricción positiva.
3. La modalidad hipotética ("quizá al norte") se marca como `hypothetical` y no se usa como restricción dura en el solver.
4. Las relaciones derivadas deben declarar `derived_from`; una inferencia sin cadena de origen es un error de anotación.

### 5.4. Rutas y movimiento

| Campo | Descripción |
|---|---|
| `actor` | entidad o personaje que se desplaza |
| `steps` | lista ordenada de pasos |
| `step.action` | `depart`, `arrive`, `cross`, `pass_through`, `return`, `move_towards`, `stop`, `follow` |
| `step.landmark` | entidad de referencia del paso |
| `step.path` | entidad lineal recorrida, si existe |
| `step.evidence` | span que sustenta el paso |
| `origin`, `destination` | extremos de la ruta, si el texto los declara |
| `means` | `walk`, `horse`, `ship`, `unknown` |
| `confidence` | \([0,1]\) |

La ruta se evalúa como secuencia: no basta con acertar los lugares, importa el orden y la acción. Se admiten pasos implícitos marcados como `inferred` cuando el texto los presupone ("cruzó el bosque y llegó a la aldea" implica salir del bosque).

### 5.5. Evidencia y confianza

Toda entidad, relación y paso de ruta debe tener al menos un span de evidencia. Se distinguen:

- **Evidencia directa:** el span contiene la mención y el predicado.
- **Evidencia de apoyo:** el span contiene solo uno de los argumentos o un antecedente.
- **Evidencia inferida:** el span sustenta la premisa de una inferencia, no la conclusión.

La confianza es una estimación ordinal con cuatro niveles (`alta`, `media`, `baja`, `indeterminada`) que se mapea a \([0.9, 0.7, 0.4, 0.1]\) para el cálculo, y se reporta por separado para elementos explícitos e inferidos.

### 5.6. Fenómenos del español que la guía debe cubrir

| Fenómeno | Ejemplos | Decisión de anotación |
|---|---|---|
| Preposiciones y locuciones locativas | "al norte de", "a orillas de", "en lo alto de", "frente a", "junto a", "a medio camino entre", "por encima de", "debajo de", "tras" | normalizar a un predicado del inventario y conservar la forma superficial en `notes` |
| Deixis espacial | "aquí", "allá", "más arriba", "río abajo", "al otro lado" | `mention_type = deictic`; enlazar antecedente; si no se resuelve, `place_class = unknown` |
| Verbos de movimiento | "salir de", "llegar a", "atravesar", "bordear", "remontar", "descender", "rodear", "cruzar" | anotar paso de ruta con acción normalizada; no convertirlo en relación estática |
| Camino vs. ubicación | "caminó por el bosque" vs. "está en el bosque" | el primero es `pass_through`; el segundo es `contains` o `adjacent_to` |
| Coreferencia y puentes | "la ciudad" → antecedente; "sus murallas" | enlazar al antecedente; si es ambiguo, marcar `unknown` y registrar nota |
| Genéricos vs. nombrados | "un río" vs. "el Río de la Plata" | `generic` vs. `literal` con `named = true` |
| Topónimos históricos y exónimos | "Basreh" por "Basora"; "Constantinopla" | `place_class = historical`; registrar variante y referente moderno si existe |
| Medidas no métricas | "a tres leguas", "a dos días de camino", "a un tiro de piedra" | `distance_of` con valor y unidad; si es cualitativa, `near`/`far_from` |
| Comparativos y superlativos | "la más alta", "más al norte que" | relación de orientación o dirección; no inventar distancia |
| Negación y modalidad | "no está lejos", "quizá al norte" | `polarity`/`modality`; no generar restricción dura |

### 5.7. Acuerdo interanotador

- **Doble anotación:** al menos el 20 % del corpus, estratificado por género.
- **Medidas:** kappa de Cohen para tipo de entidad y predicado de relación; F1 de spans a nivel de token; porcentaje de acuerdo en `place_class`.
- **Umbrales:** \(\kappa \geq 0.70\) para entidades y \(\kappa \geq 0.60\) para relaciones. Si no se alcanzan, se revisa la guía y se reanota la muestra; no se maquilla el acuerdo.
- **Adjudicación:** un tercer anotador resuelve desacuerdos; la versión adjudicada es el *gold standard*.
- **Herramienta:** INCEpTION, por su soporte de spans, relaciones, capas y exportación JSON.

---

## 6. Corpus

### 6.1. Estado: no hay corpus estándar en español

La búsqueda realizada no identificó un corpus estándar en español equivalente a SpRL (SemEval-2012 Task 3, SemEval-2013 Task 3) o SpaceEval (SemEval-2015 Task 8). Los recursos existentes son mayoritariamente en inglés (SpaceEval, SpRL, GeoWebNews) o en francés (ATLANTIS). Los corpus literarios de geoparsing (LitLong/Palimpsest en Edimburgo, CLDW en Lake District) están en inglés y anotados para otro objetivo.

**Consecuencia:** la evaluación exigirá un corpus propio. Esto es una carga, pero también una contribución: un recurso piloto anotado en español con esquema SpRL extendido, evidencia y rutas.

### 6.2. Opciones evaluadas

| Opción | Ventajas | Limitaciones | Decisión |
|---|---|---|---|
| Traducir SpaceEval/SpRL al español | referencia directa, tamaño | artefactos de traducción; no refleja fenómenos del español | solo como prueba auxiliar de transferencia |
| Adaptar un corpus existente (AnCora, UD Spanish) | morfosintaxis disponible | no tiene anotación espacial ni evidencia | útil para preprocesamiento, no para evaluación |
| Anotar un corpus propio | control del esquema, del dominio y de la licencia | costo de anotación y riesgo de baja calidad | **opción principal** |
| Usar solo evaluación con LLM juez | bajo costo | sesgo compartido, no reproducible | prohibido como evaluación única |

### 6.3. Diseño propuesto

**Tamaño:** 500 oraciones (aproximadamente 15 000–20 000 tokens), distribuidas en cuatro estratos:

| Estrato | Género | Oraciones | Propósito |
|---|---|---|---|
| S1 | Geográfico y de viaje (descripciones de lugares reales) | 150 | entidades nombradas, relaciones explícitas, distancias |
| S2 | Literario clásico (prosa de dominio público) | 150 | deixis, coreferencia, lenguaje figurado, topónimos históricos |
| S3 | Ficción y mundo inventado | 100 | lugares no georreferenciables, relaciones relativas, rutas |
| S4 | Crónica histórica y relato de viaje | 100 | rutas, secuencias, topónimos cambiantes |

**Particiones:**

- **Piloto:** 50 oraciones para calibrar el esquema y la guía. Forman parte de las 500 y no se usan en test.
- **Desarrollo:** 150 oraciones para ajustar prompts, validadores y umbrales.
- **Test:** 300 oraciones, reservadas hasta el final; no se usan para diseño.
- **Doble anotación:** 100 oraciones del total (20 %), estratificadas.

**Criterios de inclusión:** texto en español, con al menos una relación espacial explícita o una ruta; longitud de 15–80 palabras por oración; licencia compatible con uso académico.

**Criterios de exclusión:** fragmentos sin contenido espacial, texto duplicado, traducciones automáticas no revisadas.

### 6.4. Fuentes y licencias

| Fuente | Uso | Licencia |
|---|---|---|
| Obras de dominio público (Don Quijote, crónicas de Indias, relatos de viaje del siglo XIX) | S2 y S4 | dominio público |
| Wikipedia en español (artículos de geografía y lugares) | S1 | CC BY-SA; se registra atribución |
| Textos ficticios de dominio público o escritos para el proyecto | S3 | dominio público o licencia del autor |
| Corpus académicos con licencia permisiva (si se confirman) | apoyo | se verifica antes de usar |

Cada documento se registra con identificador, título, autor, año, URL, licencia y fecha de descarga. **No se usa texto cuya licencia impida la redistribución del corpus anotado.**

### 6.5. Protocolo de anotación

1. **Selección:** muestreo estratificado por género y longitud; se excluyen fragmentos sin contenido espacial.
2. **Preanotación automática:** el extractor propone una anotación inicial; el anotador corrige. Esto reduce el costo, pero la anotación humana es la referencia y la preanotación se registra como ayuda, no como verdad.
3. **Anotación manual:** dos pasadas independientes en el subconjunto de doble anotación; una pasada en el resto.
4. **Adjudicación:** revisión de desacuerdos y congelamiento de la versión 1.0.
5. **Control de calidad:** revisión aleatoria del 10 % por un tercero; registro de decisiones en un *change log*.

**Riesgo de sesgo por preanotación:** el anotador puede aceptar errores del modelo. Mitigación: en el 20 % de doble anotación, la segunda pasada se hace sin preanotación; se compara el acuerdo entre ambas condiciones.

### 6.6. Particiones y control de fuga

- Separación por documento, no por oración, para evitar que fragmentos del mismo texto aparezcan en desarrollo y test.
- Congelamiento del test antes de ajustar prompts.
- Registro de la versión del corpus y del *hash* de cada partición.
- Reporte de resultados en desarrollo y test; el test se usa una sola vez para la comparación final, salvo errores de implementación documentados.

---

## 7. Arquitectura del extractor

### 7.1. Principio: primero el pipeline lineal, después el grafo

LangGraph es un mecanismo de orquestación, no una contribución en sí misma. Para evitar complejidad prematura, el desarrollo sigue dos hitos:

1. **Hito A — pipeline lineal:** `extract → validate_schema → validate_rules → finalize`. Sin bucle. Es el baseline B4.
2. **Hito B — extractor iterativo:** se añade `critique → repair` con aristas condicionales y límite de iteraciones. Es la propuesta B5.

Si el Hito B no mejora de forma significativa al Hito A, se reporta el resultado negativo. Un bucle que no aporta es un hallazgo, no un fracaso.

### 7.2. Línea base lineal

```text
Texto
  ↓
[1] Preprocesamiento determinista (segmentación, normalización, candidatos de gazetteer)
  ↓
[2] Extracción LLM con salida estructurada (JSON Schema)
  ↓
[3] Validación de esquema (Pydantic)
  ↓
[4] Validación de reglas (evidencia, referencias, ciclos, distancias, duplicados)
  ↓
[5] Congelamiento y registro
```

### 7.3. Extractor iterativo (Actor–Crítico)

```text
                         ┌──────────────────────────────┐
                         │            TEXTO             │
                         └──────────────┬───────────────┘
                                        ↓
                         ┌──────────────────────────────┐
                         │  preprocess (determinista)   │
                         └──────────────┬───────────────┘
                                        ↓
              ┌─────────────────────────────────────────────┐
              │  extract / repair (Actor LLM, JSON Schema)  │
              └──────────────────┬──────────────────────────┘
                                 ↓
                    ┌────────────────────────┐
                    │  validate_schema       │
                    │  (Pydantic / JSON)     │
                    └───────┬────────┬───────┘
                       inválido │        │ válido
                                ↓        ↓
                    ┌──────────────┐  ┌──────────────────┐
                    │ repair_schema│  │  validate_rules  │
                    │ (determinista│  │  (determinista)  │
                    │  o re-prompt)│  └────┬────────┬────┘
                    └──────┬───────┘   issues│        │sin issues
                           │                ↓        ↓
                           │        ┌──────────────┐  │
                           │        │   critique   │  │
                           │        │ (reglas +    │  │
                           │        │  LLM acotado)│  │
                           │        └──────┬───────┘  │
                           │               ↓          │
                           │        ┌──────────────┐  │
                           │        │    repair    │  │
                           │        │ (Actor LLM)  │  │
                           │        └──────┬───────┘  │
                           │               │          │
                           └───────────────┴──────────┘
                                           ↓
                                  ┌────────────────┐
                                  │   finalize     │
                                  │ (congelar +    │
                                  │  registrar)    │
                                  └────────────────┘
```

**Regla de parada:** el bucle termina cuando `validate_rules` no reporta problemas, cuando se alcanza `max_iterations` (2–3) o cuando la reparación no cambia la anotación. En los dos últimos casos se conserva el conflicto y se marca el documento como `valid_with_warnings` o `inconsistent`.

### 7.4. Grafo LangGraph

**Estado tipado (resumen):**

```python
class ExtractionState(TypedDict):
    doc_id: str
    text: str
    entities: list[Entity]
    relations: list[Relation]
    routes: list[Route]
    issues: list[Issue]
    iteration: int
    max_iterations: int
    status: Literal["pending", "valid", "valid_with_warnings", "inconsistent"]
    history: list[dict]   # una entrada por nodo e iteración
```

**Nodos:**

| Nodo | Tipo | Responsabilidad |
|---|---|---|
| `preprocess` | determinista | segmentar, normalizar, detectar candidatos de gazetteer, resolver coreferencia simple |
| `extract` | LLM | producir anotación inicial conforme al esquema |
| `validate_schema` | determinista | validar tipos, campos obligatorios y vocabularios |
| `repair_schema` | determinista/LLM | corregir errores de formato sin cambiar el contenido semántico |
| `validate_rules` | determinista | comprobar evidencia, referencias, ciclos, RCC8, distancias, duplicados |
| `critique` | reglas + LLM acotado | emitir lista estructurada de problemas con código y evidencia |
| `repair` | LLM | corregir la anotación a partir de los problemas, sin reescribir lo válido |
| `finalize` | determinista | congelar, calcular métricas internas y registrar trazas |

**Aristas condicionales:**

```text
START → preprocess → extract → validate_schema
validate_schema --(inválido)--> repair_schema → validate_schema
validate_schema --(válido)----> validate_rules
validate_rules --(issues y iter < max)--> critique → repair → validate_schema
validate_rules --(sin issues o iter = max)--> finalize
```

**Persistencia y trazabilidad:**

- `thread_id = doc_id` para *checkpointing*; cada ejecución puede reanudarse.
- `history` registra entrada, salida, problemas detectados y diff de cada iteración.
- `interrupt` opcional antes de `finalize` para revisión humana en documentos marcados como ambiguos.
- Temperatura 0 y versión de modelo fijada para reproducibilidad; caché de respuestas para abaratar ablaciones.

### 7.5. Validadores deterministas

El Crítico no puede depender solo de otro LLM. Estos validadores son obligatorios y se ejecutan sin modelo:

| Código | Regla | Acción |
|---|---|---|
| `E001` | La evidencia no aparece en el texto o el span está fuera de rango | error; reparar |
| `E002` | Una relación referencia una entidad inexistente | error; reparar |
| `E003` | Ciclo de dirección contradictorio (`A north_of B`, `B north_of C`, `C north_of A`) | error; reparar o marcar |
| `E004` | Distancia declarada incompatible con las posiciones derivadas (tolerancia configurable) | advertencia o error |
| `E005` | Tipo de entidad fuera del vocabulario | error de esquema |
| `E006` | Predicado de relación fuera del inventario | error de esquema |
| `E007` | Paso de ruta sin entidad o sin acción válida | error; reparar |
| `E008` | Entidad duplicada con nombre normalizado y geometría compatible | advertencia; fusionar o marcar |
| `E009` | Relación RCC8 incompatible con la geometría calculada | error; marcar |
| `E010` | Confianza fuera de \([0,1]\) | error de esquema |
| `E011` | Relación con `explicit = false` sin `derived_from` | error; reparar |
| `E012` | Entidad `literal` sin `place_class` o sin geometría | error; reparar |

**Precedencia:** los errores de esquema se corrigen antes que los semánticos. Las reparaciones deterministas (normalizar confianza, completar campos, eliminar referencias colgantes) se aplican primero; el LLM solo interviene cuando la corrección exige reinterpretar el texto.

### 7.6. Crítica semántica acotada

El Crítico LLM no debe recibir la tarea abierta "encuentra todos los errores". Debe verificar **afirmaciones concretas**:

1. Para cada relación candidata, responder si el texto la sustenta, con el span exacto.
2. Para cada entidad dudosa, decidir entre las clases de lugar con justificación textual.
3. Para cada ruta, verificar el orden de los pasos y las acciones.

Este diseño sigue el principio de Chain-of-Verification: preguntas cerradas y verificables, no crítica libre. Reduce la confirmación del propio Actor y produce evidencia auditable.

**Regla de oro:** una corrección del Crítico que no pueda señalar un span del texto se rechaza. La opinión sin evidencia no modifica la anotación.

### 7.7. Límites, coste y parada

- `max_iterations = 3` por defecto; en la ablación se prueban 1, 2 y 3.
- Se registra el número de llamadas, tokens y latencia por documento.
- Se mide la **ganancia marginal** de cada iteración: si la tercera no mejora el F1 en desarrollo, se elimina.
- El coste del bucle se reporta como parte del resultado; un extractor mejor pero diez veces más caro debe justificarlo.

### 7.8. Reproducibilidad

- Versión fija de modelo, tokenizador y bibliotecas.
- Temperatura 0; `seed` cuando el proveedor lo permita.
- Caché de respuestas indexada por *hash* del prompt y del texto.
- Registro de la versión del esquema y del corpus.
- *Scripts* de evaluación que producen las mismas métricas a partir de las predicciones guardadas.

---

## 8. Baselines y experimentos

### 8.1. Baselines

| ID | Sistema | Propósito |
|---|---|---|
| B0 | Reglas y expresiones regulares + gazetteer | cota inferior; muestra cuánto aporta el LLM |
| B1 | LLM zero-shot con JSON Schema | línea base principal de la literatura |
| B2 | LLM few-shot (5–10 ejemplos) | efecto del prompting |
| B3 | Modelo abierto con LoRA/QLoRA | viabilidad del ajuste ligero con datos propios |
| B4 | Pipeline lineal + validadores deterministas | aporte de la validación sin bucle |
| B5 | Extractor iterativo Actor–Crítico | propuesta |

**Nota sobre B3:** con 500 oraciones, el ajuste fino es viable pero limitado. Se usa validación cruzada de 5 pliegues y se reporta como exploración, no como requisito. Si no mejora, se documenta.

### 8.2. Ablaciones

| Ablación | Qué se elimina | Qué se mide |
|---|---|---|
| A1 | Crítico LLM (solo reglas) | aporte de la crítica semántica |
| A2 | Validadores deterministas (solo LLM) | riesgo de auto-corrección sin feedback |
| A3 | Evidencia obligatoria | efecto en trazabilidad y alucinación |
| A4 | Few-shot | sensibilidad al contexto |
| A5 | 1, 2 y 3 iteraciones | ganancia marginal y coste |
| A6 | Salida estructurada restringida | errores de formato y su impacto |
| A7 | Preanotación en el corpus | sesgo del anotador |

### 8.3. Protocolo experimental

1. Ajustar prompts y umbrales **solo** en desarrollo.
2. Congelar la configuración.
3. Ejecutar una vez sobre test.
4. Reportar media y intervalo de confianza bootstrap (1000 remuestreos) para cada métrica.
5. Comparar B5 contra B4 y B1 con prueba de bootstrap pareado; reportar tamaño del efecto, no solo valor p.
6. Publicar las predicciones y los *scripts* para permitir la reproducción.

### 8.4. Modelos y configuración

| Rol | Candidatos | Justificación |
|---|---|---|
| LLM de referencia | GPT-4o / Claude / Gemini (versión fijada) | techo de calidad y comparabilidad |
| LLM abierto | Qwen2.5-7B/14B, Llama-3.1-8B, Mistral-7B | reproducibilidad y coste |
| Decodificación restringida | vLLM + Outlines/xGrammar, o JSON Schema estricto | validez sintáctica |
| Embeddings (si se usan) | modelo multilingüe abierto | recuperación de ejemplos y gazetteer |

**Advertencia:** la salida estructurada garantiza validez sintáctica, no corrección semántica. Un JSON perfecto puede contener una relación falsa. Por eso las métricas semánticas son el centro de la evaluación.

---

## 9. Métricas

### 9.1. Extracción

Para un conjunto de evaluación con \(N\) documentos, sea \(TP\), \(FP\) y \(FN\) el número de aciertos, falsos positivos y falsos negativos según el régimen de coincidencia (estricto o relajado).

\[
P = \frac{TP}{TP + FP}, \qquad
R = \frac{TP}{TP + FN}, \qquad
F_1 = \frac{2PR}{P + R}
\]

Se reportan:

- **Micro-F1:** suma de \(TP\), \(FP\), \(FN\) sobre todas las clases. Es la métrica principal.
- **Macro-F1:** promedio de \(F_1\) por clase. Expone clases minoritarias.
- **F1 por etapa:** detección de menciones, tipado, relaciones, rutas.
- **F1 por categoría de relación:** dirección, topología, distancia, conectividad.
- **Exact Match (EM) por documento:** proporción de documentos cuya anotación coincide exactamente con la referencia. Es una métrica severa; se reporta como complemento, no como criterio único.

### 9.2. Evidencia y validez

\[
\text{SVR} = \frac{\#\{\text{salidas que validan el esquema}\}}{\#\{\text{salidas}\}}
\]

\[
\text{EGR} = \frac{\#\{e \in E_{pred} : \text{evidence}(e) \text{ se solapa con evidencia gold}\}}{\#\{E_{pred}\}}
\]

\[
\text{HR} = \frac{\#\{e \in E_{pred} : \nexists \text{ soporte textual}\}}{\#\{E_{pred}\}}
\]

- **SVR (Schema Validity Rate):** control de sanidad; con decodificación restringida debería ser cercano a 1. No es una contribución, es un requisito.
- **EGR (Evidence Grounding Rate):** proporción de elementos predichos con evidencia verificable. Objetivo: \(\geq 0.95\).
- **HR (Hallucination Rate):** proporción de elementos sin soporte textual, medida por adjudicación humana sobre una muestra. Objetivo: reducción significativa frente a B1.

### 9.3. Reparación

\[
\text{CDR} = \frac{\#\{\text{conflictos detectados}\}}{\#\{\text{conflictos inyectados o reales}\}}
\]

\[
\text{RSR} = \frac{\#\{\text{conflictos corregidos correctamente}\}}{\#\{\text{conflictos detectados}\}}
\]

\[
\text{RR} = \frac{\#\{\text{elementos válidos que se rompen al reparar}\}}{\#\{\text{elementos válidos antes de reparar}\}}
\]

- **CDR (Conflict Detection Rate):** capacidad del Crítico para encontrar inconsistencias.
- **RSR (Repair Success Rate):** correcciones que no introducen nuevos errores.
- **RR (Regression Rate):** coste de reparar; debe ser bajo.
- **Ganancia por iteración:** \(\Delta F_1^{(k)} = F_1^{(k)} - F_1^{(k-1)}\).

### 9.4. Geocodificación (fase secundaria)

Para lugares reales con coordenada de referencia:

\[
\text{Acc@}d = \frac{\#\{\text{predicciones con error} \leq d\}}{\#\{\text{predicciones}\}}
\]

Se reportan **Accuracy@161 km** (estándar en resolución de topónimos), **Accuracy@10 km**, error absoluto medio (MAE) y error absoluto mediano (MedAE):

\[
\text{MAE} = \frac{1}{n}\sum_{i=1}^{n} \lVert \hat{p}_i - p_i \rVert, \qquad
\text{MedAE} = \operatorname{mediana}\left(\lVert \hat{p}_i - p_i \rVert\right)
\]

La mediana es preferible a la media cuando hay valores atípicos; se reportan ambas. No se afirmará "errores de cientos de metros" si la tabla muestra kilómetros: la cifra debe coincidir con la condición experimental.

### 9.5. Mapas ficticios (fase secundaria)

Para comparar la configuración reconstruida \(\hat{P}\) con un mapa de referencia \(P^\ast\):

- **Procrustes:** error residual tras la transformación óptima de similitud (traslación, rotación y escala):

\[
\text{Procrustes}(P^\ast, \hat{P}) = \min_{s, R, t} \lVert P^\ast - (s R \hat{P} + t) \rVert_F
\]

- **Correlación de distancias:** Pearson o Spearman entre las matrices de distancias por pares.
- **Acuerdo direccional:** proporción de pares cuya dirección reconstruida difiere menos de \(45^\circ\) de la referencia.
- **Acuerdo RCC8:** proporción de pares cuya relación topológica coincide.

Estas métricas evalúan la estructura, no la estética del mapa.

### 9.6. Significancia e intervalos

- Intervalos de confianza bootstrap al 95 % (1000 remuestreos) para cada métrica.
- Bootstrap pareado para comparar sistemas sobre los mismos documentos.
- Reporte de \(n\) por celda y de casos excluidos.
- No se reportan diferencias sin intervalo ni tamaño del efecto.

---

## 10. Formalización del solver (fase secundaria)

Aunque el solver pasa a segundo plano, la retroalimentación exige formalizarlo. Se conserva en el marco teórico y se implementa sobre un conjunto reducido.

### 10.1. Variables

Para cada entidad ficticia \(i\) se busca una posición \(p_i = (x_i, y_i) \in \mathbb{R}^2\). El sistema puede fijar un origen y una escala para eliminar grados de libertad:

\[
p_0 = (0,0), \qquad \lVert p_1 - p_0 \rVert = 1
\]

### 10.2. Restricciones duras

- **Dirección cardinal:** si \(i\) está al norte de \(j\), entonces \(y_i - y_j \geq \epsilon\).
- **Dirección ordinal:** para "noreste", \(x_i - x_j \geq \epsilon\) y \(y_i - y_j \geq \epsilon\).
- **Distancia:** si se declara \(d_{ij}\), entonces \(\lVert p_i - p_j \rVert = d_{ij}\) (o dentro de un intervalo si hay incertidumbre).
- **Topología RCC8:** las relaciones declaradas se traducen en restricciones geométricas sobre puntos, líneas o regiones.
- **Coherencia:** ninguna entidad puede ocupar la misma posición que otra si el texto las distingue.

### 10.3. Restricciones blandas

Las relaciones cualitativas ("cerca", "lejos", "al norte") se modelan como preferencias con peso \(w_c\):

\[
\min_{p} \; \sum_{c \in \mathcal{C}} w_c \, \ell_c(p) + \lambda \sum_{i} \lVert p_i - p_i^{0} \rVert^2
\]

donde \(\ell_c\) es la pérdida de la restricción \(c\), \(p_i^{0}\) es una posición inicial (por ejemplo, la sugerida por el LLM o por un mapa de referencia) y \(\lambda\) controla la regularización.

### 10.4. Infactibilidad

Si el sistema es infactible, se introducen variables de holgura \(s_c \geq 0\):

\[
\min_{p, s} \; \sum_{c} w_c s_c + \lambda \sum_i \lVert p_i - p_i^0 \rVert^2
\quad \text{s.a.} \quad \text{restricciones relajadas}
\]

Las holguras mayores que un umbral se reportan como conflictos; no se inventa una posición para "arreglar" el mapa. Esta es la misma filosofía del extractor: **registrar el conflicto, no ocultarlo**.

### 10.5. Implementación

- Optimización no lineal con `scipy.optimize.least_squares` o `SLSQP` para problemas pequeños.
- Programación lineal entera o `OR-Tools` si se discretiza el espacio.
- `Z3` solo si se requiere razonamiento simbólico, no para distancias continuas.
- Validación posterior con las mismas reglas deterministas del extractor (sección 7.5).

---

## 11. Análisis de errores

Se anotará manualmente una muestra de 100 errores del mejor sistema, estratificada por etapa y género. Taxonomía inicial:

| Categoría | Descripción | Ejemplo |
|---|---|---|
| `E-ENT-MISS` | entidad no detectada | "la aldea" omitida |
| `E-ENT-TYPE` | tipo incorrecto | río clasificado como camino |
| `E-ENT-CLASS` | clase de lugar incorrecta | lugar ficticio marcado como real |
| `E-REL-MISS` | relación no detectada | "al norte de" omitida |
| `E-REL-PRED` | predicado incorrecto | `near` en lugar de `north_of` |
| `E-REL-DIR` | dirección invertida | `A north_of B` cuando es al revés |
| `E-REL-ARG` | argumento incorrecto | relación atribuida a otra entidad |
| `E-DIST` | distancia mal normalizada | leguas tratadas como kilómetros |
| `E-ROUTE-ORDER` | orden de pasos incorrecto | llegada antes de la salida |
| `E-ROUTE-ACTION` | acción incorrecta | `cross` en lugar de `pass_through` |
| `E-EVID` | evidencia mal alineada o inventada | span que no contiene la mención |
| `E-INFER` | inferencia no soportada | relación derivada sin premisas |
| `E-SCHEMA` | violación de esquema | campo obligatorio ausente |
| `E-CORE` | coreferencia no resuelta | "allí" sin antecedente |

**Producto del análisis:** una tabla de frecuencia por categoría, ejemplos representativos y una discusión de causas. El análisis de errores no es un apéndice: es evidencia de qué falla y por qué el diseño propuesto lo mitiga o no.

---

## 12. Cronograma

Cronograma relativo de 16 semanas a partir de la aprobación de esta propuesta. Si la aprobación ocurre en la semana del 17 de noviembre de 2026, la última semana cae en la semana del 8 de marzo de 2027; si la entrega es anterior, se aplican las contingencias del final de esta sección. Las fechas absolutas se ajustan al calendario académico.

| Semana | Actividad | Entregable |
|---|---|---|
| S1 | Cierre del esquema v1 y de la guía de anotación | D1, D2 (borrador) |
| S2 | Piloto de 50 oraciones; calibración de guía; acuerdo interanotador | D2 (v1), informe de piloto |
| S3–S4 | Anotación de desarrollo (150) y test (300); doble anotación | D3 (corpus v1.0) |
| S5 | Congelamiento del corpus; *harness* de evaluación | D4 |
| S6–S7 | Baselines B0–B2; primeras métricas | resultados preliminares |
| S8–S9 | Validadores deterministas y pipeline lineal B4 | D5 |
| S10–S11 | Extractor iterativo B5 en LangGraph; ablaciones A1–A6 | D6 |
| S12 | Ajuste ligero B3 (si es viable); análisis de errores | resultados B3, D7 |
| S13 | Evaluación final sobre test; intervalos y significancia | D8 |
| S14 | Demostración de extremo a extremo (10–20 documentos) | D9 |
| S15 | Redacción de resultados, figuras y tablas | borrador del informe |
| S16 | Revisión, corrección de referencias y entrega | informe final |

**Hitos:**

- **M1 (S2):** esquema y guía calibrados; acuerdo mínimo alcanzado o guía revisada.
- **M2 (S4):** corpus congelado y versionado.
- **M3 (S7):** baseline zero-shot reproducible.
- **M4 (S9):** pipeline lineal con validadores funcionando.
- **M5 (S11):** extractor iterativo con ablaciones.
- **M6 (S13):** resultados finales con intervalos de confianza.

**Contingencia:**

- Si la anotación se retrasa, se reduce el test a 200 oraciones y se elimina B3.
- Si LangGraph presenta problemas de integración, se implementa el bucle con código propio y se reporta la decisión; el grafo no es el objetivo.
- Si el acuerdo interanotador no alcanza el umbral, se prioriza la calidad del corpus sobre el tamaño.

---

## 13. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| El Crítico LLM comparte los errores del Actor | Alto | validadores deterministas, verificación de afirmaciones concretas, adjudicación humana |
| Deriva hacia "solo prompt engineering" | Alto | corpus propio, baselines, ablaciones, análisis de errores, ajuste ligero si es viable |
| Costo y calidad de la anotación | Alto | piloto, guía explícita, doble anotación, INCEpTION, adjudicación |
| Corpus pequeño y sobreajuste | Medio | validación cruzada, test reservado, intervalos bootstrap |
| Fenómenos del español mal cubiertos | Medio | taxonomía de construcciones, ejemplos en la guía, revisión por hablantes |
| Pérdida de la brecha original | Medio | demostración mínima end-to-end; esquema único real/ficticio |
| Complejidad de LangGraph | Medio | pipeline lineal primero; el grafo es orquestación, no contribución |
| Fuga de información entre desarrollo y test | Alto | separación por documento, test congelado, registro de versiones |
| Dependencia de APIs y coste | Medio | modelos abiertos, caché, versiones fijadas |
| Licencias del corpus | Medio | dominio público y CC BY-SA con atribución; registro de procedencia |
| Resultado negativo del bucle | Bajo | se reporta como hallazgo; el pipeline lineal sigue siendo un aporte |

---

## 14. Decisiones abiertas

| Decisión | Opciones | Criterio |
|---|---|---|
| Tamaño final del corpus | 300–500 oraciones | acuerdo interanotador y tiempo disponible |
| Modelo principal | API cerrada vs. abierto | presupuesto y reproducibilidad |
| Ajuste fino B3 | incluir vs. posponer | viabilidad tras el corpus |
| Número de iteraciones | 2 vs. 3 | ganancia marginal en desarrollo |
| Crítico LLM | mismo modelo vs. distinto | costo y diversidad de errores |
| Herramienta de anotación | INCEpTION vs. otra | soporte de relaciones y exportación |
| Inclusión de eventos temporales | sí vs. no | relevancia para rutas; el esquema ya los admite |
| Evaluación humana del mapa | sí vs. no | tiempo; se limita a la demostración |

---

## 15. Trazabilidad con la retroalimentación

| Punto de la retroalimentación | Respuesta en esta propuesta |
|---|---|
| 1. Metodología, corpus/datasets, baselines y cronograma | Secciones 6, 8 y 12; el corpus y los baselines son explícitos y el cronograma tiene hitos y contingencia |
| 2. Métricas con fórmulas y formalización del solver; RAG innecesario | Sección 9 (fórmulas) y sección 10 (solver); se elimina RAG del relato del pipeline |
| 3. Diagrama de arquitectura e índice de tablas/figuras | Sección 7.3 y 7.4 (diagramas); el índice se incorpora en la reescritura del informe |
| 4. Consolidar capítulos y ejes | El estado del arte se reorganiza en tres ejes: extracción y anotación espacial; evaluación y limitaciones de LLM; anclaje y cartografía de espacios reales y ficticios |
| 5. Referencias y coherencia | Se corrigen las cifras de Fernando, el benchmark de Yang, RCC8, y los venues de SpRL/SpaceEval; Khojasteh se cita como `arXiv:2603.29997` |
| 6. Forma y erratas | Se corrige "irrecoverables", "defícticos", "Hybrid Mind" y la paginación en la reescritura |

**Nota sobre RAG:** se retira del pipeline propuesto. Si se menciona en el estado del arte, se hace como antecedente de NaR y no como componente del sistema.

---

## 16. Entregables

| ID | Entregable | Descripción |
|---|---|---|
| D1 | Esquema de anotación v1 | Especificación formal de entidades, relaciones, rutas, evidencia y confianza |
| D2 | Guía de anotación | Reglas, ejemplos y casos límite para anotadores |
| D3 | Corpus anotado v1.0 | 500 oraciones con particiones y acuerdo interanotador |
| D4 | *Harness* de evaluación | Scripts reproducibles para calcular todas las métricas |
| D5 | Pipeline lineal B4 | Extractor + validadores deterministas |
| D6 | Extractor iterativo B5 | Grafo LangGraph con Actor–Crítico y ablaciones |
| D7 | Análisis de errores | Taxonomía, frecuencias y ejemplos |
| D8 | Resultados finales | Tablas con medias, intervalos y comparaciones |
| D9 | Demostración end-to-end | 10–20 documentos con GeoJSON y visualización |
| D10 | Informe final | Documento consolidado con la nueva estructura |

---

## Referencias de la propuesta

Estas referencias complementan el corpus de 19 papers y **no alteran su numeración 01–19**. Se incluyen porque sustentan decisiones de arquitectura, anotación y evaluación.

**Orquestación y patrones de agente**

- Anthropic. (2024, 19 de diciembre). *Building effective agents*. https://www.anthropic.com/engineering/building-effective-agents
- LangChain. (2026). *LangGraph overview*. https://docs.langchain.com/oss/python/langgraph/overview
- LangChain. (2026). *LangGraph persistence*. https://docs.langchain.com/oss/python/langgraph/persistence
- LangChain. (2026). *LangGraph interrupts (human-in-the-loop)*. https://docs.langchain.com/oss/python/langgraph/interrupts

**Auto-corrección y verificación**

- Huang, J., Chen, X., Mishra, S., Zheng, H. S., Yu, A. W., Song, X., & Zhou, D. (2024). Large language models cannot self-correct reasoning yet. *ICLR 2024*. arXiv:2310.01798
- Madaan, A., Tandon, N., Gupta, P., Hallinan, S., Gao, L., Wiegreffe, S., Alon, U., Dziri, N., Prabhumoye, S., Yang, Y., Gupta, S., Majumder, B. P., Hermann, K., Welleck, S., Yazdanbakhsh, A., & Clark, P. (2023). Self-Refine: Iterative refinement with self-feedback. *NeurIPS 2023*. arXiv:2303.17651
- Shinn, N., Cassano, F., Berman, E., Gopinath, A., Narasimhan, K., & Yao, S. (2023). Reflexion: Language agents with verbal reinforcement learning. *NeurIPS 2023*. arXiv:2303.11366
- Dhuliawala, S., Komeili, M., Xu, J., Raileanu, R., Li, X., Celikyilmaz, A., & Weston, J. (2023). Chain-of-Verification reduces hallucination in large language models. arXiv:2309.11495
- Gou, Z., Shao, Z., Gong, Y., Shen, Y., Yang, Y., Duan, N., & Chen, W. (2024). CRITIC: Large language models can self-correct with tool-interactive critiquing. *ICLR 2024*. arXiv:2305.11738

**Salidas estructuradas y decodificación restringida**

- OpenAI. (2026). *Structured model outputs*. https://platform.openai.com/docs/guides/structured-outputs
- Willard, B. T., & Louf, R. (2023). Efficient guided generation for large language models. arXiv:2307.09702
- Dong, Y., et al. (2024). XGrammar: Flexible and efficient structured generation engine for large language models. arXiv:2411.15100

**Anotación espacial y evaluación**

- Pustejovsky, J., Lee, K., Bunt, H., & Romary, L. (2015). SemEval-2015 Task 8: SpaceEval. *Proceedings of SemEval 2015*, 884–894. ACL Anthology S15-2149
- Kordjamshidi, P., Bethard, S., & Moens, M.-F. (2012). SemEval-2012 Task 3: Spatial role labeling. *Proceedings of SemEval 2012*, 365–373. ACL Anthology S12-1048
- Kolomiyets, O., Kordjamshidi, P., Moens, M.-F., & Bethard, S. (2013). SemEval-2013 Task 3: Spatial role labeling. *Proceedings of SemEval 2013*, 255–262. ACL Anthology S13-2044
- Gritta, M., Pilehvar, M. T., & Collier, N. (2020). A pragmatic guide to geoparsing evaluation. *Language Resources and Evaluation, 54*, 683–712. https://doi.org/10.1007/s10579-019-09475-3
- Alex, B., Grover, C., Tobin, R., & Oberlander, J. (2019). Geoparsing historical and contemporary literary text set in the City of Edinburgh. *Language Resources and Evaluation, 53*(4), 651–675. https://doi.org/10.1007/s10579-019-09443-x

**Corpus y recursos**

- UMR LASTIG. (2024). *ATLANTIS dataset* [conjunto de datos]. https://github.com/umrlastig/atlantis-dataset
- Universidad de Edinburgh. (s. f.). *LitLong / Palimpsest*. https://litlong.org/
- Haris, E., Cohn, A. G., & Stell, J. G. (2024). Exploring spatial representations in the historical Lake District texts with LLM-based relation extraction. arXiv:2406.14336
- INCEpTION. (2026). *INCEpTION annotation platform*. https://inception-project.github.io/
- GeoNames. (2026). *GeoNames geographical database*. https://www.geonames.org/
- OpenStreetMap Foundation. (2026). *Nominatim*. https://nominatim.org/
- Wikimedia Foundation. (2026). *Wikidata*. https://www.wikidata.org/

**Recursos en español**

- Real Academia Española. (2026). *Corpus de Referencia del Español Actual (CREA)*. https://www.rae.es/banco-de-datos/crea
- Real Academia Española. (2026). *Corpus del Español del Siglo XXI (CORPES XXI)*. https://www.rae.es/banco-de-datos/corpes-xxi

**Nota de verificación:** las referencias de SpRL, SpaceEval y Gritta fueron contrastadas con ACL Anthology y con el DOI de Springer. Las referencias a herramientas y documentación se consultaron en noviembre de 2026. Las cifras y *venues* que se incorporen al informe deben verificarse contra la fuente primaria antes de la entrega.

---

## Anexo A. Ejemplo de anotación

Texto:

> "El castillo estaba al norte del río. Al este del castillo había un bosque. El protagonista atravesó el bosque y llegó a una aldea."

Anotación (resumida, conforme al esquema v0.2):

```json
{
  "schema_version": "0.2",
  "doc_id": "ejemplo_001",
  "source": {
    "text_id": "ejemplo_001",
    "title": null,
    "author": null,
    "year": null,
    "language": "es",
    "genre": "fictional",
    "reference_frame": "absolute",
    "spatial_mode": "relative",
    "license": null,
    "url": null
  },
  "status": "ok",
  "entities": [
    {
      "id": "ent_001",
      "spans": [{ "start": 0, "end": 11, "kind": "direct", "text": "El castillo" }],
      "head": "castillo",
      "surface_forms": ["castillo"],
      "type": "FACILITY",
      "subtype": "castle",
      "place_class": "unknown",
      "mention_type": "literal",
      "named": false,
      "geometry_type": "point",
      "referent": null,
      "position": null,
      "attributes": {},
      "confidence": 0.9,
      "notes": "Sin indicios textuales de ficción; se usa unknown y no fictional."
    },
    {
      "id": "ent_002",
      "spans": [{ "start": 32, "end": 35, "kind": "direct", "text": "río" }],
      "head": "río",
      "surface_forms": ["río"],
      "type": "LOCATION",
      "subtype": "river",
      "place_class": "unknown",
      "mention_type": "literal",
      "named": false,
      "geometry_type": "line",
      "referent": null,
      "position": null,
      "attributes": {},
      "confidence": 0.9,
      "notes": "El artículo va fusionado con la preposición («del»); el span empieza en el sustantivo."
    },
    {
      "id": "ent_003",
      "spans": [{ "start": 64, "end": 73, "kind": "direct", "text": "un bosque" }],
      "head": "bosque",
      "surface_forms": ["bosque"],
      "type": "LOCATION",
      "subtype": "forest",
      "place_class": "unknown",
      "mention_type": "literal",
      "named": false,
      "geometry_type": "polygon",
      "referent": null,
      "position": null,
      "attributes": {},
      "confidence": 0.9,
      "notes": null
    },
    {
      "id": "ent_004",
      "spans": [{ "start": 120, "end": 129, "kind": "direct", "text": "una aldea" }],
      "head": "aldea",
      "surface_forms": ["aldea"],
      "type": "LOCATION",
      "subtype": "village",
      "place_class": "unknown",
      "mention_type": "literal",
      "named": false,
      "geometry_type": "point",
      "referent": null,
      "position": null,
      "attributes": {},
      "confidence": 0.85,
      "notes": null
    }
  ],
  "relations": [
    {
      "id": "rel_001",
      "source": "ent_001",
      "target": "ent_002",
      "predicate": "north_of",
      "category": "direction",
      "value": null,
      "unit": null,
      "distance_type": null,
      "frame": "absolute",
      "polarity": "positive",
      "modality": "asserted",
      "explicit": true,
      "derived_from": [],
      "evidence": [{ "start": 19, "end": 35, "kind": "direct", "text": "al norte del río" }],
      "confidence": 0.95,
      "notes": null
    },
    {
      "id": "rel_002",
      "source": "ent_003",
      "target": "ent_001",
      "predicate": "east_of",
      "category": "direction",
      "value": null,
      "unit": null,
      "distance_type": null,
      "frame": "absolute",
      "polarity": "positive",
      "modality": "asserted",
      "explicit": true,
      "derived_from": [],
      "evidence": [{ "start": 37, "end": 57, "kind": "direct", "text": "Al este del castillo" }],
      "confidence": 0.95,
      "notes": null
    }
  ],
  "routes": [
    {
      "id": "route_001",
      "actor": "protagonista",
      "actor_entity": null,
      "steps": [
        {
          "order": 1,
          "action": "pass_through",
          "landmark": "ent_003",
          "path": null,
          "explicit": true,
          "evidence": [{ "start": 91, "end": 109, "kind": "direct", "text": "atravesó el bosque" }],
          "notes": null
        },
        {
          "order": 2,
          "action": "arrive",
          "landmark": "ent_004",
          "path": null,
          "explicit": true,
          "evidence": [{ "start": 112, "end": 129, "kind": "direct", "text": "llegó a una aldea" }],
          "notes": null
        }
      ],
      "origin": null,
      "destination": "ent_004",
      "direction": null,
      "distance_total": null,
      "distance_unit": null,
      "means": "walk",
      "confidence": 0.85,
      "notes": "No se declara el origen; el primer paso es un tránsito."
    }
  ],
  "events": [],
  "uncertainty": {
    "level": "low",
    "sources": [],
    "notes": null
  },
  "metadata": {
    "annotator": "demo",
    "extractor": null,
    "model": null,
    "timestamp": "2026-11-10T00:00:00Z",
    "iteration": 0,
    "warnings": [],
    "history_ref": null
  }
}
```

**Observación:** el ejemplo no declara coordenadas; el anclaje es una etapa posterior. La anotación solo fija qué se dice y con qué evidencia. Esa separación es la que permite evaluar la extracción sin confundirla con el solver. La versión completa de las reglas y del esquema está en `Esquema_Anotacion_v0.2.md` y `Guia_Anotacion.md`.

---

## Anexo B. Códigos de problema del Crítico

| Código | Severidad | Descripción |
|---|---|---|
| `E001` | error | evidencia ausente o fuera del texto |
| `E002` | error | referencia a entidad inexistente |
| `E003` | error | ciclo de dirección contradictorio |
| `E004` | advertencia | distancia incompatible con posiciones |
| `E005` | error | tipo de entidad inválido |
| `E006` | error | predicado inválido |
| `E007` | error | paso de ruta inválido |
| `E008` | advertencia | entidad duplicada |
| `E009` | error | RCC8 incompatible |
| `E010` | error | confianza fuera de rango |
| `E011` | error | inferencia sin `derived_from` |
| `E012` | error | entidad literal sin clase o geometría |

**Contrato del Crítico:** cada problema debe incluir código, severidad, elementos afectados, evidencia y una acción sugerida (`repair`, `flag`, `relax`). Un problema sin evidencia no se acepta.

---

## Anexo C. Relación con el esquema de `04_diseno/README.md`

Esta propuesta no reemplaza el esquema de representación; lo extiende en cuatro puntos:

1. Añade `mention_type = deictic` y `generic`, necesarios para el español.
2. Añade `polarity` y `modality` a las relaciones, para no convertir negaciones o hipótesis en restricciones duras.
3. Hace obligatoria la evidencia en entidades, relaciones y pasos de ruta, con distinción entre evidencia directa, de apoyo e inferida.
4. Define el contrato del Crítico y los códigos de problema, que el esquema original no especificaba.

La versión 0.2 del esquema debe incorporar estos cambios antes de iniciar la anotación.
