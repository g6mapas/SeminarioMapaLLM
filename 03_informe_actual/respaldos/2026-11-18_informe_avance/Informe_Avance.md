

**GENERACIÓN DE MAPAS A PARTIR DE TEXTOS MEDIANTE MODELOS DE LENGUAJE DE GRAN ESCALA**

**ELISEO GUARDA CORTÉS**

**PROFESOR GUÍA: IGNACIO ARAYA ZAMORANO**

**PROFESOR CORREFERENTE: WENCESLAO PALMA MUÑOZ**

**Proyecto de Título**  
**Ingeniería Civil Informática**  
**Septiembre 2026**

# **RESUMEN** {#resumen}

Los textos narrativos, literarios e históricos contienen información espacial no estructurada que los sistemas de información geográfica no pueden aprovechar directamente. Los modelos de lenguaje de gran escala (LLMs) han hecho viable automatizar su extracción, aunque presentan limitaciones severas en razonamiento espacial compuesto. Este proyecto desarrolla un sistema híbrido LLM-determinista que transforma textos con información espacial en representaciones cartográficas coherentes de espacios reales y ficticios. La propuesta define un pipeline de cinco fases: extracción de entidades y relaciones espaciales mediante LLM con salida JSON estructurada, clasificación de los lugares, anclaje espacial determinista (geocodificación para lugares reales y coordenadas relativas mediante solver de restricciones para ficticios), validación de coherencia espacial y generación de la cartografía en GeoJSON.

**Palabras clave:** modelos de lenguaje de gran escala; LLM; razonamiento espacial; geoparsing; mapas mentales; GeoJSON; información geográfica.

# **ABSTRACT** {#abstract}

Narrative, literary, and historical texts contain unstructured spatial information that geographic information systems cannot directly exploit. Large language models (LLMs) have made automating their extraction feasible, although they show severe limitations in compositional spatial reasoning. This project develops a hybrid LLM-deterministic system that transforms texts containing spatial information into coherent cartographic representations of real and fictional spaces. The proposal defines a five-phase pipeline: extraction of spatial entities and relations through an LLM with structured JSON output, classification of places, deterministic spatial anchoring (geocoding for real places and relative coordinates via a constraint solver for fictional ones), spatial coherence validation, and GeoJSON cartography generation.

**Keywords:** large language models; LLM; spatial reasoning; geoparsing; mental maps; GeoJSON; geographic information.

# **ÍNDICE GENERAL** {#índice-general}

[RESUMEN](#resumen)	i

[ABSTRACT](#abstract)	i

[ÍNDICE GENERAL](#índice-general)	ii

[1\. INTRODUCCIÓN	1](#1.-introducción)

[2\. DESCRIPCIÓN DEL PROBLEMA	3](#2.-descripción-del-problema)

[2.1. Información espacial en lenguaje natural	3](#2.1.-información-espacial-en-lenguaje-natural)

[2.2. Información explícita e implícita	3](#2.2.-información-explícita-e-implícita)

[2.3. Lugares reales y ficticios	4](#2.3.-lugares-reales-y-ficticios)

[2.4. Rutas y movimiento	4](#2.4.-rutas-y-movimiento)

[2.5. Ambigüedad y necesidad de coherencia espacial	4](#2.5.-ambigüedad-y-necesidad-de-coherencia-espacial)

[2.6. Limitaciones de los LLMs para razonamiento espacial	5](#2.6.-limitaciones-de-los-llms-para-razonamiento-espacial)

[2.7. Síntesis del problema	5](#2.7.-síntesis-del-problema)

[3\. OBJETIVOS	6](#3.-objetivos)

[3.1. Objetivo general	6](#3.1.-objetivo-general)

[3.2. Objetivos específicos	6](#3.2.-objetivos-específicos)

[4\. ESTADO DEL ARTE	7](#4.-estado-del-arte)

[4.1. Frameworks de GeoAI y Mapeo Narrativo Automatizado	7](#4.1.-frameworks-de-geoai-y-mapeo-narrativo-automatizado)

[4.2. Evaluación de LLMs en Razonamiento Espacial y Cognición	8](#4.2.-evaluación-de-llms-en-razonamiento-espacial-y-cognición)

[4.3. Geoparsing Literario e Histórico con Incertidumbre Temporal	9](#4.3.-geoparsing-literario-e-histórico-con-incertidumbre-temporal)

[4.4. Modelamiento y Construcción de Espacios Ficticios o No Georreferenciables	10](#4.4.-modelamiento-y-construcción-de-espacios-ficticios-o-no-georreferenciables)

[4.5. Matriz comparativa del estado del arte	11](#4.5.-matriz-comparativa-del-estado-del-arte)

[4.6. Identificación de la brecha (gap tecnológico)	11](#4.6.-identificación-de-la-brecha-\(gap-tecnológico\))

[5\. MARCO TEÓRICO	13](#5.-marco-teórico)

[5.1. Modelos de Lenguaje de Gran Escala (LLMs) y NLP	13](#5.1.-modelos-de-lenguaje-de-gran-escala-\(llms\)-y-nlp)

[5.2. Extracción de Información Lingüística (Information Extraction)	14](#5.2.-extracción-de-información-lingüística-\(information-extraction\))

[5.3. Procesamiento del Lenguaje Espacial (Spatial NLP)	14](#5.3.-procesamiento-del-lenguaje-espacial-\(spatial-nlp\))

[5.4. Razonamiento Espacial (Spatial Reasoning)	15](#5.4.-razonamiento-espacial-\(spatial-reasoning\))

[5.5. Ciencias de la Información Geográfica (GIS) y Geoparsing	16](#5.5.-ciencias-de-la-información-geográfica-\(gis\)-y-geoparsing)

[6\. PROPUESTA DE SOLUCIÓN	17](#6.-propuesta-de-solución)

[6.1. Visión general	17](#6.1.-visión-general)

[6.2. Fase 1: Extracción de información espacial	17](#6.2.-fase-1:-extracción-de-información-espacial)

[6.3. Fase 2: Clasificación de lugares	18](#6.3.-fase-2:-clasificación-de-lugares)

[6.4. Fase 3: Anclaje espacial determinista	18](#6.4.-fase-3:-anclaje-espacial-determinista)

[6.5. Fase 4: Validación de coherencia espacial	19](#6.5.-fase-4:-validación-de-coherencia-espacial)

[6.6. Fase 5: Generación de la representación cartográfica	19](#6.6.-fase-5:-generación-de-la-representación-cartográfica)

[6.7. Limitaciones y alcance	19](#6.7.-limitaciones-y-alcance)

[7\. USO DE HERRAMIENTAS DE IA	20](#7.-uso-de-herramientas-de-ia)

[7.1. Rol de las herramientas IA: asistente, no autoridad	20](#7.1.-rol-de-las-herramientas-ia:-asistente,-no-autoridad)

[7.2. Herramientas utilizadas y propósito	20](#7.2.-herramientas-utilizadas-y-propósito)

[7.3. Compromiso de integridad académica	21](#7.3.-compromiso-de-integridad-académica)

[REFERENCIAS	22](#referencias)

# **1\. INTRODUCCIÓN** {#1.-introducción}

Los textos escritos constituyen una de las principales fuentes de conocimiento espacial acumulado por la humanidad. Crónicas históricas, novelas, guías de viaje y registros científicos contienen descripciones de ubicaciones, distancias, direcciones, rutas y relaciones topológicas entre elementos del espacio. Sin embargo, esta información se presenta de forma no estructurada, lo que impide su utilización directa por sistemas de información geográfica (GIS) o herramientas cartográficas. Transformar lenguaje natural en representaciones espaciales estructuradas capaces de generar mapas coherentes constituye un desafío interdisciplinario que intersecta la lingüística computacional, la geoinformática y la inteligencia artificial generativa.

Este problema ha sido abordado desde múltiples perspectivas. En lingüística computacional, el geoparsing ha desarrollado técnicas para detectar y resolver referencias geográficas en texto, desde enfoques basados en reglas hasta modelos neuronales (Hu et al., 2023; Gritta et al., 2020). En cartografía literaria, se ha explorado cómo representar espacios reales y ficticios mencionados en obras narrativas, identificando categorías de espacialidad ficcional y fuentes de incertidumbre inherentes al proceso (Piatti et al., 2011; Piatti y Hurni, 2011). En psicología cognitiva, se ha establecido que los humanos construyen mapas mentales a partir de descripciones verbales (Louwerse y Benesh, 2012).

La irrupción de los modelos de lenguaje de gran escala (LLMs) ha generado una oportunidad tecnológica sin precedentes. Los LLMs codifican internamente representaciones de espacio geográfico linealmente decodificables (Gurnee y Tegmark, 2024), poseen conocimiento de distancias relativas entre ubicaciones (Bhandari et al., 2023\) y pueden acoplarse con motores deterministas para construir representaciones espaciales cuantitativas (Yang et al., 2025). No obstante, la evidencia también muestra limitaciones significativas en razonamiento espacial compuesto (Rizvi et al., 2024\) y sesgos espaciales sistemáticos heredados de la percepción humana (Fulman et al., 2024), lo que descarta depender únicamente de estos modelos para tareas cartográficas.

Estas limitaciones señalan la necesidad de arquitecturas híbridas que integren la capacidad de comprensión lingüística de los LLMs con componentes deterministas: solvers de restricciones para construir mapas mentales (Yang et al., 2025), LLMs ligeros fine-tuneados combinados con geocodificadores secuenciales (Hu et al., 2024), y arquitecturas multi-agente con salida GeoJSON (Luo et al., 2025). El presente proyecto de título se sitúa en esta línea: se estudia y desarrolla un sistema que transforma textos con información espacial en representaciones cartográficas coherentes, distinguiendo espacios reales, georreferenciables mediante gazetteers, de espacios ficticios, reconstruibles mediante coordenadas relativas.

La relevancia del problema trasciende el ámbito académico: la digitalización de colecciones históricas, los datos de biodiversidad con descripciones de localidad pre-GPS (Fernando et al., 2026\) y la automatización de análisis geoespacial (Luo et al., 2025\) son dominios con aplicaciones directas. El presente informe de avance presenta el estado del arte, el marco teórico y la propuesta de solución del proyecto, a partir de una revisión organizada de la literatura especializada de los últimos años.

# **2\. DESCRIPCIÓN DEL PROBLEMA** {#2.-descripción-del-problema}

## **2.1. Información espacial en lenguaje natural** {#2.1.-información-espacial-en-lenguaje-natural}

Los textos contienen información espacial en múltiples formas: menciones explícitas de lugares mediante topónimos, descripciones de relaciones espaciales entre entidades, indicaciones de movimiento y rutas, estimaciones de distancias cualitativas, y referencias contextuales que permiten inferir ubicaciones. Esta información se presenta de manera dispersa, ambigua y no estructurada, lo que impide su utilización directa por sistemas cartográficos.

Considérese el siguiente ejemplo: "El castillo estaba al norte del río. Al este del castillo había un bosque. El protagonista atravesó el bosque y llegó a una aldea." Para convertir este fragmento en un mapa, es necesario identificar las entidades espaciales (castillo, río, bosque, aldea), las relaciones espaciales entre ellas (norte, este), el movimiento del protagonista (atravesó, llegó), y sintetizar esta información en una representación coherente con posiciones calculables.

La dificultad aumenta cuando aparecen elementos como distancias numéricas o cualitativas, direcciones cardinales y relativas, relaciones topológicas complejas, secuencias de viaje con múltiples etapas, referencias ambiguas o coreferencias, información espacial implícita que debe inferirse, lugares ficticios sin coordenadas reales, topónimos históricos con nombres obsoletos, contradicciones entre referencias, y relaciones temporales asociadas a desplazamientos (Ezeani et al., 2023).

## **2.2. Información explícita e implícita** {#2.2.-información-explícita-e-implícita}

Una distinción fundamental para el problema es la que separa la información espacial explícita de la implícita. La información explícita se presenta directamente en el texto mediante expresiones como "París está al norte de Lyon" o "viajó 200 kilómetros hacia el sur". Este tipo de información puede ser extraída con mayor facilidad mediante técnicas de reconocimiento de entidades y extracción de relaciones (Rawsthorne et al., 2023; Kordjamshidi et al., 2010).

La información implícita, por el contrario, requiere inferencia. Ejemplos incluyen "continuó hacia donde se ocultaba el sol" (que implica dirección oeste), menciones que implican proximidad espacial sin declararla explícitamente, y relaciones que se deducen por transitividad cuando se conocen múltiples pares de relaciones. Diferenciar ambos tipos es esencial para evaluar la confiabilidad del sistema, ya que la información inferida puede contener errores de razonamiento que la información explícita no presenta (Yang et al., 2025; Yamada et al., 2024).

## **2.3. Lugares reales y ficticios** {#2.3.-lugares-reales-y-ficticios}

El problema se complejiza al considerar que los textos referencian tanto lugares reales como ficticios. Los lugares reales pueden georreferenciarse mediante gazetteers y geocodificadores que asocian topónimos con coordenadas geográficas. Herramientas como GeoNames, Nominatim y OpenStreetMap permiten resolver referencias a ubicaciones existentes, aunque enfrentan dificultades con topónimos ambiguos (aproximadamente 400 "Victoria Park" en el mundo), nombres históricos obsoletos y transliteraciones variantes (Gritta et al., 2020; Hu et al., 2024; Alex et al., 2019).

Los lugares ficticios, por su parte, no poseen coordenadas reales. Su representación espacial debe construirse a partir de las relaciones descritas en el texto: si "el castillo está al norte del río" y "el bosque está al este del castillo", es posible asignar coordenadas relativas. Estudios empíricos han demostrado que las frecuencias de co-ocurrencia léxica en novelas codifican la estructura espacial de mundos ficticios de manera recuperable (Louwerse y Benesh, 2012), lo que fundamenta la viabilidad de este enfoque.

La distinción entre ambos tipos de espacio tiene implicaciones arquitectónicas directas: el sistema debe utilizar geocodificación para lugares reales y construcción de coordenadas relativas para lugares ficticios, manteniendo una representación espacial intermedia común que permita generar mapas a partir de ambos (Louwerse y Benesh, 2012; Piatti y Hurni, 2011).

## **2.4. Rutas y movimiento** {#2.4.-rutas-y-movimiento}

Los textos narrativos describen frecuentemente desplazamientos a través del espacio: secuencias de lugares visitados, direcciones de viaje, puntos de decisión y llegadas. La extracción de esta información de ruta es especialmente relevante para textos históricos y literarios, donde la trayectoria de un personaje o un evento constituye una dimensión espacial fundamental.

La cadena texto→ruta→mapa implica identificar origen, destino, secuencia de lugares intermedios, direcciones y distancias de cada tramo, y modos de desplazamiento. Estudios recientes han demostrado la viabilidad de extraer rutas narrativas mediante arquitecturas híbridas LLM-simbólicas (Yang et al., 2025), aunque la evaluación de la precisión de rutas reconstruidas sigue siendo un desafío metodológico (Yamada et al., 2024).

## **2.5. Ambigüedad y necesidad de coherencia espacial** {#2.5.-ambigüedad-y-necesidad-de-coherencia-espacial}

La ambigüedad es inherente al uso del lenguaje natural para describir espacio. Los topónimos son ambiguos por naturaleza (múltiples lugares comparten el mismo nombre), las descripciones relativas dependen de un punto de referencia que puede no estar explícitamente declarado, y la vaguedad del lenguaje ("cerca", "al norte", "junto a") introduce incertidumbre en las relaciones extraídas.

Además, las relaciones espaciales extraídas deben ser coherentes entre sí. Un sistema que determina que A está al norte de B, B al norte de C, y C al norte de A genera una contradicción que debe ser detectada y resuelta. La validación de coherencia espacial-relaciones incompatibles, posiciones imposibles, rutas inconsistentes, entidades duplicadas-es un componente necesario que no puede delegarse exclusivamente al LLM, ya que los modelos presentan sesgos espaciales sistemáticos que comprometen la fiabilidad de su razonamiento (Fulman et al., 2024; Yamada et al., 2024).

## **2.6. Limitaciones de los LLMs para razonamiento espacial** {#2.6.-limitaciones-de-los-llms-para-razonamiento-espacial}

Evidencia reciente ha demostrado que los LLMs, a pesar de poseer conocimiento geográfico codificable (Gurnee y Tegmark, 2024; Bhandari et al., 2023), presentan limitaciones significativas para tareas de razonamiento espacial. En benchmarks de cognición espacial, el mejor modelo evaluado (GPT-4-turbo) alcanzó menos del 25% de aciertos (Yang et al., 2025). En razonamiento de relaciones espaciales compuestas, incluso GPT-4 con autoconsistencia no supera el 60% de F1 (Rizvi et al., 2024). En tareas de integración de trayectoria, GPT-4 alcanza una accuracy de 0,29 frente a 0,67 de humanos (Yamada et al., 2024). Y cuando se activan sesgos cognitivos, la accuracy cae dramáticamente de 87% a 24% (Fulman et al., 2024).

Estos resultados convergentes indican que un sistema robusto no puede depender exclusivamente del LLM para razonamiento espacial. La literatura sugiere que las arquitecturas más efectivas combinan el LLM (como intérprete del lenguaje) con motores deterministas (para cálculos geométricos, validación de restricciones y geocodificación) (Yang et al., 2025; Rizvi et al., 2024; Luo et al., 2025).

## **2.7. Síntesis del problema** {#2.7.-síntesis-del-problema}

El problema central puede formularse de la siguiente manera: transformar lenguaje natural que contiene información espacial explícita e implícita en una representación espacial estructurada que permita reconstruir y visualizar un espacio coherente, distinguiendo entre lugares reales (georreferenciables) y ficticios (reconstruibles mediante coordenadas relativas), y utilizando arquitecturas híbridas que mitiguen las limitaciones de los LLMs en razonamiento espacial.

# **3\. OBJETIVOS** {#3.-objetivos}

## **3.1. Objetivo general** {#3.1.-objetivo-general}

Desarrollar un sistema basado en modelos de lenguaje de gran escala capaz de extraer y estructurar información espacial contenida en textos narrativos, literarios e históricos para generar representaciones cartográficas coherentes de espacios geográficos reales y ficticios.

## **3.2. Objetivos específicos** {#3.2.-objetivos-específicos}

1. Confeccionar el estado del arte y el marco teórico del proyecto a partir de una investigación de la literatura especializada en procesamiento de lenguaje natural, modelos de lenguaje de gran escala, extracción de información espacial y razonamiento espacial.  
2. Implementar la propuesta de solución definida, que combina un modelo de lenguaje de gran escala como intérprete del lenguaje con componentes deterministas de geocodificación, construcción de coordenadas relativas para espacios ficticios, validación de coherencia espacial y generación de representaciones cartográficas en formato GeoJSON.  
3. Validar el sistema mediante la comparación y el análisis de los resultados obtenidos frente a referencias pertinentes, evaluando la exactitud, la coherencia y la utilidad cartográfica de las representaciones generadas para espacios reales y ficticios.

# **4\. ESTADO DEL ARTE** {#4.-estado-del-arte}

Esta sección presenta una discusión crítica, comparativa y organizada de las investigaciones, frameworks y metodologías publicadas en los últimos años (con énfasis en el periodo 2021-2026) que abordan la intersección entre el procesamiento de lenguaje natural (NLP), los modelos de lenguaje de gran escala (LLMs) y las ciencias de la información geográfica (GIS). El objetivo es mapear cómo otros autores han intentado resolver el problema de mapear textos narrativos, identificar sus aciertos y metodologías de evaluación y, fundamentalmente, sus limitaciones. La sección se estructura en cuatro ejes temáticos y concluye con una matriz comparativa y la identificación de la brecha tecnológica.

## **4.1. Frameworks de GeoAI y Mapeo Narrativo Automatizado** {#4.1.-frameworks-de-geoai-y-mapeo-narrativo-automatizado}

Este eje analiza los sistemas y arquitecturas de software existentes que automatizan la extracción de rutas o geografías a partir de texto no estructurado, prestando especial atención a cómo integran componentes probabilísticos (LLMs) con componentes deterministas (motores simbólicos o GIS).

Una de las propuestas más recientes y representativas es el sistema NaR (Karabatis et al., 2025), un framework neuro-simbólico diseñado para extraer conocimiento geográfico de relatos de viaje. NaR combina un LLM encargado de la comprensión del lenguaje con componentes simbólicos de ordenación de eventos y georresolución basada en gazetteers, empleando Retrieval-Augmented Generation (RAG) para anclar las entidades detectadas. Su arquitectura demuestra que el acoplamiento entre un LLM generativo y un motor determinista externo permite reconstruir itinerarios históricos con control sobre la exactitud de las coordenadas asignadas.

En la misma línea de integración LLM-sistema externo, Yang et al. (2025) proponen HybridMind, un marco que combina el LLM con un solver de restricciones para reconstruir mapas a partir de descripciones verbales de mundos virtuales. La salida del LLM, una descripción estructurada de entidades y relaciones, es traducida a restricciones numéricas que el solver posiciona de manera geométricamente consistente. Este enfoque sustituye el razonamiento espacial del modelo por un motor matemático verificable, y constituye una referencia directa para la construcción de espacios ficticios.

Alternativamente, Luo et al. (2025) presentan un framework multi-agente en el que un agente "planner" descompone la petición del usuario en subtareas y agentes "worker" ejecutan operaciones sobre datos geoespaciales (por ejemplo, consultas a servicios GIS) mediante generación de código y Function Calling. La salida se entrega en GeoJSON, lo que materializa la idea de un pipeline orientado a interoperabilidad cartográfica. Sin embargo, la dependencia de LLMs cerrados y el costo de invocación limitan su escalabilidad a volúmenes masivos o flujos conversacionales prolongados.

En el plano empírico, Ezeani et al. (2023) construyen un corpus híbrido de rutas a partir de guías de viaje y evalúan modelos como LLama 2 para la extracción de datos de ruta, mientras que Rawsthorne et al. (2023) proponen un pipeline basado en LLMs para extraer narrativas espaciales de novelas históricas. Finalmente, Fernando et al. (2026) aplican fine-tuning con QLoRA sobre Mistral-7B para geocodificar descripciones de localidad en datos de biodiversidad pre-GPS (por ejemplo, "estación Navegantes en la desembocadura del Río de la Plata"), alcanzando errores de cientos de metros. Este último trabajo evidencia que el fine-tuning eficiente es una alternativa válida a la generación zero-shot cuando el dominio está acotado y existen datos de entrenamiento geográficamente anclados.

Pese a estos avances, el análisis crítico de los frameworks existentes revela debilidades comunes: el rendimiento se degrada frente a volúmenes masivos de texto, los flujos conversacionales prolongados acumulan errores de mantenimiento de estado, y ninguna de las propuestas unifica en una misma representación intermedia la georresolución de lugares reales y el posicionamiento relativo de espacios no georreferenciables.

## **4.2. Evaluación de LLMs en Razonamiento Espacial y Cognición** {#4.2.-evaluación-de-llms-en-razonamiento-espacial-y-cognición}

Este eje analiza el rendimiento y las limitaciones intrínsecas de los LLMs cuando se enfrentan a problemas del espacio físico y lógico, contrastando la efectividad de las técnicas de prompting aplicadas a la orientación y la geometría.

Los benchmarks de evaluación cognitiva son contundentes respecto a las dificultades del razonamiento espacial autónomo. Rizvi et al. (2024) presentan los benchmarks SpaRC y SpaRP, que evalúan el razonamiento espacial compuesto a nivel conjunto de oraciones: incluso GPT-4 con autoconsistencia alcanza un F1 inferior al 60% en relaciones que exigen inferencia transitiva multi-hop, y los modelos muestran una fuerte capacidad de razonamiento individual pero una degradación abrupta al componer operaciones. De manera complementaria, Yang et al. (2025) evalúan 105 benchmarks de razonamiento espacial (tomando como referencia trabajos anteriores como el conjunto Spatial-R1) y reportan que el mejor modelo basado en prompting alcanza menos del 25% de aciertos, muy por debajo de los requerimientos mínimos para tareas cartográficas.

Los estudios de cognición espacial comparan además a los LLMs con humanos. Yamada et al. (2024) evalúan la integración de trayectoria (path integration) en GPT-4, obteniendo una accuracy de 0,29 frente a 0,67 de los participantes humanos; el análisis de errores muestra que el modelo se orienta en la dirección correcta en el tramo final pero pierde precisión en la acumulación de desplazamientos. Fulman et al. (2024) demuestran que los LLMs heredan sesgos espaciales de la percepción humana (como el sesgo de alineamiento vertical), y que técnicas de prompting como Chain-of-Thought (CoT) pueden \*activar\* estos sesgos: la exactitud cae de 87% a 24% cuando se inducen sesgos cognitivos contextuales.

Frente a esta evidencia, dos estudios analizan la capacidad latente de los modelos. Gurnee y Tegmark (2024) muestran que los LLMs desarrollan representaciones lineales internas del mundo, incluyendo un sistema de coordenadas geográficas decodificable a partir de las capas intermedias de la red en tareas de entidades del mundo. Bhandari et al. (2023) confirman que los modelos poseen conocimiento de distancias relativas entre ubicaciones, comparable al de humanos. No obstante, el consenso de la literatura es que esta capacidad latente no se traduce en razonamiento espacial multi-hop fiable: las técnicas de prompting (CoT, ToT) mejoran marginalmente el desempeño pero no resuelven la composición de relaciones. La conclusión unánime es que los LLMs (a) sí detectan el contexto espacial y la co-ocurrencia de entidades (Louwerse y Benesh, 2012), (b) codifican información de distancia "a vuelo de pájaro", pero (c) no pueden integrar de forma robusta la geometría compuesta necesaria para dibujar un mapa, por lo que requieren motores espaciales externos.

## **4.3. Geoparsing Literario e Histórico con Incertidumbre Temporal** {#4.3.-geoparsing-literario-e-histórico-con-incertidumbre-temporal}

Este eje analiza cómo la comunidad científica aborda la extracción y resolución de referencias geográficas en documentos complejos donde la geografía cambia o es ambigua, incluyendo corpus históricos y novelas ambientadas en ciudades reales.

La línea de investigación histórica tiene un hito en el trabajo de Alex et al. (2019), quienes desarrollan el Edinburgh Geoparser y lo aplican al corpus "Edinburgh's Evolution" (textos históricos sobre la ciudad escocesa, 1820-1920). El sistema enfrenta el problema clásico de desambiguación de topónimos ("Basra" frente a su transliteración histórica "Basreh") y combina reconocimiento de entidades con resolución contra gazetteers históricos. El trabajo afronta la imperfección de los datos del pasado: nombres obsoletos, ortografía variable y la ausencia de un contexto geográfico contemporáneo.

La revisión de Hu et al. (2023) sistematiza los avances en geoparsing neuronal y posiciona la desambiguación de topónimos como el cuello de botella del pipeline. Hu et al. (2024) proponen posteriormente un enfoque con LLM ligero fine-tuneado (pruning \+ LoRA) combinado con geocodificación secuencial, que reduce el costo de la resolución de referencias geográficas en textos de noticias sin sacrificar exactitud. Gritta et al. (2020), por su parte, alertan sobre los límites de los gazetteers (existen aproximadamente 400 lugares llamados "Victoria Park" en el mundo) y la necesidad de medidas de evaluación estandarizadas y robustas al desorden inherente del texto web.

El análisis crítico muestra que los gazetteers estáticos resuelven bien la georreferencia estable, pero fallan ante la dimensión temporal: el desplazamiento de personajes a lo largo de una narrativa histórica implica que una misma entidad puede referirse a ocupaciones territoriales distintas en momentos diferentes. Los grafos de conocimiento dinámicos como Wikidata ofrecen una alternativa que incorpora propiedades temporales, pero incrementan la complejidad de mantenimiento. En síntesis, la literatura aún no resuelve de manera integral la incertidumbre temporal asociada a los desplazamientos (Ezeani et al., 2023\) ni la transliteración de topónimos históricos.

## **4.4. Modelamiento y Construcción de Espacios Ficticios o No Georreferenciables** {#4.4.-modelamiento-y-construcción-de-espacios-ficticios-o-no-georreferenciables}

Este eje examina las propuestas metodológicas para cartografiar mundos literarios, mitológicos o de fantasía que carecen de coordenadas en el mundo real.

La pregunta de si es posible reconstruir la geometría de un mundo ficticio solo a partir del texto tiene respuesta afirmativa desde la lingüística de corpus. Louwerse y Benesh (2012) demuestran que las frecuencias de co-ocurrencia léxica en novelas como "El Señor de los Anillos" codifican la estructura espacial del mundo (la posición relativa de ciudades y regiones) de manera recuperable mediante análisis de correspondencias, correlacionando moderadamente con mapas auténticos de los mundos. Este hallazgo constituye el fundamento empírico de los enfoques basados en lenguaje estadístico para espacios ficticios.

En el plano metodológico, Piatti et al. (2011) sientan las bases de un GIS literario (proyecto "A Literary Atlas of Europe"), proponiendo una tipología que distingue el espacio geográfico real, el espacio proyectado por la narrativa y los elementos ficticios injertados en él. Piatti y Hurni (2011) profundizan en la cartografía de la ficción y sistematizan las fuentes de ambigüedad (estética, posicional e interpretativa) que dificultan la asignación de coordenadas. Más recientemente, Khojasteh et al. (2026) presentan YARN, un framework que abstrae eventos y personajes de historias ficticias en grafos y evalúa el mapeo de estructuras narrativas, aunque sin generar coordenadas cuantitativas.

Desde la perspectiva de los formalismos de posicionamiento, dos familias se utilizan para convertir lenguaje puro en un plano X,Y: el razonamiento espacial cualitativo (QSR), que modela relaciones simbólicas como las del álgebra de regiones RCC (Louwerse y Benesh, 2012; Kordjamshidi et al., 2010), y las redes de restricciones cuantitativas relativas, que fijan distancias y direcciones relativas entre pares de entidades y resuelven el sistema mediante un solver de satisfacción de restricciones (Yang et al., 2025). La crítica a estos modelos lógicos tradicionales es su limitada escalabilidad: cuando la ficción contiene contradicciones narrativas, información vaga ("cerca de") o topografías parcialmente definidas, los sistemas de restricciones pueden volverse infactibles o producir soluciones arbitrarias, y la literatura no ofrece todavía un mecanismo robusto de relajación guiada por el texto.

## **4.5. Matriz comparativa del estado del arte** {#4.5.-matriz-comparativa-del-estado-del-arte}

La Tabla 4.1 resume comparativamente los hallazgos de los papers más relevantes estudiados en los ejes anteriores, en función de su enfoque, el tipo de espacio tratado, su entrada de datos, su mecanismo de validación espacial y su limitación principal.

**Tabla 4.1. Matriz comparativa del estado del arte**

| Autor y Año | Enfoque / Método Principal | Tipo de Espacio | Entrada de Datos (Textos) | Mecanismo de Validación Espacial | Limitación Principal Detectada |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Karabatis et al. (2025) | Neuro-simbólico: LLM \+ RAG \+ razonamiento simbólico | Real e histórico | Relatos de viaje | Ordenación de eventos y georresolución con gazetteers | Requiere gazetteers externos; dominio acotado |
| Yang et al. (2025) | LLM \+ solver de restricciones (HybridMind) | Ficticio | Descripciones verbales de mundos virtuales | Solver lineal de restricciones | Errores del LLM irrecoverables |
| Luo et al. (2025) | Multi-agente Planner-Worker con Function Calling | Real | Instrucciones NL \+ datos geoespaciales | APIs GIS y cómputo espacial determinista | Alucinaciones residuales; LLMs cerrados |
| Hu et al. (2024) | LLM ligero (LoRA) \+ geocodificación secuencial | Real e histórico | Topónimos en contexto (noticias) | Gazetteers (GeoNames, Nominatim) | No maneja coordenadas relativas para ficticios |
| Ezeani et al. (2023) | Corpus de rutas \+ extracción con LLMs | Real | Guías de viaje | Comparación contra corpus anotado | Exactitud limitada en rutas complejas |
| Fernando et al. (2026) | Fine-tuning QLoRA Mistral-7B | Real | Descripciones de localidad en biodiversidad | Coordenadas geográficas \+ error a 10 km | Requiere datos locales de entrenamiento |
| Alex et al. (2019) | Pipeline simbólico (Edinburgh Geoparser) | Real e histórico | Textos históricos con OCR | Gazetteer histórico \+ desambiguación | No resuelve descripciones relativas |
| Louwerse y Benesh (2012) | LSA / co-ocurrencia léxica \+ MDS | Ficticio | Novelas (El Señor de los Anillos) | Correlación contra mapas auténticos | Correlaciones moderadas; método pre-LLM |
| Rizvi et al. (2024) | CoT \+ reasoners simbólicos (SpaRC/SpaRP) | Abstracto | Textos sintéticos de relaciones espaciales | Verificación simbólica de inferencias | Razonamiento multi-hop débil en LLMs |
| Yamada et al. (2024) | Integración de trayectoria zero-shot | Artificial | Instrucciones de navegación | Predicción de posición vs. ground truth | Accuracy 0,29 frente a 0,67 humano |

## **4.6. Identificación de la brecha (gap tecnológico)** {#4.6.-identificación-de-la-brecha-(gap-tecnológico)}

La revisión previa evidencia que, si bien existen frameworks exitosos para dominios específicos, cada solución resuelve un subproblema de manera aislada. Los sistemas de geoparsing histórico (Alex et al., 2019; Hu et al., 2024\) anclan lugares reales pero no ofrecen mecanismos para posicionar espacios ficticios; las propuestas basadas en solvers de restricciones (Yang et al., 2025\) construyen geometrías internamente coherentes pero dependen de la calidad del LLM; y los frameworks agentivos (Luo et al., 2025\) integran GIS pero no contemplan la incertidumbre temporal ni la ambigüedad de los corpus históricos. Ninguno de ellos comparte una representación intermedia única que permita conmutar, dentro del mismo pipeline, entre la georresolución estándar de lugares reales y el posicionamiento relativo de espacios no georreferenciables.

La brecha identificada es, por tanto, la ausencia de frameworks unificados que utilicen la flexibilidad de interpretación de los LLMs para alimentar una representación espacial intermedia común, capaz de conmutar dinámicamente entre ambos modos de posicionamiento y validada por un motor geométrico externo e independiente del modelo de lenguaje. Esta carencia es especialmente relevante en escenarios híbridos, donde un texto combina lugares reales con elementos ficticios o históricamente ambiguos.

Este proyecto de título se justifica precisamente en esa brecha: el desarrollo de un sistema que materialice una representación espacial única (entidades, relaciones, rutas, distancias y temporalidad), utilice al LLM únicamente como intérprete del lenguaje, realice la georresolución de lugares reales mediante gazetteers y la construcción de coordenadas relativas para espacios ficticios, y delegue la validación de coherencia espacial a un motor determinista que detecte y resuelva contradicciones con independencia del modelo generativo.

# **5\. MARCO TEÓRICO** {#5.-marco-teórico}

El marco teórico expone las bases conceptuales, definiciones, algoritmos y tecnologías que sirven de cimiento para el desarrollo del proyecto. Su rol es puramente explicativo y conceptual: precisa cómo funciona cada componente aislado del pipeline. Se estructura en cinco bloques: modelos de lenguaje de gran escala y NLP, extracción de información lingüística, procesamiento del lenguaje espacial, razonamiento espacial, y ciencias de la información geográfica y geoparsing.

## **5.1. Modelos de Lenguaje de Gran Escala (LLMs) y NLP** {#5.1.-modelos-de-lenguaje-de-gran-escala-(llms)-y-nlp}

La arquitectura Transformer constituye la base de los LLMs modernos. Codifica el texto mediante capas de autoatención (self-attention) que ponderan la relevancia de cada token respecto a los demás en la misma secuencia, lo que permite capturar dependencias de largo alcance sin la degradación de las redes recurrentes. El mecanismo de atención calcula, para cada token, una combinación ponderada de valores de contexto (query, key, value), de modo que el modelo asigna pesos mayores a los elementos relevantes para la predicción de cada posición. Los modelos pueden ser solo de codificador (encoder), solo de decodificador (decoder) o codificador-decodificador, según la tarea; los LLMs generativos modernos emplean por lo general arquitecturas de solo decodificador entrenadas con el objetivo de predicción del siguiente token.

La interacción con estos modelos se materializa a través del prompt, el texto de entrada que condiciona la generación. El prompt engineering sistematiza la formulación de instrucciones para mejorar la calidad de las respuestas. El few-shot prompting incorpora ejemplos anotados en el prompt para inducir el comportamiento deseado sin modificar los pesos del modelo. La generación aumentada por recuperación (RAG, por sus siglas en inglés) combina el LLM con un índice de documentos externo: primero se recuperan fragmentos relevantes de una base de conocimientos y luego se incorporan al contexto para que la respuesta se fundamente en ellos, reduciendo la dependencia exclusiva de los parámetros internos.

Para garantizar salidas procesables por sistemas externos, los LLMs han incorporado mecanismos de formato estructurado. El modo JSON fuerza la salida a un esquema JSON definido, asegurando que la información generada pueda ser parseada sin ambigüedad. Las técnicas de Function Calling (o llamada a herramientas) permiten que el modelo solicite la ejecución de funciones deterministas externas (por ejemplo, una consulta a una API de geocodificación) y utilice su resultado como argumento de la siguiente generación; de esta forma, operaciones numéricas, geométricas o de búsqueda se delegan a componentes confiables.

El fenómeno crítico de esta tecnología es la alucinación: la generación de contenido fluido y plausible pero fácticamente falso o no verificado. La alucinación se origina en la naturaleza estocástica de la predicción de tokens y en la ausencia de una conexión directa entre el modelo y el mundo; no existe devolución interna de error respecto a la veracidad de lo generado. Para aplicaciones geoespaciales, la alucinación en coordenadas, distancias o relaciones impacta directamente la exactitud del mapa resultante, por lo que su mitigación exige componentes de validación externos.

## **5.2. Extracción de Información Lingüística (Information Extraction)** {#5.2.-extracción-de-información-lingüística-(information-extraction)}

La extracción de información lingüística descompone una oración en datos estructurados mediante tres mecanismos complementarios.

El reconocimiento de entidades nombradas (NER) identifica y clasifica las menciones de entidades en el texto en categorías predefinidas. Para el dominio espacial interesan las categorías LOCATION (ubicaciones genéricas: río, bosque, valle), GPE (entidades político-administrativas: países, ciudades, regiones) y FACILITY (instituciones o construcciones: castillo, estación, universidad). En textos narrativos, el NER debe además distinguir menciones que constituyen apelativos cotidianos ("la ciudad", "el castillo") de topónimos propios, problema que se aborda con modelos entrenados sobre corpus anotados combinados con diccionarios de entidades.

La extracción de relaciones (RE) formaliza las conexiones semánticas entre entidades mediante tripletas del tipo Sujeto-Predicado-Objeto. Por ejemplo, de la oración "el castillo está al norte del río" se deriva la tripleta (castillo, norte\_de, río). La construcción de grafos de conocimiento a partir de estas tripletas permite representar la estructura descriptiva completa del texto. En el dominio espacial, los predicados relevantes corresponden a relaciones direccionales, topológicas y de distancia.

La resolución de coreferencias restablece las dependencias lingüísticas entre una mención y sus referentes previos: identificadores pronominales ("él", "ella"), defícticos y adverbios espaciales ("allí", "este lugar", "la ciudad"). Su incorporación al pipeline asegura que todas las menciones de una misma entidad espacial confluyan en un único nodo de la representación, evitando duplicaciones y relaciones inconsistentes (Louwerse y Benesh, 2012).

## **5.3. Procesamiento del Lenguaje Espacial (Spatial NLP)** {#5.3.-procesamiento-del-lenguaje-espacial-(spatial-nlp)}

El procesamiento del lenguaje espacial traduce la gramática humana en estructuras de datos con significado geométrico o geográfico, a través del etiquetado de roles espaciales (SpRL, por sus siglas en inglés).

El formalismo SpRL define tres componentes esenciales:

* Trajector (focus): la entidad que se desea posicionar. Es el elemento cuyo lugar en el espacio se establece mediante la expresión lingüística.  
* Landmark (reference): la entidad de referencia respecto a la cual se posiciona el Trajector. Puede ser un lugar real, otra entidad del texto o un sistema de referencia implícito.  
* Spatial indicator: la preposición, frase u operador que define la relación entre el Trajector y el Landmark (por ejemplo, "al norte de", "dentro de", "junto a"), junto con la información métrica asociada (distancias explícitas o cualitativas).

La anotación espacial se estandariza en esquemas de codificación como ISO-Space y el dataset SpaceEval. ISO-Space propone una ontología de tipos espaciales (objetos, lugares, movimientos) y de relaciones (ubicación, medida, dirección) destinada a corpus heterogéneos, mientras que SpaceEval operacionaliza la tarea de etiquetado de roles espaciales sobre textos anotados, proporcionando un punto de referencia para comparar sistemas de extracción (Kordjamshidi et al., 2010).

## **5.4. Razonamiento Espacial (Spatial Reasoning)** {#5.4.-razonamiento-espacial-(spatial-reasoning)}

El razonamiento espacial agrupa las bases matemáticas y lógicas que permiten inferir nuevas relaciones geométricas y validar la consistencia del espacio sin recurrir a mapas visuales.

El razonamiento espacial cualitativo (QSR) modela el espacio mediante relaciones simbólicas en lugar de coordenadas numéricas exactas, adecuado para la naturaleza vaga del lenguaje ("al norte", "lejos de", "deja a"). El cálculo de regiones conexas (Region Connection Calculus, RCC8) es el formalismo topológico de referencia: define ocho relaciones disjuntas y exhaustivas entre regiones (disconnected, externally connected, partial overlap, equal, tangential proper part, non-tangential proper part y sus inversas), que capturan posiciones de regiones sin métrica. Complementariamente, las lógicas de dirección cardinal modelan las ocho direcciones principales (N, S, E, O y sus diagonales) y las relaciones compuestas resultantes de su composición.

El razonamiento espacial multi-hop formaliza la inferencia transitiva: si \$A \\text{ north\\\_of } B\$ y \$B \\text{ north\\\_of } C\$, entonces \$A \\text{ north\\\_of } C\$. La composición de relaciones se resuelve mediante tablas de composición algebraica que pueden consultarse con complejidad constante, o mediante solvers de restricciones cuando intervienen relaciones con pesos de incertidumbre. La principal utilidad para este proyecto es la detección de contradicciones: un sistema que infiere \$A \\text{ north\\\_of } C\$ y textualmente declara \$C \\text{ north\\\_of } A\$ genera una inconsistencia identificable de forma determinista.

Finalmente, la cognición espacial y los mapas mentales aportan el marco psicológico: los humanos estructuran el espacio en sus mentes a partir de descripciones verbales, combinando información egocéntrica y alocéntrica mediante rutas y distancias. La evidencia empírica muestra que las frecuencias de co-ocurrencia léxica de los textos codifican esta estructura espacial de manera recuperable, fundamentando la viabilidad de reconstruir espacios desde la lengua (Louwerse y Benesh, 2012).

## **5.5. Ciencias de la Información Geográfica (GIS) y Geoparsing** {#5.5.-ciencias-de-la-información-geográfica-(gis)-y-geoparsing}

Las ciencias de la información geográfica aportan los conceptos de ingeniería cartográfica y geoespacial requeridos para materializar el mapa final.

El pipeline de georreferenciación distingue tres etapas conceptualmente estrictas. El geoparsing identifica las expresiones lingüísticas espaciales en los textos (topónimos y relaciones). La georesolution desambigua el lugar geográfico específico al que se refiere cada mención dentro de un contexto, resolviendo la polisemia de los topónimos. La geocoding asigna coordenadas numéricas exactas (latitud, longitud) a un lugar ya resuelto. La separación de estas etapas permite atribuir a cada una sus propios mecanismos de error y validación.

Los gazetteers son índices de nombres geográficos que asocian topónimos con coordenadas, tipos de lugar y jerarquías administrativas. Entre los más relevantes destacan OpenStreetMap (base vectorial colaborativa), GeoNames (catálogo global de millones de topónimos), Wikidata (grafo de conocimiento con propiedades temporales y multilingües) y Nominatim (motor de geocodificación sobre OpenStreetMap). La elección y combinación del gazetteer determina el alcance histórico y lingüístico de la georesolución.

El estándar GeoJSON organiza la información espacial en tres niveles: Features (objetos geográficos con propiedades arbitrarias), Geometries (puntos, líneas, polígonos u otras estructuras geométricas con coordenadas) y Properties (atributos descriptivos asociados a cada feature). Su uso como formato de intercambio garantiza la interoperabilidad con los sistemas de información geográfica (GIS), que integran, analizan y visualizan datos espaciales, permitiendo proyectar la representación intermedia generada por el pipeline en mapas cartográficos verificables (Hu et al., 2023).

# **6\. PROPUESTA DE SOLUCIÓN** {#6.-propuesta-de-solución}

## **6.1. Visión general** {#6.1.-visión-general}

A partir de la revisión del estado del arte y del marco teórico, se propone un sistema híbrido LLM-determinista para transformar textos con información espacial en mapas, genéricamente representables en GeoJSON. La premisa central de diseño es que el LLM actúe como componente de comprensión e interpretación del lenguaje, mientras que todos los cálculos geométricos, la resolución de coordenadas y la validación de coherencia se delegan a componentes deterministas (geocodificadores, gazetteers y solvers de restricciones). Esta separación responde a las evidencias de que los LLMs son potentes en comprensión lingüística pero presentan limitaciones severas en razonamiento espacial compuesto (Yang et al., 2025; Rizvi et al., 2024; Yamada et al., 2024\) y sesgos espaciales sistemáticos (Fulman et al., 2024).

El sistema procesa la entrada en cinco fases: (1) extracción de entidades y relaciones espaciales mediante LLM; (2) clasificación de los lugares en reales, ficticios o mixtos; (3) anclaje espacial determinista, con georreferenciación para los reales y construcción de coordenadas relativas para los ficticios; (4) validación de coherencia espacial; y (5) generación de la representación cartográfica GeoJSON.

## **6.2. Fase 1: Extracción de información espacial** {#6.2.-fase-1:-extracción-de-información-espacial}

La primera fase convierte el texto en una estructura de datos espaciales intermedia. Un modelo de lenguaje procesa el texto y extrae, para cada expresión espacial, los componentes del marco de etiquetado de roles espaciales (SpRL) (Kordjamshidi et al., 2010): entidades, relaciones, indicadores y coreferencias.

La salida de cada extracción sigue un esquema fijo: (a) entidad espacial (nombre, tipo) con su identificador; (b) relación entre dos entidades, con el tipo (dirección cardinal, dirección relativa, distancia, relación topológica) y el valor verbal; (c) expresiones de ruta y movimiento con origen, destino y etapas; y (d) menciones anafóricas que se resuelven por coreferencia a la entidad correspondiente. El formato de salida del LLM se restringe a una estructura JSON definida en el prompt, lo que permite que el resto del pipeline procese la extracción sin depender de texto libre.

La elección del LLM se fundamenta en los hallazgos del estado del arte: los modelos de código abierto fine-tuneados con LoRA/QLoRA alcanzan desempeños competitivos con modelos propietarios zero-shot en tareas espaciales (Hu et al., 2024; Fernando et al., 2026; Ezeani et al., 2023), por lo que la propuesta contempla fine-tuning con datos retrospectivamente anotados siguiendo el esquema SpRL.

## **6.3. Fase 2: Clasificación de lugares** {#6.3.-fase-2:-clasificación-de-lugares}

La segunda fase clasifica cada entidad espacial según su naturaleza geográfica. Se adopta la taxonomía pragmática de topónimos de Gritta et al. (2020) para distinguir menciones literales (que designan el lugar y deben georreferenciarse) de asociativas (metonimias o gentilicios que no corresponden a ubicaciones). Dentro de las menciones literales, se distingue además, aplicando el continuo de espacialidad ficcional de Piatti y Hurni (2011), si el lugar existe en el mundo real (referencia realista identificable), si corresponde a un espacio ficticio, o si es un espacio mixto o transformado.

Esta clasificación determina la estrategia de anclaje de cada entidad en la fase siguiente. Para decidir la naturaleza real o ficticia se combinan señales del texto (indicios de ficcionalidad, nombres imposibles, topónimos inventados) con la disponibilidad de coincidencias en gazetteers, procesadas por el LLM que evalúa la plausibilidad de cada candidatura.

## **6.4. Fase 3: Anclaje espacial determinista** {#6.4.-fase-3:-anclaje-espacial-determinista}

La tercera fase establece las posiciones:

Para los lugares reales, se geocodifica mediante el encadenamiento secuencial de gazetteers (GeoNames, luego Nominatim de OpenStreetMap y luego ArcGIS), conforme a la estrategia de consulta encadenada que demostró una accuracy a 161 km de 0,91 (Hu et al., 2024). Las menciones relativas a lugares reales ("a diez kilómetros al noreste de la villa") se resuelven desplazando desde la coordenada del lugar ancla mediante la operación de cálculo de rumbo y distancia, un procedimiento geométrico puro que garantiza exactitud (Fernando et al., 2026).

Para los lugares ficticios y mixtos, se construye un sistema de coordenadas relativas: las relaciones extraídas (direcciones y distancias) se convierten en restricciones lineales entre entidades, y un solver de restricciones determina las posiciones consistentes que minimizan el error global, siguiendo el enfoque de Hybrid Mind (Yang et al., 2025). A las posiciones resultantes se les asigna el sistema de referencia local del mundo narrado, con marcas de incertidumbre que se propagan desde el nivel de vaguedad de cada descripción (por ejemplo, distancias cualitativas como "cerca" reciben un radio de incertidumbre mientras que distancias numéricas no).

El resultado de la fase es una capa única de entidades con coordenadas (absolutas o relativas), incertidumbre asociada y atributos de clasificación.

## **6.5. Fase 4: Validación de coherencia espacial** {#6.5.-fase-4:-validación-de-coherencia-espacial}

La cuarta fase verifica la consistencia global de las posiciones, dado que las evidencias muestran que el razonamiento espacial del LLM no es verificable sin control externo (Yang et al., 2025; Rizvi et al., 2024). Las validaciones aplicadas son: (a) consistencia de las relaciones extraídas: la composición de direcciones entre pares de entidades no debe producir ciclos contradictorios, detectables mediante la verificación de las restricciones en el grafo; (b) consistencia con las relaciones topológicas del modelo RCC8 (Kordjamshidi et al., 2010), de modo que entidades declaradas disjuntas no se superpongan; (c) plausibilidad geográfica para lugares reales, contrastando las coordenadas con límites de países, regiones y distancias máximas declaradas.

Cuando se detecta una contradicción entre restricciones de alta confianza y posiciones calculadas, se reintroduce la información en el LLM para una segunda pasada de extracción de la contradicción. Si no es resoluble, se conserva la incertidumbre declarando la posición con su intervalo y se registra el conflicto como anotación en el mapa.

## **6.6. Fase 5: Generación de la representación cartográfica** {#6.6.-fase-5:-generación-de-la-representación-cartográfica}

La quinta fase proyecta la capa validada sobre un documento GeoJSON estándar: las entidades se serializan como FeatureCollection, las rutas y trayectorias como LineStrings y los lugares como Points con sus atributos (clasificación real o ficticia, sistema de referencia, incertidumbre). La visualización final puede realizarse con herramientas geográficas estándar (por ejemplo, Leaflet, QGIS) sin desarrollo adicional, aprovechando la compatibilidad nativa de GeoJSON (Luo et al., 2025).

## **6.7. Limitaciones y alcance** {#6.7.-limitaciones-y-alcance}

El sistema propuesto no pretende resolver toda la complejidad del problema. Es un enfoque accionable para textos descriptivos y narrativos donde las relaciones espaciales se expresan de forma explícita o recuperable, y donde la ficcionalidad es decidable con las señales del texto y los gazetteers. Las limitaciones esperadas incluyen la degradación en textos con muy poca densidad espacial, la dependencia de la calidad del modelo de lenguaje utilizado en la fase de extracción, la complejidad de resolver completo el razonamiento espacial compuesto sin un solver simbólico más rico, y la concurrente dificultad de evaluar la calidad del mapa generado de mundos ficticios sin una solución de referencia objetiva, asumiendo la evaluación por expertos humanos como referencia (Alex et al., 2019).

# **7\. USO DE HERRAMIENTAS DE IA** {#7.-uso-de-herramientas-de-ia}

En concordancia con las directrices institucionales sobre el uso de herramientas de inteligencia artificial (IA) en documentos académicos, este informe declara de manera explícita el rol que dichas herramientas desempeñaron en su elaboración. Las herramientas de IA generativa basadas en modelos de lenguaje de gran escala fueron utilizadas exclusivamente como asistentes en el proceso de redacción e investigación, y nunca como fuente autoritativa de conocimiento ni como sustituto del análisis crítico del estudiante.

## **7.1. Rol de las herramientas IA: asistente, no autoridad** {#7.1.-rol-de-las-herramientas-ia:-asistente,-no-autoridad}

Las herramientas de IA empleadas apoyaron tareas específicas de redacción académica: la síntesis y organización preliminar de argumentos, la estructuración de las secciones del informe conforme al formato institucional, la ayuda en la redacción inicial de párrafos descriptivos, el formato de citas y referencias, y la verificación de consistencia estilística entre capítulos. Ninguna afirmación técnica, dato numérico, resultado experimental ni referencia bibliográfica fue incorporada al documento sin ser contrastada de manera independiente con las fuentes primarias. La responsabilidad última sobre la veracidad, pertinencia y calidad del contenido recae íntegramente en el estudiante.

Las herramientas de IA presentan limitaciones inherentes que fueron consideradas durante su uso: se fundamentan en información disponible hasta una fecha de corte, lo que puede omitir desarrollos recientes; y, debido a su naturaleza predictiva, pueden generar contenido plausible pero no sustentado en hechos, fenómeno conocido como alucinación. Por esta razón, toda la información técnica y bibliográfica fue verificada contra los artículos originales y las fuentes confiables correspondientes antes de ser incorporada.

## **7.2. Herramientas utilizadas y propósito** {#7.2.-herramientas-utilizadas-y-propósito}

Las herramientas de IA generativa utilizadas corresponden a asistentes conversacionales basados en modelos de lenguaje de gran escala, empleados con los siguientes propósitos:

* Búsqueda y síntesis exploratoria de literatura: apoyo en la comprensión inicial de artículos técnicos y en la identificación de conceptos clave, siempre consultándose posteriormente las versiones completas de las fuentes.  
* Redacción y estructuración: generación de borradores preliminares de párrafos y secciones a partir de indicaciones del estudiante, seguida de revisión, corrección y apropiación del contenido por parte de este.  
* Referenciación y formato: asistencia en la verificación del formato de citas y referencias conforme al estilo APA y a la plantilla institucional.  
* En el marco metodológico del proyecto, el uso de LLMs es, además, objeto de estudio de la propia investigación, por lo que su correcta comprensión y limitaciones se documentan en los capítulos 4 y 5\.

## **7.3. Compromiso de integridad académica** {#7.3.-compromiso-de-integridad-académica}

El estudiante declara que el presente informe refleja su trabajo y comprensión originales, que las herramientas de IA se utilizaron como complemento del proceso de investigación y escritura, y que todo el contenido fue sometido a verificación crítica contra fuentes confiables. El uso de estas herramientas se menciona en este capítulo para garantizar la transparencia del proceso y la rigurosidad del trabajo presentado, sin referenciarlas como fuentes de conocimiento primario.

# **REFERENCIAS** {#referencias}

Alex, B., Grover, C., Tobin, R., y Oberlander, J. (2019). Geoparsing historical and contemporary literary text set in the City of Edinburgh. \*Language Resources and Evaluation, 53\*(4), 651–678.

Bhandari, P., Anastasopoulos, A., y Pfoser, D. (2023). Are large language models geospatially knowledgeable? En \*Proceedings of the 31st ACM International Conference on Advances in Geographic Information Systems (SIGSPATIAL 2023)\*.

Ezeani, I., Rayson, P., Gregory, I. N., Haris, C., Cohn, A., Stell, J., y Cole, D. (2023). Towards an extensible framework for understanding spatial narratives. Lancaster University, University of Leeds y University of Bristol.

Fernando, A., Ranathunga, S., Stock, K., Prasanna, R., y Jones, C. B. (2026). Georeferencing complex relative locality descriptions with large language models. Manuscrito enviado para publicación. arXiv:2512.14228.

Fulman, N., Memduhoglu, A., y Zipf, A. (2024). Evidence for systematic bias in the spatial memory of large language models. En \*Proceedings of the European Conference on Information Retrieval (ECIR 2024)\*.

Gritta, M., Pilehvar, M. T., y Collier, N. (2020). A pragmatic guide to geoparsing evaluation. University of Cambridge.

Gurnee, W., y Tegmark, M. (2024). Language models represent space and time. En \*Proceedings of the Twelfth International Conference on Learning Representations (ICLR 2024)\*.

Hu, X., Zhou, Z., Li, H., Hu, Y., Gu, F., Kersten, J., Fan, H., y Klan, F. (2023). Location reference recognition from texts: A survey and comparison. \*ACM Computing Surveys, 56\*(5).

Hu, X., Kersten, J., Klan, F., y Farzana, S. M. (2024). Toponym resolution leveraging lightweight and open-source large language models and geo-knowledge. \*International Journal of Geographical Information Science, 40\*(3), 670–697.

Karabatis, G., Janeja, V., y Chen, J. (2025). NaR: A neuro-symbolic GeoAI framework for extraction of travel routes from unstructured texts. \*Transactions in GIS, 29\*(7), e14234. https\://doi.org/10.1111/tgis.14234

Khojasteh, M., Jiang, Y., De Giorgis, S., van Harmelen, F., y Ilievski, F. (2026). Enhancing structural mapping with LLM-derived abstractions for analogical reasoning in narratives (YARN). Manuscrito enviado para publicación. arXiv:2026.

Kordjamshidi, P., Van Otterlo, M., y Moens, M.-F. (2010). Spatial role labeling: Task definition and annotation scheme. KU Leuven.

Louwerse, M. M., y Benesh, N. (2012). Representing spatial structure through maps and language: Lord of the Rings encodes the spatial structure of Middle Earth. \*Cognitive Science, 36\*(8), 1556–1569.

Luo, X., Lin, H., Xu, Y., Wu, Z., Mao, C., Wang, J., Feng, S., Huang, F., y Du, Y. (2025). GeoJSON Agents: A multi-agent LLM architecture for geospatial analysis: Function calling vs code generation. Zhejiang University.

Piatti, B., y Hurni, L. (2011). Cartographies of fictional worlds. \*The Cartographic Journal, 48\*(4), 218–223.

Piatti, B., Reuschel, A. K., y Hurni, L. (2011). A Literary Atlas of Europe: Analysing the geography of fiction with an interactive mapping and visualisation system. ETH Zurich.

Rawsthorne, H. M., Abadie, N., Kergosien, E., Duchêne, C., y Saux, E. (2023). Automatic nested spatial entity and spatial relation extraction from text for knowledge graph creation. En \*GeoHumanities 2023\*.

Rizvi, M. I. H., Zhu, X., y Gurevych, I. (2024). SpaRC and SpaRP: Spatial reasoning characterization and path generation for understanding spatial reasoning capability of large language models. En \*Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024)\*.

Yamada, Y., Bao, Y., Lampinen, A. K., Kasai, J., y Yildirim, I. (2024). Evaluating spatial understanding of large language models. \*Transactions on Machine Learning Research (TMLR)\*.

Yang, A., Fu, C., Jia, Q., Dong, W., Ma, M., Chen, H., Yang, F., y Wu, H. (2025). Evaluating and enhancing spatial cognition abilities of large language models. \*International Journal of Geographical Information Science, 39\*(9), 2009–2044.