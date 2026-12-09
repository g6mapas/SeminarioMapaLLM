# Instrucciones para seleccionar los 20 papers principales

## Objetivo

A partir de los 78 papers disponibles, seleccionar aproximadamente **20 papers principales** que conformen el conjunto más útil y completo para el estado del arte de un proyecto sobre:

> **Uso de modelos de lenguaje de gran escala (LLMs) para extraer información espacial desde textos narrativos, literarios e históricos, estructurar dicha información y generar representaciones cartográficas coherentes de espacios reales y ficticios.**

La selección debe priorizar la **cobertura global del conocimiento necesario para el proyecto**, no simplemente los papers más recientes, más citados o que utilicen LLMs.

---

# 1. Principio principal de selección

La selección debe tratarse como un problema de **cobertura temática**.

No se busca encontrar los 20 papers individualmente "más interesantes", sino encontrar el conjunto de aproximadamente 20 trabajos que permita cubrir la mayor cantidad posible de:

- conceptos teóricos;
- técnicas de NLP;
- extracción de información espacial;
- geoparsing;
- resolución de lugares;
- relaciones espaciales;
- razonamiento espacial;
- uso de LLMs;
- integración con GIS;
- generación de mapas;
- textos históricos;
- textos literarios y narrativos;
- mundos ficticios;
- evaluación y validación.

Se debe **minimizar la redundancia** entre los papers seleccionados.

---

# 2. Criterios de evaluación

Evaluar cada paper individualmente utilizando una escala de **0 a 5** en los siguientes criterios.

### A. Relevancia directa — 25%

¿Qué tan directamente aborda una parte central del problema del proyecto?

- **5:** aborda prácticamente el mismo problema o una parte central.
- **4:** aborda una parte muy importante.
- **3:** aporta una técnica relevante, pero más general.
- **2:** aporta principalmente contexto.
- **1:** relación indirecta.
- **0:** prácticamente irrelevante.

---

### B. Cobertura temática — 20%

¿Cuántos conceptos o necesidades importantes del proyecto cubre el paper?

Considerar, entre otros:

- NER;
- extracción de entidades;
- geoparsing;
- toponym resolution;
- geocoding/georeferencing;
- extracción de relaciones;
- Spatial Role Labeling;
- coreference resolution;
- spatial reasoning;
- rutas;
- distancias;
- coordenadas;
- LLMs;
- representación estructurada;
- GeoJSON;
- GIS;
- generación de mapas;
- validación.

Un paper que cubra varias de estas necesidades debe recibir una puntuación alta.

---

### C. Utilidad metodológica — 15%

¿Qué tan útil es la metodología del paper para diseñar o implementar el sistema propuesto?

Dar mayor puntuación a trabajos que presenten:

- arquitecturas;
- pipelines;
- algoritmos;
- esquemas de representación;
- técnicas de extracción;
- estrategias de georreferenciación;
- uso de gazetteers;
- razonamiento espacial;
- integración LLM + GIS;
- generación de representaciones estructuradas;
- métodos de validación.

---

### D. Fundamentación teórica — 10%

¿Qué tan importante es el paper para explicar conceptos fundamentales del área?

Considerar especialmente trabajos:

- fundacionales;
- que definan formalmente una tarea;
- que introduzcan un concepto;
- que establezcan una metodología ampliamente utilizada;
- que proporcionen una taxonomía o marco conceptual.

**No eliminar automáticamente papers antiguos.** Un paper fundacional puede ser más importante que uno reciente si establece una base teórica necesaria.

---

### E. Evaluación y benchmarks — 10%

¿Qué tan útil es el paper para determinar cómo evaluar el sistema?

Valorar trabajos que aporten:

- datasets;
- benchmarks;
- métricas;
- protocolos de evaluación;
- comparación entre modelos;
- análisis de errores;
- evaluación de razonamiento espacial;
- evaluación de geoparsing;
- evaluación de consistencia espacial.

---

### F. Cobertura de dominios específicos — 10%

Evaluar si el paper aborda alguno de los dominios especialmente relevantes para el proyecto:

- textos narrativos;
- literatura;
- textos históricos;
- geografías históricas;
- mundos ficticios;
- lugares reales;
- lugares ambiguos.

Los papers que cubran dominios poco representados por los demás deben recibir mayor prioridad.

---

### G. Unicidad — 10%

Determinar cuánto aporta el paper que **no esté cubierto adecuadamente por otros papers**.

Dar mayor puntuación a trabajos que:

- cubran un concepto único;
- resuelvan un problema que los demás no abordan;
- representen un dominio diferente;
- aporten una metodología complementaria;
- conecten varias áreas del proyecto.

---

# 3. Considerar la redundancia

Además de los criterios anteriores, identificar la **redundancia entre papers**.

Un paper puede ser excelente individualmente y aun así quedar fuera si otro paper seleccionado cubre prácticamente la misma información de manera más completa.

Clasificar la redundancia:

- **0:** no existe redundancia significativa.
- **1:** pequeña superposición.
- **2:** cierta superposición.
- **3:** bastante contenido compartido.
- **4:** casi completamente cubierto por otro paper.
- **5:** esencialmente redundante.

Cuando dos papers sean muy similares, conservar preferentemente el que tenga:

1. mayor cobertura;
2. mayor utilidad metodológica;
3. mayor relevancia directa;
4. mayor calidad de evaluación;
5. mayor unicidad.

---

# 4. No utilizar estos criterios como filtros absolutos

## No priorizar automáticamente papers con LLM

Que un paper utilice un LLM **no significa que sea automáticamente más importante**.

Los trabajos tradicionales de NLP, geoparsing, Spatial Role Labeling o spatial reasoning pueden ser fundamentales para establecer las bases teóricas y metodológicas del proyecto.

---

## No priorizar automáticamente papers recientes

No limitar la selección a papers de los últimos años.

Se debe combinar:

- trabajos fundacionales;
- trabajos intermedios que desarrollen las técnicas;
- trabajos recientes que representen el estado actual.

Idealmente, cuando sea necesario, utilizar la combinación:

> **concepto fundacional → evolución metodológica → aplicación moderna/LLM**

---

## No seleccionar simplemente los 20 papers con mayor puntuación

El ranking individual debe utilizarse solamente como **primera aproximación**.

La selección final debe maximizar la **cobertura conjunta**.

---

# 5. Áreas que deben quedar cubiertas

El conjunto final debería cubrir, en la medida de lo posible, las siguientes áreas:

### NLP y extracción

- Named Entity Recognition;
- extracción de información;
- extracción de relaciones;
- coreference resolution;
- identificación de referencias espaciales.

### Geoparsing

- detección de topónimos;
- toponym resolution;
- geocoding;
- georeferencing;
- resolución de ambigüedad;
- gazetteers.

### Información espacial

- relaciones espaciales;
- Spatial Role Labeling;
- direcciones;
- distancias;
- posiciones relativas;
- rutas;
- secuencias de movimiento.

### Spatial Reasoning

- razonamiento cualitativo;
- razonamiento multi-hop;
- inferencia de relaciones;
- consistencia espacial;
- capacidades y limitaciones de LLMs para razonamiento espacial.

### LLMs y GeoAI

- LLM + información geoespacial;
- LLM + GIS;
- Natural Language → GIS;
- generación de representaciones estructuradas;
- generación de mapas;
- agentes geoespaciales.

### Geografía real e histórica

- geoparsing histórico;
- georeferenciación histórica;
- cambios de topónimos;
- lugares ambiguos;
- Historical GIS.

### Literatura y narrativa

- mapas narrativos;
- literatura y espacio;
- extracción de espacialidad en narrativas;
- representación cartográfica de obras literarias.

### Mundos ficticios

- reconstrucción espacial de mundos ficticios;
- relaciones espaciales relativas;
- mapas de literatura fantástica;
- representación de espacios no georreferenciables.

### Evaluación

- métricas;
- benchmarks;
- evaluación de extracción;
- evaluación de relaciones;
- evaluación de geolocalización;
- evaluación de rutas;
- consistencia espacial.

---

# 6. Dar especial valor a los papers "puente"

Priorizar trabajos que conecten varias etapas del problema.

Por ejemplo:

> Texto → extracción espacial → razonamiento → representación → GIS → mapa

Un paper que cubra varias de estas etapas puede ser más valioso para la selección final que varios papers altamente especializados que cubran solamente una etapa.

Estos papers deben considerarse de **alta cobertura**, aunque no sean los mejores trabajos individuales en cada subárea.

---

# 7. Clasificación inicial

Primero, evaluar los 78 papers y construir una tabla con:

| Paper | Relevancia | Cobertura | Metodología | Teoría | Evaluación | Dominio | Unicidad | Redundancia | Score |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|

Calcular un **score preliminar** utilizando:

\[
Score =
0.25R +
0.20C +
0.15M +
0.10T +
0.10E +
0.10D +
0.10U
\]

donde:

- R = Relevancia directa;
- C = Cobertura;
- M = Utilidad metodológica;
- T = Fundamentación teórica;
- E = Evaluación;
- D = Cobertura de dominios;
- U = Unicidad.

La redundancia **no debe ignorarse** en la selección final, aunque no necesariamente tenga que incorporarse matemáticamente al score inicial.

---

# 8. Segunda etapa: maximizar cobertura

Después del ranking inicial, seleccionar aproximadamente los **30 mejores candidatos**.

Luego construir una matriz:

| Concepto | Paper A | Paper B | Paper C | ... |
|---|---:|---:|---:|---:|
| NER | ✓ | | ✓ | |
| Geoparsing | ✓ | ✓ | | |
| Coreference | | ✓ | | |
| Spatial Relations | | ✓ | ✓ | |
| Spatial Reasoning | | | ✓ | |
| Historical GIS | | | | ✓ |
| Fictional Worlds | | | ✓ | |
| LLM + GIS | ✓ | | ✓ | |

Identificar:

- conceptos bien cubiertos;
- conceptos con cobertura insuficiente;
- áreas completamente ausentes;
- papers que cubren demasiadas áreas repetidas.

---

# 9. Tercera etapa: reducir redundancia

Reducir los aproximadamente 30 candidatos a unos **25**.

Eliminar preferentemente papers que:

- sean muy similares a otro seleccionado;
- no aporten una metodología adicional;
- repitan conceptos ya suficientemente cubiertos;
- tengan menor cobertura que otro paper equivalente;
- sean exclusivamente contextuales cuando existe otro paper que ofrece contexto + metodología.

No eliminar un paper únicamente porque sea antiguo o no utilice LLM.

---

# 10. Cuarta etapa: selección final de aproximadamente 20

Seleccionar finalmente alrededor de **20 papers**.

El conjunto final debe buscar un equilibrio entre:

### Núcleo técnico
Aproximadamente 10–12 papers sobre:

- NLP;
- geoparsing;
- Spatial Role Labeling;
- spatial reasoning;
- LLMs;
- LLM + GIS;
- Natural Language → GIS.

### Dominios específicos
Aproximadamente 5–6 papers sobre:

- literatura;
- narrativa;
- historia;
- Historical GIS;
- mundos ficticios.

### Evaluación y limitaciones
Aproximadamente 3–4 papers sobre:

- benchmarks;
- métricas;
- capacidades de LLMs;
- errores;
- sesgos;
- consistencia espacial.

Estas cantidades son **orientativas, no restricciones rígidas**. Si un paper cubre varias categorías, puede sustituir a varios trabajos especializados.

---

# 11. Prueba final para cada paper

Para cada paper seleccionado, responder:

> **¿Qué conocimiento importante perdería si eliminara este paper?**

Si la respuesta es:

> "Otro paper seleccionado ya cubre prácticamente lo mismo."

→ Considerar eliminarlo.

Si la respuesta es:

> "Es el único que cubre este concepto/dominio/metodología."

→ Priorizar su conservación.

Si la respuesta es:

> "Aporta una metodología significativamente diferente."

→ Priorizar su conservación.

Si la respuesta es:

> "Es interesante, pero solamente repite información."

→ Considerar eliminarlo.

---

# 12. Resultado esperado

Entregar:

## A. Los 20 papers seleccionados

Para cada uno indicar:

1. posición/prioridad;
2. título;
3. autores;
4. año;
5. área principal;
6. motivo de selección;
7. conceptos que cubre;
8. contribución específica al proyecto;
9. qué otros papers complementa o reemplaza.

---

## B. Ranking de prioridad

Clasificar los seleccionados en:

- **Prioridad 1 — Fundamental**
- **Prioridad 2 — Muy importante**
- **Prioridad 3 — Complementario**

Esto permitirá saber cuáles papers deben estudiarse con mayor profundidad.

---

## C. Papers descartados relevantes

No es necesario explicar los 58 descartados individualmente.

Agruparlos por motivo:

- redundantes;
- menor cobertura;
- menor relevancia;
- demasiado especializados;
- reemplazados por otro paper;
- solamente contextuales;
- fuera del alcance.

Indicar especialmente aquellos que estuvieron cerca de entrar.

---

## D. Análisis de cobertura final

Mostrar qué tan bien cubren los 20 papers seleccionados:

| Área | Cobertura |
|---|---|
| NLP | Alta/Media/Baja |
| Geoparsing | Alta/Media/Baja |
| Spatial NLP | Alta/Media/Baja |
| Spatial Role Labeling | Alta/Media/Baja |
| Spatial Reasoning | Alta/Media/Baja |
| LLMs | Alta/Media/Baja |
| LLM + GIS | Alta/Media/Baja |
| Historical GIS | Alta/Media/Baja |
| Literatura/narrativa | Alta/Media/Baja |
| Mundos ficticios | Alta/Media/Baja |
| Evaluación | Alta/Media/Baja |

Finalmente, verificar si existe alguna **área fundamental del proyecto que quede insuficientemente cubierta**.

---

# Regla maestra

La decisión final no debe ser:

> "¿Cuáles son los 20 mejores papers individualmente?"

Debe ser:

> **"¿Cuál es el conjunto de aproximadamente 20 papers que proporciona la mayor cobertura teórica, metodológica y aplicada del problema del proyecto, minimizando la redundancia entre ellos?"**

La calidad de la selección debe medirse por la **complementariedad del conjunto**, no solamente por la calidad individual de cada paper.