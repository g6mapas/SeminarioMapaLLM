# 03 — Estado del arte y marco teórico

> **Propósito:** fijar el contenido exigido para las secciones 4 y 5 del informe y su vínculo con los 19 papers del corpus.
>
> **Prioridad:** este documento **prevalece** sobre cualquier instrucción anterior acerca de cómo estructurar el Estado del Arte y el Marco Teórico. Reemplaza a `_archivo/Nuevas_instrucciones_original.md`.

---

## 1. Regla general

El **Estado del Arte** no es un glosario ni una lista de definiciones. Es una **discusión crítica, comparativa y organizada** de investigaciones, frameworks y metodologías publicadas, con énfasis en el periodo **2021–2026**, aunque admite trabajos fundacionales cuando sean necesarios.

El **Marco Teórico** es explicativo y conceptual: define cómo funciona cada componente aislado del pipeline, sin discutir la literatura como competencia.

Ambas secciones se complementan y no deben repetirse:

| Sección | Pregunta que responde |
|---|---|
| Estado del arte | ¿Qué se ha hecho, cómo, con qué resultados y qué limitaciones tiene? |
| Marco teórico | ¿Qué conceptos, formalismos y tecnologías sostienen cada componente? |

---

## 2. Estado del arte — cuatro ejes temáticos

La sección 4 se organiza en cuatro ejes obligatorios, una matriz comparativa y la identificación de la brecha.

### 4.1. Frameworks de GeoAI y mapeo narrativo automatizado

**Foco:** sistemas y arquitecturas que automatizan la extracción de rutas o geografías desde texto no estructurado. Analizar cómo integran componentes probabilísticos (LLM) con componentes deterministas (motores simbólicos o GIS) y qué flujos predominan: zero-shot, multi-agente, RAG o Function Calling.

**Papers del corpus:**

| # | Paper | Rol en el eje |
|---|---|---|
| 01 | Yang et al. (2025) | LLM + solver de restricciones (Hybrid Mind); mapa mental cuantitativo |
| 03 | Fernando et al. (2026) | Fine-tuning QLoRA para georreferenciar descripciones relativas |
| 04 | Hu et al. (2024) | LLM ligero + geocodificación secuencial de topónimos |
| 07 | Ezeani et al. (2023) | Framework extensible de extracción de lenguaje espacial |
| 10 | Luo et al. (2025) | Arquitectura multi-agente Planner-Worker con salida GeoJSON |
| 02 | Rawsthorne et al. (2023) | Pipeline de extracción de entidades y relaciones espaciales para grafos |

**Enfoque crítico:** evaluar las debilidades de las arquitecturas integradas ante volúmenes masivos de texto y flujos conversacionales prolongados.

**Advertencia factual:** Rawsthorne et al. (2023) **no usa un LLM generativo**: emplea encoders BERT sobre un corpus marítimo francés. Ezeani et al. (2023) **no evalúa Llama 2**: usa reglas, spaCy y embeddings. No describirlos como pipelines LLM.

### 4.2. Evaluación de LLMs en razonamiento espacial y cognición

**Foco:** rendimiento y limitaciones intrínsecas de los LLM frente al espacio físico y lógico. Revisar benchmarks de cognición espacial y contrastar la efectividad de Chain-of-Thought, Tree-of-Thoughts y autoconsistencia.

**Papers del corpus:**

| # | Paper | Rol en el eje |
|---|---|---|
| 12 | Rizvi et al. (2024) | SpaRC/SpaRP; razonamiento espacial compuesto multi-hop |
| 18 | Yamada et al. (2024) | Path integration; comparación con humanos |
| 19 | Fulman et al. (2024) | Sesgos espaciales sistemáticos heredados |
| 08 | Gurnee y Tegmark (2024) | Representaciones internas lineales de espacio y tiempo |
| 09 | Bhandari et al. (2023) | Conocimiento geográfico y de distancias en LLMs |
| 01 | Yang et al. (2025) | Benchmark de cognición espacial y efecto del solver |

**Enfoque crítico:** discutir si los LLM tienen capacidad latente para resolver razonamiento espacial multi-hop o si la literatura concluye que requieren motores espaciales externos.

**Advertencia factual:** Yang et al. (2025) aplican un benchmark de **105 preguntas** de opción múltiple, no "105 benchmarks". El mejor modelo sin herramientas obtiene 26/105; con el solver, 74/105.

### 4.3. Geoparsing literario e histórico con incertidumbre temporal

**Foco:** extracción y resolución de referencias geográficas en documentos donde la geografía cambia o es ambigua. Comparar gazetteers históricos con grafos de conocimiento dinámicos (Wikidata).

**Papers del corpus:**

| # | Paper | Rol en el eje |
|---|---|---|
| 06 | Alex et al. (2019) | Edinburgh Geoparser; literatura histórica y contemporánea |
| 14 | Hu et al. (2023) | Survey y comparación de reconocimiento de referencias de ubicación |
| 16 | Gritta et al. (2020) | Taxonomía pragmática de topónimos y evaluación de geoparsing |
| 04 | Hu et al. (2024) | Resolución de topónimos con LLM y geo-knowledge |
| 07 | Ezeani et al. (2023) | Referencias espaciales cualitativas en narrativas |

**Enfoque crítico:** evaluar cómo se manejan la imperfección de los datos históricos, las transliteraciones y la dimensión temporal asociada al desplazamiento de personajes.

**Advertencia factual:** Alex et al. (2019) **no menciona el ejemplo "Basra/Basreh"**. Ese ejemplo pertenece a las instrucciones del profesor y no debe atribuirse al paper. La desambiguación de topónimos es el cuello de botella según Hu et al. (2023), pero el caso concreto debe citarse sin atribución errónea.

### 4.4. Modelamiento y construcción de espacios ficticios o no georreferenciables

**Foco:** propuestas metodológicas para cartografiar mundos literarios, mitológicos o de fantasía sin coordenadas reales. Analizar qué formalismos se usan para posicionar elementos en un plano X,Y a partir de lenguaje puro: razonamiento espacial cualitativo (QSR) y redes de restricciones cuantitativas relativas.

**Papers del corpus:**

| # | Paper | Rol en el eje |
|---|---|---|
| 05 | Louwerse y Benesh (2012) | Evidencia de que el texto codifica la estructura espacial de un mundo ficticio |
| 11 | Piatti, Reuschel y Hurni (2011) | Literary Atlas of Europe; capas de geografía de la ficción |
| 13 | Piatti y Hurni (2011) | Taxonomía real/imaginado/mixto; incertidumbre; *unmappable fiction* |
| 17 | Khojasteh et al. (2026) | YARN; narrativa → eventos → abstracciones → mapeo estructural |
| 15 | Kordjamshidi et al. (2010) | SpRL; formalismo Trajector/Landmark/Indicator |

**Enfoque crítico:** identificar las limitaciones de escalabilidad de los modelos lógicos tradicionales cuando los textos de ficción contienen contradicciones narrativas o información vaga.

**Advertencia factual:** el formalismo **RCC8 no proviene de Louwerse y Benesh (2012)**. Su origen es Randell, Cui y Cohn (1992). Louwerse y Benesh usan LSA y MDS, no RCC.

### 4.5. Matriz comparativa del estado del arte

Tabla obligatoria que sintetiza los papers más relevantes de los cuatro ejes.

Columnas mínimas:

| Autor y año | Enfoque / método principal | Tipo de espacio (real / histórico / ficticio / abstracto) | Entrada de datos | Mecanismo de validación espacial | Limitación principal detectada |
|---|---|---|---|---|---|

Reglas:

- Incluir al menos los papers citados en los cuatro ejes.
- La columna "limitación principal" debe ser específica, no genérica.
- La tabla debe ser coherente con las cifras y métodos descritos en el texto.
- Numerarla como Tabla 4.1 y referenciarla antes de aparecer.

### 4.6. Identificación de la brecha (gap tecnológico)

Redacción conclusiva de **2 a 3 párrafos** que explicite el vacío de conocimiento que justifica el proyecto. El foco debe apuntar a:

> la falta de frameworks unificados que utilicen la flexibilidad de interpretación de los LLM para alimentar una **representación intermedia común**, capaz de conmutar dinámicamente entre la georresolución estándar (lugares reales) y los algoritmos de posicionamiento relativo (lugares ficticios), manteniendo un motor de validación geométrica externo e independiente del modelo de lenguaje.

La brecha debe derivarse de las limitaciones identificadas en 4.1–4.4, no declararse de forma aislada.

---

## 3. Marco teórico — cinco bloques

### 5.1. Modelos de lenguaje de gran escala (LLMs) y NLP

- **Arquitectura Transformer:** codificación, decodificación y mecanismo de atención (query, key, value).
- **Técnicas de interacción y salida:** prompt engineering, few-shot prompting, RAG, JSON Mode y Tool/Function Calling.
- **Fenómenos críticos:** alucinación; naturaleza estocástica; ausencia de verificación interna.

Papers de apoyo: 01, 03, 04, 08, 09, 10. Referencia técnica complementaria: Vaswani et al. (2017).

### 5.2. Extracción de información lingüística

- **NER:** identificación y clasificación de entidades, con énfasis en LOCATION, GPE y FACILITY.
- **Relation Extraction:** tripletas Sujeto-Predicado-Objeto y construcción de grafos.
- **Coreference Resolution:** pronombres, anáforas y adverbios espaciales ("allí", "este lugar", "la ciudad").

Papers de apoyo: 02, 07, 14, 16.

### 5.3. Procesamiento del lenguaje espacial (Spatial NLP)

- **Spatial Role Labeling (SpRL):**
  - *Trajector (focus):* entidad que se desea posicionar.
  - *Landmark (reference):* entidad de referencia.
  - *Spatial Indicator:* preposición o frase que define la relación ("al norte de", "dentro de").
- **Estándares de anotación:** ISO-Space y dataset SpaceEval.

Papers de apoyo: 15 (definición formal), 07 (taxonomía de categorías espaciales), 02 (entidades anidadas).

### 5.4. Razonamiento espacial

- **Razonamiento espacial cualitativo (QSR):** relaciones simbólicas en lugar de coordenadas exactas.
- **Relaciones topológicas y de dirección:** RCC8 (Randell, Cui y Cohn, 1992) y lógicas de dirección cardinal.
- **Multi-hop spatial reasoning e inferencia transitiva:** si A north_of B y B north_of C, entonces A north_of C.
- **Cognición espacial y mapas mentales:** estructuras egocéntricas y alocéntricas; evidencia de Louwerse y Benesh (2012).

Papers de apoyo: 12, 15, 18, 19, 05.

### 5.5. Ciencias de la información geográfica (GIS) y geoparsing

- **Pipeline de georreferenciación:**
  - *Geoparsing:* identificación de expresiones espaciales.
  - *Georesolution:* desambiguación del lugar específico.
  - *Geocoding:* asignación de coordenadas (latitud, longitud).
- **Gazetteers y bases de datos geoespaciales:** OpenStreetMap, GeoNames, Wikidata, Nominatim.
- **Estándares de datos y visualización:** GeoJSON (Features, Geometries, Properties) y principios de los SIG.

Papers de apoyo: 04, 06, 14, 16, 10.

---

## 4. Mapeo de papers a secciones

| # | Paper | 4.1 | 4.2 | 4.3 | 4.4 | 5.1 | 5.2 | 5.3 | 5.4 | 5.5 |
|---|---|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 01 | Yang et al. (2025) | ● | ● | | | ● | | | ● | |
| 02 | Rawsthorne et al. (2023) | ● | | | | | ● | ● | | |
| 03 | Fernando et al. (2026) | ● | | ● | | ● | | | | ● |
| 04 | Hu et al. (2024) | ● | | ● | | ● | | | | ● |
| 05 | Louwerse y Benesh (2012) | | ● | | ● | | | | ● | |
| 06 | Alex et al. (2019) | | | ● | | | | | | ● |
| 07 | Ezeani et al. (2023) | ● | | ● | | | ● | ● | | |
| 08 | Gurnee y Tegmark (2024) | | ● | | | ● | | | ● | |
| 09 | Bhandari et al. (2023) | | ● | | | ● | | | ● | |
| 10 | Luo et al. (2025) | ● | | | | ● | | | | ● |
| 11 | Piatti, Reuschel y Hurni (2011) | | | | ● | | | | | ● |
| 12 | Rizvi et al. (2024) | | ● | | | | | | ● | |
| 13 | Piatti y Hurni (2011) | | | | ● | | | | | ● |
| 14 | Hu et al. (2023) | | | ● | | | ● | | | ● |
| 15 | Kordjamshidi et al. (2010) | | | | ● | | | ● | ● | |
| 16 | Gritta et al. (2020) | | | ● | | | ● | | | ● |
| 17 | Khojasteh et al. (2026) | | | | ● | | | | | |
| 18 | Yamada et al. (2024) | | ● | | | | | | ● | |
| 19 | Fulman et al. (2024) | | ● | | | | | | ● | |

---

## 5. Advertencias factuales que deben respetarse

Estas correcciones deben aplicarse cuando se reescriba el informe; no se aplican retroactivamente sin la retroalimentación del profesor.

| Afirmación a evitar | Corrección |
|---|---|
| "Rawsthorne et al. usan un LLM sobre novelas históricas" | Usan encoders BERT sobre un corpus marítimo francés (Instructiones nautiques) |
| "Ezeani et al. evalúan Llama 2" | Usan reglas, spaCy, EntityRuler y embeddings; no un LLM generativo |
| "Alex et al. mencionan Basra/Basreh" | El paper no contiene ese ejemplo; no atribuirlo |
| "Yang et al. evalúan 105 benchmarks" | Evalúan 105 preguntas de opción múltiple |
| "RCC8 según Louwerse y Benesh" | RCC8 proviene de Randell, Cui y Cohn (1992) |
| "HybridMind / Hybrid Mind / Mental Map Builder" | Unificar como **Hybrid Mind** (arquitectura de Yang et al., 2025) |
| "Yamada et al. (2023), SpatialEval" | Yamada et al. (2024), "Evaluating Spatial Understanding of Large Language Models" |
| "Khojasteh et al., arXiv:2026" | arXiv:2603.29997 |

---

## 6. Lista de verificación de las secciones 4 y 5

- [ ] La sección 4 se organiza en los cuatro ejes y no en un glosario.
- [ ] Cada eje presenta foco, papers, resultados y crítica.
- [ ] La Tabla 4.1 es completa, específica y coherente con el texto.
- [ ] La brecha se deriva de las limitaciones y ocupa 2–3 párrafos.
- [ ] La sección 5 define conceptos, no discute literatura.
- [ ] Los cinco bloques del marco teórico están presentes.
- [ ] RCC8 se atribuye a Randell, Cui y Cohn (1992).
- [ ] No se repiten contenidos entre 4 y 5.
- [ ] Todas las cifras están verificadas contra el paper.
