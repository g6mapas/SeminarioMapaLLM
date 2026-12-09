**GENERACIÓN DE MAPAS A PARTIR DE TEXTOS MEDIANTE MODELOS DE LENGUAJE DE GRAN ESCALA**

**ELISEO GUARDA CORTÉS**

**PROFESOR GUÍA: IGNACIO ARAYA ZAMORANO**

**PROFESOR CORREFERENTE: WENCESLAO PALMA MUÑOZ**

**Proyecto de Título**  
**Ingeniería Civil Informática**  
**Noviembre 2026**

---

# RESUMEN

Los textos narrativos, literarios e históricos contienen información espacial no estructurada que los sistemas de información geográfica no pueden aprovechar directamente. Los modelos de lenguaje de gran escala (LLMs) han hecho viable automatizar su extracción, aunque presentan limitaciones en razonamiento espacial compuesto y una tendencia a producir contenido plausible pero no sustentado en el texto. Este proyecto aborda la extracción robusta, trazable y evaluable de información espacial en textos en español, y conserva la reconstrucción cartográfica como fase secundaria. La propuesta define un esquema de anotación versionado que cubre entidades, relaciones, rutas y evidencia textual, un corpus estratificado de 500 oraciones con particiones por documento, un pipeline lineal con salida JSON restringida y validadores deterministas, y un extractor Actor–Crítico con crítica acotada y reparación. La evaluación mide precisión, exhaustividad y F1 por etapa contra anotación humana, junto con la validez de esquema, la evidencia anclada y la tasa de alucinación; la fase cartográfica se evalúa por separado mediante Accuracy@161 km, error medio y métricas de reconstrucción espacial. Los resultados preliminares comprenden el corpus construido, el esquema validado, cuatro baselines implementados y una demostración de extremo a extremo; la medición de calidad se reserva para la anotación humana de referencia.

**Palabras clave:** extracción de información espacial; modelos de lenguaje de gran escala; anotación; evaluación; geoparsing; GeoJSON.

# ABSTRACT

Narrative, literary, and historical texts contain unstructured spatial information that geographic information systems cannot directly exploit. Large language models (LLMs) have made its automated extraction feasible, although they show limitations in compositional spatial reasoning and a tendency to produce plausible but unsupported content. This project addresses the robust, traceable, and evaluable extraction of spatial information from Spanish texts, and keeps cartographic reconstruction as a secondary phase. The proposal defines a versioned annotation schema covering entities, relations, routes, and textual evidence, a stratified corpus of 500 sentences with document-level splits, a linear pipeline with restricted JSON output and deterministic validators, and an Actor–Critic extractor with bounded critique and repair. Evaluation measures precision, recall, and F1 per stage against human annotation, together with schema validity, grounded evidence, and hallucination rate; the cartographic phase is evaluated separately through Accuracy@161 km, mean error, and spatial reconstruction metrics. Preliminary results include the constructed corpus, the validated schema, four implemented baselines, and an end-to-end demonstration; quality measurement is reserved for the human reference annotation.

**Keywords:** spatial information extraction; large language models; annotation; evaluation; geoparsing; GeoJSON.

---

# ÍNDICE GENERAL

> Los números de página se generan en la versión Word del documento. En Word, seleccione todo (Ctrl+A) y presione F9 para actualizar los índices.

- **1. Introducción**
- **2. Descripción del problema**
  - 2.1. Información espacial y su expresión lingüística
  - 2.2. Ambigüedad, espacios reales y espacios ficticios
  - 2.3. Limitaciones de los LLM y formulación del problema
- **3. Objetivos**
  - 3.1. Objetivo general
  - 3.2. Objetivos específicos
  - 3.3. Hipótesis de trabajo
- **4. Estado del arte**
  - 4.1. Extracción y anotación de información espacial
  - 4.2. Evaluación del razonamiento espacial de los LLM
  - 4.3. Anclaje espacial, solver y cartografía de espacios ficticios
  - 4.4. Matriz comparativa del estado del arte
  - 4.5. Identificación de la brecha
- **5. Marco teórico**
  - 5.1. Modelos de lenguaje de gran escala y procesamiento de lenguaje natural
  - 5.2. Extracción de información lingüística
  - 5.3. Lenguaje espacial y esquemas de anotación
  - 5.4. Razonamiento espacial y solver de restricciones
  - 5.5. Geoparsing y sistemas de información geográfica
- **6. Propuesta de solución**
  - 6.1. Visión general y alcance
  - 6.2. Definición formal de la tarea
  - 6.3. Esquema de anotación y representación intermedia
  - 6.4. Arquitectura del extractor
    - 6.4.1. Pipeline lineal (B4)
    - 6.4.2. Extractor Actor–Crítico (B5)
    - 6.4.3. Validadores deterministas
    - 6.4.4. Reproducibilidad y trazabilidad
  - 6.5. Corpus y protocolo de anotación
  - 6.6. Baselines y ablaciones
  - 6.7. Métricas y protocolo de evaluación
    - 6.7.1. Extracción
    - 6.7.2. Validez y evidencia
    - 6.7.3. Reparación
    - 6.7.4. Geocodificación
    - 6.7.5. Reconstrucción de espacios ficticios
    - 6.7.6. Intervalos y significancia
    - 6.7.7. Protocolo de evaluación y acuerdo interanotador
  - 6.8. Fase secundaria: anclaje, solver y mapa
  - 6.9. Plan de trabajo y cronograma
  - 6.10. Riesgos, limitaciones y no alcance
- **7. Resultados preliminares**
  - 7.1. Construcción del corpus
  - 7.2. Esquema de anotación y validación
  - 7.3. Arnés de evaluación y baselines
  - 7.4. Cobertura del baseline determinista
  - 7.5. Ejemplo resuelto
  - 7.6. Demostración con un modelo real sobre un texto corto
  - 7.7. Prueba sobre un libro completo
  - 7.8. Portero de admisión geográfica
  - 7.9. Limitaciones y trabajo futuro
  - 7.10. Síntesis
- **8. Uso de herramientas de IA**
  - 8.1. Rol de las herramientas de IA: asistente, no autoridad
  - 8.2. Herramientas utilizadas y propósito
  - 8.3. Compromiso de integridad académica
- **Referencias**

# ÍNDICE DE TABLAS Y FIGURAS

## Índice de tablas

- Tabla 4.1. Matriz comparativa del estado del arte.
- Tabla 6.1. Validadores deterministas del extractor.
- Tabla 6.2. Composición del corpus por estrato y partición.
- Tabla 6.3. Baselines del proyecto.
- Tabla 6.4. Ablaciones del proyecto.
- Tabla 6.5. Cronograma de trabajo.
- Tabla 6.6. Riesgos y mitigaciones.
- Tabla 7.1. Composición del corpus por estrato y partición.
- Tabla 7.2. Distribución de las 450 oraciones de la ampliación por fenómeno.
- Tabla 7.3. Salida de B0 sobre el piloto.
- Tabla 7.4. Cobertura y validez de los sistemas sobre el cuento.
- Tabla 7.5. Rechazo de los controles negativos.
- Tabla 7.6. Segmentación de *El Principito* en ventanas.
- Tabla 7.7. Cobertura y validez de los sistemas sobre *El Principito*.
- Tabla 7.8. Decisiones del portero sobre la salida de B4 para *El Principito*.
- Tabla 7.9. Cabezas más frecuentes y decisión del portero.

## Índice de figuras

- Figura 6.1. Arquitectura general del sistema. La extracción y la validación constituyen el núcleo; el anclaje, el solver y el mapa son una fase secundaria. La línea punteada representa el bucle Actor–Crítico de B5.
- Figura 6.2. Bucle Actor–Crítico de B5. La validación de esquema y la validación de reglas son deterministas; la crítica semántica se limita a afirmaciones concretas y la reparación solo modifica los elementos señalados.
- Figura 7.1. Cobertura de B0, B1 y B4 sobre las 305 ventanas de *El Principito*. Las cifras miden elementos extraídos, no lugares distintos ni calidad de extracción.
- Figura 7.2. Distribución de las decisiones del portero sobre las 433 entidades de B4 en *El Principito*. El portero es un prototipo determinista y no una anotación de referencia.

---

# 1. Introducción

Los textos escritos constituyen una de las principales fuentes de conocimiento espacial acumulado por la humanidad. Crónicas históricas, novelas, guías de viaje y registros científicos contienen descripciones de ubicaciones, distancias, direcciones, rutas y relaciones topológicas entre elementos del espacio. Esa información se presenta de forma no estructurada, lo que impide su utilización directa por sistemas de información geográfica (GIS) o herramientas cartográficas. Transformar lenguaje natural en representaciones espaciales estructuradas y verificables constituye un desafío interdisciplinario que intersecta la lingüística computacional, la geoinformática y la inteligencia artificial generativa.

El problema ha sido abordado desde varias perspectivas. En lingüística computacional, el geoparsing desarrolló técnicas para detectar y resolver referencias geográficas en texto, desde enfoques basados en reglas hasta modelos neuronales (Hu et al., 2023; Gritta et al., 2020). En cartografía literaria, se exploró cómo representar espacios reales y ficticios mencionados en obras narrativas, identificando categorías de espacialidad ficcional y fuentes de incertidumbre inherentes al proceso (Piatti et al., 2011; Piatti y Hurni, 2011). En psicología cognitiva, se estableció que los humanos construyen mapas mentales a partir de descripciones verbales y que el lenguaje codifica parte de esa estructura (Louwerse y Benesh, 2012).

La irrupción de los modelos de lenguaje de gran escala (LLMs) abrió una oportunidad tecnológica: los modelos codifican representaciones internas del espacio geográfico (Gurnee y Tegmark, 2024), poseen conocimiento de distancias relativas entre ubicaciones (Bhandari et al., 2023) y pueden acoplarse con motores deterministas para construir representaciones espaciales cuantitativas (Yang et al., 2025). No obstante, la evidencia también muestra limitaciones en razonamiento espacial compuesto (Rizvi et al., 2024), sesgos espaciales sistemáticos (Fulman et al., 2024) y una tendencia a producir contenido plausible pero no sustentado en el texto. Esas limitaciones descartan depender únicamente del modelo para tareas cartográficas y explican el auge de las arquitecturas híbridas, en las que el LLM interpreta el lenguaje y un componente determinista calcula, valida y registra.

El presente proyecto se sitúa en esa línea, pero concentra el esfuerzo en la etapa que condiciona todo el resto: la extracción. Un error en una entidad, en una relación, en una ruta o en la evidencia textual se propaga a la geocodificación, al solver y al mapa; mejorar el solver no corrige una relación invertida ni una entidad inventada. Por esa razón, el objetivo principal no es construir un mapa vistoso, sino un extractor robusto, trazable y evaluable de información espacial en textos en español, con un esquema de anotación versionado, evidencia verificable y un protocolo de evaluación por etapas. La construcción cartográfica se conserva como demostración secundaria de extremo a extremo.

# 2. Descripción del problema

Los textos escritos contienen información espacial en forma dispersa, ambigua y no estructurada: nombres de lugares, relaciones de posición, distancias, direcciones, rutas y referencias contextuales que solo adquieren sentido dentro de un fragmento. Esa información no puede ser utilizada directamente por un sistema de información geográfica (GIS) ni por una herramienta cartográfica, porque carece de una representación explícita de entidades, relaciones, evidencia y coordenadas. El problema que aborda este proyecto no consiste únicamente en dibujar un mapa a partir de un relato, sino en construir la representación intermedia que hace posible ese mapa y en demostrar que dicha representación es correcta, trazable y evaluable.

## 2.1. Información espacial y su expresión lingüística

La información espacial comprende cuatro tipos de contenido. Las entidades espaciales designan lugares, regiones, construcciones, accidentes geográficos u objetos del entorno. Las relaciones espaciales conectan dos entidades, como "el castillo está al norte del río" o "el bosque rodea la aldea". Las rutas describen desplazamientos con origen, destino, pasos intermedios y acciones, como "salió de la aldea, cruzó el bosque y llegó al castillo". Las medidas expresan distancias numéricas ("diez kilómetros"), cualitativas ("cerca", "lejos") o relativas a un trayecto ("a dos días de camino").

La lingüística computacional formaliza esta estructura mediante el etiquetado de roles espaciales (*Spatial Role Labeling*, SpRL). En ese marco, una expresión espacial relaciona un **trajector** (la entidad que se desea posicionar), un **landmark** (la entidad de referencia) y un **indicador** (la preposición o frase que expresa la relación) (Kordjamshidi et al., 2010). La oración "el castillo está al norte del río" contiene el trajector *castillo*, el landmark *río* y el indicador *al norte de*. Esta descomposición es útil porque separa lo que se describe de cómo se describe, y permite evaluar por separado la detección de entidades, la extracción de relaciones y la asignación de una geometría.

La distinción entre información **explícita** e **implícita** atraviesa todo el problema. La información explícita se enuncia de forma directa: "París está al norte de Lyon", "viajó 200 kilómetros hacia el sur", "el río atraviesa la llanura". La información implícita requiere inferencia: "continuó hacia donde se ocultaba el sol" implica una dirección occidental; "siguió el curso del río" implica un desplazamiento a lo largo de una línea; "regresó al pueblo" implica que el pueblo ya había sido mencionado. La información implícita también incluye la transitividad: si A está al norte de B y B está al norte de C, puede derivarse que A está al norte de C, pero esa derivación es una inferencia y no una cita literal. Diferenciar ambos tipos es indispensable para la trazabilidad, porque una inferencia no puede evaluarse con el mismo criterio que una mención explícita ni debe presentarse como si el texto la afirmara.

El español añade fenómenos que complican la extracción. Las preposiciones espaciales son polisémicas: "en" puede indicar interioridad, proximidad o localización aproximada, mientras que "a" introduce destino, distancia o dirección y "por" señala tránsito, causa o ubicación imprecisa. Las contracciones "del" y "al" modifican los límites de las menciones y obligan a decidir si forman parte de la entidad o del indicador. La deixis ("aquí", "allí", "este lugar", "más allá") depende de un punto de anclaje que puede estar en la oración, en el párrafo o en el narrador. La genericidad ("el pueblo", "la ciudad", "el río") puede designar un lugar concreto del relato o una clase de lugar sin referencia geográfica, y la correferencia ("llegó a la aldea. Allí lo esperaban") exige enlazar menciones distribuidas en varias oraciones para no duplicar entidades ni perder relaciones.

Los textos narrativos e históricos añaden una dificultad adicional: la información espacial no suele aparecer en forma de descripciones ordenadas, sino de forma fragmentaria, con elipsis, cambios de punto de vista y referencias al conocimiento del lector. Un texto puede describir un lugar sin nombrarlo, nombrarlo sin describirlo o describirlo con una mezcla de rasgos reales y ficticios. La extracción, por tanto, no es una tarea de reconocimiento de nombres: es una tarea de interpretación estructurada que debe decidir qué menciones son lugares, qué relaciones están afirmadas, qué información se infiere y qué evidencia textual respalda cada decisión (Ezeani et al., 2023; Rawsthorne et al., 2023).

## 2.2. Ambigüedad, espacios reales y espacios ficticios

La ambigüedad es inherente al uso del lenguaje para describir el espacio. El nombre es ambiguo cuando un mismo topónimo designa varios lugares; Gritta et al. (2020) documentan el caso de "Victoria Park", con alrededor de 400 homónimos en el mundo, y advierten que la resolución de topónimos no puede evaluarse solo con la coincidencia de cadenas. El marco de referencia es ambiguo porque "al norte" puede interpretarse respecto del norte geográfico, de la orientación del hablante, de la fachada de un edificio o de la dirección de un río. La vaguedad aparece en expresiones como "cerca", "lejos", "junto a" o "al otro lado", que no fijan una distancia única. La contradicción surge cuando el texto afirma, por ejemplo, que A está al norte de B y que B está al norte de A, y el sistema debe detectarla en lugar de producir un mapa arbitrario.

La distinción entre lugares reales y ficticios no es binaria. Un texto puede referirse a lugares que existen en el mundo real y son georreferenciables; a lugares reales mencionados con nombres históricos o transliteraciones que ya no coinciden con la toponimia actual; a lugares ficticios injertados en un espacio real, como una calle inventada en una ciudad existente; y a mundos completamente inventados sin correspondencia geográfica. Piatti et al. (2011) y Piatti y Hurni (2011) describen este continuo en el marco del *Literary Atlas of Europe* y señalan que la cartografía de la ficción debe distinguir el espacio geográfico real, el espacio proyectado por la narración y los elementos ficticios superpuestos. Alex et al. (2019) muestran, en el corpus histórico de Edimburgo, que la dimensión temporal añade otra capa: un mismo nombre puede referirse a una entidad territorial distinta según la época.

Los lugares reales pueden anclarse mediante gazetteers y geocodificadores, aunque con limitaciones conocidas: nombres obsoletos, variantes ortográficas, transliteraciones y homonimia. Los lugares ficticios no tienen coordenadas absolutas y solo pueden posicionarse a partir de las relaciones descritas en el texto. Si "el castillo está al norte del río" y "el bosque está al este del castillo", es posible construir un sistema de coordenadas relativas coherente con esas afirmaciones. Louwerse y Benesh (2012) aportan evidencia de que la estructura espacial de un mundo ficticio es recuperable a partir de las coocurrencias léxicas del texto: en *El Señor de los Anillos*, las estimaciones basadas en el lenguaje correlacionan de forma moderada con las coordenadas de los mapas auténticos (r = 0,46 y r = 0,57 en distintas condiciones). Esa evidencia no implica que el lenguaje baste para reconstruir un mapa exacto, pero sí que contiene señal espacial explotable.

La ambigüedad también afecta la validación. Las relaciones extraídas deben ser coherentes entre sí y con la geometría que se derive de ellas. Un conjunto de restricciones puede ser inconsistente, y esa inconsistencia es información valiosa: indica que el texto es contradictorio, que la extracción falló o que la interpretación del marco de referencia es incorrecta. Ocultar el conflicto mediante una posición promedio produce un mapa visualmente plausible pero epistémicamente falso. El proyecto adopta la regla contraria: registrar el conflicto, marcar la entidad o la relación como dudosa y conservar la evidencia que lo sustenta.

## 2.3. Limitaciones de los LLM y formulación del problema

Los LLMs han demostrado una capacidad notable para interpretar lenguaje natural y para codificar conocimiento geográfico latente. Gurnee y Tegmark (2024) encuentran representaciones lineales del espacio y del tiempo en las capas internas de los modelos, y Bhandari et al. (2023) muestran que los modelos poseen conocimiento de distancias relativas entre ubicaciones. Esa capacidad explica por qué un LLM puede reconocer que "al norte de" expresa una relación direccional o que "río" es un accidente geográfico. Sin embargo, la evidencia también muestra que esa comprensión no se traduce en razonamiento espacial compuesto fiable.

Los benchmarks de razonamiento espacial muestran que esa comprensión no se traduce en un desempeño fiable cuando las relaciones se componen. En el estudio de Yang et al. (2025), el mejor modelo evaluado por prompting responde correctamente 26 de 105 preguntas, mientras que la arquitectura híbrida que combina el modelo con herramientas deterministas responde 74 de 105. Los estudios sobre transitividad, integración de trayectoria y sesgos inducidos por el contexto documentan el mismo patrón: el modelo reconoce relaciones aisladas, pero acumula error al encadenarlas y es sensible a la formulación. Estos resultados no dicen que el LLM sea inútil para la extracción; dicen que no puede ser la única fuente de verdad espacial.

La consecuencia para el diseño es una separación de responsabilidades. El LLM interpreta el lenguaje, propone entidades, relaciones y rutas, y señala la evidencia textual. Los componentes deterministas validan el esquema, comprueban la evidencia, detectan contradicciones, calculan geometrías y registran los conflictos. Esta separación es la base de la propuesta y también de su evaluación: permite atribuir cada error a una etapa y medir si la validación aporta una mejora real.

El problema central del proyecto se formula así. Dado un texto en español *T* compuesto por oraciones *s₁, …, sₙ*, se busca producir una anotación estructurada *A = (E, R, Rt, Ev)*, donde *E* es el conjunto de entidades espaciales, *R* el de relaciones, *Rt* el de rutas y *Ev* el de evidencias textuales, tal que:

1. cada entidad tenga una mención con límites verificables, un tipo, una clase de lugar y una evidencia;
2. cada relación tenga dos argumentos existentes, un predicado de un inventario controlado y una evidencia;
3. cada ruta tenga pasos ordenados, con entidad, acción y evidencia;
4. la anotación satisfaga el esquema y las reglas deterministas de coherencia;
5. la calidad se mida contra una anotación humana de referencia mediante precisión, exhaustividad y F1, desagregadas por etapa.
La salida cartográfica no forma parte de la definición del problema principal: es una función secundaria *M = f(A)* que solo puede ser tan buena como la anotación *A* que la alimenta. Un error en una entidad, en una relación o en la evidencia se propaga a la geocodificación, al solver y al mapa, y ningún ajuste posterior del solver corrige una relación invertida ni una entidad inventada. Por esa razón, el proyecto concentra el esfuerzo en la extracción robusta, trazable y evaluable, y conserva la reconstrucción cartográfica como demostración de extremo a extremo y como evaluación secundaria.

La formulación anterior tiene una consecuencia metodológica inmediata: no existe un corpus estándar en español con anotación equivalente a la de recursos anotados desarrollados para otras lenguas, como SpaceEval o el corpus anotado de Rawsthorne et al. (2023), y sin una referencia humana no es posible medir precisión ni exhaustividad. La construcción del corpus, la definición del esquema y el protocolo de anotación pasan a ser parte del problema, no un apéndice.

# 3. Objetivos

## 3.1. Objetivo general

Desarrollar un sistema de extracción robusta, trazable y evaluable de información espacial desde textos en español, basado en modelos de lenguaje de gran escala con salida estructurada y en componentes deterministas de validación, que produzca una representación intermedia versionada con entidades, relaciones, rutas y evidencia textual y que permita, como fase secundaria, reconstruir representaciones cartográficas coherentes de espacios reales y ficticios.

## 3.2. Objetivos específicos

**OE1. Confeccionar** el estado del arte y el marco teórico a partir de la literatura sobre extracción de información espacial, etiquetado de roles espaciales, evaluación del razonamiento espacial de los LLM, geoparsing y cartografía de espacios ficticios, para sistematizar los conceptos y formalismos que sustentan el proyecto, justificar las decisiones de diseño, identificar las métricas pertinentes y delimitar el problema que se aborda.

**OE2. Implementar** la propuesta de solución, incluido el esquema de anotación y el corpus estratificado en español, el pipeline de extracción con salida estructurada y validadores deterministas, el extractor Actor–Crítico con crítica acotada y reparación y la fase secundaria de anclaje y reconstrucción cartográfica, preservando la evidencia textual y el registro de conflictos en cada etapa.

**OE3. Validar** los resultados mediante la medición de precisión, exhaustividad y F1 por etapa contra la anotación humana de referencia, junto con la validez de esquema, la evidencia anclada, la tasa de alucinación y las métricas de geocodificación y reconstrucción espacial, con ablaciones, comparaciones pareadas, intervalos de confianza y análisis de errores, y con la documentación y publicación de los artefactos necesarios para reproducir los resultados.

## 3.3. Hipótesis de trabajo

El proyecto se organiza en torno a tres hipótesis verificables. La primera sostiene que la combinación de salida estructurada y validadores deterministas mejora la precisión y la trazabilidad de la extracción frente a un LLM en modo zero-shot, especialmente en lo relativo a evidencia y a relaciones incoherentes. La segunda sostiene que un bucle Actor–Crítico acotado mejora al pipeline lineal en desarrollo, pero con una ganancia marginal decreciente que debe medirse frente a su coste. La tercera sostiene que la calidad del mapa está acotada por la calidad de la anotación: sin una extracción correcta y completa, el anclaje y el solver no pueden producir una representación fiel.

Las tres hipótesis admiten resultados negativos. Si el bucle no mejora al pipeline lineal, si la validación no reduce los errores o si la reconstrucción cartográfica no supera una línea base trivial, esos resultados se reportarán como hallazgos y no se ocultarán. El valor del proyecto no depende de que las tres hipótesis se confirmen, sino de que la comparación sea honesta, reproducible y esté sustentada por una referencia humana.

# 4. Estado del arte

La literatura que intersecta el procesamiento de lenguaje natural, los modelos de lenguaje de gran escala y las ciencias de la información geográfica es amplia y se organiza en torno a varios subproblemas: reconocer topónimos, resolverlos contra un gazetteer, evaluar el razonamiento espacial de un modelo y cartografiar un mundo ficticio. La discusión reciente se concentra en cómo esas piezas se relacionan con la representación intermedia que conecta el texto con el mapa. Esta revisión organiza la evidencia en tres ejes y cierra con una matriz comparativa y con los temas abiertos que se desprenden de la literatura.

## 4.1. Extracción y anotación de información espacial

El primer eje reúne los trabajos que definen qué se anota, cómo se anota y cómo se evalúa la extracción. Su punto de partida es el etiquetado de roles espaciales. Kordjamshidi et al. (2010) formulan la tarea SpRL y su esquema de anotación: una expresión espacial relaciona un trajector, un landmark y un indicador, y el esquema distingue entidades, relaciones y regiones. Esa formulación tuvo continuidad en las campañas SemEval de 2012, 2013 y 2015, que fijaron un vocabulario y un formato de evaluación para el inglés. El aporte conceptual sigue siendo válido y el esquema original ha servido de base para trabajos posteriores centrados en el inglés. Los propios autores sitúan su alcance en entidades, relaciones y regiones.

Rawsthorne et al. (2023) abordan un problema que los esquemas planos no resuelven: las entidades espaciales anidadas. En textos descriptivos, una mención puede contener otra ("la orilla norte del río", "la puerta del castillo"), y una anotación que solo marca spans disjuntos pierde la estructura. Los autores proponen un corpus anotado y un modelo basado en BERT (monolingüe francés y multilingüe) para extraer entidades y relaciones anidadas y construir un grafo de conocimiento. El trabajo demuestra que el anidamiento es frecuente y que un esquema jerárquico mejora la representación, aunque su evaluación se limita al francés y a un dominio acotado.

Ezeani et al. (2023) amplían la mirada desde la oración hacia la narrativa. Su framework para el análisis de narrativas espaciales combina un corpus de guías de viaje, un extractor basado en spaCy con reglas y una discusión sobre cómo integrar rutas, lugares y eventos en una representación única. El trabajo muestra que las rutas son una dimensión de primer orden y que integrarlas con lugares y eventos en una representación única sigue siendo un problema abierto; su evaluación se concentra en la extracción de entidades.

La línea del geoparsing aporta la tradición de evaluación más madura. Gritta et al. (2020) revisan las métricas empleadas para evaluar la resolución de topónimos y muestran que muchas comparaciones son incomparables porque usan umbrales distintos, gazetteers distintos y criterios de coincidencia distintos. Su recomendación de reportar Accuracy@161 km, junto con el error medio y la cobertura, se ha convertido en un estándar de facto. Los autores también advierten sobre la ambigüedad de los gazetteers (el caso de los aproximadamente 400 "Victoria Park") y sobre la necesidad de distinguir la detección de la mención de su resolución geográfica. Esa distinción se ha convertido en un criterio habitual de evaluación en la literatura.

Alex et al. (2019) llevan el geoparsing al texto literario e histórico. El Edinburgh Geoparser se aplica a un corpus de textos sobre Edimburgo y combina reconocimiento de entidades con resolución contra gazetteers históricos. El trabajo muestra que la dimensión temporal es irreducible: los nombres cambian, la ortografía varía y un mismo topónimo puede referirse a entidades territoriales distintas en épocas distintas. También muestra el límite de la aproximación: el sistema resuelve menciones a lugares reales, pero no describe relaciones relativas ni espacios ficticios.

Hu et al. (2023) sistematizan la literatura de reconocimiento de referencias de localización y ordenan el pipeline en detección, resolución y geocodificación. Su revisión confirma que la desambiguación de topónimos es el cuello de botella y que la evaluación se concentra en la exactitud de la coordenada final, no en la estructura extraída. Hu et al. (2024) proponen un enfoque con un LLM ligero y código abierto, ajustado con técnicas de poda y LoRA, combinado con conocimiento geográfico y geocodificación secuencial. El sistema alcanza un Accuracy@161 km de 0,91 en textos de noticias, lo que demuestra que un modelo pequeño puede competir con alternativas más costosas cuando el dominio está acotado. El trabajo, sin embargo, resuelve lugares reales y no contempla relaciones, rutas ni espacios ficticios.

En conjunto, este eje muestra que la anotación espacial se ha tratado como una tarea de estructura, no solo de segmentación de spans, y que las entidades anidadas, las relaciones y las rutas requieren esquemas jerárquicos. La evidencia textual se reconoce como el medio para auditar una extracción y distinguir una mención de una inferencia. La evaluación del geoparsing está bien desarrollada para lugares reales, aunque su extensión a la extracción completa en español y a textos que mezclan espacios reales y ficticios aparece como un tema menos explorado.

## 4.2. Evaluación del razonamiento espacial de los LLM

El segundo eje reúne los benchmarks y estudios que miden hasta dónde llega la comprensión espacial de los modelos. Estos trabajos muestran, por un lado, la utilidad de las arquitecturas híbridas y, por otro, que los benchmarks de razonamiento no sustituyen una evaluación de extracción.

Yang et al. (2025) construyen un benchmark de 105 preguntas de cognición espacial y evalúan modelos de lenguaje en tareas de orientación, relaciones topológicas y razonamiento compuesto. El mejor modelo basado en prompting, GPT-4-turbo, responde correctamente 26 de 105 preguntas. Los autores proponen Hybrid Mind, una arquitectura que combina el LLM con herramientas deterministas y un solver de restricciones, y elevan el resultado a 74 de 105. La conclusión es inequívoca: el modelo aporta interpretación, pero la precisión espacial mejora cuando se delega el cálculo a un componente externo.

Rizvi et al. (2024) atacan el problema desde la composición. SpaRC y SpaRP evalúan el razonamiento espacial a nivel de conjunto de oraciones y la generación de rutas a partir de descripciones. Los resultados muestran que los modelos resuelven bien relaciones aisladas pero se degradan al componer operaciones: GPT-4 con autoconsistencia obtiene un F1 de 60,32 en el conjunto más simple (SpaRP-S-PS1) y de 40,23 en el más complejo (SpaRP-S-PS4), donde la inferencia transitiva multi-hop es más exigente. El hallazgo sugiere que el error no está en la detección de una relación individual, sino en la composición de varias.

Yamada et al. (2024) comparan a los modelos con humanos en integración de trayectoria. GPT-4 obtiene una *accuracy* de 0,29 frente a 0,67 de los participantes humanos; el análisis de errores muestra que el modelo acierta la dirección general pero acumula desviaciones en los desplazamientos sucesivos. Fulman et al. (2024) añaden una capa cognitiva: los LLM reproducen sesgos espaciales humanos, como el sesgo de alineamiento vertical, y ciertas técnicas de prompting pueden activarlos. En sus experimentos, la exactitud cae de 87 % a 24 % cuando se inducen sesgos contextuales. La implicación práctica es que el prompting no es una solución estable: una técnica que mejora un caso puede empeorar otro.

Frente a esta evidencia negativa, dos trabajos documentan la capacidad latente de los modelos. Gurnee y Tegmark (2024) encuentran representaciones lineales del espacio y del tiempo en las activaciones internas de los LLM, decodificables a partir de las capas intermedias. Bhandari et al. (2023) muestran que los modelos poseen conocimiento de distancias relativas entre ubicaciones y que ese conocimiento es comparable al de humanos en algunas tareas. Louwerse y Benesh (2012), desde la psicología cognitiva, aportan evidencia complementaria: las coocurrencias léxicas de una novela codifican la estructura espacial del mundo narrado y correlacionan de forma moderada con las coordenadas de mapas auténticos (r = 0,46 y r = 0,57). La conclusión que se extrae de los tres trabajos es que el lenguaje contiene señal espacial, pero esa señal es ruidosa y no equivale a una geometría verificable.

El balance de este eje es claro. Los benchmarks de razonamiento espacial son útiles para decidir qué debe hacer el modelo y qué debe hacer un componente determinista; no son útiles para medir la calidad de una anotación. Un modelo puede fallar en un test de transitividad y, sin embargo, extraer correctamente las relaciones explícitas de un texto; y un modelo puede responder bien un test y producir relaciones invertidas en una oración real. Estos trabajos motivan las arquitecturas híbridas, pero la evaluación de la extracción requiere un corpus anotado con precisión, exhaustividad y F1.

## 4.3. Anclaje espacial, solver y cartografía de espacios ficticios

El tercer eje reúne los trabajos que convierten una representación lingüística en una representación geométrica. Se divide, a su vez, en dos problemas: el anclaje de lugares reales y la construcción de coordenadas para espacios ficticios.

En el anclaje de lugares reales, Fernando et al. (2026) abordan la georreferenciación de descripciones de localidad complejas en datos de biodiversidad pre-GPS. Su propuesta ajusta un Mistral-7B con QLoRA y combina el modelo con conocimiento geográfico y reglas de resolución. En el conjunto de evaluación, el sistema predice el 70,43 % de las localidades dentro de un radio de 10 km, el 25,36 % dentro de 1 km, y obtiene un error absoluto medio de 41,95 km. La cifra es relevante porque corrige una expectativa frecuente: la georreferenciación de descripciones relativas produce errores de kilómetros, no de cientos de metros, y la evaluación debe reportar la unidad y el umbral con precisión. El trabajo también muestra que el ajuste ligero es viable cuando existen datos geográficamente anclados, pero no resuelve el problema de los espacios ficticios.

En la construcción de espacios ficticios, Yang et al. (2025) son la referencia más directa. Hybrid Mind traduce la salida del LLM (entidades y relaciones) a restricciones numéricas y deja que un solver determine posiciones geométricamente consistentes. El enfoque separa la interpretación lingüística del cálculo espacial y obtiene una mejora sustancial frente al modelo solo. Los autores acotan la evaluación a descripciones controladas, por lo que sus resultados no cubren descripciones narrativas extensas.

Luo et al. (2025) exploran una arquitectura multi-agente para análisis geoespacial. Un agente planificador descompone la petición y agentes trabajadores ejecutan operaciones mediante *function calling* o generación de código; la salida se entrega en GeoJSON. El trabajo demuestra la viabilidad de la interoperabilidad cartográfica al comparar dos mecanismos de invocación de herramientas, pero su dominio es el análisis de datos geoespaciales, no la extracción de narrativas.

La cartografía literaria aporta el marco conceptual para los espacios ficticios. Piatti et al. (2011) construyen el *Literary Atlas of Europe* y proponen una tipología que distingue el espacio geográfico real, el espacio proyectado por la narración y los elementos ficticios injertados en él. Piatti y Hurni (2011) sistematizan las fuentes de ambigüedad (estética, posicional e interpretativa) que dificultan la asignación de coordenadas y advierten que un mapa literario no es una copia del mundo, sino una interpretación. Khojasteh et al. (2026) presentan YARN, un framework que abstrae eventos y personajes de historias ficticias en grafos y evalúa el mapeo de estructuras narrativas y el razonamiento analógico. El trabajo aporta una representación simbólica de la estructura narrativa, pero no genera coordenadas cuantitativas ni evalúa la fidelidad espacial del grafo.

Louwerse y Benesh (2012) cierran el eje con una contribución empírica: la estructura espacial de un mundo ficticio es recuperable a partir de las coocurrencias léxicas. Su método, basado en análisis semántico latente y escalamiento multidimensional, correlaciona de forma moderada con los mapas auténticos. El hallazgo fundamenta la viabilidad de reconstruir espacios ficticios desde el lenguaje, pero también marca un límite: la correlación es moderada, el método es pre-LLM y no produce una anotación verificable.

El balance de este eje muestra una separación persistente. Los sistemas de geocodificación resuelven lugares reales con métricas claras, mientras que los sistemas de solver construyen geometrías internamente coherentes a partir de las relaciones que reciben. La cartografía literaria aporta categorías y advertencias sobre la ambigüedad del espacio narrado. La articulación de estas líneas en una representación intermedia única con validez comprobable aparece como un tema abierto.

## 4.4. Matriz comparativa del estado del arte

La Tabla 4.1 resume los trabajos más relevantes de los tres ejes. Las columnas indican el enfoque, el tipo de espacio tratado, la entrada, el mecanismo de validación y las limitaciones reportadas en los propios trabajos.

**Tabla 4.1.** Matriz comparativa del estado del arte.

| Autor y año | Enfoque principal | Tipo de espacio | Entrada | Validación espacial | Alcance y limitaciones reportadas |
|---|---|---|---|---|---|
| Kordjamshidi et al. (2010) | Esquema SpRL: trajector, landmark, indicador | Real y abstracto | Oraciones en inglés | Anotación y acuerdo | Esquema original para inglés |
| Rawsthorne et al. (2023) | BERT para entidades y relaciones anidadas | Real | Textos descriptivos en francés | Corpus anotado y grafo | Francés y dominio acotado |
| Ezeani et al. (2023) | Framework de narrativas espaciales con spaCy | Real | Guías de viaje | Corpus y extracción de entidades | Evaluación centrada en entidades |
| Hu et al. (2023) | Revisión de reconocimiento de referencias | Real | Textos diversos | Comparación de pipelines | Detección, resolución y geocodificación |
| Hu et al. (2024) | LLM ligero + conocimiento geográfico | Real | Noticias | Accuracy@161 km = 0,91 | Topónimos en textos de noticias |
| Alex et al. (2019) | Edinburgh Geoparser | Real e histórico | Textos literarios e históricos | Gazetteer histórico | Lugares reales e históricos |
| Gritta et al. (2020) | Guía de evaluación de geoparsing | Real | Texto web | Accuracy@161 km, error medio | Evaluación de la resolución de topónimos |
| Yang et al. (2025) | Hybrid Mind: LLM + solver | Ficticio e hipotético | Descripciones verbales | Solver de restricciones; 74/105 | Descripciones controladas |
| Rizvi et al. (2024) | Benchmarks SpaRC y SpaRP | Abstracto | Textos sintéticos | Verificación simbólica | Razonamiento en conjuntos de oraciones |
| Yamada et al. (2024) | Integración de trayectoria | Artificial | Instrucciones de navegación | Posición contra referencia | Integración de trayectoria |
| Fulman et al. (2024) | Sesgos espaciales en LLM | Abstracto | Tareas de percepción | Exactitud antes y después del sesgo | Sesgos espaciales sistemáticos |
| Fernando et al. (2026) | QLoRA sobre Mistral-7B | Real | Descripciones de localidad | Accuracy@10 km = 70,43 %; MAE = 41,95 km | Descripciones con datos geográficamente anclados |
| Luo et al. (2025) | Multi-agente con function calling | Real | Instrucciones y datos GIS | APIs y cómputo determinista | Análisis geoespacial con herramientas |
| Piatti et al. (2011) | Literary Atlas of Europe | Real y ficticio | Textos literarios | Tipología y visualización | Tipología y visualización |
| Piatti y Hurni (2011) | Cartografía de mundos ficticios | Ficticio | Textos literarios | Análisis de ambigüedad | Fuentes de ambigüedad cartográfica |
| Khojasteh et al. (2026) | YARN: grafos narrativos | Ficticio | Historias | Estructura narrativa | Grafos de estructura narrativa |
| Louwerse y Benesh (2012) | Coocurrencia léxica y MDS | Ficticio | Novelas | Correlación con mapas (r = 0,46–0,57) | Correlación moderada con mapas auténticos |

## 4.5. Identificación de la brecha

La revisión muestra que cada eje ha avanzado por separado. La extracción dispone de esquemas y de una tradición de anotación consolidada en inglés y en francés. La evaluación del razonamiento advierte que el modelo no puede ser la única fuente de verdad espacial y que las arquitecturas híbridas mejoran el cálculo cuando se delega a componentes externos. El anclaje y la cartografía producen geometrías y mapas a partir de las relaciones que reciben.

Los temas abiertos que se desprenden de esta literatura se concentran en la articulación de estas líneas. Uno es la extensión de los esquemas de anotación a otros idiomas y géneros textuales. Otro es la definición de criterios comunes para distinguir lugares, marcos y clases genéricas cuando un texto describe espacios reales y ficticios. El tercero es la construcción de protocolos que permitan evaluar la extracción y la fase cartográfica con métricas separadas, de modo que los avances en una etapa puedan atribuirse correctamente.

# 5. Marco teórico

El marco teórico expone los conceptos y formalismos que sustentan la investigación sobre extracción y reconstrucción de información espacial. Su función es explicar cómo se representa la información espacial, cómo se extrae, cómo se valida y cómo se mide, sin avanzar decisiones de implementación. Se revisan los modelos de lenguaje y el procesamiento de lenguaje natural, la extracción de información, el lenguaje espacial y sus esquemas de anotación, el razonamiento espacial, el geoparsing y los sistemas de información geográfica.

## 5.1. Modelos de lenguaje de gran escala y procesamiento de lenguaje natural

La arquitectura Transformer es la base de los LLM contemporáneos. Codifica el texto mediante capas de autoatención que ponderan la relevancia de cada token respecto de los demás y permiten capturar dependencias de largo alcance sin la degradación de las redes recurrentes. En cada capa, el mecanismo de atención calcula una combinación ponderada de valores de contexto (consultas, claves y valores) de modo que el modelo asigna pesos mayores a los elementos relevantes para la predicción de cada posición (Vaswani et al., 2017). Los modelos generativos actuales emplean por lo general arquitecturas de solo decodificador, entrenadas con el objetivo de predecir el siguiente token sobre grandes volúmenes de texto.

La interacción con el modelo se materializa mediante el *prompt*, el texto de entrada que condiciona la generación. El diseño de prompts sistematiza la formulación de instrucciones, el formato de la respuesta y los ejemplos. El *few-shot prompting* incorpora ejemplos anotados en el contexto para inducir el comportamiento deseado sin modificar los pesos. El *zero-shot prompting* no incorpora ejemplos y exige que el modelo infiera la tarea a partir de la instrucción. La diferencia entre ambas condiciones es relevante para el proyecto porque permite medir cuánto aporta el contexto y cuánto depende del conocimiento previo del modelo.

Para que la salida sea procesable por un sistema externo, los LLM incorporan mecanismos de formato estructurado. El modo JSON restringe la respuesta a un esquema definido y garantiza que pueda analizarse sin ambigüedad sintáctica. La decodificación restringida (mediante gramáticas, autómatas o esquemas) impide que el modelo genere tokens incompatibles con el formato. El *function calling* permite que el modelo solicite la ejecución de una función determinista y utilice su resultado como argumento de la siguiente generación; de este modo, una consulta a un gazetteer o un cálculo geométrico se delega a un componente confiable. La salida estructurada garantiza validez sintáctica, no corrección semántica: un JSON perfecto puede contener una relación falsa, una entidad inventada o una evidencia que no aparece en el texto.

El fenómeno crítico de esta tecnología es la alucinación: la generación de contenido fluido y plausible pero fácticamente falso o no sustentado. Se origina en la naturaleza estocástica de la predicción y en la ausencia de una conexión directa entre el modelo y el mundo; no existe una señal interna que indique si una afirmación es verdadera. En aplicaciones geoespaciales, la alucinación de coordenadas, distancias o relaciones impacta directamente la exactitud del mapa. Por esa razón, la trazabilidad exige que cada elemento extraído tenga una evidencia textual verificable y que los componentes deterministas comprueben la coherencia antes de aceptar la anotación.

La recuperación aumentada por generación (*Retrieval-Augmented Generation*, RAG) combina al modelo con un índice externo de documentos. En la extracción de información espacial, la evidencia debe provenir del texto que se anota, por lo que un recuperador externo introduciría información ajena al documento. La consulta a gazetteers para lugares reales constituye una operación de resolución, no de generación, y se distingue de la recuperación documental.

## 5.2. Extracción de información lingüística

La extracción de información descompone una oración en datos estructurados mediante tres mecanismos complementarios: reconocimiento de entidades, extracción de relaciones y resolución de correferencias.

El reconocimiento de entidades nombradas identifica y clasifica menciones en categorías predefinidas. Para el dominio espacial interesan las categorías `LOCATION` (ubicaciones genéricas como río, bosque o valle), `GPE` (entidades político-administrativas como países, ciudades o regiones), `FACILITY` (construcciones como castillo, estación o universidad) y `REGION` (áreas delimitadas). En textos narrativos, el reconocimiento debe distinguir además los apelativos cotidianos ("la ciudad", "el castillo") de los topónimos propios, y debe decidir si una mención designa un lugar o una clase de lugar. Esa decisión no es trivial: "el río" puede ser un curso concreto del relato o una clase genérica sin coordenadas.

La extracción de relaciones formaliza las conexiones semánticas entre entidades mediante tripletas del tipo sujeto–predicado–objeto. De "el castillo está al norte del río" se deriva la tripleta (castillo, `north_of`, río). En el dominio espacial, los predicados relevantes corresponden a relaciones direccionales (`north_of`, `southeast_of`), topológicas (`inside`, `adjacent_to`, `surrounds`), de distancia (`distance_of`) y de conectividad (`connects_to`). La construcción de un grafo a partir de estas tripletas permite representar la estructura descriptiva del texto y detectar contradicciones mediante la composición de relaciones.

La resolución de correferencias restablece las dependencias entre una mención y sus referentes previos: pronombres ("él", "ella"), deícticos ("allí", "este lugar", "más allá") y descripciones definidas ("la ciudad", "el castillo"). Su incorporación asegura que todas las menciones de una misma entidad confluyan en un único nodo y evita duplicaciones y relaciones inconsistentes. En textos narrativos, la correferencia puede cruzar oraciones y párrafos, y su resolución incorrecta es una fuente frecuente de errores en cadena.

La extracción de entidades anidadas merece una mención aparte. En español, una mención espacial puede contener otra: "la orilla norte del río" contiene "la orilla norte" y "el río"; "la puerta del castillo" contiene "la puerta" y "el castillo". Un esquema que solo admite spans disjuntos pierde esta estructura y impide representar la relación de pertenencia. Rawsthorne et al. (2023) muestran que el anidamiento es frecuente y que un modelo basado en BERT puede abordarlo con una codificación adecuada. Los esquemas jerárquicos admiten spans anidados y registran la cabeza de cada mención para distinguir el núcleo del modificador.

La evaluación de la extracción distingue dos regímenes de coincidencia. En el régimen **estricto**, una predicción se considera correcta solo si los límites del span coinciden exactamente con la referencia. En el régimen **relajado**, se acepta un solapamiento mínimo o una coincidencia de la cabeza. El régimen estricto es más informativo para la trazabilidad, porque una evidencia desplazada no permite verificar la afirmación; el relajado es más tolerante con las diferencias de criterio entre anotadores.

## 5.3. Lenguaje espacial y esquemas de anotación

El procesamiento del lenguaje espacial traduce la gramática humana en estructuras con significado geométrico o geográfico. El formalismo SpRL define tres componentes: el **trajector**, entidad que se desea posicionar; el **landmark**, entidad de referencia; y el **indicador**, preposición o frase que expresa la relación, junto con la información métrica asociada (Kordjamshidi et al., 2010). A esta tríada se añaden las relaciones topológicas, las rutas y las medidas.

La anotación espacial se estandariza en esquemas como ISO-Space y en campañas como SpaceEval (Pustejovsky et al., 2015). ISO-Space propone una ontología de tipos espaciales (objetos, lugares, movimientos) y de relaciones (ubicación, medida, dirección) destinada a corpus heterogéneos. SpaceEval operacionaliza el etiquetado de roles espaciales sobre textos anotados y proporciona un punto de comparación entre sistemas. Ambos esquemas se diseñaron para el inglés y no cubren todos los fenómenos del español.

## 5.4. Razonamiento espacial y solver de restricciones

El razonamiento espacial agrupa las bases matemáticas y lógicas que permiten inferir relaciones geométricas y validar la consistencia de un espacio sin recurrir a un mapa visual. Se distinguen dos familias: el razonamiento cualitativo y el razonamiento cuantitativo.

El razonamiento espacial cualitativo (QSR) modela el espacio mediante relaciones simbólicas en lugar de coordenadas exactas, lo que resulta adecuado para la vaguedad del lenguaje ("al norte", "lejos de", "junto a"). El cálculo de regiones conexas (RCC8) es el formalismo topológico de referencia: define ocho relaciones disjuntas y exhaustivas entre regiones (desconectado, conectado externamente, solapamiento parcial, igual, parte propia tangencial, parte propia no tangencial y sus inversas) que capturan la posición relativa sin métrica (Randell et al., 1992). Complementariamente, las lógicas de dirección cardinal modelan las ocho direcciones principales y sus composiciones. Las tablas de composición permiten inferir una relación a partir de dos y detectar contradicciones con complejidad constante.

El razonamiento cuantitativo representa cada entidad mediante una posición y resuelve un sistema de restricciones. Es el enfoque habitual para los espacios ficticios, donde no hay coordenadas absolutas pero sí relaciones y distancias relativas. La formalización es la siguiente.

Sea *E = {e₁, …, eₙ}* el conjunto de entidades ficticias que se desea posicionar. Para cada entidad *i* se busca una posición *pᵢ = (xᵢ, yᵢ)* en el plano. El sistema puede fijar un origen y una escala para eliminar los grados de libertad globales: *p₀ = (0, 0)* y *||p₁ − p₀|| = 1*. Sin esta fijación, cualquier traslación, rotación o cambio de escala de una solución válida también sería una solución válida.

Las **restricciones duras** codifican las relaciones que el texto afirma de forma explícita. Si la entidad *i* está al norte de *j*, se impone *yᵢ − yⱼ ≥ ε*. Si está al noreste, se impone *xᵢ − xⱼ ≥ ε* y *yᵢ − yⱼ ≥ ε*. Si se declara una distancia *dᵢⱼ*, se impone *||pᵢ − pⱼ|| = dᵢⱼ*, o bien *dᵢⱼ − δ ≤ ||pᵢ − pⱼ|| ≤ dᵢⱼ + δ* cuando la distancia tiene un margen de incertidumbre. Las relaciones topológicas RCC8 se traducen en restricciones geométricas sobre puntos, líneas o regiones. Finalmente, se impone que dos entidades distintas no ocupen la misma posición si el texto las distingue.

Las **restricciones blandas** codifican las relaciones cualitativas y las preferencias. "Cerca" no fija una distancia, pero sugiere que la distancia debe ser menor que la de "lejos"; "al norte" puede admitir un margen angular. Cada restricción blanda *c* tiene un peso *w_c* y una función de pérdida *ℓ_c(p)* que mide cuánto se aleja la solución de la relación deseada. La función objetivo combina la suma ponderada de las pérdidas con un término de regularización que evita soluciones arbitrarias:

min sobre *p* de  *Σ_c w_c · ℓ_c(p) + λ · Σ_i ||pᵢ − pᵢ⁰||²*

donde *pᵢ⁰* es una posición inicial, por ejemplo la sugerida por el LLM o por un mapa de referencia, y *λ* controla el peso de la regularización. Si *λ* es demasiado bajo, el solver puede producir posiciones que satisfacen las restricciones pero se alejan de la interpretación inicial; si es demasiado alto, la solución se apega a la posición inicial y desaprovecha las restricciones del texto.

Cuando el sistema es **infactible** (porque las restricciones duras se contradicen) se introducen variables de holgura *s_c ≥ 0* y se resuelve un problema relajado:

min sobre *p, s* de  *Σ_c w_c · s_c + λ · Σ_i ||pᵢ − pᵢ⁰||²*

sujeto a las restricciones relajadas. Las holguras mayores que un umbral se reportan como conflictos. El solver no inventa una posición para "arreglar" el mapa: registra la contradicción y la deja disponible para revisión humana.

La implementación puede resolverse con optimización no lineal, como `scipy.optimize.least_squares` o `SLSQP`, para problemas pequeños, con programación lineal entera u `OR-Tools` si se discretiza el espacio, o con `Z3` si se requiere razonamiento simbólico. Para distancias continuas, la optimización no lineal es la opción natural. La solución puede validarse posteriormente con reglas deterministas, de modo que el solver no se convierta en una fuente de verdad independiente.

## 5.5. Geoparsing y sistemas de información geográfica

La georreferenciación distingue tres etapas conceptualmente estrictas. El **geoparsing** identifica las expresiones lingüísticas espaciales en el texto: topónimos, relaciones y descripciones de localidad. La **georresolución** desambigua el lugar específico al que se refiere cada mención, resolviendo la polisemia de los topónimos. La **geocodificación** asigna coordenadas numéricas (latitud y longitud) a un lugar ya resuelto. La separación permite atribuir a cada etapa sus propios mecanismos de error y sus propias métricas.

Los **gazetteers** son índices de nombres geográficos que asocian topónimos con coordenadas, tipos de lugar y jerarquías administrativas. Entre los más relevantes destacan OpenStreetMap, GeoNames, Wikidata y Nominatim. La elección y combinación del gazetteer determina el alcance histórico y lingüístico de la georresolución. Un gazetteer contemporáneo puede no contener un topónimo histórico, y uno global puede devolver decenas de candidatos para un nombre ambiguo. La estrategia de consulta encadenada (probar un gazetteer, luego otro y conservar el primer resultado aceptable) es una forma de mitigar la cobertura incompleta, aunque introduce dependencia del orden de consulta.

El estándar **GeoJSON** organiza la información espacial en tres niveles: *Features* (objetos geográficos con propiedades), *Geometries* (puntos, líneas, polígonos y otras estructuras con coordenadas) y *Properties* (atributos descriptivos). Su uso como formato de intercambio garantiza la interoperabilidad con sistemas de información geográfica y permite visualizar la representación con herramientas estándar. En la cartografía de espacios narrados, las entidades pueden serializarse como puntos, las rutas como líneas y los atributos conservar la clase de lugar, el marco, la incertidumbre y la evidencia.

La incertidumbre espacial merece un tratamiento explícito. Una coordenada puede ser exacta, aproximada o relativa. Un lugar real geocodificado tiene una incertidumbre que depende del gazetteer y de la ambigüedad del nombre; una descripción relativa tiene una incertidumbre que depende de la distancia y del marco de referencia; un lugar ficticio tiene una incertidumbre que depende de las restricciones y de la calidad de la extracción. Una representación adecuada no elimina esa incertidumbre, sino que la registra y la reporta en el mapa, de modo que el usuario pueda distinguir una posición bien sustentada de una posición conjetural.

# 6. Propuesta de solución

## 6.1. Visión general y alcance

La propuesta consiste en un sistema de extracción de información espacial desde textos en español, con una fase secundaria de anclaje y reconstrucción cartográfica. El núcleo es la anotación: convertir el texto en una representación intermedia de entidades, relaciones, rutas y evidencia, validada por componentes deterministas y evaluada contra una referencia humana. El mapa es una consecuencia de esa anotación, no su sustituto.

El alcance se organiza en torno a cuatro elementos. El esquema de anotación define el contrato de datos y permite comparar sistemas. El corpus estratificado en español aporta la referencia humana sin la cual no hay evaluación posible. El pipeline de extracción con salida estructurada y validadores deterministas constituye el baseline B4, y el extractor Actor–Crítico B5 añade crítica acotada y reparación con límite de iteraciones. La geocodificación, el solver de restricciones y la generación de GeoJSON se tratan como fase secundaria y como demostración de extremo a extremo.

El alcance excluye tres aspiraciones. No se promete un mapa exacto de cualquier texto, porque su calidad está acotada por la calidad de la extracción y por la disponibilidad de un mapa de referencia. Tampoco se promete resolver la ambigüedad total del lenguaje, ya que los casos dudosos se registran y se derivan a adjudicación humana. Por último, el sistema no es multilingüe: el esquema, la guía y el corpus son en español, y la transferencia a otras lenguas queda como trabajo futuro.

La Figura 6.1 resume la arquitectura. El texto entra por un preprocesamiento determinista; la extracción produce una anotación conforme al esquema; la validación de esquema y la validación de reglas comprueban la forma y la coherencia; y solo entonces se ejecuta la fase secundaria de anclaje, solver y mapa. La línea punteada indica el bucle de crítica y reparación que añade B5.

![Arquitectura general del sistema](figuras/figura_6_1_arquitectura.png)

**Figura 6.1.** Arquitectura general del sistema. La extracción y la validación constituyen el núcleo; el anclaje, el solver y el mapa son una fase secundaria. La línea punteada representa el bucle Actor–Crítico de B5.

## 6.2. Definición formal de la tarea

La tarea se define como una función *f* que, dado un texto *T* compuesto por oraciones *s₁, …, sₙ*, produce una anotación *A = (E, R, Rt, Ev)*. El conjunto *E* contiene entidades espaciales; *R*, relaciones; *Rt*, rutas; y *Ev*, evidencias textuales. Cada entidad tiene un identificador, uno o más spans, una cabeza, un tipo, una clase de lugar, una evidencia y un estado. Cada relación tiene dos o más argumentos, un predicado de un inventario controlado, una evidencia y una marca de explicititud. Cada ruta tiene un origen, un destino, una secuencia ordenada de pasos y una evidencia por paso.

La anotación es válida cuando todos los campos obligatorios están presentes y los valores pertenecen a los vocabularios admitidos. También debe ocurrir que cada relación apunte a entidades existentes, que cada paso de ruta tenga una entidad y una acción válidas y que cada span aparezca en el texto con los límites correctos. La coherencia espacial cierra la comprobación: las relaciones no forman ciclos contradictorios, las distancias encajan con las posiciones derivadas y las relaciones topológicas no se contradicen.

La calidad de la anotación se mide contra una referencia humana *G* mediante precisión, exhaustividad y F1, desagregadas por etapa. El objetivo es maximizar el F1 micro sobre el conjunto de prueba, sujeto a las restricciones de validez y a un presupuesto de coste. La formulación reconoce un compromiso explícito: un sistema que extrae mucho y se equivoca mucho puede tener una exhaustividad alta y una precisión baja; un sistema que extrae poco y acierta puede tener una precisión alta y una exhaustividad baja. El F1 equilibra ambos, y el análisis de errores explica el equilibrio.

La tarea se descompone en cinco subtareas evaluables de forma independiente: detección de menciones, tipado de entidades, clasificación de lugar, extracción de relaciones y extracción de rutas. A ellas se añade la verificación de evidencia, que no es una subtarea separada sino una condición transversal. Esta descomposición permite atribuir cada error a una etapa y evita que una métrica global oculte un fallo sistemático.

## 6.3. Esquema de anotación y representación intermedia

El contrato de datos es el esquema v0.2, cuya forma ejecutable es un JSON Schema 2020-12. El esquema define entidades, relaciones n-arias, rutas y pasos, e incorpora evidencia obligatoria, polaridad, modalidad, deixis, genericidad y una posición nula durante la extracción. La evidencia de una entidad es la mención mínima con determinante y sin preposición; la de una relación es el predicado con su argumento contiguo. Esta convención reduce la variabilidad entre anotadores y facilita la verificación automática.

El esquema se acompaña de 27 reglas de validación (A000–A026). Veintiséis se aplican de forma automática y una (la negación no marcada) queda como revisión manual. Las reglas cubren la coherencia de offsets, la existencia de las entidades referidas, la ausencia de tripletas duplicadas, la coherencia entre pasos y extremos de ruta, la validez de los enums, la correspondencia entre evidencia y texto y la coherencia del campo `status`. Este último distingue un vacío legítimo (`no_spatial_content`) de un fallo de extracción (`error`), de modo que una oración sin contenido espacial no se confunde con una omisión del sistema.

La cadena de anotación se implementó con INCEpTION (Klie et al., 2018). Un conversor traduce la exportación WebAnno TSV 3.3, con offsets en unidades UTF-16, al JSON del esquema, con offsets en code points Unicode, y realiza el camino inverso. El *round-trip* semántico es exacto en los ejemplos de referencia y las pruebas cubren caracteres fuera del plano básico y spans apilados. La guía de anotación documenta las convenciones, los casos límite y los ejemplos de calibración.

## 6.4. Arquitectura del extractor

### 6.4.1. Pipeline lineal (B4)

El pipeline lineal implementa el Hito A de la propuesta: `preprocess → extract → validate_schema → repair_schema → validate_rules → finalize`. No tiene bucle de crítica ni de reparación con LLM. Sus etapas son las siguientes.

1. **Preprocesamiento determinista.** Segmenta el texto en oraciones, normaliza espacios y comillas, detecta candidatos de gazetteer y resuelve coreferencias simples. No interpreta relaciones ni asigna coordenadas.
2. **Extracción con LLM.** El modelo recibe el texto, el esquema de salida y, en la condición *few-shot*, un conjunto de ejemplos. Devuelve una anotación JSON conforme al contrato.
3. **Validación de esquema.** Comprueba tipos, campos obligatorios y vocabularios. Los errores de formato se reparan de forma determinista cuando es posible; si no, se registran.
4. **Reparación determinista.** Normaliza confianza, completa campos derivables, elimina referencias colgantes y realinea spans. No cambia el contenido semántico.
5. **Validación de reglas.** Comprueba evidencia, referencias, ciclos, distancias, duplicados y coherencia entre pasos y extremos de ruta.
6. **Congelamiento y registro.** Guarda la anotación, las advertencias, las reparaciones y la versión del esquema y del modelo.
El pipeline lineal es el baseline principal de la propuesta porque aísla el efecto de la validación sin el coste del bucle. Si B4 no mejora a B1, el problema no está en la falta de iteraciones sino en la calidad de la extracción o en la definición del esquema.

### 6.4.2. Extractor Actor–Crítico (B5)

El extractor iterativo añade dos nodos al pipeline lineal: `critique` y `repair`. El Actor es el LLM que produce o corrige la anotación; el Crítico es un componente mixto de reglas y LLM acotado que emite una lista estructurada de problemas con código y evidencia. La Figura 6.2 muestra el flujo.

![Bucle Actor–Crítico del extractor](figuras/figura_6_2_actor_critico.png)

**Figura 6.2.** Bucle Actor–Crítico de B5. La validación de esquema y la validación de reglas son deterministas; la crítica semántica se limita a afirmaciones concretas y la reparación solo modifica los elementos señalados.

El Crítico no recibe la instrucción abierta de "encontrar todos los errores". Verifica afirmaciones concretas: si el texto sustenta una relación candidata, con el span exacto; si una entidad dudosa pertenece a una clase de lugar, con justificación textual; y si una ruta respeta el orden de los pasos y las acciones. Este diseño sigue el principio de verificación en cadena: preguntas cerradas y verificables, no crítica libre. Reduce la confirmación del propio Actor y produce evidencia auditable.

La regla de oro es que una corrección del Crítico que no pueda señalar un span del texto se rechaza. La opinión sin evidencia no modifica la anotación. El bucle termina cuando la validación de reglas no reporta problemas, cuando se alcanza `max_iterations` (2 o 3 por defecto) o cuando la reparación no cambia la anotación. En los dos últimos casos se conserva el conflicto y se marca el documento como `valid_with_warnings` o `inconsistent`.

El coste se registra por documento: número de llamadas, tokens y latencia. Se mide la ganancia marginal de cada iteración. Si la tercera no mejora el F1 en desarrollo, se elimina. Un extractor mejor pero diez veces más caro debe justificarlo; un bucle que no aporta es un hallazgo, no un fracaso.

### 6.4.3. Validadores deterministas

El Crítico no puede depender solo de otro LLM. Los validadores deterministas se ejecutan sin modelo y cubren los errores que una regla puede decidir sin ambigüedad. La Tabla 6.1 resume los principales.

**Tabla 6.1.** Validadores deterministas del extractor.

| Código | Regla | Acción |
|---|---|---|
| E001 | La evidencia no aparece en el texto o el span está fuera de rango | Error; reparar |
| E002 | Una relación referencia una entidad inexistente | Error; reparar |
| E003 | Ciclo de dirección contradictorio | Error; reparar o marcar |
| E004 | Distancia incompatible con las posiciones derivadas | Advertencia o error |
| E005 | Tipo de entidad fuera del vocabulario | Error de esquema |
| E006 | Predicado de relación fuera del inventario | Error de esquema |
| E007 | Paso de ruta sin entidad o sin acción válida | Error; reparar |
| E008 | Entidad duplicada con nombre normalizado y geometría compatible | Advertencia; fusionar o marcar |
| E009 | Relación RCC8 incompatible con la geometría calculada | Error; marcar |
| E010 | Confianza fuera del intervalo [0, 1] | Error de esquema |
| E011 | Relación implícita sin `derived_from` | Error; reparar |
| E012 | Entidad literal sin clase de lugar o sin geometría | Error; reparar |

La precedencia es explícita: los errores de esquema se corrigen antes que los semánticos; las reparaciones deterministas se aplican antes de invocar al LLM; y el modelo solo interviene cuando la corrección exige reinterpretar el texto. Esta precedencia evita que una reparación cosmética oculte un problema semántico.

### 6.4.4. Reproducibilidad y trazabilidad

La reproducibilidad se sostiene en cinco decisiones. Primera, versión fija del modelo, del tokenizador y de las bibliotecas. Segunda, temperatura 0 y semilla cuando el proveedor lo permite. Tercera, caché de respuestas indexada por el hash del prompt y del texto. Cuarta, registro de la versión del esquema, del corpus y de las particiones. Quinta, *scripts* de evaluación que producen las mismas métricas a partir de las predicciones guardadas.

La trazabilidad se sostiene en la evidencia. Cada entidad, relación y paso de ruta conserva el span que lo respalda; cada reparación se registra con su código y su diff; cada conflicto se conserva con su motivo. Un documento puede ser reconstruido desde el texto hasta la decisión final sin depender de la memoria del anotador ni del historial de chat del modelo.

## 6.5. Corpus y protocolo de anotación

La búsqueda realizada no identificó un corpus estándar en español con anotación equivalente a la de recursos anotados desarrollados para otras lenguas, como SpaceEval o el corpus anotado de Rawsthorne et al. (2023). Estos recursos se construyeron para el inglés y el francés y responden a objetivos propios, por lo que la evaluación exige un corpus en español. El recurso se anota con un esquema que extiende el etiquetado de roles espaciales e incorpora evidencia y rutas.

El corpus comprende 500 oraciones, aproximadamente 15 000–20 000 tokens, distribuidas en cuatro estratos. La Tabla 6.2 resume la composición.

**Tabla 6.2.** Composición del corpus por estrato y partición.

| Estrato | Género | Piloto | Desarrollo | Prueba | Total |
|---|---|---|---|---|---|
| S1 | Geográfico y de viaje | 15 | 45 | 90 | 150 |
| S2 | Literario clásico | 15 | 45 | 90 | 150 |
| S3 | Ficción con geografía inventada | 10 | 30 | 60 | 100 |
| S4 | Crónica histórica y relato de viaje | 10 | 30 | 60 | 100 |
| **Total** |  | **50** | **150** | **300** | **500** |

Las particiones se asignan por grupo de fuga (el texto completo) y no por oración, para evitar que fragmentos del mismo texto aparezcan en desarrollo y en prueba. Los criterios de inclusión exigen texto en español, al menos una relación espacial explícita o una ruta, longitud de 15–80 palabras por oración y licencia compatible con el uso académico. Se excluyen fragmentos sin contenido espacial, texto duplicado y traducciones automáticas no revisadas.

Las fuentes son obras de dominio público (*Don Quijote*, crónicas de Indias y relatos de viaje del siglo XIX), artículos de Wikipedia en español con licencia CC BY-SA y textos ficticios de dominio público o escritos para el proyecto. Cada documento se registra con identificador, título, autor, año, URL, licencia y fecha de descarga. No se usa texto cuya licencia impida la redistribución del corpus anotado.

## 6.6. Baselines y ablaciones

La comparación se organiza en seis baselines. La Tabla 6.3 los resume.

**Tabla 6.3.** Baselines del proyecto.

| ID | Sistema | Propósito |
|---|---|---|
| B0 | Reglas y expresiones regulares + gazetteer | Cota inferior; muestra cuánto aporta el LLM |
| B1 | LLM zero-shot con JSON Schema | Línea base principal de la literatura |
| B2 | LLM few-shot (5–10 ejemplos) | Efecto del prompting |
| B3 | Modelo abierto con LoRA/QLoRA | Viabilidad del ajuste ligero |
| B4 | Pipeline lineal + validadores deterministas | Aporte de la validación sin bucle |
| B5 | Extractor iterativo Actor–Crítico | Propuesta |

B0 es una cota inferior deliberadamente simple: reconoce solo los lugares de su gazetteer y las rutas que puede detectar con patrones. Su utilidad no es competir con el LLM, sino mostrar qué se gana y qué se pierde cuando se introduce el modelo. B1 y B2 aíslan el efecto del contexto. B3 explora si un modelo abierto ajustado con 500 oraciones puede competir con un modelo propietario; se usa validación cruzada de cinco pliegues y se reporta como exploración, no como requisito. B4 añade la validación determinista sin bucle. B5 añade la crítica y la reparación.

Las ablaciones aíslan el efecto de cada componente. La Tabla 6.4 las resume.

**Tabla 6.4.** Ablaciones del proyecto.

| Ablación | Qué se elimina | Qué se mide |
|---|---|---|
| A1 | Crítico LLM (solo reglas) | Aporte de la crítica semántica |
| A2 | Validadores deterministas (solo LLM) | Riesgo de autocorrección sin retroalimentación |
| A3 | Evidencia obligatoria | Efecto en trazabilidad y alucinación |
| A4 | Few-shot | Sensibilidad al contexto |
| A5 | 1, 2 y 3 iteraciones | Ganancia marginal y coste |
| A6 | Salida estructurada restringida | Errores de formato y su impacto |
| A7 | Preanotación en el corpus | Sesgo del anotador |

Los modelos candidatos son un LLM de referencia (GPT-4o, Claude o Gemini, con versión fijada) para medir el techo de calidad y modelos abiertos (Qwen2.5-7B/14B, Llama-3.1-8B y Mistral-7B) para reproducibilidad y coste. La decodificación restringida se implementa con vLLM y Outlines/xGrammar o con un JSON Schema estricto, y los embeddings, si se usan, provienen de un modelo multilingüe abierto. La salida estructurada garantiza validez sintáctica, no corrección semántica.

## 6.7. Métricas y protocolo de evaluación

La evaluación distingue la calidad de la extracción, la validez formal de la salida, la capacidad de reparación, la exactitud de la geocodificación y la fidelidad de la reconstrucción de espacios ficticios. Cada familia responde a una pregunta distinta y ninguna sustituye a las demás.

### 6.7.1. Extracción

Para un conjunto de evaluación con *N* documentos, se consideran los aciertos (*TP*), los falsos positivos (*FP*) y los falsos negativos (*FN*) según el régimen de coincidencia adoptado. La precisión, la exhaustividad y el F1 se calculan como:

P = TP / (TP + FP)

R = TP / (TP + FN)

F1 = 2 · P · R / (P + R)

La micro-F1 suma *TP*, *FP* y *FN* sobre todas las clases y constituye la métrica principal. La macro-F1 promedia el F1 por clase y expone el rendimiento en clases minoritarias. El F1 por etapa desagrega el resultado en detección de menciones, tipado de entidades, relaciones y rutas, y el F1 por categoría de relación distingue dirección, topología, distancia y conectividad. El *Exact Match* (EM) por documento mide la proporción de documentos cuya anotación coincide exactamente con la referencia y se reporta como complemento, no como criterio único.

### 6.7.2. Validez y evidencia

La tasa de validez de esquema (SVR) mide la proporción de salidas que satisfacen el esquema:

SVR = número de salidas válidas / número de salidas

La tasa de evidencia anclada (EGR) mide la proporción de elementos predichos cuya evidencia se solapa con la evidencia de referencia:

EGR = número de elementos con evidencia verificable / número de elementos predichos

La tasa de alucinación (HR) mide la proporción de elementos sin soporte textual, determinada por adjudicación humana sobre una muestra:

HR = número de elementos sin soporte / número de elementos predichos

La SVR funciona como control de sanidad: con decodificación restringida se espera cercana a 1 y no constituye una contribución en sí misma. La EGR y la HR distinguen una extracción trazable de una extracción plausible.

### 6.7.3. Reparación

La tasa de detección de conflictos (CDR) mide la capacidad del crítico para encontrar inconsistencias:

CDR = número de conflictos detectados / número de conflictos inyectados o reales

La tasa de reparación exitosa (RSR) mide las correcciones que no introducen nuevos errores:

RSR = número de conflictos corregidos correctamente / número de conflictos detectados

La tasa de regresión (RR) mide el coste de reparar:

RR = número de elementos válidos que se rompen al reparar / número de elementos válidos antes de reparar

La ganancia por iteración se define como ΔF1(k) = F1(k) − F1(k−1). Si la tercera iteración no mejora el F1 en desarrollo, se elimina y se reporta el resultado.

### 6.7.4. Geocodificación

Para lugares reales con coordenada de referencia, la exactitud a una distancia *d* se define como:

Acc@d = número de predicciones con error ≤ d / número de predicciones

Se reportan Accuracy@161 km, el estándar de la literatura de resolución de topónimos, y Accuracy@10 km, más exigente y relevante para descripciones locales. El error absoluto medio (MAE) y el error absoluto mediano (MedAE) se definen como:

MAE = (1/n) · Σᵢ ||p̂ᵢ − pᵢ||

MedAE = mediana de ||p̂ᵢ − pᵢ||

La mediana es preferible a la media cuando hay valores atípicos, y se reportan ambas. La unidad se explicita siempre, porque confundir kilómetros con metros invalida la comparación.

### 6.7.5. Reconstrucción de espacios ficticios

Para comparar una configuración reconstruida *P̂* con un mapa de referencia *P∗*, se reportan cuatro medidas. El error de Procrustes mide el residuo tras la transformación óptima de similitud (traslación, rotación y escala):

Procrustes(P∗, P̂) = mínimo sobre s, R, t de ||P∗ − (s · R · P̂ + t)||_F

La correlación de distancias es el coeficiente de Pearson o Spearman entre las matrices de distancias por pares. El acuerdo direccional es la proporción de pares cuya dirección reconstruida difiere menos de 45° de la referencia. El acuerdo RCC8 es la proporción de pares cuya relación topológica coincide. Estas medidas evalúan la estructura del mapa, no su estética, y requieren un mapa de referencia que solo existe para un conjunto reducido de obras.

### 6.7.6. Intervalos y significancia

Cada métrica se reporta con un intervalo de confianza bootstrap al 95 %, calculado con 1000 remuestreos y semilla fija. Las comparaciones entre sistemas usan bootstrap pareado sobre los mismos documentos para controlar la variabilidad del corpus. Se reporta el tamaño del efecto, no solo el valor *p*, y se informa el número de casos por celda y los casos excluidos. No se reportan diferencias sin intervalo ni tamaño del efecto.

### 6.7.7. Protocolo de evaluación y acuerdo interanotador

La evaluación de la extracción exige una referencia humana. El corpus se organiza en 500 oraciones en español, distribuidas en cuatro estratos: textos geográficos y de viaje, narrativa clásica, ficción con geografía inventada y crónicas históricas. Las oraciones se asignan a desarrollo y prueba por grupo de fuga, entendido como el texto completo, y no por oración, para evitar que fragmentos del mismo texto aparezcan en ambas particiones. El conjunto de prueba se congela antes de ajustar prompts y umbrales y se usa una sola vez para la comparación final.

La anotación sigue cinco pasos: selección estratificada, preanotación automática, anotación manual, adjudicación de desacuerdos y control de calidad con revisión aleatoria del 10 % por un tercero. La preanotación reduce el coste, pero la anotación humana es la referencia. El 20 % del corpus se anota dos veces de forma independiente y, en la mitad de ese subconjunto, la segunda pasada se realiza sin preanotación para medir el sesgo de aceptación. El acuerdo se calcula con kappa de Cohen para las categorías y con alfa de Krippendorff para las anotaciones con varios anotadores. La fórmula de kappa es:

κ = (P_o − P_e) / (1 − P_e)

donde *P_o* es la proporción de acuerdos observados y *P_e* la proporción de acuerdos esperados por azar. Un kappa inferior a 0,60 obliga a revisar la guía y a repetir la calibración antes de congelar el corpus.

La comparación entre baselines se realiza sobre las mismas particiones. Los prompts, los umbrales y las reparaciones se ajustan solo en desarrollo y la configuración se congela antes de evaluar en prueba. La ejecución sobre prueba reporta media e intervalo bootstrap para cada métrica y compara B5 contra B4 y B1 con bootstrap pareado y tamaño del efecto, no solo con el valor *p*. Se ejecutan ablaciones para aislar el efecto de la crítica semántica, de los validadores deterministas, de la evidencia obligatoria, del *few-shot*, del número de iteraciones, de la salida estructurada y de la preanotación.

La evaluación se desagrega por etapa, por categoría de relación y por género textual. El análisis de errores se realiza sobre una muestra de 100 errores del mejor sistema, estratificada por etapa y género, con una taxonomía que comprende entidad no detectada, tipo incorrecto, clase de lugar incorrecta, relación no detectada, predicado incorrecto, dirección invertida, argumento incorrecto, distancia mal normalizada, orden de ruta incorrecto, acción incorrecta, evidencia mal alineada, inferencia no soportada, violación de esquema y correferencia no resuelta. Para cada categoría se reporta frecuencia, ejemplo y causa probable. Los resultados negativos se reportan como hallazgos, y las predicciones y los *scripts* se publican para permitir la reproducción.

## 6.8. Fase secundaria: anclaje, solver y mapa

La fase secundaria convierte una anotación validada en una representación cartográfica. Se ejecuta solo sobre documentos cuya anotación haya pasado las validaciones, y se evalúa por separado para no confundir la calidad de la extracción con la calidad del mapa.

Para los lugares reales, la geocodificación se realiza mediante el encadenamiento secuencial de gazetteers (GeoNames, Nominatim de OpenStreetMap y ArcGIS), conforme a la estrategia de consulta encadenada que alcanzó un Accuracy@161 km de 0,91 (Hu et al., 2024). Las menciones relativas a lugares reales, como "a diez kilómetros al noreste de la villa", se resuelven desplazando desde la coordenada del lugar ancla mediante una operación de rumbo y distancia. Esa operación es geométricamente exacta, pero hereda la incertidumbre de la coordenada del ancla y de la distancia declarada.

Para los lugares ficticios y mixtos, las relaciones extraídas se convierten en restricciones y se resuelve un sistema de posiciones relativas. El solver determina posiciones consistentes que minimizan el error global, con un término de regularización que evita soluciones arbitrarias. Si el sistema es infactible, se introducen holguras y se reportan los conflictos; no se inventa una posición para ocultarlos. Las posiciones resultantes se expresan en el sistema de referencia local del mundo narrado, con marcas de incertidumbre que se propagan desde la vaguedad de cada descripción.

El resultado se serializa en GeoJSON: las entidades como puntos, las rutas como líneas y los atributos con la clase de lugar, el marco, la incertidumbre y la evidencia. La visualización puede realizarse con Leaflet, QGIS u otra herramienta estándar. La demostración de extremo a extremo se ejecuta sobre 10–20 documentos, no sobre el corpus completo, porque su objetivo es mostrar la viabilidad del flujo y no medir la calidad de la extracción.

## 6.9. Plan de trabajo y cronograma

El trabajo realizado hasta esta entrega se desarrolló en un periodo de aproximadamente nueve semanas. La Tabla 6.5 resume las actividades ejecutadas y sus entregables. Las actividades que faltan se abordarán en la siguiente entrega sin una duración prefijada y se enumeran a continuación de la tabla.

**Tabla 6.5.** Cronograma de trabajo.

| Semana | Actividad | Entregable |
|---|---|---|
| S1 | Definición del esquema de anotación y de la guía | Esquema y guía |
| S2 | Selección del piloto y de la ampliación del corpus; registro de fuentes y licencias | Corpus de 500 oraciones |
| S3 | Particionamiento por documento y construcción del arnés de evaluación | Particiones y arnés |
| S4 | Implementación de B0, B1 y B2; primeras mediciones de cobertura | Baselines deterministas y LLM |
| S5 | Implementación de validadores deterministas y del pipeline B4 | Pipeline lineal |
| S6 | Demostración de extremo a extremo con modelo real y controles negativos | Demostración |
| S7 | Caché de respuestas, versiones fijadas y registro de ejecuciones | Reproducibilidad |
| S8 | Validación del esquema y de las reglas sobre el piloto | Esquema validado |
| S9 | Redacción del informe con resultados preliminares | Informe de avance |

Para la siguiente entrega quedan la anotación humana del piloto y de la ampliación, el cálculo del acuerdo interanotador, la adjudicación y el congelamiento del corpus, la implementación del extractor Actor–Crítico B5 y del ajuste ligero B3, las ablaciones y la evaluación final contra la referencia humana, y la fase de anclaje, solver y visualización cartográfica. Estas actividades se ejecutarán sin una asignación temporal determinada, según el tiempo disponible en ese periodo. Como contingencias previstas se consideran la reducción del conjunto de prueba si el acuerdo no alcanza el umbral, el uso de orquestación propia si el bucle presenta problemas y la priorización de la calidad del corpus sobre su tamaño.

## 6.10. Riesgos, limitaciones y no alcance

La Tabla 6.6 resume los riesgos principales y sus mitigaciones.

**Tabla 6.6.** Riesgos y mitigaciones.

| Riesgo | Impacto | Mitigación |
|---|---|---|
| El Crítico comparte los errores del Actor | Alto | Validadores deterministas, verificación de afirmaciones concretas, adjudicación humana |
| Deriva hacia la ingeniería de prompts | Alto | Corpus propio, baselines, ablaciones, análisis de errores, ajuste ligero |
| Coste y calidad de la anotación | Alto | Piloto, guía explícita, doble anotación, INCEpTION, adjudicación |
| Corpus pequeño y sobreajuste | Medio | Validación cruzada, prueba reservada, intervalos bootstrap |
| Fenómenos del español mal cubiertos | Medio | Taxonomía de construcciones, ejemplos en la guía, revisión por hablantes |
| Complejidad de la orquestación | Medio | Pipeline lineal primero; el grafo es orquestación, no contribución |
| Fuga entre desarrollo y prueba | Alto | Separación por documento, prueba congelada, registro de versiones |
| Dependencia de APIs y coste | Medio | Modelos abiertos, caché, versiones fijadas |
| Licencias del corpus | Medio | Dominio público y CC BY-SA con atribución; registro de procedencia |
| Resultado negativo del bucle | Bajo | Se reporta como hallazgo; el pipeline lineal sigue siendo un aporte |

Las limitaciones esperadas se relacionan con la degradación en textos de baja densidad espacial, con la dependencia de la calidad del modelo durante la extracción, con la dificultad de evaluar la fidelidad de un mapa ficticio sin una referencia objetiva y con la imposibilidad de resolver toda la ambigüedad léxica y la deixis sin adjudicación humana.

El no alcance es igualmente explícito. El proyecto no construye un sistema multilingüe, no garantiza la exactitud geográfica de todos los lugares reales, no resuelve la totalidad de las contradicciones narrativas y no produce un mapa cartográficamente publicable de cualquier obra. Su contribución es una representación intermedia robusta, trazable y evaluable, y un protocolo que permite medir hasta dónde llega.

# 7. Resultados preliminares

> **Advertencia metodológica.** Los resultados de este capítulo describen la construcción del corpus, la validez formal del esquema y la cobertura de los componentes implementados. No constituyen una medición de calidad de extracción: el gold humano no está anotado y ningún baseline se ha evaluado contra él. Las cifras de entidades, relaciones y rutas miden cobertura y validez, no precisión ni exhaustividad.

## 7.1. Construcción del corpus

Se construyó una selección provisional de 500 oraciones en español con información espacial, distribuida en cuatro estratos y tres particiones. Las 50 oraciones del piloto están seleccionadas y listas para la anotación humana; las 450 restantes constituyen una ampliación seleccionada de forma determinista y pendiente de revisión humana. Los textos sintéticos incluidos en el corpus se generaron con ayuda de IA generativa como material de placeholder temporal y serán sustituidos por textos elaborados y revisados por una persona en la siguiente entrega.

**Tabla 7.1.** Composición del corpus por estrato y partición.

| Estrato | Piloto | Desarrollo | Prueba | Total |
|---|---|---|---|---|
| S1: textos enciclopédicos | 15 | 45 | 90 | 150 |
| S2: narrativa | 15 | 45 | 90 | 150 |
| S3: ficción con geografía inventada | 10 | 30 | 60 | 100 |
| S4: crónicas históricas | 10 | 30 | 60 | 100 |
| **Total** | **50** | **150** | **300** | **500** |

La extensión total es de 19 070 palabras, con una media de 38,1 palabras por oración y un máximo de 80. Las 500 oraciones provienen de 49 textos distintos, registrados en 54 fuentes: 25 de dominio público, 23 con licencia CC BY-SA 4.0 y 6 con licencia CC BY 4.0 correspondientes a textos sintéticos elaborados por el proyecto.

La asignación de particiones se realizó por grupo de fuga, entendido como el texto completo, y no por oración. Cada grupo se asigna íntegramente a una sola partición, de modo que ninguna oración de un texto aparece simultáneamente en desarrollo y en prueba. La partición se determinó mediante un hash SHA-256 del identificador del grupo, con un reparto proporcional de grupos por partición y un ajuste posterior para cubrir las cuotas por estrato. El resultado son 42 grupos: 14 en desarrollo y 28 en prueba.

La ampliación se obtuvo de un conjunto de 9456 oraciones candidatas extraídas con patrones deterministas. Cada candidata se clasificó según dos atributos: la fuerza de la señal espacial (`fuerte` o `débil`) y la presencia de anclaje léxico (`concreto` o `sin_anclaje`). La selección agotó primero las candidatas fuertes y ancladas, 3154 disponibles, y descartó el resto por cuota, deduplicación y tope del 30 % por texto. Las 450 oraciones seleccionadas son, en su totalidad, fuertes y ancladas.

**Tabla 7.2.** Distribución de las 450 oraciones de la ampliación por fenómeno.

| Fenómeno | Oraciones |
|---|---|
| Topología | 85 |
| Ruta | 81 |
| Dirección | 79 |
| Orientación | 75 |
| Distancia | 66 |
| Conectividad | 64 |
| **Total** | **450** |

La revisión humana de esta selección está pendiente. Se priorizaron 30 oraciones, 12 de prioridad alta y 18 de prioridad media, por indicios léxicos de abstracción, uso de "lejos de" y presencia de apellidos que podrían confundirse con topónimos.

## 7.2. Esquema de anotación y validación

El contrato de datos es el esquema v0.2, cuya forma ejecutable es un JSON Schema 2020-12. El esquema define entidades espaciales, relaciones n-arias, rutas y pasos de ruta, e incorpora evidencia obligatoria, polaridad, modalidad, deixis, genericidad y una posición nula durante la fase de extracción. La evidencia de una entidad es la mención mínima con determinante y sin preposición; la de una relación es el predicado con su argumento contiguo.

El esquema se acompaña de 27 reglas de validación (A000–A026). Veintiséis se aplican de forma automática y una, la negación no marcada, A011, queda como revisión manual. Las reglas cubren la coherencia de offsets, la existencia de las entidades referidas, la ausencia de tripletas duplicadas, la coherencia entre pasos y extremos de ruta, la validez de los enums, la correspondencia entre evidencia y texto y la coherencia del campo `status`, que distingue un vacío legítimo (`no_spatial_content`) de un fallo de extracción (`error`).

La cadena de anotación se implementó con la plataforma INCEpTION 42.3 (Klie et al., 2018). Un conversor traduce la exportación WebAnno TSV 3.3, con offsets en unidades UTF-16, al JSON del esquema, con offsets en code points Unicode, y realiza el camino inverso. El *round-trip* semántico es exacto en los ejemplos de referencia; las pruebas cubren además caracteres fuera del plano básico y spans apilados.

La versión 0.3 del esquema se encuentra en estado de borrador. Añade `geographic_scope`, `map_role`, `mappable` y `sense`, y responde al hallazgo de que las menciones espaciales no equivalen a lugares. Su ejemplo de referencia está validado contra el JSON Schema, pero la versión no se ha aplicado todavía a documentos reales ni está conectada al validador, al conversor o al paquete de anotación. Por esa razón, los resultados de este capítulo se reportan sobre la versión 0.2 y la versión 0.3 se presenta como trabajo en curso.

## 7.3. Arnés de evaluación y baselines

El arnés de evaluación calcula métricas estrictas y relajadas de spans, tipos de entidad, relaciones, pasos de ruta y similitud de rutas, junto con la tasa de evidencia anclada (EGR), la coincidencia exacta de documento (EM) y la validez de esquema (SVR). Los intervalos de confianza se estiman por bootstrap con semilla fija. Las relaciones y los *landmarks* de las rutas se comparan en el espacio de entidades emparejadas por spans, no por identificador, de modo que dos anotadores pueden usar identificadores distintos y aun así ser comparables.

Se implementaron cuatro baselines: un extractor de reglas deterministas (B0), dos configuraciones de extracción con LLM en modo *zero-shot* y *few-shot* (B1 y B2) y un pipeline lineal con preprocesamiento, reparaciones deterministas y validadores (B4). El ajuste ligero con LoRA/QLoRA (B3) y el extractor iterativo Actor–Crítico (B5) permanecen pendientes.

La suite automatizada comprende 277 pruebas y cubre métricas, bootstrap, normalización de *payloads*, reglas del baseline, reparaciones, cliente LLM con caché, prompts, estados del documento, evaluación, la demostración sin gold, la segmentación de textos largos y el portero de admisión geográfica. Todas las pruebas se ejecutan sin red y sin anotaciones humanas, mediante *fixtures* sintéticos y clientes guion. La suite se ejecuta con `python -X utf8 -m unittest discover -s pruebas` y finaliza con 277 pruebas correctas.

## 7.4. Cobertura del baseline determinista

El baseline B0 se ejecutó sobre las 50 oraciones del piloto. Produjo 109 entidades, 18 relaciones y 23 rutas. Los 50 documentos resultaron válidos contra el esquema y el validador no registró errores ni advertencias.

**Tabla 7.3.** Salida de B0 sobre el piloto.

| Elemento | Cantidad |
|---|---|
| Documentos procesados | 50 |
| Documentos válidos contra el esquema | 50 |
| Entidades extraídas | 109 |
| Relaciones extraídas | 18 |
| Rutas extraídas | 23 |
| Errores de validación | 0 |
| Advertencias de validación | 0 |

Estas cifras deben interpretarse con precisión. Miden la **cobertura del conjunto de reglas** sobre el piloto y la **validez formal** de la salida; no miden precisión ni exhaustividad, porque no existe todavía una referencia humana contra la cual comparar. La evaluación de B0 contra su propia salida arroja F1 = 1,000 por construcción y se conserva únicamente como prueba de fontanería del arnés.

El pipeline B4, alimentado con la salida de B0 como guion, reprodujo los mismos 109/18/23 con cero reparaciones y cero inconsistencias. Este resultado verifica que las etapas de normalización, reparación y validación son deterministas y no alteran una entrada ya válida; tampoco constituye una medida de calidad. Al inyectar 50 incoherencias reparables, origen y destino invertidos, relaciones duplicadas y reflexivas, B4 las corrigió todas y volvió a F1 = 1,000 frente a B0; sin reparaciones, detectó 15 documentos inconsistentes. Esta prueba aísla la capacidad de reparación del pipeline y confirma que las reglas detectan los conflictos para los que fueron diseñadas.

## 7.5. Ejemplo resuelto

El ejemplo de referencia de la propuesta se validó contra el esquema y se convirtió a TSV y de vuelta a JSON sin pérdida semántica. La relación de localización usa como evidencia el fragmento "al norte del río" (offsets 19–35), no la oración completa, y la entidad "río" se marca sin la contracción "del", conforme a la convención de spans adoptada. El ejemplo se conserva como referencia reproducible del flujo completo.

## 7.6. Demostración con un modelo real sobre un texto corto

Para comprobar el funcionamiento de extremo a extremo con un modelo real se construyó un cuento original de 16 oraciones, "El mapa de Tomás", con lugares ficticios y licencia CC BY 4.0, más ocho controles negativos. El cuento y sus controles se generaron con ayuda de IA generativa como material de placeholder temporal para la fase de experimentación; serán reemplazados por material construido y revisado por una persona en la siguiente entrega. El texto no pertenece al corpus de 500 oraciones ni al piloto, y no dispone de anotación humana. Por esa razón, la demostración no mide precisión, sino cobertura, validez de esquema, estabilidad entre ejecuciones, concordancia entre sistemas y rechazo de oraciones sin contenido geográfico.

**Tabla 7.4.** Cobertura y validez de los sistemas sobre el cuento.

| Sistema | Documentos | Entidades | Relaciones | Rutas | `ok` | Sin contenido | Válidos | Con descartes |
|---|---|---|---|---|---|---|---|---|
| B0 · reglas + gazetteer | 16 | 17 | 1 | 5 | 13 | 3 | 16/16 | 0 |
| B1 · Gemini zero-shot | 16 | 33 | 10 | 8 | 16 | 0 | 16/16 | 2 |
| B1 · repetición sin caché | 16 | 33 | 10 | 8 | 16 | 0 | 16/16 | 2 |
| B2 · Gemini few-shot | 16 | 31 | 11 | 8 | 16 | 0 | 16/16 | 0 |
| B4 · pipeline lineal + validadores | 16 | 33 | 8 | 8 | 16 | 0 | 16/16 | 2 |

El modelo empleado fue `gemini-3.1-flash-lite`. Las cinco configuraciones produjeron documentos válidos contra el esquema. B0 reconoció únicamente los lugares presentes en su gazetteer y marcó tres oraciones como `no_spatial_content`; al tratarse de topónimos inventados, esa diferencia es esperable y no debe leerse como un fallo del baseline.

Para comprobar si los sistemas inventan contenido espacial, se añadieron ocho oraciones de control sin nombres de lugar ni relaciones espaciales, intercaladas en la lista de documentos. La etiqueta esperada se deduce por construcción, no de una anotación humana: cualquier entidad, relación o ruta en ellas cuenta como falso positivo. La Tabla 7.5 resume el resultado.

**Tabla 7.5.** Rechazo de los controles negativos.

| Sistema | Controles | `no_spatial_content` | `ok` | Con extracción | Tasa de FP |
|---|---|---|---|---|---|
| B0 · reglas + gazetteer | 8 | 8 | 0 | 0/8 | 0 % |
| B1 · Gemini zero-shot | 8 | 8 | 0 | 0/8 | 0 % |
| B1 · repetición sin caché | 8 | 8 | 0 | 0/8 | 0 % |
| B2 · Gemini few-shot | 8 | 8 | 0 | 0/8 | 0 % |
| B4 · pipeline lineal + validadores | 8 | 8 | 0 | 0/8 | 0 % |

Los cinco sistemas rechazaron los ocho controles: todos quedaron con `status = no_spatial_content` y las tres listas vacías. La tasa observada fue, por tanto, 0/8 (0 %) en cada configuración. Esta cifra es una señal de sanidad acotada, no una medida de precisión: los controles son pocos y fáciles, porque no contienen vocabulario espacial. Una prueba más exigente, pendiente para la siguiente fase, consistiría en añadir negativos con palabras espaciales usadas de forma no espacial.

La repetición de B1 sin caché reprodujo exactamente los mismos 33/10/8, con concordancia de 1,000 en spans, relaciones y pasos de ruta. Esta cifra mide estabilidad, no corrección. La comparación entre sistemas arrojó los siguientes valores, tomando siempre el primer sistema de cada pareja como referencia: B1 frente a B2, 0,781 en spans, 0,857 en relaciones y 0,632 en pasos; B1 frente a B4, 1,000, 0,889 y 1,000; B0 frente a B1, 0,560, 0,000 y 0,267.

B4 aplicó siete reparaciones deterministas sobre la salida del modelo: eliminó dos relaciones reflexivas y corrigió extremos de ruta incoherentes con sus pasos. Ninguna reparación alteró los spans de entidad, que se normalizan antes de la validación. Este resultado ilustra el papel del Crítico determinista: el modelo puede producir relaciones bien tipadas pero semánticamente inválidas, y las reglas las detectan sin intervención humana.

En el plano cualitativo, la realineación de spans corrigió menciones desplazadas o truncadas. En la primera oración, "Villa Roble" y "río Claro" quedaron con sus límites exactos y la evidencia de la relación pasó de un fragmento incompleto a "al norte del río Claro". En la segunda, la evidencia se completó como "Al este de la villa". Estos ajustes son deterministas, se registran como advertencias en `metadata.warnings` y no dependen del modelo.

La demostración también expuso límites que el gold deberá medir: dos documentos de B1, y de B4, que hereda la normalización, perdieron relaciones por descartes estructurales, dos relaciones `between` sin argumentos y una referencia a una entidad inexistente, y una ruta conservó solo el paso `follow`, sin `depart` ni `arrive`. El pipeline detectó los casos reparables, pero no puede inventar los pasos que el modelo no produjo.

## 7.7. Prueba sobre un libro completo

Para comprobar que el pipeline no depende de textos de una sola oración, se segmentó *El Principito* en ventanas de cinco oraciones con solape de uno. El segmentador descarta el encabezado editorial, detecta los 27 capítulos y no permite que una ventana cruce de un capítulo a otro. El texto canónico conserva 75 708 caracteres y 13 030 palabras, y su SHA-256 queda registrado para que la segmentación sea reproducible. La Tabla 7.6 resume el resultado de la segmentación.

**Tabla 7.6.** Segmentación de *El Principito* en ventanas.

| Métrica | Valor |
|---|---|
| Bloques | 28 (Preliminar y 27 capítulos) |
| Oraciones | 1 206 |
| Ventanas | 305 |
| Ventanas de cinco oraciones | 283 |
| Ventanas cortas (2–4 oraciones) | 22 |
| Media de oraciones por ventana | 3,95 |
| Media de palabras por ventana | 52,03 |
| Problemas de verificación de offsets | 0 |

Cada ventana guarda `base_offset`, el recorte exacto y los offsets relativos de sus oraciones, de modo que cualquier span devuelto por un modelo se proyecta al libro sumando `base_offset`. Las ventanas comparten la última oración con la siguiente, lo que mantiene la correferencia local sin duplicar el coste de una oración por petición.

El baseline determinista B0 se ejecutó sobre las 305 ventanas. Extrajo 61 entidades, ninguna relación y 44 rutas; 80 ventanas quedaron en `ok` y 225 en `no_spatial_content`, sin documentos inválidos. El 26,2 % de las ventanas produjo alguna extracción. Las menciones más frecuentes fueron "desierto" (15), "montaña" (6), "pueblo" (5), "océano" (4), "Francia" (4) y "África" (4).

El baseline B1, con `gemini-3.1-flash-lite` en modo *zero-shot*, procesó las 305 ventanas en 71,4 minutos. Extrajo 424 entidades, 62 relaciones y 56 rutas. Dejó 204 ventanas en `ok`, 98 en `no_spatial_content` y 3 en `error`; la tasa de extracción fue del 67,9 %. Los 305 documentos satisfacen el esquema y las invariantes. En 17 ventanas el validador retiró un elemento, una relación con predicado inválido, una `distance_of` incompleta, una entidad inexistente, una relación sin evidencia o un paso de ruta inválido, pero el documento siguió siendo válido. Los 3 errores fueron dos tiempos de espera agotados y una petición rechazada por cuota diaria del nivel gratuito; quedan registrados con `status = error` y una advertencia `error_llm:*`, sin inventar contenido.

El pipeline B4 se ejecutó después, reutilizando la caché de B1: 295 de las 305 ventanas compartían *prompt* y solo fue necesario realizar diez llamadas reales. Extrajo 433 entidades, 47 relaciones y 58 rutas, con 207 ventanas en `ok`, 98 en `no_spatial_content` y ninguna en `error`. Los 305 documentos satisfacen el esquema, 17 conservan descartes del validador y se registraron 40 reparaciones deterministas, realineación de spans y extensión de evidencias hasta el argumento ancla, .

**Tabla 7.7.** Cobertura y validez de los sistemas sobre *El Principito*.

| Sistema | Ventanas | Entidades | Relaciones | Rutas | `ok` | `no_spatial_content` | `error` | Esquema OK | Con descartes |
|---|---|---|---|---|---|---|---|---|---|
| B0 · reglas + gazetteer | 305 | 61 | 0 | 44 | 80 | 225 | 0 | 305/305 | 0 |
| B1 · Gemini zero-shot | 305 | 424 | 62 | 56 | 204 | 98 | 3 | 305/305 | 17 |
| B4 · pipeline lineal | 305 | 433 | 47 | 58 | 207 | 98 | 0 | 305/305 | 17 |

![Cobertura de los sistemas sobre El Principito](figuras/figura_7_1_cobertura_principito.png)

**Figura 7.1.** Cobertura de B0, B1 y B4 sobre las 305 ventanas de *El Principito*. Las cifras miden elementos extraídos, no lugares distintos ni calidad de extracción.

La concordancia entre B0 y B1 es baja, F1 de spans 0,161, de relaciones 0,000 y de pasos de ruta 0,018, lo que refleja que B0 solo reconoce su gazetteer y rutas simples. La concordancia entre B1 y B4 es alta: 0,985 en spans, 0,833 en relaciones y 0,978 en pasos de ruta. Esa cifra mide acuerdo entre sistemas, no calidad; indica que el pipeline apenas altera lo que el modelo devuelve y que sus reparaciones son conservadoras.

Las cifras de entidades no equivalen a lugares distintos. Un análisis de menciones mostró que las 433 entidades de B4 contienen 440 spans y 141 cabezas únicas, con un factor de repetición de 3,12 por el solape de ventanas y la recurrencia léxica del libro. De esas menciones, 334 son lugares ficticios, 55 reales y 51 de clase desconocida; solo 54 corresponden a nombres propios. Por número de entidades, las cabezas más frecuentes son "planeta" (66), "tierra" (27), "estrellas" (27), "desierto" (14) y "casa" (12). Los topónimos reales son una minoría y su conteo de menciones no coincide con sus apariciones literales en el libro, "Tierra" aparece 11 veces como mención extraída frente a 27 apariciones en el texto, y "Francia" 5 frente a 4, porque las ventanas solapadas repiten menciones y el modelo no etiqueta todas las ocurrencias. Todos los spans del visor coinciden exactamente con el recorte del texto canónico, de modo que la discrepancia no proviene de offsets mal calculados, sino de qué se decide considerar una entidad geográfica.

Estas cifras son descriptivas y no miden calidad. El libro contiene mucho vocabulario espacial usado de forma no geográfica, desierto, pozo, planeta, asteroide, viaje, por lo que funciona mejor como banco de negativos difíciles que como corpus de positivos geográficos. La fusión de entidades entre ventanas solapadas todavía no está implementada: una misma entidad puede aparecer con dos identificadores distintos. La licencia del texto está pendiente de confirmación documental y se usa como material de trabajo para los resultados preliminares.

## 7.8. Portero de admisión geográfica

El análisis de *El Principito* mostró que el esquema v0.2 registra bien la evidencia y la procedencia, pero no distingue con suficiente nitidez entre un lugar localizable, un marco espacial, una clase genérica y un no lugar. Para explorar esa distinción se implementó un prototipo determinista de portero de admisión geográfica. El portero no modifica los documentos, no produce gold y no mide precisión: recibe una salida ya extraída, asigna a cada entidad una decisión (`lugar`, `marco`, `generico`, `no_lugar` o `dudoso`) con su motivo, y conserva o descarta relaciones y rutas según la decisión de sus argumentos.

**Tabla 7.8.** Decisiones del portero sobre la salida de B4 para *El Principito*.

| Decisión | Entidades | Porcentaje |
|---|---|---|
| `lugar` | 128 | 29,6 % |
| `marco` | 149 | 34,4 % |
| `generico` | 37 | 8,5 % |
| `no_lugar` | 88 | 20,3 % |
| `dudoso` | 31 | 7,2 % |
| **Total** | **433** | **100 %** |

De las 47 relaciones de B4, el portero conservó 20 y descartó 27; de las 58 rutas, conservó 47 y descartó 11. La diferencia entre "entidad extraída" y "lugar mapeable" es, por tanto, sustancial: solo el 29,6 % de las entidades se propone como lugar, y algo más de un tercio se clasifica como marco espacial. La Tabla 7.9 muestra las decisiones más frecuentes.

**Tabla 7.9.** Cabezas más frecuentes y decisión del portero.

| Cabeza | Decisión | Motivo | Menciones |
|---|---|---|---|
| planeta | `marco` | marco | 66 |
| estrellas | `marco` | marco | 28 |
| desierto | `lugar` | lugar | 15 |
| tierra | `marco` | tierra_planeta | 13 |
| casa | `lugar` | lugar | 12 |
| volcanes | `lugar` | tipo_geografico | 12 |
| arena | `no_lugar` | sustancias | 9 |
| cielo | `marco` | marco | 9 |
| pozo | `lugar` | lugar | 9 |
| tierra | `dudoso` | tierra_posesiva | 9 |
| avión | `no_lugar` | vehículos | 8 |
| estrella | `marco` | marco | 8 |
| flor | `no_lugar` | plantas | 8 |
| aquí | `dudoso` | deíctico sin antecedente | 7 |
| farol | `dudoso` | ambiguo por contexto | 7 |

El conteo de la tabla corresponde a las cabezas normalizadas por el portero, minúsculas y artículo inicial suprimido, de modo que algunos valores difieren en una unidad respecto del conteo directo de entidades.

![Decisiones del portero sobre las entidades de B4](figuras/figura_7_2_portero.png)

**Figura 7.2.** Distribución de las decisiones del portero sobre las 433 entidades de B4 en *El Principito*. El portero es un prototipo determinista y no una anotación de referencia.

El portero también se aplicó a la salida de B0. De sus 61 entidades, 49 se propusieron como `lugar`, 9 como `generico` y 3 como `no_lugar`; se conservaron 43 de 44 rutas. La diferencia con B4 es coherente con la naturaleza de cada baseline: B0 solo reconoce los lugares de su gazetteer y no produce entidades para marcos o clases genéricas, mientras que B4, alimentado por el LLM, extrae muchas más menciones y requiere una distinción más fina.

El portero no resuelve la ambigüedad por sí solo. Marca como `dudoso` los casos en que la evidencia contextual no alcanza, "tierra" posesiva, "muro", "farol", deícticos sin antecedente, y los deja para adjudicación humana. Su valor es doble: hace explícita la diferencia entre mención y lugar, y proporciona una señal que el esquema v0.3 podrá incorporar como `geographic_scope`, `map_role` y `mappable`. Su limitación es igualmente clara: es un prototipo basado en léxico y reglas, no una anotación de referencia, y su acuerdo con un anotador humano aún no se ha medido.

## 7.9. Limitaciones y trabajo futuro

Los resultados presentados tienen cuatro limitaciones principales. La más importante es la ausencia del gold humano: sin él no es posible calcular precisión, exhaustividad, F1 ni acuerdo entre anotadores, y cualquier cifra de calidad sería prematura. Las métricas de cobertura, validez y concordancia que se reportan no sustituyen esa medición.

La ampliación del corpus todavía es una selección provisional. Las 450 oraciones deben someterse a revisión humana antes de considerarse definitivas, y esa revisión puede retirar o sustituir oraciones y alterar la composición final.

La demostración con Gemini se ejecutó sobre un texto corto y ficticio, no sobre el corpus. Sus cifras verifican cobertura, validez, estabilidad y concordancia, pero no sustituyen una evaluación contra anotación humana. Los controles negativos añaden una señal de rechazo, aunque son pocos y fáciles, y no permiten estimar la tasa de falsos positivos sobre el corpus. La prueba sobre *El Principito* amplía la escala a un libro completo, pero tampoco tiene gold y su principal hallazgo es negativo: el esquema admite como entidades lugares ficticios y sustantivos comunes, de modo que las cifras altas describen menciones, no lugares distintos.

Por último, el esquema v0.3 y el portero son borradores. El primero no se ha aplicado a documentos reales ni está conectado al validador, al conversor o al paquete de anotación; el segundo no se ha validado contra adjudicación humana. La fusión de entidades entre ventanas solapadas tampoco está implementada, de modo que una misma entidad puede aparecer con dos identificadores distintos.

El trabajo inmediato comprende: completar la prueba de anotación con tres oraciones, anotar las 50 oraciones del piloto, doble-anotar el 20 %, calcular el acuerdo, adjudicar las diferencias y congelar el esquema v1.0 y el corpus piloto v1.0. Solo después de ese cierre tendrá sentido ejecutar los baselines contra el gold y reportar métricas de extracción. En paralelo, la fusión de entidades entre ventanas solapadas permitirá convertir menciones en lugares distintos, y la implementación del esquema v0.3 permitirá distinguir con más nitidez entre topónimo, lugar ficticio, marco y objeto del entorno.

## 7.10. Síntesis

La fase actual deja aportes verificables. El corpus queda estratificado y particionado por documento, con fuentes y licencias registradas. El esquema de anotación es ejecutable, cuenta con validación automatizada y conserva una conversión exacta entre la herramienta de anotación y el formato de intercambio. El arnés de evaluación es reproducible, reúne baselines deterministas y baselines LLM y está cubierto por 277 pruebas automatizadas. La demostración de extremo a extremo con un modelo real verifica cobertura, validez, estabilidad, concordancia y rechazo de controles negativos, y la prueba de escala sobre un libro completo confirma ventanas con offsets verificados. El portero de admisión geográfica, aún en forma de prototipo, hace explícita la diferencia entre mención y lugar y anticipa los campos del esquema v0.3.

La medición de calidad se realizará cuando esté disponible el gold humano, como consecuencia metodológica de haber definido la extracción como el núcleo del proyecto y de no reportar precisión sin una referencia.

# 8. Uso de herramientas de IA

En concordancia con las directrices institucionales sobre el uso de herramientas de inteligencia artificial en documentos académicos, este informe declara de manera explícita el rol que dichas herramientas desempeñaron en su elaboración. Las herramientas de IA generativa basadas en modelos de lenguaje de gran escala se utilizaron como asistentes en el proceso de redacción e investigación, nunca como fuente autoritativa de conocimiento ni como sustituto del análisis crítico.

## 8.1. Rol de las herramientas de IA: asistente, no autoridad

Las herramientas empleadas apoyaron tareas específicas de redacción académica: la síntesis y organización preliminar de argumentos, la estructuración de las secciones conforme al formato institucional, la redacción inicial de párrafos descriptivos, el formato de citas y referencias y la verificación de consistencia estilística entre capítulos. Ninguna afirmación técnica, dato numérico, resultado experimental ni referencia bibliográfica se incorporó al documento sin ser contrastada de manera independiente con las fuentes primarias. La responsabilidad última sobre la veracidad, la pertinencia y la calidad del contenido recae íntegramente en el autor.

Las herramientas presentan limitaciones inherentes que se consideraron durante su uso: se fundamentan en información disponible hasta una fecha de corte, lo que puede omitir desarrollos recientes, y, debido a su naturaleza predictiva, pueden generar contenido plausible pero no sustentado en hechos. Por esta razón, toda la información técnica y bibliográfica fue verificada contra los artículos originales y las fuentes confiables correspondientes antes de ser incorporada.

## 8.2. Herramientas utilizadas y propósito

Las herramientas de IA generativa utilizadas corresponden a asistentes conversacionales basados en modelos de lenguaje de gran escala, empleados con los siguientes propósitos:

- **Búsqueda y síntesis exploratoria de literatura:** apoyo en la comprensión inicial de artículos técnicos y en la identificación de conceptos clave, con consulta posterior a las versiones completas de las fuentes.
- **Redacción y estructuración:** generación de versiones iniciales de párrafos y secciones a partir de indicaciones del autor, seguida de revisión, corrección y apropiación del contenido.
- **Referenciación y formato:** asistencia en la verificación del formato de citas y referencias conforme al estilo APA y a la plantilla institucional.
- **Verificación de consistencia:** revisión de la numeración de secciones, tablas y figuras, y de la coherencia entre las citas del texto y la lista de referencias.
- **Material de placeholder para la experimentación:** generación de textos sintéticos, ejemplos de demostración y controles con ayuda de IA generativa, empleados únicamente como soporte temporal durante la fase de experimentación. Este material no introdujo datos empíricos, resultados ni referencias que condicionaran las decisiones del proyecto, y será sustituido por material construido y revisado por una persona en la siguiente entrega.

En el marco metodológico del proyecto, el uso de LLM es además objeto de estudio de la propia investigación. El sistema propuesto los utiliza como componentes de interpretación lingüística, no como autoridades espaciales.

## 8.3. Compromiso de integridad académica

El autor declara que el presente informe refleja su trabajo y comprensión originales, que las herramientas de IA se utilizaron como complemento del proceso de investigación y escritura, y que todo el contenido fue sometido a verificación crítica contra fuentes confiables. El uso de estas herramientas se menciona en este capítulo para garantizar la transparencia del proceso y la rigurosidad del trabajo presentado, sin referenciarlas como fuentes de conocimiento primario.

# Referencias

Las referencias se listan en orden alfabético y siguen la normativa APA (sistema autor-fecha), en concordancia con las citas del texto.

Alex, B., Grover, C., Tobin, R., y Oberlander, J. (2019). Geoparsing historical and contemporary literary text set in the City of Edinburgh. *Language Resources and Evaluation, 53*(4), 651–678. https://doi.org/10.1007/s10579-019-09443-x

Bhandari, P., Anastasopoulos, A., y Pfoser, D. (2023). Are large language models geospatially knowledgeable? En *Proceedings of the 31st ACM International Conference on Advances in Geographic Information Systems (SIGSPATIAL 2023)*. ACM. https://doi.org/10.1145/3589132.3625625

Ezeani, I., Rayson, P., Gregory, I., Haris, E., Cohn, A., Stell, J., Cole, T., Taylor, J., Bodenhamer, D., Devadasan, N., Steiner, E., Frank, Z., y Olson, J. (2023). Towards an extensible framework for understanding spatial narratives. En *Proceedings of the 7th ACM SIGSPATIAL Workshop on Geospatial Humanities (GeoHumanities '23)* (pp. 1–10). ACM. https://doi.org/10.1145/3615887.3627761

Fernando, A., Ranathunga, S., Stock, K., Prasanna, R., y Jones, C. B. (2026). Georeferencing complex relative locality descriptions with large language models. *arXiv preprint arXiv:2512.14228*. https://doi.org/10.48550/arXiv.2512.14228

Fulman, N., Memduhoğlu, A., y Zipf, A. (2024). Evidence for systematic bias in the spatial memory of large language models. En *Proceedings of the Second International Workshop on Geographic Information Extraction from Texts (GeoExT 2024) at ECIR 2024*. Springer.

Gritta, M., Pilehvar, M. T., y Collier, N. (2020). A pragmatic guide to geoparsing evaluation. *Language Resources and Evaluation, 54*, 683–712. https://doi.org/10.1007/s10579-019-09475-3

Gurnee, W., y Tegmark, M. (2024). Language models represent space and time. En *Proceedings of the Twelfth International Conference on Learning Representations (ICLR 2024)*. https://doi.org/10.48550/arXiv.2310.02207

Hu, X., Zhou, Z., Li, H., Hu, Y., Gu, F., Kersten, J., Fan, H., y Klan, F. (2023). Location reference recognition from texts: A survey and comparison. *ACM Computing Surveys, 56*(5), 1–37. https://doi.org/10.1145/3625819

Hu, X., Kersten, J., Klan, F., y Farzana, S. M. (2024). Toponym resolution leveraging lightweight and open-source large language models and geo-knowledge. *International Journal of Geographical Information Science, 40*(3), 670–697. https://doi.org/10.1080/13658816.2024.2405182

Khojasteh, M., Jiang, Y., De Giorgis, S., van Harmelen, F., y Ilievski, F. (2026). Enhancing structural mapping with LLM-derived abstractions for analogical reasoning in narratives (YARN). *arXiv preprint arXiv:2603.29997*. https://doi.org/10.48550/arXiv.2603.29997

Klie, J.-C., Bugert, M., Boullosa, B., Eckart de Castilho, R., y Gurevych, I. (2018). The INCEpTION platform: Machine-assisted and knowledge-oriented interactive annotation. En *Proceedings of the 27th International Conference on Computational Linguistics: System Demonstrations* (pp. 5–9). Association for Computational Linguistics.

Kordjamshidi, P., Van Otterlo, M., y Moens, M.-F. (2010). Spatial role labeling: Task definition and annotation scheme. En *Proceedings of the 7th International Conference on Language Resources and Evaluation (LREC 2010)* (pp. 1201–1208). European Language Resources Association.

Louwerse, M. M., y Benesh, N. (2012). Representing spatial structure through maps and language: Lord of the Rings encodes the spatial structure of Middle Earth. *Cognitive Science, 36*(8), 1556–1569. https://doi.org/10.1111/cogs.12000

Luo, Q., Lin, Q., Xu, L., Wu, S., Mao, R., Wang, C., Feng, H., Huang, B., y Du, Z. (2025). *GeoJSON Agents: A multi-agent LLM architecture for geospatial analysis: Function calling vs code generation* [Preprint]. https://doi.org/10.6084/m9.figshare.29921492

Piatti, B., y Hurni, L. (2011). Cartographies of fictional worlds. *The Cartographic Journal, 48*(4), 218–223. https://doi.org/10.1179/174327711X13190991350051

Piatti, B., Reuschel, A. K., y Hurni, L. (2011). A Literary Atlas of Europe: Analysing the geography of fiction with an interactive mapping and visualisation system. En *Proceedings of the 24th International Cartographic Conference*. Santiago de Chile.

Pustejovsky, J., Lee, K., Bunt, H., y Romary, L. (2015). SemEval-2015 Task 8: SpaceEval. En *Proceedings of the 9th International Workshop on Semantic Evaluation (SemEval 2015)* (pp. 884–894). Association for Computational Linguistics.

Randell, D. A., Cui, Z., y Cohn, A. G. (1992). A spatial logic based on regions and connection. En *Proceedings of the Third International Conference on Principles of Knowledge Representation and Reasoning (KR'92)* (pp. 165–176). Morgan Kaufmann.

Rawsthorne, H. M., Abadie, N., Kergosien, E., Duchêne, C., y Saux, E. (2023). Automatic nested spatial entity and spatial relation extraction from text for knowledge graph creation. En *Proceedings of the 7th ACM SIGSPATIAL Workshop on Geospatial Humanities (GeoHumanities '23)* (pp. 1–10). ACM. https://doi.org/10.1145/3615887.3627754

Rizvi, M. I. H., Zhu, X., y Gurevych, I. (2024). SpaRC and SpaRP: Spatial reasoning characterization and path generation for understanding spatial reasoning capability of large language models. En *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL 2024)*. Association for Computational Linguistics.

Saint-Exupéry, A. de (1943). *Le Petit Prince*. Reynal & Hitchcock.

Vaswani, A., Shazeer, N., Parmar, N., Uszkoreit, J., Jones, L., Gomez, A. N., Kaiser, Ł., y Polosukhin, I. (2017). Attention is all you need. En *Advances in Neural Information Processing Systems 30 (NeurIPS 2017)* (pp. 5998–6008). Curran Associates.

Yamada, Y., Bao, Y., Lampinen, A. K., Kasai, J., y Yildirim, I. (2024). Evaluating spatial understanding of large language models. *Transactions on Machine Learning Research (TMLR)*.

Yang, A., Fu, C., Jia, Q., Dong, W., Ma, M., Chen, H., Yang, F., y Wu, H. (2025). Evaluating and enhancing spatial cognition abilities of large language models. *International Journal of Geographical Information Science, 39*(9), 2009–2044. https://doi.org/10.1080/13658816.2025.2490701
