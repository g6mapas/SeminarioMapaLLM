# 2. Descripción del problema

## 2.1. Información espacial en lenguaje natural

Los textos contienen información espacial en múltiples formas: menciones explícitas de lugares mediante topónimos, descripciones de relaciones espaciales entre entidades, indicaciones de movimiento y rutas, estimaciones de distancias cualitativas, y referencias contextuales que permiten inferir ubicaciones. Esta información se presenta de manera dispersa, ambigua y no estructurada, lo que impide su utilización directa por sistemas cartográficos.

Considérese el siguiente ejemplo: "El castillo estaba al norte del río. Al este del castillo había un bosque. El protagonista atravesó el bosque y llegó a una aldea." Para convertir este fragmento en un mapa, es necesario identificar las entidades espaciales (castillo, río, bosque, aldea), las relaciones espaciales entre ellas (norte, este), el movimiento del protagonista (atravesó, llegó), y sintetizar esta información en una representación coherente con posiciones calculables.

La dificultad aumenta cuando aparecen elementos como distancias numéricas o cualitativas, direcciones cardinales y relativas, relaciones topológicas complejas, secuencias de viaje con múltiples etapas, referencias ambiguas o coreferencias, información espacial implícita que debe inferirse, lugares ficticios sin coordenadas reales, topónimos históricos con nombres obsoletos, contradicciones entre referencias, y relaciones temporales asociadas a desplazamientos (Ezeani et al., 2023).

## 2.2. Información explícita e implícita

Una distinción fundamental para el problema es la que separa la información espacial explícita de la implícita. La información explícita se presenta directamente en el texto mediante expresiones como "París está al norte de Lyon" o "viajó 200 kilómetros hacia el sur". Este tipo de información puede ser extraída con mayor facilidad mediante técnicas de reconocimiento de entidades y extracción de relaciones (Rawsthorne et al., 2023; Kordjamshidi et al., 2010).

La información implícita, por el contrario, requiere inferencia. Ejemplos incluyen "continuó hacia donde se ocultaba el sol" (que implica dirección oeste), menciones que implican proximidad espacial sin declararla explícitamente, y relaciones que se deducen por transitividad cuando se conocen múltiples pares de relaciones. Diferenciar ambos tipos es esencial para evaluar la confiabilidad del sistema, ya que la información inferida puede contener errores de razonamiento que la información explícita no presenta (Yang et al., 2025; Yamada et al., 2024).

## 2.3. Lugares reales y ficticios

El problema se complejiza al considerar que los textos referencian tanto lugares reales como ficticios. Los lugares reales pueden georreferenciarse mediante gazetteers y geocodificadores que asocian topónimos con coordenadas geográficas. Herramientas como GeoNames, Nominatim y OpenStreetMap permiten resolver referencias a ubicaciones existentes, aunque enfrentan dificultades con topónimos ambiguos (aproximadamente 400 "Victoria Park" en el mundo), nombres históricos obsoletos y transliteraciones variantes (Gritta et al., 2020; Hu et al., 2024; Alex et al., 2019).

Los lugares ficticios, por su parte, no poseen coordenadas reales. Su representación espacial debe construirse a partir de las relaciones descritas en el texto: si "el castillo está al norte del río" y "el bosque está al este del castillo", es posible asignar coordenadas relativas. Estudios empíricos han demostrado que las frecuencias de co-ocurrencia léxica en novelas codifican la estructura espacial de mundos ficticios de manera recuperable (Louwerse y Benesh, 2012), lo que fundamenta la viabilidad de este enfoque.

La distinción entre ambos tipos de espacio tiene implicaciones arquitectónicas directas: el sistema debe utilizar geocodificación para lugares reales y construcción de coordenadas relativas para lugares ficticios, manteniendo una representación espacial intermedia común que permita generar mapas a partir de ambos (Louwerse y Benesh, 2012; Piatti y Hurni, 2011).

## 2.4. Rutas y movimiento

Los textos narrativos describen frecuentemente desplazamientos a través del espacio: secuencias de lugares visitados, direcciones de viaje, puntos de decisión y llegadas. La extracción de esta información de ruta es especialmente relevante para textos históricos y literarios, donde la trayectoria de un personaje o un evento constituye una dimensión espacial fundamental.

La cadena texto→ruta→mapa implica identificar origen, destino, secuencia de lugares intermedios, direcciones y distancias de cada tramo, y modos de desplazamiento. Estudios recientes han demostrado la viabilidad de extraer rutas narrativas mediante arquitecturas híbridas LLM-simbólicas (Yang et al., 2025), aunque la evaluación de la precisión de rutas reconstruidas sigue siendo un desafío metodológico (Yamada et al., 2024).

## 2.5. Ambigüedad y necesidad de coherencia espacial

La ambigüedad es inherente al uso del lenguaje natural para describir espacio. Los topónimos son ambiguos por naturaleza (múltiples lugares comparten el mismo nombre), las descripciones relativas dependen de un punto de referencia que puede no estar explícitamente declarado, y la vaguedad del lenguaje ("cerca", "al norte", "junto a") introduce incertidumbre en las relaciones extraídas.

Además, las relaciones espaciales extraídas deben ser coherentes entre sí. Un sistema que determina que A está al norte de B, B al norte de C, y C al norte de A genera una contradicción que debe ser detectada y resuelta. La validación de coherencia espacial-relaciones incompatibles, posiciones imposibles, rutas inconsistentes, entidades duplicadas-es un componente necesario que no puede delegarse exclusivamente al LLM, ya que los modelos presentan sesgos espaciales sistemáticos que comprometen la fiabilidad de su razonamiento (Fulman et al., 2024; Yamada et al., 2024).

## 2.6. Limitaciones de los LLMs para razonamiento espacial

Evidencia reciente ha demostrado que los LLMs, a pesar de poseer conocimiento geográfico codificable (Gurnee y Tegmark, 2024; Bhandari et al., 2023), presentan limitaciones significativas para tareas de razonamiento espacial. En benchmarks de cognición espacial, el mejor modelo evaluado (GPT-4-turbo) alcanzó menos del 25% de aciertos (Yang et al., 2025). En razonamiento de relaciones espaciales compuestas, incluso GPT-4 con autoconsistencia no supera el 60% de F1 (Rizvi et al., 2024). En tareas de integración de trayectoria, GPT-4 alcanza una accuracy de 0,29 frente a 0,67 de humanos (Yamada et al., 2024). Y cuando se activan sesgos cognitivos, la accuracy cae dramáticamente de 87% a 24% (Fulman et al., 2024).

Estos resultados convergentes indican que un sistema robusto no puede depender exclusivamente del LLM para razonamiento espacial. La literatura sugiere que las arquitecturas más efectivas combinan el LLM (como intérprete del lenguaje) con motores deterministas (para cálculos geométricos, validación de restricciones y geocodificación) (Yang et al., 2025; Rizvi et al., 2024; Luo et al., 2025).

## 2.7. Síntesis del problema

El problema central puede formularse de la siguiente manera: transformar lenguaje natural que contiene información espacial explícita e implícita en una representación espacial estructurada que permita reconstruir y visualizar un espacio coherente, distinguiendo entre lugares reales (georreferenciables) y ficticios (reconstruibles mediante coordenadas relativas), y utilizando arquitecturas híbridas que mitiguen las limitaciones de los LLMs en razonamiento espacial.