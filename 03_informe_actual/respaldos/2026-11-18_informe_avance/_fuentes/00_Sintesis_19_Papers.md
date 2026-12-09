# Síntesis de los 19 papers del corpus

> **Proyecto:** Generación de mapas a partir de textos mediante LLMs.
> **Documento:** síntesis de trabajo para el Estado del Arte y el Marco Teórico del informe.
> **Corpus:** 19 papers de `02_papers/`, numeración única 01–19.
> **Estado:** vigente. Reemplaza a `00_Sintesis_20_Papers_obsoleta.md` (archivada).
> **Regla:** toda cifra debe verificarse contra el PDF/MD del paper antes de citarse en el informe.

---

## 1. Propósito

Este documento condensa el corpus en cuatro ejes temáticos, identifica hallazgos transversales, evalúa la cobertura del conjunto y formula la brecha que justifica el proyecto. No reemplaza a las fichas individuales (`01_Fichas_Papers_01_10.md` y `02_Fichas_Papers_11_19.md`), que contienen el detalle metodológico.

---

## 2. Corpus definitivo

| # | Autor y año | Aporte central | Tipo de espacio | ¿Usa LLM? |
|---|---|---|---|---|
| 01 | Yang et al. (2025) | Benchmark de cognición espacial + arquitectura Hybrid Mind (LLM + solver) | Ficticio/hipotético | Sí |
| 02 | Rawsthorne et al. (2023) | Extracción de entidades anidadas y relaciones espaciales para grafos | Real | No (BERT) |
| 03 | Fernando et al. (2026) | Georreferenciación de descripciones relativas con QLoRA | Real | Sí |
| 04 | Hu et al. (2024) | Resolución de topónimos con LLM ligero + geocodificación secuencial | Real e histórico | Sí |
| 05 | Louwerse y Benesh (2012) | El texto codifica la estructura espacial de un mundo ficticio | Ficticio | No (LSA/MDS) |
| 06 | Alex et al. (2019) | Edinburgh Geoparser: literatura histórica y contemporánea | Real e histórico | No |
| 07 | Ezeani et al. (2023) | Framework extensible de lenguaje espacial en narrativas | Real | No (spaCy) |
| 08 | Gurnee y Tegmark (2024) | Representaciones internas lineales de espacio y tiempo | Real y ficticio | Sí (análisis) |
| 09 | Bhandari et al. (2023) | Conocimiento geográfico y de distancias en LLMs | Real | Sí |
| 10 | Luo et al. (2025) | Multi-agente Planner-Worker con salida GeoJSON | Real | Sí |
| 11 | Piatti, Reuschel y Hurni (2011) | Literary Atlas of Europe; capas de geografía de la ficción | Real con espacios transformados | No |
| 12 | Rizvi et al. (2024) | SpaRC/SpaRP: razonamiento espacial compuesto | Abstracto/sintético | Sí |
| 13 | Piatti y Hurni (2011) | Cartographies of Fictional Worlds; taxonomía e incertidumbre | Mixto | No |
| 14 | Hu et al. (2023) | Survey de reconocimiento de referencias de ubicación | Real | No |
| 15 | Kordjamshidi et al. (2010) | Definición formal de Spatial Role Labeling | General | No |
| 16 | Gritta et al. (2020) | Taxonomía pragmática y evaluación de geoparsing | Real | No |
| 17 | Khojasteh et al. (2026) | YARN: narrativa → eventos → abstracciones → mapeo | Ficticio/narrativo | Sí |
| 18 | Yamada et al. (2024) | Path integration y comparación con humanos | Artificial | Sí |
| 19 | Fulman et al. (2024) | Sesgos espaciales sistemáticos en LLMs | Real | Sí |

**Nota:** el framework NaR (Karabatis et al., 2025) citado en el informe **no pertenece a este corpus**. Debe incorporarse como PDF o tratarse como referencia externa; no debe contarse entre los 19 papers.

---

## 3. Los cuatro ejes temáticos

### 3.1. Eje 1 — Frameworks de GeoAI y mapeo narrativo automatizado

**Papers:** 01, 02, 03, 04, 07, 10.

La literatura reciente converge en arquitecturas híbridas que separan la comprensión lingüística (LLM) del cálculo espacial (motores deterministas).

- **01 Yang et al. (2025)** propone **Hybrid Mind**: un orquestador LLM, tres agentes extractores (dirección, distancia, enlaces) y un solver lineal de restricciones que construye un mapa mental cuantitativo. Es la evidencia más directa de que acoplar el LLM con un solver mejora el rendimiento: 26/105 respuestas correctas con GPT-4-turbo solo frente a 74/105 con la arquitectura completa.
- **03 Fernando et al. (2026)** aplica prompting y fine-tuning QLoRA sobre Mistral-7B para convertir descripciones de localidad en coordenadas. El fine-tuning supera a modelos propietarios zero-shot (71% frente a 59,4% de GPT-5 en Accuracy@10 km) y demuestra que el dominio acotado favorece modelos abiertos.
- **04 Hu et al. (2024)** combina un LLM ligero fine-tuneado con LoRA (que genera una referencia administrativa inequívoca) y geocodificación secuencial GeoNames → Nominatim → ArcGIS, alcanzando Accuracy@161 km de 0,91.
- **10 Luo et al. (2025)** presenta una arquitectura multi-agente Planner-Worker con salida GeoJSON; la generación de código supera al Function Calling (97,14% frente a 85,71%) y la ausencia del Planner degrada el rendimiento a 58,57%/45,71%.
- **07 Ezeani et al. (2023)** aporta un framework extensible para extraer 11 categorías de lenguaje espacial (PLNAME, GEONOUN, SPPREL, LOCADV, DISTANCE, MOVEMENT, etc.) mediante reglas y spaCy.
- **02 Rawsthorne et al. (2023)** propone un pipeline de extracción de entidades espaciales anidadas y relaciones binarias con encoders BERT, orientado a la construcción de knowledge graphs. No es un sistema generativo.

**Crítica del eje:** los frameworks integrados funcionan en dominios acotados, pero se degradan con volúmenes masivos de texto, flujos conversacionales prolongados y cambios de dominio. Ninguno unifica en una misma representación intermedia el anclaje de lugares reales y el posicionamiento relativo de espacios ficticios.

### 3.2. Eje 2 — Evaluación de LLMs en razonamiento espacial y cognición

**Papers:** 01, 08, 09, 12, 18, 19.

La evidencia es convergente: los LLM poseen conocimiento espacial latente, pero no razonan espacialmente de forma robusta.

- **12 Rizvi et al. (2024)** muestra que incluso GPT-4 con autoconsistencia no supera aproximadamente el 60% de F1 en relaciones que exigen inferencia multi-hop; los reasoners simbólicos superan el 90%, y el fine-tuning con QLoRA aporta entre 7 y 32 puntos.
- **18 Yamada et al. (2024)** evalúa path integration: GPT-4 alcanza 0,29 frente a 0,67 de humanos; el rendimiento se acerca en grillas cuadradas (0,69 frente a 0,90) pero colapsa en hexagonales (0,05).
- **19 Fulman et al. (2024)** demuestra que los LLM heredan sesgos cognitivos: la exactitud cae de 87% a 24% cuando se activan sesgos de proximidad, rotación, alineación o jerarquía.
- **08 Gurnee y Tegmark (2024)** encuentra coordenadas linealmente decodificables en las activaciones internas (R² de 0,911 para el mundo y 0,885 para entidades ficticias en Llama-2-70B).
- **09 Bhandari et al. (2023)** confirma que los LLM representan distancias relativas con un error muy inferior a Word2Vec (386 km frente a 2.612 km), aunque sus mapas MDS son localmente plausibles y globalmente distorsionados.
- **01 Yang et al. (2025)** cuantifica el límite del prompting: el mejor modelo sin herramientas acierta menos del 25% de las 105 preguntas.

**Crítica del eje:** existe una disociación entre **conocimiento decodificable** y **razonamiento composicional fiable**. La capacidad latente no se traduce en geometría correcta para dibujar un mapa; por ello la literatura concluye que se requieren motores espaciales externos.

### 3.3. Eje 3 — Geoparsing literario e histórico con incertidumbre temporal

**Papers:** 04, 06, 07, 14, 16.

- **06 Alex et al. (2019)** aplica el Edinburgh Geoparser a literatura sobre Edimburgo. Obtiene F1 de geotagging entre 0,68 y 0,82, resolución exacta de 65,9–70,3% y, dentro de la ciudad, Accuracy@1 km de 94,6–96,6%. Su limitación explícita es que **no resuelve descripciones relativas** ("junto a la torre").
- **14 Hu et al. (2023)** sistematiza 27 herramientas y 26 datasets (39.736 referencias de ubicación). Los métodos de deep learning dominan en precisión, pero tienen recall bajo y son aproximadamente 20 veces más lentos que las reglas.
- **16 Gritta et al. (2020)** propone una taxonomía pragmática de topónimos (53% literales frente a 47% asociativos en noticias) y recomienda las métricas Accuracy@161 km, Mean Error y AUC. Advierte que los gazetteers estáticos no cubren toda la ambigüedad.
- **04 Hu et al. (2024)** traslada la resolución de topónimos a LLM ligeros y demuestra que generar una referencia administrativa inequívoca funciona mejor que pedir coordenadas directamente.
- **07 Ezeani et al. (2023)** amplía la extracción más allá del topónimo: preposiciones espaciales, adverbios locativos, distancias y movimiento.

**Crítica del eje:** los gazetteers resuelven bien la georreferencia estable, pero fallan ante la dimensión temporal y la ambigüedad histórica. Los grafos de conocimiento dinámicos (Wikidata) incorporan propiedades temporales, pero aumentan la complejidad de mantenimiento. La literatura no resuelve de forma integral la incertidumbre temporal asociada a los desplazamientos ni la transliteración de topónimos históricos.

### 3.4. Eje 4 — Modelamiento y construcción de espacios ficticios

**Papers:** 05, 11, 13, 15, 17.

- **05 Louwerse y Benesh (2012)** demuestra que las frecuencias de co-ocurrencia léxica de *El Señor de los Anillos* codifican la estructura espacial de la Tierra Media: r = 0,46 en regresión bidimensional y r = 0,57 con Procrustes, explicando entre 21% y 33% de la varianza. Es el fundamento empírico de la premisa del proyecto.
- **11 Piatti, Reuschel y Hurni (2011)** construye un atlas literario interactivo y distingue marcadores, *settings* y *projected spaces*, con cinco fuentes de incertidumbre.
- **13 Piatti y Hurni (2011)** sistematiza el continuo realista → transformado → imaginado → contrafactual y acuña la noción de *unmappable fiction*.
- **15 Kordjamshidi et al. (2010)** define formalmente el SpRL (Trajector, Landmark, Spatial Indicator) y su mapeo a RCC8 y direcciones.
- **17 Khojasteh et al. (2026)** presenta YARN, que descompone narrativas en unidades de evento, las abstrae en cuatro niveles y aplica mapeo estructural; supera al LLM puro en analogías *far* (0,46 frente a 0,42) y sin abstracción el mapeo queda bajo el azar (0,17).

**Crítica del eje:** los formalismos cualitativos y las redes de restricciones permiten posicionar entidades en un plano X,Y, pero escalan mal cuando la ficción contiene contradicciones, vaguedad o topografías parciales. No existe un mecanismo robusto de relajación guiada por el texto.

---

## 4. Hallazgos transversales

1. **El texto codifica espacio recuperable.** La evidencia va de la estadística clásica (05) a las representaciones internas de los LLM (08, 09). Es el argumento que fundamenta la viabilidad del proyecto.
2. **El LLM solo no basta.** Los resultados convergen: menos del 25% en cognición espacial (01), límite cercano al 60% de F1 en composición (12), 0,29 frente a 0,67 humano en path integration (18) y 24% bajo sesgos (19).
3. **El acoplamiento con componentes deterministas funciona.** LLM + solver (01), LLM + geocoders (04), LLM + fine-tuning local (03, 04, 12) y Planner + Worker con GeoJSON (10) superan consistentemente al LLM aislado. Este es el núcleo de la propuesta.
4. **La separación real/ficticio tiene base técnica.** Lo real se ancla con gazetteers y geocoding (04, 06, 16); lo ficticio se reconstruye con coordenadas relativas (05, 01) y se clasifica con la taxonomía de Piatti (11, 13). La taxonomía pragmática de topónimos (16) ayuda a descartar menciones asociativas.
5. **La representación intermedia debe ser lingüística, no solo de coordenadas.** SpRL (15), las categorías de Ezeani (07) y el esquema anidado de Rawsthorne (02) definen el vocabulario; GeoJSON (10) es el formato de salida; las restricciones cualitativas (01) son lo que el motor espacial debe resolver.
6. **La validación debe ser externa al LLM.** Los sesgos (19), los errores de composición (12) y las alucinaciones (04) justifican un motor determinista de verificación.

---

## 5. Matriz de cobertura del corpus

| Área | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| NER / referencias de lugar | | ● | | ● | | ● | ● | | | | | | | ● | | ● | | | |
| Relaciones espaciales | ● | ● | ● | | | | ● | | | | | ● | | | ● | | | | |
| SpRL / esquema formal | | ● | | | | | ● | | | | | | | | ● | | | | |
| Geoparsing / geocoding | | | ● | ● | | ● | | | | | | | | ● | | ● | | | |
| Razonamiento espacial | ● | | | | ● | | | ● | ● | | | ● | | | ● | | | ● | ● |
| LLM + GIS / NL → GIS | ● | | ● | ● | | | | | | ● | | | | | | | | | |
| Literatura / narrativa | | | | | ● | ● | ● | | | | ● | | ● | | | | ● | | |
| Mundos ficticios | ● | | | | ● | | | ● | | | ● | | ● | | ● | | ● | | |
| Textos históricos | | | | ● | | ● | ● | | | | | | | ● | | | | | |
| Evaluación / benchmarks | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | | ● | | ● | | ● | ● | ● | ● |
| Validación de coherencia | ● | | | | | | | | | | | ● | | | ● | | | | ● |

**Lectura:** el corpus cubre con alta densidad la extracción, el geoparsing, el razonamiento y la evaluación. La cobertura es más débil en **validación geométrica explícita**, **relajación de restricciones** y **conmutación real/ficticio dentro de un mismo pipeline**. Esa intersección es la brecha del proyecto.

---

## 6. Brecha tecnológica

La revisión muestra que cada línea resuelve un subproblema de forma aislada:

- el geoparsing histórico (06, 04) ancla lugares reales, pero no posiciona espacios ficticios;
- los solvers de restricciones (01) construyen geometrías internamente coherentes, pero dependen de la calidad del LLM;
- los frameworks agentivos (10) integran GIS, pero no abordan la incertidumbre temporal ni la ambigüedad de corpus históricos;
- la cartografía literaria (11, 13) aporta taxonomías e incertidumbre, pero no automatiza la extracción;
- los benchmarks (12, 18, 19) demuestran los límites del LLM, pero no ofrecen una arquitectura que los mitigue.

**Brecha:** no existe un framework unificado que use la flexibilidad de interpretación del LLM para alimentar una **representación intermedia común**, capaz de conmutar dinámicamente entre georresolución estándar (lugares reales) y posicionamiento relativo (lugares ficticios), con un motor de validación geométrica externo e independiente del modelo de lenguaje.

El proyecto se justifica en esa brecha: propone una representación única (entidades, relaciones, rutas, distancias y temporalidad), usa el LLM solo como intérprete, ancla los lugares reales con gazetteers y los ficticios con coordenadas relativas, y delega la validación a un motor determinista.

---

## 7. Mapeo a los capítulos del informe

| Sección del informe | Papers principales | Uso |
|---|---|---|
| 1. Introducción | 01, 05, 08, 09, 10, 12, 14, 16, 18, 19 | Contexto, oportunidad y límites |
| 2. Descripción del problema | 02, 07, 12, 15, 18, 19 | Tipos de información, ambigüedad y límites del LLM |
| 3. Objetivos | — | Se derivan de la brecha |
| 4.1 Frameworks de GeoAI | 01, 02, 03, 04, 07, 10 | Comparación de arquitecturas |
| 4.2 Evaluación de LLM | 01, 08, 09, 12, 18, 19 | Evidencia de capacidades y límites |
| 4.3 Geoparsing literario e histórico | 04, 06, 07, 14, 16 | Anclaje de lugares reales e históricos |
| 4.4 Espacios ficticios | 05, 11, 13, 15, 17 | Formalismo y cartografía de la ficción |
| 4.5 Matriz comparativa | Todos | Síntesis tabular |
| 4.6 Brecha | Todos | Justificación del proyecto |
| 5.1 LLM y NLP | 01, 03, 04, 08, 09, 10 | Transformer, prompting, RAG, salida estructurada |
| 5.2 Extracción de información | 02, 07, 14, 16 | NER, RE, coreferencia |
| 5.3 Spatial NLP | 02, 07, 15 | SpRL, ISO-Space, SpaceEval |
| 5.4 Razonamiento espacial | 05, 12, 15, 18, 19 | QSR, RCC8, multi-hop, mapas mentales |
| 5.5 GIS y geoparsing | 04, 06, 10, 14, 16 | Geoparsing, georesolution, geocoding, GeoJSON |
| 6. Propuesta de solución | 01, 02, 03, 04, 05, 10, 13, 15, 16 | Arquitectura de cinco fases |

---

## 8. Cifras clave verificables

| Paper | Dato | Condición |
|---|---|---|
| 01 Yang | 26/105 (<25%) y 74/105 (70,48%) | GPT-4-turbo solo vs. Hybrid Mind |
| 02 Rawsthorne | F1 entidades 92,3; relaciones 64,2; end-to-end 63,9 | Multilingüe W=200; monolingüe W=0 |
| 03 Fernando | 70,43% @10 km (NZ); 71% vs. 59,4% (GPT-5) | Mistral-7B QLoRA |
| 04 Hu (2024) | Accuracy@161 km 0,91; ME 211 km | FT-Mistral 7B; mejor previo 0,84 |
| 05 Louwerse | r = 0,46 (2D); r = 0,57 (Procrustes); 21–33% varianza | 32 ciudades de la Tierra Media |
| 06 Alex | F1 0,68–0,82; resolución exacta 65,9–70,3% | Corpus de Edimburgo |
| 07 Ezeani | PLNAME F1 90,20 (CLDW) / 72,86 (HST) | Extracción híbrida |
| 08 Gurnee | R² 0,911 (World); 0,885 (ficticio) | Llama-2-70B |
| 09 Bhandari | 386 km vs. 2.612 km | LLaMA-13B vs. Word2Vec |
| 10 Luo | 97,14% CodeGen vs. 85,71% Function Calling | 70 tareas |
| 12 Rizvi | F1 28–60 (GPT-4 SC); +7–32 puntos con QLoRA | SpaRC/SpaRP |
| 14 Hu (2023) | 27 herramientas, 26 datasets, 39.736 referencias | Survey comparativo |
| 16 Gritta | F1 88,6; 53% literal / 47% asociativo | NCRF++; noticias |
| 17 Khojasteh | 0,46 vs. 0,42 en analogías *far* | YARN vs. Llama |
| 18 Yamada | 0,29 vs. 0,67; hexágonos 0,05 | GPT-4 vs. humanos |
| 19 Fulman | 87% vs. 24% | Sin sesgo vs. con sesgo |

> **Precaución:** estas cifras provienen de las fichas y deben contrastarse con el PDF antes de incorporarse al informe. No se deben citar como propias de un paper si la condición experimental difiere.

---

## 9. Advertencias de uso

- No citar esta síntesis como fuente primaria: es un documento de trabajo.
- No atribuir a un paper métodos que no emplea (Rawsthorne = BERT; Ezeani = spaCy; Alex ≠ Basra/Basreh).
- No atribuir RCC8 a Louwerse y Benesh: corresponde a Randell, Cui y Cohn (1992).
- No usar la numeración antigua 02–20.
- No presentar NaR (Karabatis et al., 2025) como parte del corpus mientras no se incorpore su PDF.
- Unificar "Hybrid Mind" y corregir "105 benchmarks" por "105 preguntas".
