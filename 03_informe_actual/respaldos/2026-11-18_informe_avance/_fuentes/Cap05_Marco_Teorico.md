# 5. Marco Teórico

El marco teórico expone las bases conceptuales, definiciones, algoritmos y tecnologías que sirven de cimiento para el desarrollo del proyecto. Su rol es puramente explicativo y conceptual: precisa cómo funciona cada componente aislado del pipeline. Se estructura en cinco bloques: modelos de lenguaje de gran escala y NLP, extracción de información lingüística, procesamiento del lenguaje espacial, razonamiento espacial, y ciencias de la información geográfica y geoparsing.

## 5.1. Modelos de Lenguaje de Gran Escala (LLMs) y NLP

La arquitectura Transformer constituye la base de los LLMs modernos. Codifica el texto mediante capas de autoatención (self-attention) que ponderan la relevancia de cada token respecto a los demás en la misma secuencia, lo que permite capturar dependencias de largo alcance sin la degradación de las redes recurrentes. El mecanismo de atención calcula, para cada token, una combinación ponderada de valores de contexto (query, key, value), de modo que el modelo asigna pesos mayores a los elementos relevantes para la predicción de cada posición. Los modelos pueden ser solo de codificador (encoder), solo de decodificador (decoder) o codificador-decodificador, según la tarea; los LLMs generativos modernos emplean por lo general arquitecturas de solo decodificador entrenadas con el objetivo de predicción del siguiente token.

La interacción con estos modelos se materializa a través del prompt, el texto de entrada que condiciona la generación. El prompt engineering sistematiza la formulación de instrucciones para mejorar la calidad de las respuestas. El few-shot prompting incorpora ejemplos anotados en el prompt para inducir el comportamiento deseado sin modificar los pesos del modelo. La generación aumentada por recuperación (RAG, por sus siglas en inglés) combina el LLM con un índice de documentos externo: primero se recuperan fragmentos relevantes de una base de conocimientos y luego se incorporan al contexto para que la respuesta se fundamente en ellos, reduciendo la dependencia exclusiva de los parámetros internos.

Para garantizar salidas procesables por sistemas externos, los LLMs han incorporado mecanismos de formato estructurado. El modo JSON fuerza la salida a un esquema JSON definido, asegurando que la información generada pueda ser parseada sin ambigüedad. Las técnicas de Function Calling (o llamada a herramientas) permiten que el modelo solicite la ejecución de funciones deterministas externas (por ejemplo, una consulta a una API de geocodificación) y utilice su resultado como argumento de la siguiente generación; de esta forma, operaciones numéricas, geométricas o de búsqueda se delegan a componentes confiables.

El fenómeno crítico de esta tecnología es la alucinación: la generación de contenido fluido y plausible pero fácticamente falso o no verificado. La alucinación se origina en la naturaleza estocástica de la predicción de tokens y en la ausencia de una conexión directa entre el modelo y el mundo; no existe devolución interna de error respecto a la veracidad de lo generado. Para aplicaciones geoespaciales, la alucinación en coordenadas, distancias o relaciones impacta directamente la exactitud del mapa resultante, por lo que su mitigación exige componentes de validación externos (Vaswani et al., 2017).

## 5.2. Extracción de Información Lingüística (Information Extraction)

La extracción de información lingüística descompone una oración en datos estructurados mediante tres mecanismos complementarios.

El reconocimiento de entidades nombradas (NER) identifica y clasifica las menciones de entidades en el texto en categorías predefinidas. Para el dominio espacial interesan las categorías LOCATION (ubicaciones genéricas: río, bosque, valle), GPE (entidades político-administrativas: países, ciudades, regiones) y FACILITY (instituciones o construcciones: castillo, estación, universidad). En textos narrativos, el NER debe además distinguir menciones que constituyen apelativos cotidianos ("la ciudad", "el castillo") de topónimos propios, problema que se aborda con modelos entrenados sobre corpus anotados combinados con diccionarios de entidades.

La extracción de relaciones (RE) formaliza las conexiones semánticas entre entidades mediante tripletas del tipo Sujeto-Predicado-Objeto. Por ejemplo, de la oración "el castillo está al norte del río" se deriva la tripleta (castillo, norte_de, río). La construcción de grafos de conocimiento a partir de estas tripletas permite representar la estructura descriptiva completa del texto. En el dominio espacial, los predicados relevantes corresponden a relaciones direccionales, topológicas y de distancia.

La resolución de coreferencias restablece las dependencias lingüísticas entre una mención y sus referentes previos: identificadores pronominales ("él", "ella"), defícticos y adverbios espaciales ("allí", "este lugar", "la ciudad"). Su incorporación al pipeline asegura que todas las menciones de una misma entidad espacial confluyan en un único nodo de la representación, evitando duplicaciones y relaciones inconsistentes (Louwerse y Benesh, 2012).

## 5.3. Procesamiento del Lenguaje Espacial (Spatial NLP)

El procesamiento del lenguaje espacial traduce la gramática humana en estructuras de datos con significado geométrico o geográfico, a través del etiquetado de roles espaciales (SpRL, por sus siglas en inglés).

El formalismo SpRL define tres componentes esenciales:
- Trajector (focus): la entidad que se desea posicionar. Es el elemento cuyo lugar en el espacio se establece mediante la expresión lingüística.
- Landmark (reference): la entidad de referencia respecto a la cual se posiciona el Trajector. Puede ser un lugar real, otra entidad del texto o un sistema de referencia implícito.
- Spatial indicator: la preposición, frase u operador que define la relación entre el Trajector y el Landmark (por ejemplo, "al norte de", "dentro de", "junto a"), junto con la información métrica asociada (distancias explícitas o cualitativas).

La anotación espacial se estandariza en esquemas de codificación como ISO-Space y el dataset SpaceEval. ISO-Space propone una ontología de tipos espaciales (objetos, lugares, movimientos) y de relaciones (ubicación, medida, dirección) destinada a corpus heterogéneos, mientras que SpaceEval operacionaliza la tarea de etiquetado de roles espaciales sobre textos anotados, proporcionando un punto de referencia para comparar sistemas de extracción (Kordjamshidi et al., 2010).

## 5.4. Razonamiento Espacial (Spatial Reasoning)

El razonamiento espacial agrupa las bases matemáticas y lógicas que permiten inferir nuevas relaciones geométricas y validar la consistencia del espacio sin recurrir a mapas visuales.

El razonamiento espacial cualitativo (QSR) modela el espacio mediante relaciones simbólicas en lugar de coordenadas numéricas exactas, adecuado para la naturaleza vaga del lenguaje ("al norte", "lejos de", "deja a"). El cálculo de regiones conexas (Region Connection Calculus, RCC8) es el formalismo topológico de referencia: define ocho relaciones disjuntas y exhaustivas entre regiones (disconnected, externally connected, partial overlap, equal, tangential proper part, non-tangential proper part y sus inversas), que capturan posiciones de regiones sin métrica. Complementariamente, las lógicas de dirección cardinal modelan las ocho direcciones principales (N, S, E, O y sus diagonales) y las relaciones compuestas resultantes de su composición.

El razonamiento espacial multi-hop formaliza la inferencia transitiva: si $A \text{ north\_of } B$ y $B \text{ north\_of } C$, entonces $A \text{ north\_of } C$. La composición de relaciones se resuelve mediante tablas de composición algebraica que pueden consultarse con complejidad constante, o mediante solvers de restricciones cuando intervienen relaciones con pesos de incertidumbre. La principal utilidad para este proyecto es la detección de contradicciones: un sistema que infiere $A \text{ north\_of } C$ y textualmente declara $C \text{ north\_of } A$ genera una inconsistencia identificable de forma determinista.

Finalmente, la cognición espacial y los mapas mentales aportan el marco psicológico: los humanos estructuran el espacio en sus mentes a partir de descripciones verbales, combinando información egocéntrica y alocéntrica mediante rutas y distancias. La evidencia empírica muestra que las frecuencias de co-ocurrencia léxica de los textos codifican esta estructura espacial de manera recuperable, fundamentando la viabilidad de reconstruir espacios desde la lengua (Louwerse y Benesh, 2012; Randell et al., 1992).

## 5.5. Ciencias de la Información Geográfica (GIS) y Geoparsing

Las ciencias de la información geográfica aportan los conceptos de ingeniería cartográfica y geoespacial requeridos para materializar el mapa final.

El pipeline de georreferenciación distingue tres etapas conceptualmente estrictas. El geoparsing identifica las expresiones lingüísticas espaciales en los textos (topónimos y relaciones). La georesolution desambigua el lugar geográfico específico al que se refiere cada mención dentro de un contexto, resolviendo la polisemia de los topónimos. La geocoding asigna coordenadas numéricas exactas (latitud, longitud) a un lugar ya resuelto. La separación de estas etapas permite atribuir a cada una sus propios mecanismos de error y validación.

Los gazetteers son índices de nombres geográficos que asocian topónimos con coordenadas, tipos de lugar y jerarquías administrativas. Entre los más relevantes destacan OpenStreetMap (base vectorial colaborativa), GeoNames (catálogo global de millones de topónimos), Wikidata (grafo de conocimiento con propiedades temporales y multilingües) y Nominatim (motor de geocodificación sobre OpenStreetMap). La elección y combinación del gazetteer determina el alcance histórico y lingüístico de la georesolución.

El estándar GeoJSON organiza la información espacial en tres niveles: Features (objetos geográficos con propiedades arbitrarias), Geometries (puntos, líneas, polígonos u otras estructuras geométricas con coordenadas) y Properties (atributos descriptivos asociados a cada feature). Su uso como formato de intercambio garantiza la interoperabilidad con los sistemas de información geográfica (GIS), que integran, analizan y visualizan datos espaciales, permitiendo proyectar la representación intermedia generada por el pipeline en mapas cartográficos verificables (Hu et al., 2023).