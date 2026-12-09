# 04 — Papers y referencias

> **Propósito:** registrar el corpus definitivo de 19 papers con numeración única, prioridad y rol, y documentar los problemas de referencias detectados para corregirlos cuando se reescriba el informe.
>
> **Fuente primaria:** `02_papers/` (19 PDF + 19 `.md`). **Fichas detalladas:** `03_informe_actual/_fuentes/01_Fichas_Papers_01_10.md` y `02_Fichas_Papers_11_19.md`.

---

## 1. Metodología de selección (resumen)

La selección se trató como un problema de **cobertura temática**, no como un ranking de papers individuales. Se evaluó cada candidato con siete criterios ponderados:

```text
Score = 0,25·R + 0,20·C + 0,15·M + 0,10·T + 0,10·E + 0,10·D + 0,10·U
```

| Criterio | Peso | Contenido |
|---|---:|---|
| R | 25% | Relevancia directa al problema del proyecto |
| C | 20% | Cobertura temática (NER, geoparsing, SpRL, razonamiento, GIS, etc.) |
| M | 15% | Utilidad metodológica (arquitecturas, pipelines, esquemas) |
| T | 10% | Fundamentación teórica (trabajos fundacionales) |
| E | 10% | Evaluación y benchmarks (datasets, métricas, protocolos) |
| D | 10% | Cobertura de dominios (literatura, historia, ficción, lugares reales) |
| U | 10% | Unicidad (aporte no cubierto por otros papers) |

Principios:

- No priorizar automáticamente papers con LLM ni papers recientes.
- Combinar **concepto fundacional → evolución metodológica → aplicación moderna**.
- Minimizar redundancia y maximizar complementariedad del conjunto.
- Conservar papers "puente" que conectan varias etapas del pipeline.

El resultado es un corpus de **19 papers** (el rótulo "20 papers" de documentos anteriores es obsoleto).

---

## 2. Registro del corpus (numeración única 01–19)

| # | Referencia | Año | Área principal | Prioridad | Eje / rol |
|---|---|---|---|---|---|
| 01 | Yang et al., *Evaluating and enhancing spatial cognition abilities of large language models* | 2025 | LLM + cognición espacial | 1 | 4.1 / 4.2 — Hybrid Mind; benchmark y solver |
| 02 | Rawsthorne et al., *Automatic Nested Spatial Entity and Spatial Relation Extraction From Text for Knowledge Graph Creation* | 2023 | NER espacial anidado / KG | 1 | 4.1 / 5.2 — esquema de entidades y relaciones |
| 03 | Fernando et al., *Georeferencing complex relative locality descriptions with large language models* | 2026 | Georreferenciación con LLM | 1 | 4.1 / 4.3 — descripciones relativas → coordenadas |
| 04 | Hu et al., *Toponym resolution leveraging lightweight and open-source large language models and geo-knowledge* | 2024 | Geoparsing / resolución de topónimos | 1 | 4.1 / 4.3 — LLM ligero + geocodificación secuencial |
| 05 | Louwerse y Benesh, *Representing Spatial Structure Through Maps and Language: Lord of the Rings Encodes the Spatial Structure of Middle Earth* | 2012 | Mundos ficticios / premisa empírica | 1 | 4.4 / 5.4 — el texto codifica estructura espacial |
| 06 | Alex et al., *Geoparsing historical and contemporary literary text set in the City of Edinburgh* | 2019 | Geoparsing literario e histórico | 2 | 4.3 / 5.5 — pipeline simbólico y evaluación |
| 07 | Ezeani et al., *Towards an Extensible Framework for Understanding Spatial Narratives* | 2023 | NLP espacial / narrativas | 2 | 4.1 / 4.3 / 5.3 — taxonomía de lenguaje espacial |
| 08 | Gurnee y Tegmark, *Language Models Represent Space and Time* | 2024 | Representaciones internas de LLM | 2 | 4.2 / 5.1 / 5.4 — espacio linealmente decodificable |
| 09 | Bhandari et al., *Are Large Language Models Geospatially Knowledgeable?* | 2023 | Conocimiento geográfico de LLM | 2 | 4.2 — distancias y ubicaciones relativas |
| 10 | Luo et al., *GeoJSON Agents: A Multi-Agent LLM Architecture for Geospatial Analysis* | 2025 | NL → GIS / multi-agente | 2 | 4.1 / 5.5 — GeoJSON y Function Calling |
| 11 | Piatti, Reuschel y Hurni, *A Literary Atlas of Europe* | 2011 | Cartografía literaria | 2 | 4.4 — capas de geografía de la ficción |
| 12 | Rizvi, Zhu y Gurevych, *SpaRC and SpaRP: Spatial Reasoning Characterization and Path Generation* | 2024 | Razonamiento espacial / benchmarks | 2 | 4.2 / 5.4 — razonamiento multi-hop |
| 13 | Piatti y Hurni, *Cartographies of Fictional Worlds* | 2011 | Mundos ficticios / teoría cartográfica | 2 | 4.4 — taxonomía real/imaginado/mixto |
| 14 | Hu et al., *Location Reference Recognition from Texts: A Survey and Comparison* | 2023 | Survey de reconocimiento de lugares | 2 | 4.3 / 5.2 / 5.5 — mapa de métodos y datasets |
| 15 | Kordjamshidi, Van Otterlo y Moens, *Spatial Role Labeling: Task Definition and Annotation Scheme* | 2010 | SpRL / fundamentos | 3 | 4.4 / 5.3 / 5.4 — Trajector/Landmark/Indicator |
| 16 | Gritta, Pilehvar y Collier, *A pragmatic guide to geoparsing evaluation* | 2020 | Evaluación de geoparsing | 3 | 4.3 / 5.2 / 5.5 — taxonomía y métricas |
| 17 | Khojasteh et al., *Enhancing Structural Mapping with LLM-derived Abstractions for Analogical Reasoning in Narratives (YARN)* | 2026 | Narrativas / abstracción con LLM | 3 | 4.4 — narrativa → eventos → abstracciones |
| 18 | Yamada et al., *Evaluating Spatial Understanding of Large Language Models* | 2024 | Evaluación espacial de LLM | 3 | 4.2 / 5.4 — path integration |
| 19 | Fulman, Memduhoglu y Zipf, *Evidence for Systematic Bias in the Spatial Memory of Large Language Models* | 2024 | Sesgos espaciales de LLM | 3 | 4.2 / 5.4 — sesgos y verificación |

### 2.1. Grupos de prioridad

| Prioridad | Papers | Uso |
|---|---|---|
| 1 — Fundamental | 01, 02, 03, 04, 05 | Lectura profunda obligatoria; sostienen la propuesta |
| 2 — Muy importante | 06, 07, 08, 09, 10, 11, 12, 13, 14 | Sostienen ejes y marco teórico |
| 3 — Complementario | 15, 16, 17, 18, 19 | Fundamentos, evaluación y crítica |

### 2.2. Identidad canónica (para evitar confusiones)

- **01** Yang et al. (2025) — arquitectura **Hybrid Mind** (no "HybridMind" ni "Mental Map Builder").
- **04** Hu et al. (2024) — IJGIS 40(3), 670–697 (edición 2026; publicación en línea 2024).
- **05** Louwerse y Benesh (2012) — usa LSA y MDS; **no** usa RCC8.
- **06** Alex et al. (2019) — Edinburgh Geoparser; **no** menciona "Basra/Basreh".
- **07** Ezeani et al. (2023) — reglas + spaCy; **no** evalúa Llama 2.
- **02** Rawsthorne et al. (2023) — encoders BERT; **no** es un LLM generativo.
- **17** Khojasteh et al. (2026) — arXiv:2603.29997.
- **18** Yamada et al. (2024) — TMLR; título *Evaluating Spatial Understanding of Large Language Models* (no "SpatialEval").

---

## 3. Problemas de referencias detectados

### 3.1. Errores que deben corregirse en el informe

| Referencia | Problema detectado | Corrección |
|---|---|---|
| Khojasteh et al. (2026) | `arXiv:2026` no es un identificador válido | `arXiv:2603.29997` |
| Hu et al. (2024) | El año del texto (2024) no coincide con el volumen/edición (40(3), 2026) | Mantener la cita en el texto como Hu et al. (2024) y consignar en la referencia IJGIS 40(3), 670–697 (2026), o adoptar un criterio único y declararlo |
| Yamada et al. (2024) | `Seleccion Papers Principales.md` lo registra como 2023 y con título "SpatialEval" | Corregir a 2024 y al título real |
| Fernando et al. (2026) | Año variable entre fichas (2025/2026) | Usar 2026; arXiv:2512.14228 |
| Karabatis et al. (2025) | Citado en §4.1 del informe, pero **no existe en `02_papers/`** | Incorporar el PDF al corpus (y asignarle número) o declararlo como referencia externa y justificar su uso |
| Randell, Cui y Cohn (1992) | Aparece en `Referencias.md` pero **no** en la lista del informe consolidado | Si se cita RCC8, debe figurar en la lista final |
| Vaswani et al. (2017) | Aparece en `Referencias.md` pero **no** en la lista del informe consolidado | Si se describe Transformer, debe figurar en la lista final |

### 3.2. Errores factuales que afectan referencias

| Afirmación del informe | Estado | Corrección |
|---|---|---|
| Rawsthorne et al. (2023) usan un LLM sobre novelas históricas | Falso | Usan BERT sobre corpus marítimo francés |
| Ezeani et al. (2023) evalúan Llama 2 | Falso | Usan reglas, spaCy y embeddings |
| Alex et al. (2019) mencionan "Basra/Basreh" | Falso | El paper no contiene ese ejemplo |
| Yang et al. (2025) evalúan "105 benchmarks" | Impreciso | Son 105 preguntas de opción múltiple |
| RCC8 atribuido a Louwerse y Benesh (2012) | Falso | RCC8 es de Randell, Cui y Cohn (1992) |
| "HybridMind" / "Hybrid Mind" / "Mental Map Builder" | Inconsistente | Unificar como **Hybrid Mind** |
| "SpatialEval" como título de Yamada | Falso | Título: *Evaluating Spatial Understanding of Large Language Models* |

### 3.3. Referencias complementarias (fuera del corpus de 19)

| Referencia | Uso previsto | Estado |
|---|---|---|
| Randell, Cui y Cohn (1992) | Definición de RCC8 en §5.4 | Verificar y citar; no está en `02_papers/` |
| Vaswani et al. (2017) | Mecanismo de atención en §5.1 | Verificar y citar; no está en `02_papers/` |
| Karabatis et al. (2025) — NaR | Framework neuro-simbólico citado en §4.1 | **Decidir**: incorporar al corpus o eliminar la dependencia |

---

## 4. Reglas de citación

1. Citar por **autor-año**, nunca por número interno.
2. Usar `y` entre autores en español; `et al.` desde tres autores.
3. No citar papers que no estén en el corpus sin declararlos como referencias complementarias.
4. Verificar que toda cifra citada exista en el paper y esté correctamente etiquetada.
5. Mantener correspondencia exacta entre citas del texto y lista de referencias.
6. Ordenar la lista alfabéticamente.
7. No usar la síntesis obsoleta como fuente: solo los PDF/MD de `02_papers/`.

---

## 5. Cobertura del corpus

| Área | Cobertura | Papers principales |
|---|---|---|
| NLP y extracción | Alta | 02, 07, 14, 16 |
| Geoparsing y geocoding | Alta | 04, 06, 14, 16 |
| Spatial NLP / SpRL | Alta | 07, 15, 02 |
| Razonamiento espacial | Alta | 12, 18, 19, 08, 09 |
| LLM + GIS / NL → GIS | Media-alta | 10, 01, 03 |
| Literatura y narrativa | Alta | 05, 07, 11, 13, 17 |
| Mundos ficticios | Alta | 05, 11, 13, 15 |
| Textos históricos | Media | 06, 04, 14 |
| Evaluación y benchmarks | Alta | 12, 16, 18, 19, 09 |
| Validación de coherencia | Media | 01, 12, 15 |

**Área menos cubierta:** validación geométrica explícita y relajación de restricciones en espacios ficticios. Es, precisamente, la brecha que el proyecto aborda.
