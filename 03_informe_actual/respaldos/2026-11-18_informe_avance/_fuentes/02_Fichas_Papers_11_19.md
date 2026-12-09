# Fichas de los papers 11–19

> Cada ficha sigue el formato del inicializador (sección 13). Campo "Relevancia" enfocado en la relación con el proyecto de título.

---

## Paper 11 — Piatti, Reuschel, Hurni (2011)

- **Título y autores:** "A Literary Atlas of Europe — Analysing the Geography of Fiction with an Interactive Mapping and Visualisation System" — B. Piatti, A. K. Reuschel, L. Hurni. ETH Zurich / Göttingen / Praha.
- **Problema:** mapear la dimensión espacial de la ficción literaria de forma interactiva y sistemática, superando mapas estáticos impresos.
- **Entrada:** lecturas formalizadas de ~200 textos literarios por expertos literarios (autor, título, género, nacionalidad, localizaciones, espacios proyectados, grado de correspondencia con lo real).
- **Método:** atlas interactivo web con base de datos; mapas bajo demanda; superficies de densidad; comparación lado a lado; leyenda interactiva; cambio animado entre setting ↔ projected space.
- **LLM:** ninguno (GIS/cartográfico).
- **Representación:** coordenadas geográficas sobre OSM/mapas históricos; símbolos: grises (markers), violeta (projected spaces), rojos (settings); intensidad = grado de correspondencia ficción-real.
- **Tipo de espacio:** real (Praga, Frisia del Norte, Lucerna/Gotardo) con espacios transformados/ficticios.
- **Salida:** mapas interactivos individuales y comparativos; superficies de densidad estadística.
- **Dataset:** ~200 textos literarios europeos en 3 regiones modelo.
- **Evaluación:** cualitativa (expertos literarios y cartógrafos).
- **Resultados:** prototipo funcional validado conceptualmente; no hay métricas cuantitativas.
- **Limitaciones:** extracción manual por expertos; subjetividad; 5 fuentes de incertidumbre identificadas; escalabilidad limitada.
- **Relevancia:** precedente directo del proyecto; categorías markers/settings/projected spaces; distinción geografía literaria vs cartografía literaria; 5 fuentes de incertidumbre.

---

## Paper 12 — Rizvi, Zhu, Gurevych (2024)

- **Título y autores:** "SpaRC and SpaRP: Spatial Reasoning Characterization and Path Generation for Understanding Spatial Reasoning Capability of Large Language Models" — M. I. H. Rizvi, X. Zhu, I. Gurevych. ACL 2024.
- **Problema:** evaluar integralmente la capacidad de LLMs para razonamiento espacial (relaciones y composiciones); identificar deficiencias y proponer formas de mejorar.
- **Entrada:** textos sintéticos con descripciones de relaciones espaciales (contextos pares h,r,t + preguntas de composición).
- **Método:** SpaRC (framework de 6 propiedades espaciales: Point/Extended Objects × Relation Incomplete/Complete × Quantitative Specified/Unspecified → 8 combinaciones); SpaRP (razonamiento CoT verbalizado + verificación con reasoners simbólicos); fine-tuning QLoRA sobre Llama-2-13B/70B.
- **LLM:** Llama-2-13B/70B (preentrenados + fine-tuneados QLoRA), GPT-4.
- **Representación:** tuplas (head, relation, tail) en 2D; RCC8 (topología), direcciones relativas/absolutas/reloj, distancias cualitativas/cuantitativas.
- **Tipo de espacio:** abstracto/sintético (entidades genéricas).
- **Salida:** relación espacial predicha + cadena de razonamiento.
- **Dataset:** SpaRP-S-PS1 (SPARTUN), PS2 (StepGame), PS3/PS4 (PO/EO); total original ~56.000 contextos + ~160.000 preguntas.
- **Evaluación:** exact-match accuracy; F1 macro; correlación Pearson num_hop.
- **Resultados:** todos los LLMs con desempeño bajo; Llama-2-70B preentrenado F1 22–26; GPT-4 (SC=20) F1 28–60; fine-tuning +7–32 puntos (13B), +7–13 puntos (70B); reasoners simbólicos >90% F1.
- **Limitaciones:** datasets sintéticos; propiedades en aislamiento; reasoners simbólicos heredan limitaciones.
- **Relevancia:** demuestra que los LLM necesitan fine-tuning para razonamiento espacial; taxonomía SpaRC útil para priorizar relaciones a extraer.

---

## Paper 13 — Piatti & Hurni (2011)

- **Título y autores:** "Cartographies of Fictional Worlds" — B. Piatti, L. Hurni. The Cartographic Journal 48(4).
- **Problema:** presentar y contextualizar el estado de la cartografía literaria; identificar desafíos teóricos y metodológicos para mapear mundos ficticios.
- **Entrada:** textos literarios narrativos con contenido espacial referencial.
- **Método:** marco interdisciplinario teoría literaria + cartografía/GIS; compila contribuciones sobre mapeo individual, superficies de densidad, cartografía digital, simbología, ambigüedad e incertidumbre.
- **LLM:** ninguno (GIS y humanidades digitales).
- **Representación:** capas cartográficas múltiples; símbolos; superficies de densidad; barra temporal; propuesta de "mapas morfados".
- **Tipo de espacio:** mixto (Berlin transformado, Middle-earth inventado, Praga alterada).
- **Salida:** mapas, discusión teórica sobre qué es mapeable vs unmappable.
- **Dataset:** compilación de múltiples proyectos (Literary Atlas of Europe, Mapping the Lakes, Middle-earth, World Atlas of Crime Fiction).
- **Evaluación:** cualitativa y teórica.
- **Resultados:** no cuantitativos; contribuciones cualitativas: categorías de espacio ficcional, fuentes de incertidumbre, argumento GIS como única tecnología capaz de manejar esta complejidad.
- **Limitaciones:** discursivo/editorial; subjetividad del análisis literario; mapas como "resultados intermedios".
- **Relevancia:** continuo de espacialidad ficcional (realista→transformado→imaginado→contrafactual); concepto *unmappable fiction*; "los mapas son generadores de ideas, no productos finales".

---

## Paper 14 — Hu et al. (2023)

- **Título y autores:** "Location Reference Recognition from Texts: A Survey and Comparison" — X. Hu, Z. Zhou, H. Li, Y. Hu, F. Gu, J. Kersten, H. Fan, F. Klan. ACM Computing Surveys 56(5).
- **Problema:** revisión comprehensiva y comparación experimental de enfoques para reconocimiento de referencias de ubicación en textos (27 herramientas, 26 datasets).
- **Entrada:** textos no estructurados: redes sociales, noticias, artículos, blogs, archivos históricos.
- **Método:** revisión sistemática + evaluación experimental de 4 categorías: reglas, gazetteer matching, aprendizaje estadístico (CRF, BiLSTM-CRF, Transformer-based: BERT, Flair, spaCy), híbridos.
- **LLM:** no usa LLMs generativos; evalúa encoders Transformer (BERT, Flair, spaCy, Stanza).
- **Representación:** secuencias etiquetadas (B-LOC, I-LOC) en BIO tagging; post-proceso geocodificación.
- **Tipo de espacio:** real (todos los textos referencian lugares reales).
- **Salida:** referencias de ubicación marcadas en el texto; post-proceso a coordenadas.
- **Dataset:** 26 datasets (3 formales, 23 informales); 39.736 referencias de ubicación.
- **Evaluación:** P/R/F1 por tipo de texto, categoría de lugar, forma de referencia; eficiencia computacional.
- **Resultados:** top-5 deep learning (GazPNE2, Flair, nLORE, Stanza); mayoría con precision >0,7 pero recall bajo; deep learning ~20× más lento que reglas; votación > herramienta individual.
- **Limitaciones:** no evalúa geocodificación; pocos textos literarios/históricos; datasets mayormente unidades administrativas gruesas.
- **Relevancia:** survey más completo para la etapa 1 del pipeline (reconocimiento de referencias de ubicación); identifica gap claro en textos literarios/narrativos.

---

## Paper 15 — Kordjamshidi, Van Otterlo, Moens (2010)

- **Título y autores:** "Spatial Role Labeling: Task Definition and Annotation Scheme" — P. Kordjamshidi, M. Van Otterlo, M.-F. Moens. KU Leuven.
- **Problema:** definir formalmente la tarea de "spatial role labeling" y proponer un esquema de anotación independiente del idioma que cubra relaciones espaciales estáticas y dinámicas.
- **Entrada:** oraciones en inglés (simples y complejas: descripciones de rutas, escenas secuenciales, declaraciones locativas).
- **Método:** marco de anotación basado en Holistic Spatial Semantics (HSS, Zlatev); 5 componentes: TRAJECTOR, LANDMARK, SPATIAL-INDICATOR, MOTION-INDICATOR, SPATIAL-RELATION; mapeo a RCC8 y direcciones.
- **LLM:** ninguno (marco de anotación pre-dating).
- **Representación:** etiquetas XML sobre texto tokenizado; mapeo a RCC8 (8 relaciones topológicas), direcciones relativas/absolutas, distancias cualitativas/cuantitativas; 3 frames of reference (intrínseco, relativo, absoluto).
- **Tipo de espacio:** general (independiente del dominio).
- **Salida:** documento anotado como ground truth para entrenamiento de modelos.
- **Evaluación:** consistencia del esquema y cobertura de descripciones simples y complejas (sin resultados experimentales de ML).
- **Resultados:** no hay resultados cuantitativos; demostración cualitativa de cobertura.
- **Limitaciones:** no presenta corpus terminado; mapeo lingüístico→RCC8 "no siempre es claro"; ambigüedad en anotación.
- **Relevancia:** define el framework teórico fundamental para la extracción de información espacial del texto; distinción trajector/landmark/indicator es directamente aplicable.

---

## Paper 16 — Gritta, Pilehvar, Collier (2020)

- **Título y autores:** "A pragmatic guide to geoparsing evaluation" — M. Gritta, M. T. Pilehvar, N. Collier. University of Cambridge.
- **Problema:** falta un marco estandarizado para evaluar geoparsing; definiciones inconsistentes de topónimos; métricas incompatibles.
- **Entrada:** textos de noticias (200 artículos multilingües).
- **Método:** taxonomía pragmática de topónimos (11 tipos); revisión de métricas; dataset GeoWebNews; tagger NCRF++ con GloVe + dependencias sintácticas.
- **LLM:** no usa LLM generativo; evalúa NCRF++, spaCy, Google Cloud NLP, Stanford NER, Edinburgh Geoparser.
- **Representación:** coordenadas geográficas; clasificación pragmática de topónimos.
- **Tipo de espacio:** real (noticias sobre ubicaciones reales).
- **Salida:** topónimos clasificados (literal vs asociativo) + coordenadas.
- **Dataset:** GeoWebNews (200 artículos, 2.720 topónimos anotados); recomendaciones WikToR, LGL, GeoVirus, TR-NEWS.
- **Evaluación:** F-Score geotagging; A@161km, ME, AUC geocoding; test McNemar y Wilcoxon.
- **Resultados:** NCRF++ geotagging F1 88,6 (solo "Location"); F1 77,6 (con taxonomy literal+associative); Google Cloud NLP F1 83,2; IAA 96–97.
- **Limitaciones:** dataset limitado (200 artículos); data augmentation no mejoró; ~8% de topónimos requiere fuentes fuera de GeoNames.
- **Relevancia:** taxonomía literal vs asociativo (53% vs 47% en noticias) directamente aplicable a decidir qué geolocalizar; métricas recomendadas para el proyecto; gap en textos literarios.

---

## Paper 17 — Khojasteh et al. (2026)

- **Título y autores:** "Enhancing Structural Mapping with LLM-derived Abstractions for Analogical Reasoning in Narratives (YARN)" — M. Khojasteh, Y. Jiang, S. De Giorgis, F. van Harmelen, F. Ilievski. Vrije Universiteit Amsterdam / USC. arXiv 2026.
- **Problema:** razonamiento analógico entre estructuras narrativas; los LLM fallan en analogías *far* (similares estructuralmente, distintas superficialmente).
- **Entrada:** pares de historias narrativas completas.
- **Método:** YARN (3 fases): (1) Unit Extraction (LLM → unidades de evento); (2) Unit Abstraction (4 niveles: conceptual, evaluativa, arco narrativo, stage); (3) Mapping (similitud coseno enriquecida con constraints de abstracciones + greedy).
- **LLM:** Qwen3-8B, Llama-3.1-8B (few-shot + CoT); vLLM para inferencia.
- **Representación:** eventos textuales + abstracciones jerárquicas (4 niveles); embeddings de frases (all-MiniLM-L6-v2).
- **Tipo de espacio:** ficticio/narrativo (historias inventadas, proverbios).
- **Salida:** selección del target más análogo al base story; puntuación de similitud estructural.
- **Dataset:** StoryAnalogy-MCQ (360 preguntas MCQ) y ARN (1.096 pares, categorías near/far).
- **Evaluación:** accuracy; comparación de variantes sin/con abstracciones.
- **Resultados:** YARN supera a LLM puro en far analogies (0,46 vs 0,42 Llama); sin abstracción el mapeo queda bajo random (0,17); abstracción conceptual más efectiva.
- **Limitaciones:** embeddings capturan superficie, no causalidad; LLMs inconsistentes por granularidad; benchmarks con atajos.
- **Relevancia:** pipeline narrativa→eventos→abstracciones es modelo paradigmático para procesar textos del proyecto; la taxonomía de abstracciones es transferible a información espacial.

---

## Paper 18 — Yamada et al. (2024)

- **Título y autores:** "Evaluating Spatial Understanding of Large Language Models" — Y. Yamada, Y. Bao, A. K. Lampinen, J. Kasai, I. Yildirim. Yale / TTI Chicago. TMLR 2024.
- **Problema:** ¿pueden los LLM construir representaciones de estructuras espaciales a partir de texto secuencial?
- **Entrada:** instrucciones de navegación paso a paso sobre grillas sintéticas (cuadrada, hexagonal, triangular, ring, árbol).
- **Método:** task de "path integration": secuencia de movimientos → predicción del siguiente objeto; modos local (paso a paso) y global (mapa completo); zero-shot exclusivamente.
- **LLM:** GPT-3.5-turbo, GPT-4, Llama2-7B/13B/70B, CodeLlama-34B.
- **Representación:** descripción textual secuencial de movimientos; estructura latente en las transiciones.
- **Tipo de espacio:** artificial/sintético (grillas geométricas).
- **Salida:** nombre del objeto predicho en la siguiente posición.
- **Dataset:** sintéticamente generado; 6.100 predicciones; 18 participantes humanos (80 prompts).
- **Evaluación:** accuracy exacta; regresión logística; análisis de errores (distancia espacial vs temporal).
- **Resultados:** humanos 0,67; GPT-4 0,29; square 0,90/0,69; hexagon 0,41/0,05; ring 0,78/0,22; Llama2-7B/13B ~0.
- **Limitaciones:** solo zero-shot; estructuras simples; sesgo WEIRD en humanos.
- **Relevancia:** demuestra comprensión espacial parcial pero limitada de LLMs; bias espacial-topológico (errores en vecinos cercanos); justifica no depender del LLM solo.

---

## Paper 19 — Fulman, Memduhoglu, Zipf (2024)

- **Título y autores:** "Evidence for Systematic Bias in the Spatial Memory of Large Language Models" — N. Fulman, A. Memduhoglu, A. Zipf. Heidelberg University / Harran University / HeiGIT. ECIR 2024.
- **Problema:** ¿los LLMs heredan sesgos cognitivos humanos de percepción espacial en su razonamiento geográfico?
- **Entrada:** preguntas directas sobre relaciones geográficas entre ciudades reales (40 preguntas: 10 por tipo de sesgo × 4-6 por condición).
- **Método:** diseño inspirado en psicología cognitiva: preguntas desafiantes (donde el sesgo se activa) vs control; 10 repeticiones por pregunta; modo zero-shot.
- **LLM:** GPT-3.5, GPT-4, Gemini 1.0 Pro, Llama-2.
- **Representación:** conocimiento geográfico implícito del LLM (sin herramientas externas).
- **Tipo de espacio:** real (ciudades del mundo).
- **Salida:** dirección intercardinal o ciudad más cercana más al oeste.
- **Evaluación:** accuracy por pregunta y tipo de sesgo.
- **Resultados:** 87% sin sesgos vs 24% con sesgos; GPT-4 mejor en jerárquico (75% total); bias de proximidad: 0% en caso Philadelphia/New Haven; bias de rotación: 10%; bias de alineación: 0%.
- **Limitaciones:** muestra pequeña (40 preguntas); no determina fuente de sesgos; workshop paper.
- **Relevancia:** los LLMs heredan distorsiones sistemáticas de percepción espacial; justifica componente de verificación/normalización en el pipeline; "conocimiento factual correcto" ≠ "representación no distorsionada".
