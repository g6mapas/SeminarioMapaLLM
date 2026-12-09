# Análisis de los 20 papers principales — Preparación del Informe de Avance

> Proyecto de título: **Generación de mapas a partir de textos mediante LLMs**
> Documento de trabajo previo a la redacción del informe de avance. Los 19 papers analizados (numeración 02–20 de `02_papers/`) corresponden a la selección documentada en `03_estado_del_arte/Seleccion_20_Papers_Principales.md`. Las fichas individuales están en `01_Fichas_Papers_02_11.md` y `02_Fichas_Papers_12_20.md`.

---

## 1. Resumen ejecutivo

Los 19 papers cubren las etapas de la cadena **texto → información espacial → mapa** y se agrupan en 7 ejes:

| Eje | Papers | Rol en la tesis |
|---|---|---|
| Premisa teórica: el texto codifica espacio | 06 (LOTR), 09 (Gurnee), 10 (Bhandari) | Fundamentan que el lenguaje/narrativa contiene estructura espacial recuperable |
| Extracción de entidades y relaciones espaciales | 03 (Rawsthorne), 15 (Hu survey), 16 (Kordjamshidi SpRL), 08 (Ezeani) | Definen el "qué" y "cómo" estructurar la información espacial del texto |
| Geoparsing y resolución de lugares | 05 (Hu LLM topónimos), 07 (Edinburgh), 17 (Gritta) | Anclaje de lugares reales/históricos a coordenadas |
| Georreferenciado de descripciones relativas | 04 (Fernando) | Traducir "al norte del río X, 10 km" a coordenadas con LLM |
| Razonamiento espacial y evaluación de LLM | 02 (Yang), 13 (SpaRC), 19 (Yamada), 20 (Fulman) | Capacidades y límites de los LLM → justifican arquitectura híbrida |
| Narrativas, mundos ficticios y cartografía | 12 (Atlas Europa), 14 (Piatti & Hurni), 18 (YARN) | Marco para representar y mapear espacios literarios/ficticios |
| LLM + GIS / NL → GIS | 11 (GeoJSON Agents) | Arquitectura operativa para convertir texto en análisis cartográfico |

**Conclusión transversal:** ningún paper resuelve el problema completo. Los LLM solos son débiles en razonamiento espacial (02, 13, 19, 20), pero acoplados con motores deterministas (solver de restricciones, geocoders, gazetteers, reglas) y/o fine-tuning con datos locales (04, 05, 13), superan a los enfoques clásicos. Esto valida la arquitectura híbrida "LLM + motor espacial + validación" del inicializador y define el aporte de la tesis.

---

## 2. Vínculo con las secciones del informe de avance

Secciones del inicializador (sección 18): 1.Introducción, 2.Descripción del problema, 3.Objetivos, 4.Estado del arte, 5.Marco teórico, 6.Propuesta de solución.

| Paper | Estado del arte | Marco teórico | Propuesta de solución | Evaluación |
|---|---|---|---|---|
| 02 Yang | cognición espacial LLM | landmark/route/survey; Mental Map Builder | LLM + constraint solver → mapa mental | benchmark 105 preguntas |
| 03 Rawsthorne | NER espacial anidado, KG | jerarquía feature/name/geographic name | extracción anidada + relaciones para grafo | F1 por tarea |
| 04 Fernando | georreferenciado LLM | spatial indicators | fine-tuning QLoRA → coordenadas | Accuracy@10km/1km, SAE |
| 05 Hu | toponym resolution LLM | resolución en 2 pasos | LLM ligero + geocoding secuencial | A@161km, ME, AUC |
| 06 Louwerse | premisa empírica | LSA/MDS, mapas cognitivos | precedente texto→mapa | correlaciones/Procrustes |
| 07 Alex | geoparsing literario | pipeline simbólico, métricas A@n | criterios de corpus, evaluación | F1, A@1, A@5, IAA |
| 08 Ezeani | NLP espacial narrativo | taxonomía de 11 categorías espaciales | qué tipos de entidades extraer | F1 cross-corpus |
| 09 Gurnee | interpretabilidad geoespacial | por qué el LLM geolocaliza | conocimiento espacial interno | R² out-of-sample |
| 10 Bhandari | conocimiento geográfico LLM | límites de precisión → gazetteer | híbrido LLM+GIS | error medio (km), MDS |
| 11 GeoJSON Agents | agentes GeoAI | multi-agente Planner/Worker | arquitectura NL→GIS con GeoJSON | benchmark 70 tareas, coste |
| 12 Piatti Atlas | cartografía literaria | markers/settings/projected; incertidumbre | enfoque de visualización | — |
| 13 SpaRC/SpaRP | razonamiento espacial LLM | framework 6 propiedades; RCC8 | CoT verificado + QLoRA | exact-match, F1 |
| 14 Piatti & Hurni | mundos ficticios | real/imaginado/mixto; unmappable | — | — |
| 15 Hu survey | LRR survey + benchmark | 4 categorías de métodos | selección de herramienta de detección | P/R/F1 (26 datasets) |
| 16 Kordjamshidi | SpRL fundacional | Trajector/Landmark/Indicator; HSS; RCC8 | esquema de anotación para corpus propio | — |
| 17 Gritta | geoparsing y evaluación | taxonomía pragmática de topónimos | — | protocolo completo (3 métricas) |
| 18 YARN | narrativas con LLM | 4 niveles de abstracción narrativa | descomposición narrativa → abstracciones | accuracy MC |
| 19 Yamada | evaluación espacial LLM | path integration; biases espacial/temporal | evidencia: no depender solo del LLM | accuracy por estructura |
| 20 Fulman | sesgos espaciales | 4 sesgos cognitivos heredados | necesidad de verificación/normalización | diseño de experimentos de sesgo |

---

## 3. Cifras clave y hallazgos citables

> **Precaución:** verificar cada cifra contra el PDF original durante la redacción. `03_estado_del_arte` marcaba varios campos *No especificado*; este análisis los completa con lo leído en los markdown.

- **02 Yang:** GPT-4-turbo solo: 26/105 (<25%) en benchmark de cognición espacial; acoplar LLM + solver de restricciones (Hybrid Mind / "Mental Map Builder") sube a 74/105 (70,48%); categoría de síntesis survey (LR→S) con 0 aciertos en todos los modelos sin herramientas.
- **03 Rawsthorne:** entidades F1 92,3 (BERT multilingüe); relaciones gold 64,2 y end-to-end 63,9 (monolingüe); más contexto cruzado mejora entidades y degrada relaciones.
- **04 Fernando:** fine-tuning QLoRA de Mistral-7B: NZ 70,43% @10km (GEOLocate 45,39%); New York ~85% @10km y ~67% @1km; con solo 5.000 muestras supera a GEOLocate; transferencia entre países requiere datos locales.
- **05 Hu:** FT-Mistral 7B: Accuracy@161km 0,91 vs 0,84 (mejor previo, voting); test sobre 7 datasets públicos incl. históricos (WOTR, CLDW, NCEN); generar *referencia administrativa inequívoca* funciona mejor que pedir coordenadas; geocoders secuenciales corrigen errores.
- **06 Louwerse:** LSA sobre LOTR+Hobbit predice la posición de 32 ciudades del mapa auténtico: r=0,46 (regresión bidimensional) y r=0,57 (Procrustes); humanos: texto r=0,78 vs mapa r=0,82; explica 21–33% de la varianza.
- **07 Alex:** geotagging F1 MODERN 0,75 (0,82 solo Edimburgo); georresolución exacta 65,9–70,3% según calidad de texto; dentro de Edimburgo A@1 km 94,6–96,6% y A@5 km 96,1–98,2%; descripciones relativas ("junto a la torre") no resueltas → brecha que los LLM podrían cubrir.
- **08 Ezeani:** extractor híbrido regex+spaCy: PLNAME F1 90,20 (CLDW) pero 72,86 en historia oral (HST); define 11 tipos de entidades espaciales (PLNAME, GEONOUN, SPPREL, LOCADV, DISTANCE, MOVEMENT…).
- **09 Gurnee:** coordenadas linealmente decodificables: R² 0,911 (World, Llama-2-70B), 0,864 (USA), 0,835 (Historical), 0,885 (entidades ficticias); neuronas dedicadas a espacio y tiempo.
- **10 Bhandari:** LLaMA-13B reduce el error de distancia ~85% vs Word2Vec (386 km vs 2.612 km); mapas MDS plausibles pero distorsionados → el LLM no reemplaza a gazetteers.
- **11 GeoJSON Agents:** CodeGen 97,14% vs Function Calling 85,71% (70 tareas); sin Planner caen a 58,57%/45,71%; código más barato y con menos tokens que function-calling.
- **12 Piatti Atlas:** distinción geografía literaria (tema) vs cartografía literaria (método); categorías markers / settings / projected spaces / function changes; 5 fuentes de incertidumbre.
- **13 SpaRC:** incluso GPT-4 con self-consistency no supera ~60% F1; Llama-2-13B preentrenado ~0,5–1,8 F1; fine-tuning QLoRA con cadenas de CoT verificadas: +7–32 puntos F1; reasoners simbólicos >90%.
- **14 Piatti & Hurni:** continuo realista→transformado→imaginado→contrafactual; concepto de *unmappable fiction* (Stockhammer, 2007); "los mapas son resultados intermedios, no finales".
- **15 Hu survey:** 27 herramientas, 26 datasets, 39.736 referencias locativas; top-5 basados en deep learning (GazPNE2, Flair, nLORE, Stanza); la mayoría tiene alta precisión pero recall bajo; deep learning ~20× más lento.
- **16 Kordjamshidi:** define SpRL: TRAJECTOR, LANDMARK, SPATIAL-INDICATOR, MOTION-INDICATOR, SPATIAL-RELATION; mapeo a RCC8 y direcciones; marco Holistic Spatial Semantics (Zlatev).
- **17 Gritta:** taxonomía pragmática de topónimos (11 tipos); 53% literales vs 47% asociativos en noticias; NCRF++ geotagging F1 88,6 (solo locación); métricas recomendadas: A@161km, ME, AUC; dataset GeoWebNews.
- **18 YARN:** pipeline LLM→unidades de evento→abstracciones (conceptual, evaluativa, arco narrativo, stage)→mapeo estructural; supera al LLM puro en analogías *far* (0,46 vs 0,42); sin abstracción, el mapeo estructural queda bajo random.
- **19 Yamada:** GPT-4 0,29 vs humanos 0,67 en path integration; en grillas cuadradas se acerca (0,69 vs 0,90) pero fracasa en hexagonales (0,05); errores concentrados en vecinos topológicos (sesgo espacial-topológico).
- **20 Fulman:** 87% de accuracy en hechos geográficos directos vs 24% cuando se activan sesgos cognitivos; replica el sesgo jerárquico de Stevens & Coupe (1978), de proximidad, de rotación y de alineación.

---

## 4. Hallazgos transversales para la argumentación del informe

1. **El texto narrativo codifica espacio recuperable.** Desde la evidencia estadística clásica (06) hasta las representaciones internas de LLM (09, 10), es defendible que el lenguaje contiene la estructura espacial del mundo que describe. Es el argumento de fundamentación del problema.

2. **El LLM solo no basta.** Resultados convergentes: 02 (<25%), 13 (límite ~60%), 19 (0,29 vs 0,67 humano), 20 (24% bajo sesgos). Cita obligada en Descripción del problema y Propuesta de solución.

3. **Acoplar el LLM con componentes deterministas funciona:**
   - LLM + solver de restricciones (02): +45 puntos;
   - LLM + geocoders/gazetteers (05): A@161km 0,84→0,91;
   - LLM + fine-tuning QLoRA con datos locales (04, 05, 13);
   - LLM + razonamiento simbólico verificado (13): reasoners >90%;
   - Planner + Worker con GeoJSON (11): 97%.
   Este es el núcleo de la Propuesta de solución y su justificación técnica.

4. **La separación real/ficticio tiene base técnica:**
   - Lo real se ancla con gazetteers/geocoding (05, 07, 17); los lugares ficticios simplemente no resuelven;
   - Lo ficticio se reconstruye con coordenadas relativas desde las relaciones del texto (06, 02) y se clasifica con la taxonomía de Piatti (12, 14);
   - La taxonomía pragmática de topónimos (17) ayuda a descartar menciones asociativas (metonimia, gentilicios) que no deben geolocalizarse.

5. **La representación intermedia debe ser lingüística, no solo de coordenadas.** SpRL (16), las 11 categorías de Ezeani (08) y el esquema anidado de Rawsthorne (03) definen el vocabulario a extraer; GeoJSON (11) es el formato de salida; las restricciones cualitativas (02) son lo que el motor espacial debe resolver.

6. **Brecha identificada = oportunidad de la tesis.** Los enfoques clásicos (07, 08, 15) no usan LLM y no resuelven descripciones relativas/implícitas; los enfoques con LLM (04, 05, 11) no trabajan sobre narrativas literarias/ficticias/históricas. La combinación "LLM sobre narrativa + motor espacial + validación" es el aporte de la tesis.

---

## 5. Recomendaciones para la redacción

- **Estado del arte:** organizar por las 11 líneas del inicializador. Los papers 15, 16 (fundacionales) y 17 (métricas) deben citarse temprano como base; los papers 02, 13, 19, 20 como estado actual de capacidades; 11 como estado del arte en NL→GIS.
- **Marco teórico:** la triada 16 (SpRL) → 03 (entidades/relaciones) → 05 (resolución) da el vocabulario; 06 + 09 + 10 dan la fundamentación de por qué el lenguaje contiene espacio; 12/14 dan el marco de representación de mundos ficticios.
- **Propuesta de solución:** la arquitectura del inicializador se respalda punto a punto: extractor LLM (04, 08, 16), representación estructurada (03, 02), anclaje real vía geocoders (05, 07, 17), coordenadas relativas para ficticio (06, 02), validación (13, 20), salida GeoJSON (11).
- **Evaluación (futuro informe final):** adoptar Accuracy@10km/1km y SAE (04), A@161km/ME/AUC (05, 17), F1 por tarea (03), benchmark jerárquico y por niveles (11), y tests de consistencia/contradicción espacial (02).
- **Citas:** preferir las cifras de la sección 3; verificar contra PDF. Marcar en `03_estado_del_arte` los campos ahora completados.