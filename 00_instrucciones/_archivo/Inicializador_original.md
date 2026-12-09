# Inicializador del proyecto de título
## Generación de mapas a partir de textos mediante LLMs

> **Propósito de este documento:** entregar el contexto completo para continuar el desarrollo del proyecto en futuras sesiones sin tener que redefinir el tema, alcance, arquitectura o líneas de investigación.

---

# 1. Contexto y tema del proyecto

El proyecto consiste en estudiar y desarrollar un sistema capaz de **transformar textos con información espacial en representaciones cartográficas**, utilizando modelos de lenguaje de gran escala (LLMs).

La idea no es que el LLM genere directamente una imagen de un mapa, sino que actúe como componente de comprensión e interpretación del lenguaje:

```text
Texto
  ↓
LLM
  ↓
Extracción de información espacial
  ↓
Representación estructurada
  ↓
Procesamiento / razonamiento espacial
  ↓
Modelo espacial
  ↓
GIS / GeoJSON
  ↓
Mapa
```

El sistema debe aspirar a funcionar con diferentes fuentes:

- textos geográficos explícitos;
- textos narrativos;
- textos literarios;
- textos históricos;
- textos de ficción y fantasía.

Debe existir una distinción entre **espacios reales o históricamente identificables** y **espacios ficticios o no georreferenciables**, pero ambos deben poder utilizar una representación espacial común.

### Descripción actual del tema

> "Este enfoque propone utilizar LLMs para crear mapas automáticos basados en narraciones textuales de obras de fantasía, textos religiosos o documentos históricos. El proceso implica extraer descripciones explícitas espaciales —como distancias, direcciones, relaciones topológicas y secuencias de viaje— y descripciones implícitas espaciales, para reconstruir representaciones cartográficas plausibles que respeten la coherencia narrativa. Así, se facilita la visualización de mundos literarios o históricos con un soporte cartográfico consistente."

Esta descripción puede refinarse posteriormente.

---

# 2. Problema y enfoque

Los textos contienen información espacial en lenguaje natural, pero esta información no está estructurada para ser utilizada directamente por un sistema cartográfico.

Por ejemplo:

> "El castillo estaba al norte del río. Al este del castillo había un bosque. El protagonista atravesó el bosque y llegó a una aldea."

Para convertir esto en un mapa es necesario identificar:

```text
Entidades:
- castillo
- río
- bosque
- aldea

Relaciones:
- castillo north_of río
- bosque east_of castillo

Movimiento:
- protagonista → castillo → bosque → aldea
```

El problema se vuelve más complejo cuando aparecen:

- distancias y direcciones;
- relaciones topológicas;
- secuencias de viaje;
- referencias ambiguas;
- pronombres y coreferencias;
- información espacial implícita;
- lugares ficticios;
- topónimos históricos;
- nombres alternativos;
- información incompleta;
- contradicciones;
- relaciones temporales asociadas a desplazamientos.

Por ello, el problema central del proyecto se puede expresar como:

> **Transformar lenguaje natural que contiene información espacial explícita e implícita en una representación espacial estructurada que permita reconstruir y visualizar un espacio coherente.**

---

# 3. Arquitectura conceptual

La arquitectura propuesta utiliza una **representación espacial intermedia** entre el lenguaje y el mapa.

```text
┌─────────────────────┐
│      TEXTO FUENTE   │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│         LLM         │
│                     │
│ NER                 │
│ Relation Extraction │
│ Coreference         │
│ Spatial Extraction  │
│ Geoparsing          │
│ Interpretación      │
└──────────┬──────────┘
           ↓
┌──────────────────────────┐
│ REPRESENTACIÓN ESPACIAL  │
│ ESTRUCTURADA             │
│                          │
│ Entidades               │
│ Relaciones              │
│ Posiciones              │
│ Rutas                   │
│ Distancias              │
│ Movimiento              │
│ Temporalidad             │
│ Evidencia textual        │
└──────────┬───────────────┘
           ↓
    ┌──────┴──────┐
    ↓             ↓
 LUGAR REAL    LUGAR FICTICIO
    ↓             ↓
Geocoding      Coordenadas
Georesolution  relativas
Gazetteer      Spatial Reasoning
    └──────┬──────┘
           ↓
┌─────────────────────┐
│    MODELO ESPACIAL  │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│ VALIDACIÓN ESPACIAL │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│       GeoJSON       │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│       MAPA 2D       │
└─────────────────────┘
```

La separación entre LLM y procesamiento espacial es fundamental:

- el **LLM** interpreta el lenguaje y extrae información;
- el **motor espacial** transforma esa información en posiciones y relaciones;
- el **GIS** representa y visualiza el resultado.

Esto permite reducir la dependencia del LLM para cálculos geométricos y facilita la validación.

---

# 4. Representación espacial

La representación intermedia debe ser independiente del visualizador y capaz de representar tanto geografías reales como ficticias.

Una estructura conceptual podría ser:

```json
{
  "entities": [],
  "relations": [],
  "routes": [],
  "events": [],
  "coordinates": {},
  "metadata": {}
}
```

Por ejemplo:

```json
{
  "relation": {
    "source": "castle",
    "type": "north_of",
    "target": "river",
    "evidence": "El castillo estaba al norte del río."
  }
}
```

La evidencia textual es recomendable porque permite mantener trazabilidad:

```text
Texto original
      ↓
Fragmento relevante
      ↓
Relación extraída
      ↓
Elemento espacial
      ↓
Elemento del mapa
```

También conviene diferenciar:

```text
Información explícita
        vs.
Información inferida
```

Esto será especialmente importante al evaluar razonamiento espacial implícito.

---

# 5. Espacios reales y ficticios

## 5.1. Lugares reales

Cuando el texto menciona lugares existentes:

```text
"Viajó desde Santiago hasta Valparaíso."
```

el sistema puede utilizar:

```text
Geoparsing
     ↓
Georesolution
     ↓
Geocoding
     ↓
Coordenadas reales
     ↓
GIS
```

Fuentes y herramientas posibles:

- OpenStreetMap;
- Nominatim;
- GeoNames;
- Wikidata;
- gazetteers.

Los textos históricos presentan dificultades adicionales:

- nombres antiguos;
- nombres alternativos;
- transliteraciones;
- lugares desaparecidos;
- cambios territoriales;
- ambigüedad temporal.

---

## 5.2. Lugares ficticios

Cuando no existen coordenadas reales:

```text
"El castillo está al norte del río."
```

se puede construir un sistema de coordenadas relativas:

```text
Río      = (0, 0)
Castillo = (0, 1)
```

Si:

```text
"El bosque está al este del castillo."
```

entonces:

```text
Bosque = (1, 1)
```

Así, el sistema puede construir un espacio ficticio sin requerir coordenadas GPS.

La representación común podría utilizar:

```text
Sistema geográfico:
longitude / latitude

Sistema relativo:
x / y

Extensión futura:
elevation
```

---

# 6. Tipos de información espacial

El sistema debería estudiar la extracción de:

### Entidades

- ciudades;
- países;
- regiones;
- edificios;
- caminos;
- ríos;
- montañas;
- bosques;
- territorios;
- lugares históricos;
- lugares ficticios;
- puntos de interés.

### Relaciones

- north_of;
- south_of;
- east_of;
- west_of;
- near;
- far_from;
- inside;
- outside;
- adjacent_to;
- between;
- connected_to;
- crosses;
- contains.

### Movimiento y rutas

- origen;
- destino;
- dirección;
- desplazamiento;
- llegada;
- salida;
- recorrido;
- secuencia de lugares;
- regreso;
- cruce.

### Distancia

- kilómetros;
- metros;
- tiempo de viaje;
- distancias aproximadas;
- relaciones cualitativas como "cerca" o "lejos".

### Temporalidad

- antes;
- después;
- posteriormente;
- durante;
- previamente.

La temporalidad es relevante para reconstruir rutas narrativas e históricas.

---

# 7. Conceptos que deben estudiarse

La investigación teórica debe concentrarse en la cadena completa de transformación **lenguaje → información espacial → mapa**.

## 7.1. LLM y NLP

Estudiar:

- Large Language Models;
- Transformer;
- prompting;
- few-shot prompting;
- structured output;
- JSON;
- tool/function calling;
- RAG;
- limitaciones y alucinaciones.

No es necesario estudiar en profundidad el entrenamiento de Transformers ya que no se entrenará un modelo propio.

---

## 7.2. Extracción de información

### Named Entity Recognition — NER

Identificación de entidades:

```text
"Napoleón salió de París y llegó a Moscú."

Napoleón → PERSON
París    → LOCATION
Moscú    → LOCATION
```

### Relation Extraction

Identificación de relaciones:

```text
"París está al norte de Lyon."

París ── north_of ──> Lyon
```

### Coreference Resolution

Resolución de referencias:

```text
"Juan llegó al castillo. Se demoró tres días en llegar allí."

allí → castillo
```

Estos tres componentes deben estudiarse como parte del proceso de transformar texto en datos estructurados.

---

# 8. Información espacial y razonamiento

## Spatial Role Labeling — SpRL

Permite estructurar expresiones espaciales.

Ejemplo:

> "El castillo está al norte del río."

```text
Trajector:
CASTILLO

Spatial Indicator:
AL NORTE DE

Landmark:
RÍO

Relation:
NORTH_OF
```

Debe investigarse junto con:

- Spatial Role Labeling;
- Spatial Relation Extraction;
- SpaceEval;
- datasets espaciales.

---

## Spatial Reasoning

El sistema puede necesitar inferir relaciones que no aparecen directamente.

Ejemplo:

```text
A north_of B
B north_of C
```

permite inferir:

```text
A north_of C
```

También deben investigarse:

- multi-hop spatial reasoning;
- qualitative spatial reasoning;
- relative position;
- spatial cognition;
- mental maps.

---

## Razonamiento espacial implícito

Ejemplo:

> "Continuó hacia donde se ocultaba el sol."

Puede interpretarse como:

```text
ocaso → oeste
```

Pero estas inferencias deben diferenciarse de la información explícita, ya que pueden introducir incertidumbre.

---

# 9. Geoparsing, geocoding y GIS

Estos conceptos deben mantenerse separados.

### Geoparsing

Identificar e interpretar referencias geográficas en un texto.

### Georesolution

Determinar qué lugar concreto corresponde a una referencia.

### Geocoding

Convertir el lugar identificado en coordenadas.

### GIS

Procesar, almacenar, analizar y visualizar información geográfica.

### GeoJSON

Puede utilizarse como formato de intercambio entre el modelo espacial y el visualizador.

Ejemplo:

```json
{
  "type": "Feature",
  "geometry": {
    "type": "Point",
    "coordinates": [-70.65, -33.45]
  },
  "properties": {
    "name": "Santiago"
  }
}
```

---

# 10. Coherencia y validación espacial

El sistema no debería limitarse a producir una salida del LLM. Debe existir una etapa de validación.

Ejemplo:

```text
A north_of B
B north_of C
C north_of A
```

La representación contiene una contradicción.

La validación debería considerar, según el alcance:

- relaciones incompatibles;
- contradicciones;
- posiciones imposibles;
- rutas inconsistentes;
- entidades duplicadas;
- referencias sin resolver;
- distancias incompatibles.

Una arquitectura preferible es:

```text
LLM
 ↓
Interpretación
 ↓
Motor espacial
 ↓
Validación
```

en lugar de confiar únicamente en que el LLM valide su propia salida.

---

# 11. Casos de estudio y experimentación futura

Los experimentos no corresponden todavía al informe de avance. Se realizarán posteriormente en el informe final.

Se propone dividirlos en:

| Categoría | Principal dificultad |
|---|---|
| Textos geográficos explícitos | Extracción básica |
| Textos narrativos | Rutas y secuencias |
| Textos literarios | Ambigüedad e inferencia |
| Textos históricos | Georesolution y temporalidad |
| Textos ficticios | Construcción de espacio relativo |

### 11.1. Geográficos explícitos

> "Santiago está al norte de Talca."

Evaluar extracción de lugares y relaciones directas.

### 11.2. Narrativos

> "Juan salió de Santiago, viajó hacia el sur y llegó a Talca."

Evaluar origen, destino, movimiento y secuencia.

### 11.3. Literarios

Evaluar referencias indirectas, lenguaje figurativo e información implícita.

### 11.4. Históricos

Evaluar topónimos, lugares reales, nombres históricos, temporalidad y rutas.

### 11.5. Ficticios

Evaluar la construcción de mapas sin coordenadas reales mediante relaciones relativas.

---

# 12. Evaluación futura

La evaluación debe considerar diferentes niveles del pipeline.

### Extracción

- Precision;
- Recall;
- F1-Score;
- Exact Match.

### Relaciones espaciales

- Relation Extraction F1;
- Spatial Relation Accuracy.

### Geoparsing

- Toponym Accuracy;
- Geolocation Accuracy;
- Georesolution Accuracy.

### Rutas

- Route Accuracy;
- Route Order Accuracy;
- Path Similarity.

### Espacios ficticios

- Relative Position Accuracy;
- Spatial Consistency;
- Constraint Satisfaction.

### Resultado cartográfico

- consistencia espacial;
- correspondencia con el texto;
- geometrías generadas correctamente;
- evaluación humana, si resulta necesaria.

La evaluación debe intentar medir la **correctitud espacial**, no solamente la apariencia visual del mapa.

---

# 13. Estado del arte

La revisión bibliográfica debe organizarse alrededor de las siguientes líneas:

```text
1. Geoparsing
2. Spatial NLP
3. Spatial Role Labeling
4. Spatial Reasoning
5. LLMs y razonamiento espacial
6. Geoparsing histórico
7. Literatura y mapas narrativos
8. Mundos ficticios
9. Historical GIS
10. LLM + GIS / GeoAI
11. Natural Language → GIS
```

Para cada paper se debe registrar:

| Campo | Información |
|---|---|
| Autor/es | Autores |
| Año | Año |
| Problema | Problema abordado |
| Entrada | Tipo de texto/datos |
| Método | Técnica utilizada |
| LLM | Modelo utilizado, si corresponde |
| Representación | Cómo representa el espacio |
| Tipo de espacio | Real / histórico / ficticio |
| Salida | Resultado |
| Dataset | Dataset |
| Evaluación | Métricas/metodología |
| Resultados | Resultados principales |
| Limitaciones | Limitaciones |
| Relevancia | Relación con el proyecto |

---

# 14. Papers y líneas iniciales prioritarias

Los primeros trabajos/líneas que se deben revisar son:

### Muy alta prioridad

1. **A Neuro-Symbolic GeoAI Framework for Extraction of Travel Routes From Unstructured Texts (NaR)**
   - extracción de rutas narrativas;
   - LLM;
   - GIS;
   - RAG;
   - razonamiento simbólico.

2. **Evaluating and enhancing spatial cognition abilities of large language models**
   - razonamiento espacial;
   - capacidades y limitaciones de LLMs;
   - representación espacial;
   - GIS.

3. **Geoparsing historical and contemporary literary text set in the City of Edinburgh**
   - literatura;
   - geoparsing;
   - lugares históricos;
   - geocodificación.

4. **Spatial Role Labeling: Towards extraction of spatial relations from natural language**
   - relaciones espaciales;
   - Trajector;
   - Landmark;
   - Spatial Indicator.

5. **Representing Spatial Structure Through Maps and Language: Lord of the Rings Encodes the Spatial Structure of Middle Earth**
   - literatura fantástica;
   - mapas ficticios;
   - relación texto-mapa.

### Alta prioridad

6. **StepGame**
   - multi-hop spatial reasoning.

7. **Geoparsing History**
   - extracción geográfica de documentos históricos.

8. **Basreh or Basra?**
   - desambiguación de topónimos históricos.

9. **Visualizing the Spatiality in Fictional Narratives**
   - mapas narrativos;
   - literatura;
   - visualización espacial.

10. **End-to-end Neural Coreference Resolution**
    - resolución de referencias.

Además, buscar trabajos recientes sobre:

- LLM + GIS;
- GeoAI;
- Natural Language to GIS;
- LLM spatial reasoning;
- LLM GeoJSON;
- fictional world reconstruction;
- narrative geography;
- literary geography.

La lista anterior es un punto de partida y debe ampliarse mediante las referencias de esos trabajos.

---

# 15. Tecnologías candidatas

Una primera implementación podría utilizar:

```text
Python
    ↓
LLM
    ↓
JSON estructurado
    ↓
GeoPandas / Shapely
    ↓
GeoJSON
    ↓
Leaflet / MapLibre / Folium
```

Para lugares reales:

```text
OpenStreetMap / Nominatim
GeoNames
Wikidata
```

Para análisis geográfico:

```text
QGIS
```

No es necesario utilizar todas estas herramientas. La selección definitiva dependerá de la revisión bibliográfica y del alcance de implementación.

---

# 16. Objetivos preliminares

## Objetivo general

> **Desarrollar un sistema basado en modelos de lenguaje de gran escala capaz de extraer y estructurar información espacial contenida en textos narrativos, literarios e históricos para generar representaciones cartográficas coherentes de espacios geográficos reales y ficticios.**

## Objetivos específicos

1. Investigar técnicas de NLP, LLM y extracción de información espacial aplicables al problema.

2. Estudiar técnicas de NER, Relation Extraction, Coreference Resolution, Geoparsing, Spatial Role Labeling y Spatial Reasoning.

3. Diseñar una representación espacial estructurada para entidades, relaciones, posiciones, rutas, distancias y temporalidad.

4. Implementar un mecanismo basado en LLM para transformar lenguaje natural en dicha representación.

5. Incorporar geocodificación y georesolution para lugares reales.

6. Desarrollar un mecanismo de coordenadas relativas para espacios ficticios.

7. Incorporar mecanismos de validación de coherencia espacial.

8. Generar mapas a partir de la representación espacial obtenida.

9. Evaluar posteriormente el sistema con diferentes tipos de textos.

10. Analizar como extensión futura la incorporación de información de elevación para posibles representaciones 3D.

11. Validar la coherencia topológica y la fidelidad cartográfica de las representaciones generadas con cartografías de referencia, reales o ficticias.

---

# 17. Alcance

El proyecto busca desarrollar un **prototipo funcional**, no resolver completamente el problema de comprensión espacial de cualquier texto.

El alcance principal es:

> **Transformar textos con información espacial en una representación estructurada y generar mapas coherentes, utilizando coordenadas reales cuando las referencias puedan georreferenciarse y coordenadas relativas cuando se trate de espacios ficticios o no georreferenciables.**

No es necesario:

- entrenar un LLM desde cero;
- construir un GIS completo;
- interpretar perfectamente cualquier texto;
- reconstruir perfectamente cualquier mundo ficticio;
- resolver todos los problemas de geoparsing histórico;
- generar mapas 3D;
- generar modelos tridimensionales complejos.

---

# 18. Informe de avance

El informe de avance debe contener:

## 1. Introducción

- contexto;
- importancia del problema;
- relación entre texto y espacio;
- LLMs como oportunidad tecnológica;
- motivación.

## 2. Descripción del problema

- información espacial en lenguaje natural;
- dificultad de estructuración;
- información explícita e implícita;
- lugares reales y ficticios;
- rutas;
- ambigüedad;
- necesidad de coherencia espacial.

## 3. Objetivos

- objetivo general;
- objetivos específicos.

## 4. Estado del arte

- historia;
- literatura;
- razonamiento espacial;
- NLP espacial;
- geoparsing;
- mapas narrativos;
- espacios ficticios;
- GIS;
- LLM + GIS.

## 5. Marco teórico

- NLP;
- LLM;
- NER;
- Relation Extraction;
- Coreference Resolution;
- Geoparsing;
- Geocoding;
- Georesolution;
- Spatial Role Labeling;
- Spatial Reasoning;
- GIS;
- GeoJSON;
- representación espacial.

## 6. Propuesta de solución

- arquitectura;
- representación intermedia;
- extracción mediante LLM;
- tratamiento de lugares reales;
- tratamiento de lugares ficticios;
- procesamiento espacial;
- validación;
- generación del mapa.

Los experimentos y resultados corresponden al informe final.

---

# 19. 3D como extensión futura

El 3D **no forma parte del foco principal del proyecto**.

El objetivo actual es:

```text
Texto
 ↓
Información espacial
 ↓
Modelo espacial
 ↓
Mapa 2D
```

Sin embargo, la estructura de datos puede diseñarse para permitir posteriormente:

```json
{
  "position": {
    "x": 10,
    "y": 20,
    "elevation": 100
  }
}
```

Actualmente se utilizarían principalmente `x` e `y`.

`elevation` puede conservarse como atributo opcional para una futura extensión hacia:

```text
Mapa 2D
 ↓
Elevación / DEM
 ↓
Terreno 3D
```

No investigar ni implementar esta parte en profundidad durante la etapa actual.

---

# 20. Principios que deben mantenerse

### 1. El LLM no debe ser el mapa

Debe producir conocimiento estructurado que posteriormente pueda convertirse en mapa.

### 2. La representación intermedia es central

Debe existir una estructura común entre texto y visualización.

### 3. Real y ficticio deben compartir arquitectura

```text
Real → coordenadas geográficas
Ficticio → coordenadas relativas
```

### 4. Extracción y razonamiento son procesos diferentes

No confundir identificar una relación con inferir nuevas relaciones.

### 5. Diferenciar información explícita e inferida

Esto es importante para evaluar la confiabilidad del sistema.

### 6. Mantener trazabilidad

Cuando sea posible, cada elemento espacial debe poder vincularse con el fragmento textual que lo originó.

### 7. Validar fuera del LLM

Las restricciones espaciales deberían comprobarse mediante reglas o algoritmos deterministas cuando sea posible.

### 8. El modelo espacial debe ser independiente del visualizador

La salida debería poder utilizarse posteriormente con diferentes herramientas GIS.

---

# 21. Próxima etapa de trabajo

El siguiente objetivo es **realizar una revisión bibliográfica profunda antes de comenzar a implementar**.

La revisión debe permitir responder:

1. ¿Qué sistemas similares ya existen?
2. ¿Cómo extraen información espacial de textos?
3. ¿Qué papel desempeñan los LLMs?
4. ¿Qué esquemas de representación utilizan?
5. ¿Cómo realizan geoparsing y georesolution?
6. ¿Cómo manejan las relaciones espaciales?
7. ¿Cómo resuelven referencias y ambigüedades?
8. ¿Cómo realizan razonamiento espacial?
9. ¿Cómo convierten los resultados en mapas?
10. ¿Qué herramientas GIS utilizan?
11. ¿Cómo manejan textos históricos?
12. ¿Cómo manejan literatura y ficción?
13. ¿Cómo representan lugares sin coordenadas reales?
14. ¿Qué datasets existen?
15. ¿Qué métricas se utilizan?
16. ¿Qué limitaciones presentan los enfoques existentes?
17. ¿Qué arquitectura resulta más apropiada para el prototipo?

La revisión debe terminar permitiendo justificar técnicamente la arquitectura:

```text
Texto
 ↓
LLM
 ↓
Extracción estructurada
 ↓
Modelo espacial
 ↓
Geoparsing / Spatial Reasoning
 ↓
Validación
 ↓
GeoJSON / GIS
 ↓
Mapa
```

---

# 22. Idea central resumida

El proyecto debe entenderse como un **puente entre lenguaje natural y representación cartográfica**:

```text
                 LENGUAJE NATURAL
                        │
                        ▼
                       LLM
                        │
                        ▼
              INFORMACIÓN ESPACIAL
                        │
                        ▼
          REPRESENTACIÓN ESTRUCTURADA
                        │
             ┌──────────┴──────────┐
             ▼                     ▼
        ESPACIO REAL          ESPACIO FICTICIO
             │                     │
        Geocoding             Coordenadas
        Georesolution         relativas
             │                     │
             └──────────┬──────────┘
                        ▼
                MODELO ESPACIAL
                        │
                        ▼
                   VALIDACIÓN
                        │
                        ▼
                    GEOJSON
                        │
                        ▼
                     MAPA 2D
```

La contribución práctica del proyecto será explorar y materializar este proceso como un prototipo capaz de trabajar con diferentes clases de textos, manteniendo una representación espacial común.

El **3D queda como extensión futura**, potencialmente utilizando elevación como atributo adicional, pero no debe desviar el foco del desarrollo principal.