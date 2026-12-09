# 6. Propuesta de solución

## 6.1. Visión general

A partir de la revisión del estado del arte y del marco teórico, se propone un sistema híbrido LLM-determinista para transformar textos con información espacial en mapas, genéricamente representables en GeoJSON. La premisa central de diseño es que el LLM actúe como componente de comprensión e interpretación del lenguaje, mientras que todos los cálculos geométricos, la resolución de coordenadas y la validación de coherencia se delegan a componentes deterministas (geocodificadores, gazetteers y solvers de restricciones). Esta separación responde a las evidencias de que los LLMs son potentes en comprensión lingüística pero presentan limitaciones severas en razonamiento espacial compuesto (Yang et al., 2025; Rizvi et al., 2024; Yamada et al., 2024) y sesgos espaciales sistemáticos (Fulman et al., 2024).

El sistema procesa la entrada en cinco fases: (1) extracción de entidades y relaciones espaciales mediante LLM; (2) clasificación de los lugares en reales, ficticios o mixtos; (3) anclaje espacial determinista, con georreferenciación para los reales y construcción de coordenadas relativas para los ficticios; (4) validación de coherencia espacial; y (5) generación de la representación cartográfica GeoJSON.

## 6.2. Fase 1: Extracción de información espacial

La primera fase convierte el texto en una estructura de datos espaciales intermedia. Un modelo de lenguaje procesa el texto y extrae, para cada expresión espacial, los componentes del marco de etiquetado de roles espaciales (SpRL) (Kordjamshidi et al., 2010): entidades, relaciones, indicadores y coreferencias.

La salida de cada extracción sigue un esquema fijo: (a) entidad espacial (nombre, tipo) con su identificador; (b) relación entre dos entidades, con el tipo (dirección cardinal, dirección relativa, distancia, relación topológica) y el valor verbal; (c) expresiones de ruta y movimiento con origen, destino y etapas; y (d) menciones anafóricas que se resuelven por coreferencia a la entidad correspondiente. El formato de salida del LLM se restringe a una estructura JSON definida en el prompt, lo que permite que el resto del pipeline procese la extracción sin depender de texto libre.

La elección del LLM se fundamenta en los hallazgos del estado del arte: los modelos de código abierto fine-tuneados con LoRA/QLoRA alcanzan desempeños competitivos con modelos propietarios zero-shot en tareas espaciales (Hu et al., 2024; Fernando et al., 2026; Ezeani et al., 2023), por lo que la propuesta contempla fine-tuning con datos retrospectivamente anotados siguiendo el esquema SpRL.

## 6.3. Fase 2: Clasificación de lugares

La segunda fase clasifica cada entidad espacial según su naturaleza geográfica. Se adopta la taxonomía pragmática de topónimos de Gritta et al. (2020) para distinguir menciones literales (que designan el lugar y deben georreferenciarse) de asociativas (metonimias o gentilicios que no corresponden a ubicaciones). Dentro de las menciones literales, se distingue además, aplicando el continuo de espacialidad ficcional de Piatti y Hurni (2011), si el lugar existe en el mundo real (referencia realista identificable), si corresponde a un espacio ficticio, o si es un espacio mixto o transformado.

Esta clasificación determina la estrategia de anclaje de cada entidad en la fase siguiente. Para decidir la naturaleza real o ficticia se combinan señales del texto (indicios de ficcionalidad, nombres imposibles, topónimos inventados) con la disponibilidad de coincidencias en gazetteers, procesadas por el LLM que evalúa la plausibilidad de cada candidatura.

## 6.4. Fase 3: Anclaje espacial determinista

La tercera fase establece las posiciones:

Para los lugares reales, se geocodifica mediante el encadenamiento secuencial de gazetteers (GeoNames, luego Nominatim de OpenStreetMap y luego ArcGIS), conforme a la estrategia de consulta encadenada que demostró una accuracy a 161 km de 0,91 (Hu et al., 2024). Las menciones relativas a lugares reales ("a diez kilómetros al noreste de la villa") se resuelven desplazando desde la coordenada del lugar ancla mediante la operación de cálculo de rumbo y distancia, un procedimiento geométrico puro que garantiza exactitud (Fernando et al., 2026).

Para los lugares ficticios y mixtos, se construye un sistema de coordenadas relativas: las relaciones extraídas (direcciones y distancias) se convierten en restricciones lineales entre entidades, y un solver de restricciones determina las posiciones consistentes que minimizan el error global, siguiendo el enfoque de Hybrid Mind (Yang et al., 2025). A las posiciones resultantes se les asigna el sistema de referencia local del mundo narrado, con marcas de incertidumbre que se propagan desde el nivel de vaguedad de cada descripción (por ejemplo, distancias cualitativas como "cerca" reciben un radio de incertidumbre mientras que distancias numéricas no).

El resultado de la fase es una capa única de entidades con coordenadas (absolutas o relativas), incertidumbre asociada y atributos de clasificación.

## 6.5. Fase 4: Validación de coherencia espacial

La cuarta fase verifica la consistencia global de las posiciones, dado que las evidencias muestran que el razonamiento espacial del LLM no es verificable sin control externo (Yang et al., 2025; Rizvi et al., 2024). Las validaciones aplicadas son: (a) consistencia de las relaciones extraídas: la composición de direcciones entre pares de entidades no debe producir ciclos contradictorios, detectables mediante la verificación de las restricciones en el grafo; (b) consistencia con las relaciones topológicas del modelo RCC8 (Kordjamshidi et al., 2010), de modo que entidades declaradas disjuntas no se superpongan; (c) plausibilidad geográfica para lugares reales, contrastando las coordenadas con límites de países, regiones y distancias máximas declaradas.

Cuando se detecta una contradicción entre restricciones de alta confianza y posiciones calculadas, se reintroduce la información en el LLM para una segunda pasada de extracción de la contradicción. Si no es resoluble, se conserva la incertidumbre declarando la posición con su intervalo y se registra el conflicto como anotación en el mapa.

## 6.6. Fase 5: Generación de la representación cartográfica

La quinta fase proyecta la capa validada sobre un documento GeoJSON estándar: las entidades se serializan como FeatureCollection, las rutas y trayectorias como LineStrings y los lugares como Points con sus atributos (clasificación real o ficticia, sistema de referencia, incertidumbre). La visualización final puede realizarse con herramientas geográficas estándar (por ejemplo, Leaflet, QGIS) sin desarrollo adicional, aprovechando la compatibilidad nativa de GeoJSON (Luo et al., 2025).

## 6.7. Limitaciones y alcance

El sistema propuesto no pretende resolver toda la complejidad del problema. Es un enfoque accionable para textos descriptivos y narrativos donde las relaciones espaciales se expresan de forma explícita o recuperable, y donde la ficcionalidad es decidable con las señales del texto y los gazetteers. Las limitaciones esperadas incluyen la degradación en textos con muy poca densidad espacial, la dependencia de la calidad del modelo de lenguaje utilizado en la fase de extracción, la complejidad de resolver completo el razonamiento espacial compuesto sin un solver simbólico más rico, y la concurrente dificultad de evaluar la calidad del mapa generado de mundos ficticios sin una solución de referencia objetiva, asumiendo la evaluación por expertos humanos como referencia (Alex et al., 2019).