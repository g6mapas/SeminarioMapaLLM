# 00 — Contexto y alcance del proyecto

> **Propósito:** entregar el contexto maestro del proyecto de título para que cualquier sesión de trabajo posterior pueda retomarlo sin redefinir tema, alcance, arquitectura ni principios de diseño.
>
> **Estado del documento:** vigente. Reemplaza al `Inicializador_original.md`, archivado en `_archivo/`.
>
> **Última actualización:** noviembre de 2026.

---

## 1. Tema del proyecto

El proyecto estudia y desarrolla un sistema capaz de **transformar textos con información espacial en representaciones cartográficas coherentes**, utilizando modelos de lenguaje de gran escala (LLMs) como componente de interpretación lingüística.

El LLM **no genera directamente una imagen de mapa**. Su función es producir una representación estructurada del espacio descrito en el texto; un motor determinista posterior se encarga de las posiciones, la validación y la salida cartográfica.

```text
Texto
  ↓
LLM (interpretación)
  ↓
Información espacial estructurada
  ↓
Motor espacial (geocoding / solver de restricciones)
  ↓
Validación de coherencia
  ↓
GeoJSON
  ↓
Mapa 2D
```

### Descripción de trabajo

> Este enfoque propone utilizar LLMs para crear mapas automáticos basados en narraciones textuales de obras de fantasía, textos religiosos o documentos históricos. El proceso implica extraer descripciones espaciales explícitas —distancias, direcciones, relaciones topológicas y secuencias de viaje— y descripciones espaciales implícitas, para reconstruir representaciones cartográficas plausibles que respeten la coherencia narrativa.

El sistema debe aspirar a operar sobre:

- textos geográficos explícitos;
- textos narrativos;
- textos literarios;
- textos históricos;
- textos de ficción y fantasía.

---

## 2. Fase actual del proyecto

El proyecto se organiza en seis etapas. El estado a la fecha es el siguiente:

| Etapa | Contenido | Estado |
|---|---|---|
| 1 | Revisión bibliográfica, selección del corpus y estado del arte | Completada |
| 2 | Diseño de la representación espacial intermedia | **Siguiente / en curso** |
| 3 | Implementación del extractor LLM | Pendiente |
| 4 | Anclaje espacial determinista (geocoding y solver) | Pendiente |
| 5 | Validación de coherencia y generación cartográfica (GeoJSON) | Pendiente |
| 6 | Evaluación, experimentos y redacción del informe final | Pendiente |

**Situación documental:** la retroalimentación del profesor guía ya fue recibida (`03_informe_actual/Retroalimentacion_Avance.md`). El informe de avance (`03_informe_actual/Informe_Avance.md`) **permanece congelado hasta que se apruebe el alcance revisado**; la propuesta que lo define está en `04_diseno/Propuesta_Extraccion_Robusta.md`.

**Nuevo énfasis (propuesta en revisión):** el núcleo del proyecto pasa a ser la **extracción robusta y evaluable de información espacial**. El motor determinista, el solver y la representación cartográfica se conservan como fase secundaria de demostración de extremo a extremo. La propuesta detalla alcance, esquema de anotación, corpus en español, baselines, métricas, cronograma y riesgos; una vez aprobada, se incorpora a este documento y a `05_implementacion/`.

**Trabajo habilitante ya realizado:** recreación del corpus de 19 papers con numeración única, reorganización del repositorio y creación de la documentación de instrucciones.

---

## 3. Problema y enfoque

Los textos contienen información espacial en lenguaje natural, pero no estructurada para un sistema cartográfico. Por ejemplo:

> "El castillo estaba al norte del río. Al este del castillo había un bosque. El protagonista atravesó el bosque y llegó a una aldea."

Para convertir ese fragmento en un mapa es necesario identificar:

```text
Entidades:   castillo, río, bosque, aldea
Relaciones:  castillo north_of río
             bosque east_of castillo
Movimiento:  protagonista → castillo → bosque → aldea
```

La dificultad aumenta con distancias, direcciones, relaciones topológicas, secuencias de viaje, referencias ambiguas, coreferencias, información implícita, lugares ficticios, topónimos históricos, contradicciones y temporalidad.

**Formulación del problema:**

> Transformar lenguaje natural que contiene información espacial explícita e implícita en una representación espacial estructurada que permita reconstruir y visualizar un espacio coherente.

---

## 4. Arquitectura conceptual

La arquitectura se apoya en una **representación espacial intermedia** entre el lenguaje y el mapa.

```text
┌─────────────────────┐
│    TEXTO FUENTE     │
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│         LLM         │
│  NER · Relaciones   │
│  Coreferencia       │
│  Extracción espacial│
│  Geoparsing         │
└──────────┬──────────┘
           ↓
┌──────────────────────────┐
│ REPRESENTACIÓN ESPACIAL  │
│ Entidades · Relaciones   │
│ Posiciones · Rutas       │
│ Distancias · Movimiento  │
│ Temporalidad · Evidencia │
└──────────┬───────────────┘
           ↓
     ┌─────┴─────┐
     ↓           ↓
 LUGAR REAL   LUGAR FICTICIO
     ↓           ↓
 Geocoding    Coordenadas
 Georesolution relativas
 Gazetteer    Solver de
              restricciones
     └─────┬─────┘
           ↓
┌─────────────────────┐
│   MODELO ESPACIAL   │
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

La separación entre LLM y procesamiento espacial es un principio, no un detalle de implementación:

- el **LLM** interpreta el lenguaje y extrae información;
- el **motor espacial** transforma esa información en posiciones y relaciones;
- el **GIS** representa y visualiza el resultado.

Esto reduce la dependencia del LLM para cálculos geométricos y hace posible la validación determinista.

---

## 5. Representación espacial intermedia

La representación debe ser independiente del visualizador y capaz de describir geografías reales y ficticias. Su esquema definitivo se especifica en `04_diseno/README.md`; aquí se fija únicamente el principio.

Estructura conceptual mínima:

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

Cada elemento espacial debe conservar **evidencia textual** para mantener trazabilidad:

```text
Texto original → fragmento relevante → relación extraída → elemento espacial → elemento del mapa
```

Debe distinguirse siempre entre **información explícita** e **información inferida**. La distinción es necesaria para evaluar la confiabilidad del sistema.

---

## 6. Espacios reales y ficticios

### 6.1. Lugares reales

Cuando el texto menciona lugares existentes, el sistema puede usar:

```text
Geoparsing → Georesolution → Geocoding → Coordenadas reales → GIS
```

Fuentes y herramientas candidatas: OpenStreetMap, Nominatim, GeoNames, Wikidata y gazetteers especializados. Los textos históricos añaden dificultades: nombres antiguos, nombres alternativos, transliteraciones, lugares desaparecidos, cambios territoriales y ambigüedad temporal.

### 6.2. Lugares ficticios

Cuando no existen coordenadas reales, se construye un sistema de coordenadas relativas a partir de las relaciones descritas:

```text
"El castillo está al norte del río."   → Río = (0, 0); Castillo = (0, 1)
"El bosque está al este del castillo." → Bosque = (1, 1)
```

La representación común admite:

```text
Sistema geográfico:  longitude / latitude
Sistema relativo:    x / y
Extensión futura:    elevation
```

**Regla:** ambos tipos de espacio comparten arquitectura y representación; solo cambia la estrategia de anclaje.

---

## 7. Tipos de información espacial a extraer

| Categoría | Elementos |
|---|---|
| Entidades | ciudades, países, regiones, edificios, caminos, ríos, montañas, bosques, territorios, lugares históricos, lugares ficticios, puntos de interés |
| Relaciones | north_of, south_of, east_of, west_of, near, far_from, inside, outside, adjacent_to, between, connected_to, crosses, contains |
| Movimiento y rutas | origen, destino, dirección, desplazamiento, llegada, salida, recorrido, secuencia de lugares, regreso, cruce |
| Distancia | kilómetros, metros, tiempo de viaje, distancias aproximadas, relaciones cualitativas ("cerca", "lejos") |
| Temporalidad | antes, después, posteriormente, durante, previamente |

La temporalidad es relevante para reconstruir rutas narrativas e históricas.

---

## 8. Alcance y no alcance

### 8.1. Alcance

> Desarrollar un **prototipo funcional** que transforme textos con información espacial en una representación estructurada y genere mapas coherentes, usando coordenadas reales cuando las referencias sean georreferenciables y coordenadas relativas cuando se trate de espacios ficticios o no georreferenciables.

### 8.2. No alcance

- Entrenar un LLM desde cero.
- Construir un GIS completo.
- Interpretar perfectamente cualquier texto.
- Reconstruir perfectamente cualquier mundo ficticio.
- Resolver todos los problemas de geoparsing histórico.
- Generar mapas 3D o modelos tridimensionales complejos.

---

## 9. Principios de diseño

1. **El LLM no es el mapa.** Debe producir conocimiento estructurado convertible en mapa.
2. **La representación intermedia es central.** Debe existir una estructura común entre texto y visualización.
3. **Real y ficticio comparten arquitectura.** Real → coordenadas geográficas; ficticio → coordenadas relativas.
4. **Extracción y razonamiento son procesos distintos.** Identificar una relación no es inferir nuevas relaciones.
5. **Información explícita e inferida se diferencian.** Es indispensable para evaluar confiabilidad.
6. **Trazabilidad obligatoria.** Cada elemento espacial debe poder vincularse con el fragmento textual que lo originó.
7. **Validación fuera del LLM.** Las restricciones espaciales se comprueban con reglas o algoritmos deterministas.
8. **El modelo espacial es independiente del visualizador.** La salida debe poder usarse con distintas herramientas GIS.

---

## 10. Stack tecnológico candidato

```text
Python
  ↓
LLM (API o modelo local)
  ↓
JSON estructurado
  ↓
GeoPandas / Shapely
  ↓
GeoJSON
  ↓
Leaflet / MapLibre / Folium / QGIS
```

Para lugares reales: OpenStreetMap, Nominatim, GeoNames, Wikidata.

La selección definitiva se justifica en `05_implementacion/README.md` y puede ajustarse según la retroalimentación del profesor.

---

## 11. 3D como extensión futura

El 3D **no forma parte del foco actual**. El objetivo es:

```text
Texto → Información espacial → Modelo espacial → Mapa 2D
```

La estructura de datos puede reservar un atributo opcional de elevación:

```json
{ "position": { "x": 10, "y": 20, "elevation": 100 } }
```

Durante la etapa actual se usan principalmente `x` e `y`. `elevation` queda como atributo opcional para una futura línea:

```text
Mapa 2D → Elevación / DEM → Terreno 3D
```

No investigar ni implementar esta parte en profundidad durante la etapa actual.

---

## 12. Documentos de instrucciones

| Documento | Contenido |
|---|---|
| `00_Contexto_y_alcance.md` | Este documento: tema, fase, arquitectura, alcance, principios, stack |
| `01_Reglas_de_trabajo.md` | Fuente de verdad, numeración, flujo de trabajo, citas, uso de IA, versionado |
| `02_Estructura_del_informe.md` | Estructura PTICI, mapeo a la rúbrica, figuras y tablas, avance vs. final |
| `03_Estado_del_arte_y_marco_teorico.md` | Contenido exigido para las secciones 4 y 5 del informe |
| `04_Papers_y_referencias.md` | Registro de los 19 papers y problemas de referencias detectados |

Documentos de apoyo:

- `04_diseno/README.md`: esquema de la representación intermedia.
- `05_implementacion/README.md`: módulos, stack y estado de implementación.
- `03_informe_actual/_fuentes/00_Sintesis_19_Papers.md`: síntesis del corpus.
- `01_formato_informe/formato_ptici_cheatsheet.md`: reglas de formato.
