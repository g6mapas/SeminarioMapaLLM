# Fichas de los papers 01–10

> Cada ficha sigue el formato del inicializador (sección 13). Campo "Relevancia" enfocado en la relación con el proyecto de título.

---

## Paper 01 — Yang et al. (2025)

- **Título y autores:** "Evaluating and enhancing spatial cognition abilities of large language models" — Anran Yang, Cheng Fu, Qingren Jia, Weihua Dong, Mengyu Ma, Hao Chen, Fei Yang, Hui Wu. IJGIS 39(9):2009–2044.
- **Problema:** evaluar la cognición espacial a gran escala de los LLM (landmark/route/survey knowledge); los LLM fallan al sintetizar información espacial fragmentada.
- **Entrada:** prompts textuales few-shot (temp. 0) con conocimiento extraído de un mapa virtual hipotético; 105 preguntas de opción múltiple en 7 categorías de transición de conocimiento.
- **Método:** benchmark 105 preguntas; arquitectura "Hybrid Mind": orquestador LLM + 3 agentes extractores (dirección, distancia, enlaces) + solver lineal de restricciones que construye un "mapa mental cuantitativo" + agente answer con feedback-and-retry.
- **LLM:** GPT-4-turbo, GPT-3.5-turbo, Llama3-70B/8B, Mixtral 8x22B, WizardLM2. Sin fine-tuning, sin RAG.
- **Representación:** mapa cuantitativo con coordenadas calculadas por constraint solver a partir de restricciones cualitativas; mapas SVG.
- **Tipo de espacio:** ficticio/hipotético (mapa virtual).
- **Salida:** respuestas a preguntas de cognición espacial y mapas SVG.
- **Dataset:** benchmark propio (105 preguntas sobre mapa virtual de Kim & Bock 2021, 32 localizaciones).
- **Evaluación:** score global y por categoría; comparación Hybrid Mind vs GPT-4-turbo; análisis cualitativo.
- **Resultados:** GPT-4-turbo 26/105 (<25%); Hybrid Mind 74/105 (70,48%), categoría LR→S de 0 a 11 aciertos; ~20% de fallos de Hybrid Mind por errores básicos irrecoverables del LLM.
- **Limitaciones:** errores básicos del LLM (invertir direcciones, ignorar giros); confusión alocéntrico/egocéntrico; no maneja conocimiento no previsto.
- **Relevancia:** respaldo directo de la arquitectura texto→restricciones→mapa; demuestra que acoplar LLM con componentes deterministas supera al LLM solo por un amplio margen.

---

## Paper 02 — Rawsthorne et al. (2023)

- **Título y autores:** "Automatic Nested Spatial Entity and Spatial Relation Extraction From Text for Knowledge Graph Creation" — H. M. Rawsthorne, N. Abadie, E. Kergosien, C. Duchêne, E. Saux. GeoHumanities '23.
- **Problema:** extraer entidades espaciales anidadas (tipo + nombre) y relaciones espaciales binarias desde texto para poblar grafos de conocimiento geoespaciales.
- **Entrada:** texto francés marítimo (Instructiones nautiques, 101.400 tokens) con nombres geográficos plurilingües.
- **Método:** baseline PURE adaptado a entidades anidadas (pipeline de 2 encoders: entidades + relaciones); ventanas de contexto cruzado W=0–248; 5 ejecuciones por configuración.
- **LLM:** encoders BERT (fr-europeana-cased, multilingual); no generativo.
- **Representación:** etiquetas anidadas (geographic feature / name / geographic name); 19 relaciones binarias (16 direcciones + 3 topológicas); triples RDF según ontología ATLANTIS.
- **Tipo de espacio:** real (marítimo), diseñado para generalizar a histórico/literario/ficticio.
- **Salida:** etiquetas anidadas + relaciones + triples RDF para knowledge graph.
- **Dataset:** ATLANTIS (101.400 tokens, 16.777 entidades, 3.051 relaciones), partición 80/10/10.
- **Evaluación:** P/R/F1 por tarea (entidades, relaciones gold, end-to-end); variación de ventana de contexto; mono vs multilingüe.
- **Resultados:** F1 entidades 92,3 (multilingüe W=200); relaciones gold 64,2 (monolingüe W=0); end-to-end 63,9 (monolingüe W=0).
- **Limitaciones:** pocas instancias por relación; esquema limitado (16 direcciones + 3 topológicas); sin coordenadas; corpus de un solo dominio.
- **Relevancia:** esquema de extracción anidada directamente aplicable para construir el modelo de datos espacial del proyecto (entidades + relaciones del texto).

---

## Paper 03 — Fernando et al. (2025/2026)

- **Título y autores:** "Georeferencing complex relative locality descriptions with large language models" — A. Fernando, S. Ranathunga, K. Stock, R. Prasanna, C. B. Jones. arXiv:2512.14228.
- **Problema:** georreferenciar descripciones de localidad relativas (registros de biodiversidad pre-GPS), que tardan 5–15 min manualmente.
- **Entrada:** descripciones textuales de localidad + país/estado de registros GBIF.
- **Método:** prompting (mejor patrón: Context Manager) + fine-tuning QLoRA de Mistral-7B para predecir coordenadas decimales directamente; fine-tuning por región.
- **LLM:** Mistral-7B base (QLoRA); comparación con Llama2/3-7B, Gemma-7B, GPT-4o/4.1/5.
- **Representación:** coordenadas (lat, lon) punto.
- **Tipo de espacio:** real (registros de biodiversidad).
- **Salida:** coordenadas geográficas por descripción.
- **Dataset:** GBIF: NZ (29.024), USA (29.566), Australia (29.566), México (32.116, español); split 70/15/15.
- **Evaluación:** Accuracy@10km, Accuracy@1km, SAE (distancia Haversine) vs ground truth; baselines GEOLocate y gazetteer-matching.
- **Resultados:** NZ 70,43% @10km / 25,36% @1km; NY ~85%/67%; con 5.000 muestras supera a GEOLocate; fine-tuned Mistral 71% @10km vs GPT-5 59,4%; error correlaciona con longitud de descripción (ρ=−0,19).
- **Limitaciones:** requiere datos locales; transferencia limitada entre países; sin incertidumbre formal en coordenadas.
- **Relevancia:** caso de uso casi idéntico al proyecto (texto narrativo→coordenadas); demuestra ventaja del fine-tuning doméstico sobre GPT propietarios.

---

## Paper 04 — Hu et al. (2024)

- **Título y autores:** "Toponym resolution leveraging lightweight and open-source large language models and geo-knowledge" — X. Hu, J. Kersten, F. Klan, S. M. Farzana. IJGIS 40(3):670–697.
- **Problema:** resolver topónimos ambiguos (≈400 "Victoria Park" en el mundo) con LLM ligeros de bajo costo.
- **Entrada:** topónimo en contexto con etiquetas START/END; entrenamiento LGL (4.291 ejemplos).
- **Método:** fine-tuning LoRA para generar la *referencia administrativa inequívoca* (city/state/country) + geocoding secuencial GeoNames→Nominatim→ArcGIS.
- **LLM:** Mistral 7B, Baichuan2 7B, Llama2 7B/13B/70B, Falcon 7B.
- **Representación:** referencia jerárquica textual → coordenadas/polígonos vía geocoders.
- **Tipo de espacio:** real, incl. histórico (WOTR, CLDW, NCEN).
- **Salida:** topónimo resuelto con coordenadas y atributos geográficos.
- **Dataset:** test: 7 datasets (83.365 topónimos, incl. históricos s. XVII–XIX); train: LGL.
- **Evaluación:** A@161km, Mean Error (km), AUC; comparación con 20 métodos; análisis de sesgo y eficiencia.
- **Resultados:** FT-Mistral 7B: A@161km 0,91 (mejor previo 0,84); ME 211 km vs ~403; sin sesgo de población; 7B en GPU 14 GB (0,3–0,5 s/topónimo).
- **Limitaciones:** genera referencias ficticias plausibles en lugares poco prominentes; dependencia de geocoders; asume detección gold.
- **Relevancia:** precedente directo de "LLM ligero + geo-knowledge"; criterio para separar real vs ficticio (los ficticios no resuelven en gazetteers).

---

## Paper 05 — Louwerse & Benesh (2012)

- **Título y autores:** "Representing Spatial Structure Through Maps and Language: Lord of the Rings Encodes the Spatial Structure of Middle Earth" — M. M. Louwerse, N. Benesh. Cognitive Science 36(8):1556–1569.
- **Problema:** ¿el lenguaje codifica información espacial implícita que permite reconstruir un mapa? Middle Earth aísla fuente lingüística vs perceptual.
- **Entrada:** texto LOTR+Hobbit (629.570 palabras) y 32 nombres de ciudades.
- **Método:** LSA (SVD 300 dims) → cosenos → MDS 2D → regresión bidimensional/Procrustes vs mapa auténtico de Fonstad; estudio humano (lectores vs memorización de mapa).
- **LLM:** ninguno (estadístico clásico LSA/SVD).
- **Representación:** coordenadas relativas en plano 2D.
- **Tipo de espacio:** ficticio (Middle Earth).
- **Salida:** configuración espacial estimada de 32 ciudades.
- **Dataset:** textos LOTR+Hobbit; mapa auténtico del *Atlas of Middle-Earth* (Fonstad, 2001).
- **Evaluación:** correlaciones (r) con Procrustes; pruebas Monte Carlo (1.000 permutaciones).
- **Resultados:** r=0,46 (regresión 2D) y r=0,57 (Procrustes, p<0,001); humanos: texto r=0,78 vs mapa r=0,82; 21–33% de varianza explicada.
- **Limitaciones:** correlaciones moderadas; riesgo de contaminación mapa/percepción; solo ciudades puntuales; método LSA no LLM.
- **Relevancia:** fundamentación empírica de la premisa de la tesis: textos ficticios codifican estructura espacial reconstruible como mapa.

---

## Paper 06 — Alex et al. (2019)

- **Título y autores:** "Geoparsing historical and contemporary literary text set in the City of Edinburgh" — B. Alex, C. Grover, R. Tobin, J. Oberlander. Language Resources and Evaluation.
- **Problema:** georreferenciar topónimos en literatura ambientada en Edimburgo (histórica y contemporánea) para producir mapas interactivos.
- **Entrada:** OCR histórico (OCRED), histórico corregido (CORRECTED), ediciones modernas (MODERN); corpus Palimpsest.
- **Método:** Edinburgh Geoparser simbólico (tokenización→POS→lematización→gazetteer→NER→resolución→georresolución); salida XML con etiquetas PRF (Place, Relationship, Feature).
- **LLM:** ninguno (sistema de reglas + gazetteer).
- **Representación:** lat/lon; anotaciones XML PRF.
- **Tipo de espacio:** real, histórico + contemporáneo (Edimburgo).
- **Salida:** texto anotado con topónimos y coordenadas + mapas interactivos (LitLong).
- **Dataset:** Palimpsest (546 obras, ~1.600 lugares); gold sets OCRED/CORRECTED/MODERN; gazetteer de Edimburgo (10.204 topónimos).
- **Evaluación:** F1 geotagging; accuracy georresolución exacta y A@0,1–5 km; IAA.
- **Resultados:** geotagging F1 0,68–0,82; resolución exacta 65,9–70,3%; dentro de Edimburgo A@1 km 94,6–96,6%, A@5 km 96,1–98,2%; IAA >0,96.
- **Limitaciones:** cobertura del gazetteer; calidad OCR; no resuelve descripciones relativas ("junto a la torre").
- **Relevancia:** pipeline de referencia texto→coordenadas→mapa; brecha de descripciones relativas que los LLM podrían cubrir; criterios de calidad de corpus.

---

## Paper 07 — Ezeani et al. (2023)

- **Título y autores:** "Towards an Extensible Framework for Understanding Spatial Narratives" — I. Ezeani, P. Rayson, I. N. Gregory, C. Haris, A. Cohn, J. Stell, D. Cole et al. (Lancaster, Leeds, Bristol).
- **Problema:** extraer de narrativas información espacial rica más allá del topónimo: preposiciones espaciales, adverbios locativos, distancias, movimiento.
- **Entrada:** CLDW (Lake District contemporáneo, ~1,5M palabras) y HST (historia oral, ~21,5M palabras).
- **Método:** híbrido reglas + spaCy + EntityRuler + regex + recursos léxicos PyMUSAS; 11 tipos de entidades espaciales; anotación BRAT; clasificador STR.
- **LLM:** no generativo (spaCy; embeddings BLOOM + CNN para STR).
- **Representación:** categorías lingüísticas espaciales (PLNAME, GEONOUN, SPPREL, LOCADV, DISTANCE, MOVEMENT, etc.).
- **Tipo de espacio:** real (Lake District, histórico y contemporáneo).
- **Salida:** texto anotado con 11 categorías; tópicos espaciales.
- **Evaluación:** F1 vs gold; transferencia cross-corpus CLDW↔HST.
- **Resultados:** PLNAME F1 90,20 (CLDW) / 72,86 (HST); GEONOUN 85,78/68,33; LOCADV 63,85/57,07; DISTANCE 79,29/68,08.
- **Limitaciones:** degradación cross-dominio; dependencia de gazetteers; aproximación estática.
- **Relevancia:** taxonomía completa de lenguaje espacial a extraer; fuente directa para el diseño del componente extractor del proyecto.

---

## Paper 08 — Gurnee & Tegmark (2024)

- **Título y autores:** "Language Models Represent Space and Time" — W. Gurnee, M. Tegmark. ICLR 2024.
- **Problema:** ¿los LLM forman representaciones internas coherentes de espacio y tiempo a partir de datos no estructurados?
- **Entrada:** tripletas entidad-relación ("Paris is in France").
- **Método:** sondas lineales (regresión ridge) sobre activaciones; neuronas espaciales/temporales; ablación e intervenciones causales.
- **LLM:** Llama-2 (7B/13B/70B), Pythia (160M–6,9B).
- **Representación:** lat/lon y fechas linealmente decodificables.
- **Tipo de espacio:** real + ficticio (art/entertainment).
- **Evaluación:** R² out-of-sample; verificación causal.
- **Resultados:** R² World 0,911, USA 0,864, Historical 0,835, Entertainment 0,885 (70B); NYC 0,359.
- **Limitaciones:** decodificable ≠ usado causalmente siempre; depende de escala del modelo; resolución gruesa.
- **Relevancia:** fundamenta teóricamente que el LLM contiene conocimiento geográfico recuperable, incluso de ficción; justifica hibrivar LLM + gazetteer.

---

## Paper 09 — Bhandari et al. (2023)

- **Título y autores:** "Are Large Language Models Geospatially Knowledgeable?" — P. Bhandari, A. Anastasopoulos, D. Pfoser. ACM SIGSPATIAL 2023.
- **Problema:** cuantificar el conocimiento geográfico de los LLM (distancias y ubicaciones relativas de ciudades).
- **Entrada:** pares de ciudades en prompts zero/few-shot.
- **Método:** prompting; reconstrucción de distancias desde embeddings; MDS para mapas; comparación con Word2Vec/BERT/GPT-2.
- **LLM:** OPT 6,7B/13B, LLaMA 7B/13B, Alpaca 7B.
- **Representación:** embeddings; mapas MDS con escala calibrada.
- **Tipo de espacio:** real (ciudades mundiales >100k; ciudades EEUU).
- **Evaluación:** error km frente a geodesia real; MDS; baselines pre-LLM.
- **Resultados:** LLaMA-13B error ~85% menor que Word2Vec (386 km vs 2.612 km); mapas plausibles localmente pero distorsionados globalmente.
- **Limitaciones:** resolución gruesa; sesgo EEUU/ciudades grandes; no reemplaza gazetteers.
- **Relevancia:** el LLM "recuerda" ubicaciones con error de cientos de km → complementar con GIS/gazetteer exactos.

---

## Paper 10 — Luo et al. (2025)

- **Título y autores:** "GeoJSON Agents: A Multi-Agent LLM Architecture for Geospatial Analysis — Function Calling vs Code Generation" — Luo, Lin, Xu, Wu, Mao, Wang, Feng, Huang, Du. Zhejiang University.
- **Problema:** automatizar análisis espacial complejo desde lenguaje natural; los LLM de propósito general no pueden interactuar directamente con herramientas GIS.
- **Entrada:** instrucciones en lenguaje natural + archivos GeoJSON del usuario.
- **Método:** arquitectura multi-agente Planner–Worker con bucle plan→ejecución→feedback; Worker vía Function Calling (40 APIs) o Code Generation (GeoPandas/Shapely/Matplotlib con auto-depuración ≤5 rondas).
- **LLM:** GPT-4o, qwen-plus, GLM-4.
- **Representación:** GeoJSON como formato universal de entrada y salida.
- **Tipo de espacio:** real (datos abiertos EEUU/Nigeria).
- **Salida:** GeoJSON procesado, CSV, HTML interactivo, PNG (mapas/gráficos).
- **Dataset:** benchmark propio 70 tareas (40 básicas, 20 intermedias, 10 avanzadas) en 6 categorías.
- **Evaluación:** accuracy por nivel; ablación sin Planner; tokens y coste.
- **Resultados:** CodeGen 97,14% vs FC 85,71%; sin Planner 58,57%/45,71%; LLM general solo 48,57%; CG más eficiente en tokens y coste.
- **Limitaciones:** dependencia de LLM cerrados; alucinaciones residuales; benchmark limitado (70 tareas).
- **Relevancia:** arquitectura de referencia para NL→GIS con salida GeoJSON; decide function-calling vs code generation en el pipeline.
