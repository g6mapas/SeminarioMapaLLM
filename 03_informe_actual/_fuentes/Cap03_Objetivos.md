# 3. Objetivos

## 3.1. Objetivo general

Diseñar, implementar y evaluar un sistema de extracción robusta, trazable y evaluable de información espacial desde textos en español, basado en modelos de lenguaje de gran escala con salida estructurada y en componentes deterministas de validación, que produzca una representación intermedia versionada —entidades, relaciones, rutas y evidencia textual— y que permita, como fase secundaria, reconstruir representaciones cartográficas coherentes de espacios reales y ficticios.

## 3.2. Objetivos específicos

**OE1. Establecer el marco conceptual y el estado del arte.** Revisar críticamente la literatura sobre extracción de información espacial, etiquetado de roles espaciales, evaluación del razonamiento espacial de los LLM, geoparsing y cartografía de espacios ficticios, con el fin de justificar las decisiones de diseño, identificar las métricas pertinentes y delimitar la brecha que el proyecto aborda.

**OE2. Definir y versionar el esquema de anotación y el corpus de evaluación.** Especificar un esquema ejecutable en español para entidades, relaciones, rutas, evidencia, deixis, genericidad y clase de lugar; construir un corpus estratificado de 500 oraciones con particiones por documento, fuentes y licencias registradas; y elaborar la guía de anotación y el protocolo de doble anotación que permitan obtener una referencia humana con acuerdo medible.

**OE3. Implementar el pipeline de extracción y el extractor iterativo.** Desarrollar un pipeline lineal —preprocesamiento, extracción con salida JSON restringida, validación de esquema, reparaciones deterministas y validación de reglas— que constituya el baseline B4, y un extractor Actor–Crítico —B5— con crítica acotada, reparación y límite de iteraciones, preservando en todo momento la evidencia textual y el registro de conflictos.

**OE4. Evaluar la calidad de la extracción con un protocolo reproducible.** Medir precisión, exhaustividad y F1 por etapa y por categoría, junto con la tasa de validez de esquema, la tasa de evidencia anclada y la tasa de alucinación, contra los baselines B0–B5 y sobre las particiones de desarrollo y prueba. El protocolo comprende métricas con fórmulas explícitas, intervalos de confianza por bootstrap, comparaciones pareadas, ablaciones y análisis de errores, y se ejecuta solo después de congelar el corpus y la configuración.

**OE5. Evaluar la fase secundaria de anclaje y reconstrucción cartográfica.** Medir la exactitud de la geocodificación de lugares reales mediante Accuracy@161 km, Accuracy@10 km, error absoluto medio y error absoluto mediano; y evaluar la reconstrucción de espacios ficticios, sobre un conjunto reducido con mapa de referencia, mediante Procrustes, correlación de distancias, acuerdo direccional y acuerdo topológico RCC8. Esta evaluación es secundaria y se reporta con independencia de la calidad de la extracción.

**OE6. Documentar y publicar los artefactos del proyecto.** Dejar disponibles el esquema y su JSON Schema, la guía de anotación, el corpus con sus particiones y licencias, las predicciones de cada baseline, los *scripts* de evaluación y la documentación técnica necesaria para reproducir los resultados.

## 3.3. Hipótesis de trabajo

El proyecto se organiza en torno a tres hipótesis verificables. La primera sostiene que la combinación de salida estructurada y validadores deterministas mejora la precisión y la trazabilidad de la extracción frente a un LLM en modo zero-shot, especialmente en lo relativo a evidencia y a relaciones incoherentes. La segunda sostiene que un bucle Actor–Crítico acotado mejora al pipeline lineal en desarrollo, pero con una ganancia marginal decreciente que debe medirse frente a su coste. La tercera sostiene que la calidad del mapa está acotada por la calidad de la anotación: sin una extracción correcta y completa, el anclaje y el solver no pueden producir una representación fiel.

Las tres hipótesis admiten resultados negativos. Si el bucle no mejora al pipeline lineal, si la validación no reduce los errores o si la reconstrucción cartográfica no supera una línea base trivial, esos resultados se reportarán como hallazgos y no se ocultarán. El valor del proyecto no depende de que las tres hipótesis se confirmen, sino de que la comparación sea honesta, reproducible y esté sustentada por una referencia humana.
