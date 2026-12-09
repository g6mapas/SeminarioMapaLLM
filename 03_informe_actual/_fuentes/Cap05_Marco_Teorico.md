# 5. Marco teórico

El marco teórico expone los conceptos, los formalismos y las métricas que sostienen el proyecto. Su función es explicar cómo se representa la información espacial, cómo se extrae, cómo se valida y cómo se mide, no describir la implementación concreta. El capítulo se organiza en siete bloques: modelos de lenguaje y procesamiento de lenguaje natural; extracción de información lingüística; lenguaje espacial y esquemas de anotación; razonamiento espacial y solver de restricciones; geoparsing y sistemas de información geográfica; métricas de evaluación; y protocolo de evaluación y acuerdo interanotador.

## 5.1. Modelos de lenguaje de gran escala y procesamiento de lenguaje natural

La arquitectura Transformer es la base de los LLM contemporáneos. Codifica el texto mediante capas de autoatención que ponderan la relevancia de cada token respecto de los demás y permiten capturar dependencias de largo alcance sin la degradación de las redes recurrentes. En cada capa, el mecanismo de atención calcula una combinación ponderada de valores de contexto —consultas, claves y valores— de modo que el modelo asigna pesos mayores a los elementos relevantes para la predicción de cada posición (Vaswani et al., 2017). Los modelos generativos actuales emplean por lo general arquitecturas de solo decodificador, entrenadas con el objetivo de predecir el siguiente token sobre grandes volúmenes de texto.

La interacción con el modelo se materializa mediante el *prompt*, el texto de entrada que condiciona la generación. El diseño de prompts sistematiza la formulación de instrucciones, el formato de la respuesta y los ejemplos. El *few-shot prompting* incorpora ejemplos anotados en el contexto para inducir el comportamiento deseado sin modificar los pesos. El *zero-shot prompting* no incorpora ejemplos y exige que el modelo infiera la tarea a partir de la instrucción. La diferencia entre ambas condiciones es relevante para el proyecto porque permite medir cuánto aporta el contexto y cuánto depende del conocimiento previo del modelo.

Para que la salida sea procesable por un sistema externo, los LLM incorporan mecanismos de formato estructurado. El modo JSON restringe la respuesta a un esquema definido y garantiza que pueda analizarse sin ambigüedad sintáctica. La decodificación restringida —mediante gramáticas, autómatas o esquemas— impide que el modelo genere tokens incompatibles con el formato. El *function calling* permite que el modelo solicite la ejecución de una función determinista y utilice su resultado como argumento de la siguiente generación; de este modo, una consulta a un gazetteer o un cálculo geométrico se delega a un componente confiable. La salida estructurada garantiza validez sintáctica, no corrección semántica: un JSON perfecto puede contener una relación falsa, una entidad inventada o una evidencia que no aparece en el texto.

El fenómeno crítico de esta tecnología es la alucinación: la generación de contenido fluido y plausible pero fácticamente falso o no sustentado. Se origina en la naturaleza estocástica de la predicción y en la ausencia de una conexión directa entre el modelo y el mundo; no existe una señal interna que indique si una afirmación es verdadera. En aplicaciones geoespaciales, la alucinación de coordenadas, distancias o relaciones impacta directamente la exactitud del mapa. Por esa razón, el proyecto exige que cada elemento extraído tenga una evidencia textual verificable y que los componentes deterministas comprueben la coherencia antes de aceptar la anotación.

El proyecto no utiliza recuperación aumentada por generación (*Retrieval-Augmented Generation*, RAG). La tarea no requiere consultar un índice externo de documentos: la evidencia debe provenir del texto que se está anotando, y un recuperador externo introduciría información que el texto no contiene. La única recuperación admitida es la consulta a gazetteers para lugares reales, que es una operación de resolución, no de generación. Esta decisión simplifica la arquitectura y evita confundir el respaldo documental con la evidencia textual.

## 5.2. Extracción de información lingüística

La extracción de información descompone una oración en datos estructurados mediante tres mecanismos complementarios: reconocimiento de entidades, extracción de relaciones y resolución de correferencias.

El reconocimiento de entidades nombradas identifica y clasifica menciones en categorías predefinidas. Para el dominio espacial interesan las categorías `LOCATION` (ubicaciones genéricas como río, bosque o valle), `GPE` (entidades político-administrativas como países, ciudades o regiones), `FACILITY` (construcciones como castillo, estación o universidad) y `REGION` (áreas delimitadas). En textos narrativos, el reconocimiento debe distinguir además los apelativos cotidianos («la ciudad», «el castillo») de los topónimos propios, y debe decidir si una mención designa un lugar o una clase de lugar. Esa decisión no es trivial: «el desierto» puede ser un lugar concreto del relato o una clase genérica sin coordenadas.

La extracción de relaciones formaliza las conexiones semánticas entre entidades mediante tripletas del tipo sujeto–predicado–objeto. De «el castillo está al norte del río» se deriva la tripleta (castillo, `north_of`, río). En el dominio espacial, los predicados relevantes corresponden a relaciones direccionales (`north_of`, `southeast_of`), topológicas (`inside`, `adjacent_to`, `surrounds`), de distancia (`distance_of`) y de conectividad (`connects_to`). La construcción de un grafo a partir de estas tripletas permite representar la estructura descriptiva del texto y detectar contradicciones mediante la composición de relaciones.

La resolución de correferencias restablece las dependencias entre una mención y sus referentes previos: pronombres («él», «ella»), deícticos («allí», «este lugar», «más allá») y descripciones definidas («la ciudad», «el castillo»). Su incorporación asegura que todas las menciones de una misma entidad confluyan en un único nodo y evita duplicaciones y relaciones inconsistentes. En textos narrativos, la correferencia puede cruzar oraciones y párrafos, y su resolución incorrecta es una fuente frecuente de errores en cadena.

La extracción de entidades anidadas merece una mención aparte. En español, una mención espacial puede contener otra: «la orilla norte del río» contiene «la orilla norte» y «el río»; «la puerta del castillo» contiene «la puerta» y «el castillo». Un esquema que solo admite spans disjuntos pierde esta estructura y impide representar la relación de pertenencia. Rawsthorne et al. (2023) muestran que el anidamiento es frecuente y que un modelo basado en BERT puede abordarlo con una codificación adecuada. El esquema del proyecto admite spans anidados y registra la cabeza de cada mención para distinguir el núcleo del modificador.

La evaluación de la extracción distingue dos regímenes de coincidencia. En el régimen **estricto**, una predicción se considera correcta solo si los límites del span coinciden exactamente con la referencia. En el régimen **relajado**, se acepta un solapamiento mínimo o una coincidencia de la cabeza. El régimen estricto es más informativo para la trazabilidad, porque una evidencia desplazada no permite verificar la afirmación; el relajado es más tolerante con las diferencias de criterio entre anotadores. El proyecto reporta ambos y usa el estricto como métrica principal para las entidades y las evidencias.

## 5.3. Lenguaje espacial y esquemas de anotación

El procesamiento del lenguaje espacial traduce la gramática humana en estructuras con significado geométrico o geográfico. El formalismo SpRL define tres componentes: el **trajector**, entidad que se desea posicionar; el **landmark**, entidad de referencia; y el **indicador**, preposición o frase que expresa la relación, junto con la información métrica asociada (Kordjamshidi et al., 2010). A esta tríada se añaden las relaciones topológicas, las rutas y las medidas.

La anotación espacial se estandariza en esquemas como ISO-Space y en campañas como SpaceEval (Pustejovsky et al., 2015). ISO-Space propone una ontología de tipos espaciales —objetos, lugares, movimientos— y de relaciones —ubicación, medida, dirección— destinada a corpus heterogéneos. SpaceEval operacionaliza el etiquetado de roles espaciales sobre textos anotados y proporciona un punto de comparación entre sistemas. Ambos esquemas están diseñados para el inglés y no cubren todos los fenómenos del español ni la evidencia obligatoria que exige este proyecto.

El esquema del proyecto extiende la tradición SpRL con cinco decisiones. Primera, **evidencia obligatoria**: cada entidad, relación y paso de ruta debe indicar el span del texto que lo respalda. Segunda, **clases de lugar**: cada entidad se clasifica como lugar localizable, marco espacial, clase genérica, no lugar o dudosa. Tercera, **rutas**: se anotan como secuencias ordenadas de pasos, con entidad, acción y evidencia. Cuarta, **deixis y genericidad**: se registran las menciones que dependen de un antecedente o que designan una clase. Quinta, **estado del documento**: se distingue un vacío legítimo (`no_spatial_content`) de un fallo de extracción (`error`), para no confundir la ausencia de información espacial con una omisión del sistema.

La versión 0.2 del esquema es el contrato operativo. Define entidades, relaciones n-arias, rutas y pasos, e incorpora evidencia, polaridad, modalidad, deixis, genericidad y una posición nula durante la extracción. Su forma ejecutable es un JSON Schema 2020-12 y se acompaña de 27 reglas de validación (A000–A026), de las cuales 26 se aplican de forma automática y una —la negación no marcada— queda como revisión manual. Las reglas cubren la coherencia de offsets, la existencia de las entidades referidas, la ausencia de tripletas duplicadas, la coherencia entre pasos y extremos de ruta, la validez de los enums, la correspondencia entre evidencia y texto y la coherencia del campo `status`.

La versión 0.3, aún en borrador, separa tres informaciones que la versión 0.2 mezcla en `place_class` y `type`: la **escala** (`geographic_scope`), el **papel en el mapa** (`map_role`) y la **mapeabilidad** (`mappable`). La escala distingue local, regional, nacional, continental, global, celestial y cosmológico. El papel distingue marcador, área, ruta, marco, contenedor y ninguno. La mapeabilidad es un booleano relativo a un marco declarado en `metadata.map_frame`: una entidad puede ser un lugar ficticio válido y, al mismo tiempo, no ser mapeable en un marco terrestre. La versión 0.3 añade además un campo opcional `sense` para registrar la lectura adoptada en casos de ambigüedad léxica. Esta separación es la respuesta técnica al problema descrito en el capítulo 2: contar menciones no es contar lugares.

La unidad de anotación es la oración, con acceso al párrafo para resolver correferencia y deixis. La unidad documental registra metadatos de género, época, variedad del español, marco de referencia predominante y modo espacial (`geographic`, `relative`, `mixed`). Los offsets se expresan en code points Unicode sobre el texto de la oración, con `start` inclusivo y `end` exclusivo; la herramienta de anotación exporta UTF-16 y el conversor traduce. Esta convención evita los errores que aparecen cuando se mezclan unidades de codificación y permite verificar cada span contra el texto canónico.

## 5.4. Razonamiento espacial y solver de restricciones

El razonamiento espacial agrupa las bases matemáticas y lógicas que permiten inferir relaciones geométricas y validar la consistencia de un espacio sin recurrir a un mapa visual. Se distinguen dos familias: el razonamiento cualitativo y el razonamiento cuantitativo.

El razonamiento espacial cualitativo (QSR) modela el espacio mediante relaciones simbólicas en lugar de coordenadas exactas, lo que resulta adecuado para la vaguedad del lenguaje («al norte», «lejos de», «junto a»). El cálculo de regiones conexas (RCC8) es el formalismo topológico de referencia: define ocho relaciones disjuntas y exhaustivas entre regiones —desconectado, conectado externamente, solapamiento parcial, igual, parte propia tangencial, parte propia no tangencial y sus inversas— que capturan la posición relativa sin métrica (Randell et al., 1992). Complementariamente, las lógicas de dirección cardinal modelan las ocho direcciones principales y sus composiciones. Las tablas de composición permiten inferir una relación a partir de dos y detectar contradicciones con complejidad constante.

El razonamiento cuantitativo representa cada entidad mediante una posición y resuelve un sistema de restricciones. Es el enfoque que se usa para los espacios ficticios, donde no hay coordenadas absolutas pero sí relaciones y distancias relativas. La formalización es la siguiente.

Sea *E = {e₁, …, eₙ}* el conjunto de entidades ficticias que se desea posicionar. Para cada entidad *i* se busca una posición *pᵢ = (xᵢ, yᵢ)* en el plano. El sistema puede fijar un origen y una escala para eliminar los grados de libertad globales: *p₀ = (0, 0)* y *||p₁ − p₀|| = 1*. Sin esta fijación, cualquier traslación, rotación o cambio de escala de una solución válida también sería una solución válida.

Las **restricciones duras** codifican las relaciones que el texto afirma de forma explícita. Si la entidad *i* está al norte de *j*, se impone *yᵢ − yⱼ ≥ ε*. Si está al noreste, se impone *xᵢ − xⱼ ≥ ε* y *yᵢ − yⱼ ≥ ε*. Si se declara una distancia *dᵢⱼ*, se impone *||pᵢ − pⱼ|| = dᵢⱼ*, o bien *dᵢⱼ − δ ≤ ||pᵢ − pⱼ|| ≤ dᵢⱼ + δ* cuando la distancia tiene un margen de incertidumbre. Las relaciones topológicas RCC8 se traducen en restricciones geométricas sobre puntos, líneas o regiones. Finalmente, se impone que dos entidades distintas no ocupen la misma posición si el texto las distingue.

Las **restricciones blandas** codifican las relaciones cualitativas y las preferencias. «Cerca» no fija una distancia, pero sugiere que la distancia debe ser menor que la de «lejos»; «al norte» puede admitir un margen angular. Cada restricción blanda *c* tiene un peso *w_c* y una función de pérdida *ℓ_c(p)* que mide cuánto se aleja la solución de la relación deseada. La función objetivo combina la suma ponderada de las pérdidas con un término de regularización que evita soluciones arbitrarias:

min sobre *p* de  *Σ_c w_c · ℓ_c(p) + λ · Σ_i ||pᵢ − pᵢ⁰||²*

donde *pᵢ⁰* es una posición inicial —por ejemplo, la sugerida por el LLM o por un mapa de referencia— y *λ* controla el peso de la regularización. Si *λ* es demasiado bajo, el solver puede producir posiciones que satisfacen las restricciones pero se alejan de la interpretación inicial; si es demasiado alto, la solución se apega a la posición inicial y desaprovecha las restricciones del texto.

Cuando el sistema es **infactible** —porque las restricciones duras se contradicen— se introducen variables de holgura *s_c ≥ 0* y se resuelve un problema relajado:

min sobre *p, s* de  *Σ_c w_c · s_c + λ · Σ_i ||pᵢ − pᵢ⁰||²*

sujeto a las restricciones relajadas. Las holguras mayores que un umbral se reportan como conflictos. El solver no inventa una posición para «arreglar» el mapa: registra la contradicción y la deja disponible para revisión humana. Esta es la misma filosofía del extractor: registrar el conflicto, no ocultarlo.

La implementación puede resolverse con optimización no lineal —`scipy.optimize.least_squares` o `SLSQP`— para problemas pequeños, con programación lineal entera u `OR-Tools` si se discretiza el espacio, o con `Z3` si se requiere razonamiento simbólico. Para distancias continuas, la optimización no lineal es la opción natural. La solución se valida después con las mismas reglas deterministas del extractor, de modo que el solver no se convierte en una fuente de verdad independiente.

El solver es una fase secundaria en este proyecto. Su formalización se conserva porque la retroalimentación lo exige y porque permite explicar cómo se construiría un mapa de un espacio ficticio, pero la evaluación principal se concentra en la extracción. Un solver perfecto sobre una anotación incorrecta produce un mapa incorrecto; un solver imperfecto sobre una anotación correcta puede producir un mapa aproximado y, sobre todo, auditable.

## 5.5. Geoparsing y sistemas de información geográfica

La georreferenciación distingue tres etapas conceptualmente estrictas. El **geoparsing** identifica las expresiones lingüísticas espaciales en el texto: topónimos, relaciones y descripciones de localidad. La **georresolución** desambigua el lugar específico al que se refiere cada mención, resolviendo la polisemia de los topónimos. La **geocodificación** asigna coordenadas numéricas —latitud y longitud— a un lugar ya resuelto. La separación permite atribuir a cada etapa sus propios mecanismos de error y sus propias métricas.

Los **gazetteers** son índices de nombres geográficos que asocian topónimos con coordenadas, tipos de lugar y jerarquías administrativas. Entre los más relevantes destacan OpenStreetMap, GeoNames, Wikidata y Nominatim. La elección y combinación del gazetteer determina el alcance histórico y lingüístico de la georresolución. Un gazetteer contemporáneo puede no contener un topónimo histórico, y uno global puede devolver decenas de candidatos para un nombre ambiguo. La estrategia de consulta encadenada —probar un gazetteer, luego otro y conservar el primer resultado aceptable— es una forma de mitigar la cobertura incompleta, aunque introduce dependencia del orden de consulta.

El estándar **GeoJSON** organiza la información espacial en tres niveles: *Features* (objetos geográficos con propiedades), *Geometries* (puntos, líneas, polígonos y otras estructuras con coordenadas) y *Properties* (atributos descriptivos). Su uso como formato de intercambio garantiza la interoperabilidad con sistemas de información geográfica y permite visualizar la representación con herramientas estándar. En el proyecto, GeoJSON es el formato de salida de la fase secundaria: las entidades se serializan como puntos, las rutas como líneas y los atributos conservan la clase de lugar, el marco, la incertidumbre y la evidencia.

La incertidumbre espacial merece un tratamiento explícito. Una coordenada puede ser exacta, aproximada o relativa. Un lugar real geocodificado tiene una incertidumbre que depende del gazetteer y de la ambigüedad del nombre; una descripción relativa tiene una incertidumbre que depende de la distancia y del marco de referencia; un lugar ficticio tiene una incertidumbre que depende de las restricciones y de la calidad de la extracción. El proyecto no elimina esa incertidumbre: la registra en el esquema y la reporta en el mapa, de modo que el usuario pueda distinguir una posición bien sustentada de una posición conjetural.

## 5.6. Métricas de evaluación

La evaluación del proyecto distingue la calidad de la extracción, la validez formal de la salida, la capacidad de reparación, la exactitud de la geocodificación y la fidelidad de la reconstrucción de espacios ficticios. Cada familia tiene métricas propias y ninguna sustituye a las demás.

### 5.6.1. Extracción

Para un conjunto de evaluación con *N* documentos, sea *TP* el número de aciertos, *FP* el de falsos positivos y *FN* el de falsos negativos, según el régimen de coincidencia adoptado. La precisión, la exhaustividad y el F1 se definen como:

P = TP / (TP + FP)

R = TP / (TP + FN)

F1 = 2 · P · R / (P + R)

La **micro-F1** suma *TP*, *FP* y *FN* sobre todas las clases y es la métrica principal. La **macro-F1** promedia el F1 por clase y expone el rendimiento en clases minoritarias. El **F1 por etapa** desagrega el resultado en detección de menciones, tipado de entidades, relaciones y rutas. El **F1 por categoría de relación** distingue dirección, topología, distancia y conectividad. El **Exact Match (EM)** por documento mide la proporción de documentos cuya anotación coincide exactamente con la referencia; es una métrica severa y se reporta como complemento, no como criterio único.

### 5.6.2. Validez y evidencia

La **tasa de validez de esquema** (SVR) mide la proporción de salidas que satisfacen el esquema:

SVR = número de salidas válidas / número de salidas

La **tasa de evidencia anclada** (EGR) mide la proporción de elementos predichos cuya evidencia se solapa con la evidencia de referencia:

EGR = número de elementos con evidencia verificable / número de elementos predichos

La **tasa de alucinación** (HR) mide la proporción de elementos sin soporte textual, determinada por adjudicación humana sobre una muestra:

HR = número de elementos sin soporte / número de elementos predichos

La SVR es un control de sanidad: con decodificación restringida debería ser cercana a 1 y no constituye una contribución. La EGR y la HR son las métricas que distinguen una extracción trazable de una extracción plausible.

### 5.6.3. Reparación

La **tasa de detección de conflictos** (CDR) mide la capacidad del crítico para encontrar inconsistencias:

CDR = número de conflictos detectados / número de conflictos inyectados o reales

La **tasa de reparación exitosa** (RSR) mide las correcciones que no introducen nuevos errores:

RSR = número de conflictos corregidos correctamente / número de conflictos detectados

La **tasa de regresión** (RR) mide el coste de reparar:

RR = número de elementos válidos que se rompen al reparar / número de elementos válidos antes de reparar

La **ganancia por iteración** se define como ΔF1(k) = F1(k) − F1(k−1). Si la tercera iteración no mejora el F1 en desarrollo, se elimina y se reporta el resultado.

### 5.6.4. Geocodificación

Para lugares reales con coordenada de referencia, la **exactitud a una distancia d** se define como:

Acc@d = número de predicciones con error ≤ d / número de predicciones

Se reportan **Accuracy@161 km**, el estándar de la literatura de resolución de topónimos, y **Accuracy@10 km**, más exigente y relevante para descripciones locales. El **error absoluto medio** (MAE) y el **error absoluto mediano** (MedAE) se definen como:

MAE = (1/n) · Σᵢ ||p̂ᵢ − pᵢ||

MedAE = mediana de ||p̂ᵢ − pᵢ||

La mediana es preferible a la media cuando hay valores atípicos; se reportan ambas. La unidad debe explicitarse siempre: un error de 41,95 km no es un error de cientos de metros, y confundir las unidades invalida la comparación.

### 5.6.5. Reconstrucción de espacios ficticios

Para comparar una configuración reconstruida *P̂* con un mapa de referencia P∗, se reportan cuatro medidas. El **error de Procrustes** mide el residuo tras la transformación óptima de similitud —traslación, rotación y escala—:

Procrustes(P∗, P̂) = mínimo sobre s, R, t de ||P∗ − (s · R · P̂ + t)||_F

La **correlación de distancias** es el coeficiente de Pearson o Spearman entre las matrices de distancias por pares. El **acuerdo direccional** es la proporción de pares cuya dirección reconstruida difiere menos de 45° de la referencia. El **acuerdo RCC8** es la proporción de pares cuya relación topológica coincide. Estas métricas evalúan la estructura del mapa, no su estética. Requieren un mapa de referencia, que solo existe para un conjunto reducido de obras; por esa razón la evaluación de espacios ficticios es secundaria y se reporta con esa limitación.

### 5.6.6. Intervalos y significancia

Cada métrica se reporta con un intervalo de confianza bootstrap al 95 %, calculado con 1000 remuestreos y una semilla fija. Las comparaciones entre sistemas se realizan con bootstrap pareado sobre los mismos documentos, de modo que se controla la variabilidad del corpus. Se reporta el tamaño del efecto, no solo el valor *p*, y se informa el número de casos por celda y los casos excluidos. No se reportan diferencias sin intervalo ni tamaño del efecto.

## 5.7. Protocolo de evaluación y acuerdo interanotador

La evaluación de la extracción exige una referencia humana. El proyecto construye un corpus de 500 oraciones en español, distribuidas en cuatro estratos: textos geográficos y de viaje, narrativa clásica, ficción con geografía inventada y crónicas históricas. Las oraciones se asignan a desarrollo y prueba por grupo de fuga —el texto completo— y no por oración, para evitar que fragmentos del mismo texto aparezcan en ambas particiones. El conjunto de prueba se congela antes de ajustar prompts y umbrales y se usa una sola vez para la comparación final.

La anotación sigue un protocolo de cinco pasos: selección estratificada, preanotación automática, anotación manual, adjudicación y control de calidad. La preanotación reduce el coste, pero la anotación humana es la referencia y la preanotación se registra como ayuda, no como verdad. El 20 % del corpus se anota dos veces de forma independiente; en la mitad de ese subconjunto, la segunda pasada se realiza sin preanotación para medir el sesgo de aceptación. El acuerdo se calcula con kappa de Cohen para las categorías y con alfa de Krippendorff para las anotaciones con varios anotadores. La fórmula de kappa es:

κ = (P_o − P_e) / (1 − P_e)

donde *P_o* es la proporción de acuerdos observados y *P_e* la proporción de acuerdos esperados por azar. Un kappa inferior a 0,60 obliga a revisar la guía y a repetir la calibración antes de congelar el corpus.

El protocolo experimental compara los baselines B0–B5 sobre las mismas particiones. Los prompts, los umbrales y las reparaciones se ajustan solo en desarrollo; la configuración se congela antes de evaluar en prueba. Se ejecutan ablaciones para aislar el efecto de la crítica semántica, de los validadores deterministas, de la evidencia obligatoria, del *few-shot*, del número de iteraciones, de la salida estructurada y de la preanotación. Los resultados se reportan con intervalos bootstrap, comparaciones pareadas y un análisis de errores estratificado por etapa y género. Las predicciones y los *scripts* se publican para permitir la reproducción.

El análisis de errores utiliza una taxonomía explícita: entidad no detectada, tipo incorrecto, clase de lugar incorrecta, relación no detectada, predicado incorrecto, dirección invertida, argumento incorrecto, distancia mal normalizada, orden de ruta incorrecto, acción incorrecta, evidencia mal alineada, inferencia no soportada, violación de esquema y correferencia no resuelta. Para cada categoría se reporta frecuencia, ejemplo y causa probable. El análisis no es un apéndice: es la evidencia que permite decidir si el diseño propuesto mitiga los errores o solo los desplaza.
