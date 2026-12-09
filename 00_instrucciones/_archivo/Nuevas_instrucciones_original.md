# Nuevas Instrucciones

Estas nuevas instrucciones tienen **TOTAL PRIORIDAD** sobre las instrucciones iniciales de cómo debería estar estructurado la sección "Estado del Arte" y la sección "Marco Teórico". 

---

# 4. Estado del Arte (Revisión de la Literatura y Soluciones Recientes)

El Estado del Arte no es un glosario de conceptos ni una lista de definiciones teóricas. Debe ser una **discusión crítica, comparativa y organizada** de las investigaciones, frameworks y metodologías publicadas en los últimos años (con especial énfasis en el periodo 2021-2026) que abordan la intersección entre el Procesamiento de Lenguaje Natural (NLP), Modelos de Lenguaje (LLMs) y Ciencias de la Información Geográfica (GIS).

El objetivo de esta sección es mapear cómo otros autores han intentado resolver el problema de mapear textos narrativos, identificar sus aciertos, metodologías de evaluación y, fundamentalmente, sus limitaciones. Deberá estructurarse bajo los siguientes cuatro ejes temáticos de solución:

### 4.1. Frameworks de GeoAI y Mapeo Narrativo Automatizado
Análisis de los sistemas y arquitecturas de software existentes que automatizan la extracción de rutas o geografías a partir de texto no estructurado.
* **Foco del análisis:** Revisar frameworks empíricos recientes. Se debe analizar cómo integran componentes probabilísticos (LLMs) con componentes deterministas (motores simbólicos o GIS) y qué tipos de flujos predominan (Zero-shot, Multi-agent, pipelines basados en RAG o Function Calling).
* **Enfoque crítico:** Evaluar las debilidades de estas arquitecturas integradas al enfrentarse a volúmenes masivos de texto o flujos conversacionales.

### 4.2. Evaluación de LLMs en Razonamiento Espacial y Cognición
Análisis del rendimiento y las limitaciones intrínsecas de los modelos de lenguaje masivos cuando se enfrentan a problemas del espacio físico y lógico.
* **Foco del análisis:** Revisar papers de evaluación cognitiva (como benchmarks tipo StepGame o estudios de capacidades espaciales en LLMs). Se debe contrastar la efectividad de las técnicas de prompting (Chain-of-Thought, Tree-of-Thoughts) aplicadas a la orientación y la geometría.
* **Enfoque crítico:** Discutir las conclusiones de la literatura científica respecto a las alucinaciones espaciales. ¿Tienen los LLMs la capacidad latente de resolver problemas espaciales multi-hop de manera autónoma, o la literatura concluye que requieren motores espaciales externos?

### 4.3. Geoparsing Literario e Histórico con Incertidumbre Temporal
Análisis de cómo la comunidad científica aborda la extracción y resolución de referencias geográficas en documentos complejos donde la geografía cambia o es ambigua.
* **Foco del análisis:** Revisar casos de estudio aplicados a corpus históricos o novelas ambientadas en ciudades reales (ej. proyectos de geoparsing histórico o desambiguación de topónimos como "Basreh or Basra?"). Analizar el uso de Gazetteers históricos frente a Grafos de Conocimiento dinámicos (Wikidata).
* **Enfoque crítico:** Evaluar cómo los enfoques actuales manejan la imperfección de los datos históricos, las transliteraciones y la dimensión temporal asociada al desplazamiento de personajes.

### 4.4. Modelamiento y Construcción de Espacios Ficticios o No Georreferenciables
Análisis de las propuestas metodológicas para cartografiar mundos literarios, mitológicos o de fantasía que carecen de coordenadas en el mundo real.
* **Foco del análisis:** Revisar investigaciones pioneras orientadas a la geografía de la ficción (ej. estudios cuantitativos sobre la estructura espacial de "El Señor de los Anillos" o visualización de narrativas ficticias). Analizar qué formalismos (como el Razonamiento Spatial Cualitativo o redes de restricciones cuantitativas relativas) se han propuesto para posicionar elementos en un plano X,Y a partir de lenguaje puro.
* **Enfoque crítico:** Identificar las limitaciones de escalabilidad de los modelos lógicos tradicionales cuando los textos de ficción contienen contradicciones narrativas o información vaga.

### 4.5. Matriz Comparativa del Estado del Arte
Síntesis tabular obligatoria que condense los hallazgos de los papers más relevantes estudiados en las secciones anteriores:

| Autor y Año | Enfoque / Método Principal | Tipo de Espacio (Real/Ficticio/Histórico) | Entrada de Datos (Textos) | Mecanismo de Validación Espacial | Limitación Principal Detectada |
| :--- | :--- | :--- | :--- | :--- | :--- |
| *Ej: XY (2024)* | RAG + GIS | Real e Histórico | Relatos de viajes | Filtros simbólicos externos | No maneja coordenadas relativas para mundos ficticios. |
| *Ej: Autores (2023)* | Grafos cualitativos relacionales | Ficticio | Novelas de fantasía | Red de satisfacción de restricciones | Escala deficientemente con textos largos o ambiguos. |

### 4.6. Identificación de la Brecha (Gap Tecnológico)
Redacción conclusiva de 2 a 3 párrafos que explicite el vacío de conocimiento que justifica este proyecto de título. El foco debe apuntar a la falta de frameworks unificados que utilicen la flexibilidad de interpretación de los LLMs para alimentar una **representación intermedia común**, la cual sea capaz de conmutar dinámicamente entre la georresolución estándar (lugares reales) y algoritmos de posicionamiento relativo (lugares ficticios), manteniendo un motor de validación geométrica externo e independiente del modelo de lenguaje.

---

# 5. Marco Teórico (Bases Conceptuales y Tecnológicas)

El Marco Teórico expone los conceptos, definiciones, algoritmos y tecnologías fundamentales que sirven de cimiento para el desarrollo del proyecto. Su rol es puramente explicativo y conceptual, definiendo de forma matemática, lógica o técnica el "cómo funciona" cada componente aislado del pipeline. 

Debe estructurarse en los siguientes bloques conceptuales:

### 5.1. Modelos de Lenguaje de Gran Escala (LLMs) y NLP
Definición técnica de las bases de la computación lingüística necesarias para la interpretación del texto fuente.
* **La Arquitectura Transformer:** Conceptos clave de codificación, decodificación y el mecanismo de atención (Attention Mechanism).
* **Técnicas de Interacción y Salida:** Definición de Prompt Engineering, Few-shot prompting, RAG (Retrieval-Augmented Generation) y los mecanismos para forzar salidas estructuradas (JSON Mode y Tool/Function Calling).
* **Fenómenos Críticos:** Explicación técnica de las limitaciones intrínsecas de los modelos, específicamente el fenómeno de la alucinación (generación de contenido plausible pero fácticamente falso).

### 5.2. Extracción de Información Lingüística (Information Extraction)
Conceptos fundamentales del procesamiento de lenguaje natural tradicional necesarios para descomponer una oración en datos estructurados.
* **Named Entity Recognition (NER):** Definición del proceso de identificación y clasificación de entidades (especialmente entidades de tipo LOCATION, GPE y FACILITY).
* **Relation Extraction (RE):** Concepto y formalización de la extracción de tripletas conceptuales (Sujeto, Predicado, Objeto) para la construcción de grafos.
* **Coreference Resolution:** Definición de los mecanismos lógicos para resolver dependencias lingüísticas y anáforas (asociar pronombres o adverbios como "allí", "este lugar", "la ciudad" con su entidad correspondiente).

### 5.3. Procesamiento del Lenguaje Espacial (Spatial NLP)
Modelos teóricos que permiten traducir la gramática humana en estructuras de datos con significado geométrico o geográfico.
* **Spatial Role Labeling (SpRL):** Definición detallada del formalismo para etiquetar roles espaciales en el texto. Explicación matemática y conceptual de sus componentes esenciales:
  - *Trajector (Focus):* La entidad que se desea posicionar.
  - *Landmark (Reference):* La entidad de referencia respecto a la cual se posiciona el Trajector.
  - *Spatial Indicator:* La preposición o frase que define la relación espacial (ej: "al norte de", "dentro de").
* **Estándares de Anotación:** Breve mención a esquemas de codificación como ISO-Space o el dataset SpaceEval.

### 5.4. Razonamiento Espacial (Spatial Reasoning)
Bases matemáticas y lógicas que gobiernan la inferencia de nuevas relaciones geométricas y la consistencia espacial sin recurrir a mapas visuales.
* **Razonamiento Espacial Cualitativo (QSR):** Modelado del espacio basado en relaciones cualitativas en lugar de coordenadas numéricas exactas.
* **Relaciones Topológicas y de Dirección:** Explicación de los modelos de conexión de regiones (como el Region Connection Calculus - RCC8) y lógicas de dirección cardinal (Norte, Sur, Este, Oeste).
* **Multi-hop Spatial Reasoning e Inferencia Transitiva:** Formalización lógica de la transitividad espacial (ej: si $A \text{ north\_of } B$ y $B \text{ north\_of } C \implies A \text{ north\_of } C$).
* **Cognición Espacial y Mapas Mentales:** Conceptos de la psicología cognitiva sobre cómo los humanos estructuran el espacio en sus mentes a partir de descripciones verbales.

### 5.5. Ciencias de la Información Geográfica (GIS) y Geoparsing
Conceptos de ingeniería cartográfica y geoespacial requeridos para la materialización del mapa final.
* **El Pipeline de Georreferenciación:** Distinción teórica estricta entre:
  - *Geoparsing:* Identificación de expresiones lingüísticas espaciales en textos.
  - *Georesolution:* Desambiguación del lugar geográfico específico al que se refiere el texto dentro de un contexto.
  - *Geocoding:* Asignación de coordenadas numéricas exactas (Latitud, Longitud) a un lugar resuelto.
* **Gazetteers y Bases de Datos Geoespaciales:** Funcionamiento de índices de nombres geográficos y grafos de conocimiento públicos (OpenStreetMap, GeoNames, Wikidata, Nominatim).
* **Estándares de Datos y Visualización:** Definición del estándar GeoJSON (Features, Geometries, Properties) como formato de intercambio de datos espaciales y principios de funcionamiento de Sistemas de Información Geográfica (GIS).
