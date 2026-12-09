# 01 — Reglas de trabajo

> **Propósito:** fijar las convenciones operativas del proyecto para que el repositorio, el informe y las referencias se mantengan consistentes entre sesiones y entre personas.
>
> **Alcance:** obligatorio para todo trabajo sobre el informe, el corpus de papers, la síntesis y los documentos de diseño e implementación.

---

## 1. Fuente de verdad

### 1.1. Informe

La **única fuente de verdad del informe** es:

```text
03_informe_actual/Informe_Avance.md
```

Reglas asociadas:

- Toda edición del informe se hace sobre ese archivo.
- La versión `.docx` es un **producto derivado**, no una fuente. Si difieren, prevalece el `.md`.
- Los capítulos sueltos (`Cap01`–`Cap07`) están en `03_informe_actual/_fuentes/` y son **histórico**, no fuente vigente.
- La síntesis obsoleta (`_fuentes/00_Sintesis_20_Papers_obsoleta.md`) es **solo referencia histórica**; no debe citarse ni actualizarse.

### 1.2. Corpus de papers

La única fuente primaria bibliográfica es `02_papers/`, con 19 documentos (PDF + `.md`). Toda afirmación atribuida a un paper debe poder rastrearse a su archivo.

### 1.3. Estado actual del informe

El informe está **congelado** hasta recibir la retroalimentación del profesor guía y la nueva dirección del proyecto. Mientras tanto:

- no se reescribe el informe;
- sí se preparan insumos (instrucciones, síntesis, diseño, implementación);
- toda corrección detectada se registra en `04_Papers_y_referencias.md` o en la síntesis, no se aplica silenciosamente al informe.

---

## 2. Numeración única de papers

El corpus se numera **01–19**, en coincidencia exacta con el prefijo del nombre de archivo en `02_papers/`.

| # | Autor y año | Archivo |
|---|---|---|
| 01 | Yang et al. (2025) | `01 Evaluating and enhancing spatial cognition abilities...` |
| 02 | Rawsthorne et al. (2023) | `02 Automatic Nested Spatial Entity...` |
| 03 | Fernando et al. (2026) | `03 Georeferencing complex relative locality descriptions...` |
| 04 | Hu et al. (2024) | `04 Toponym resolution leveraging lightweight...` |
| 05 | Louwerse y Benesh (2012) | `05 Representing Spatial Structure Through Maps and Language...` |
| 06 | Alex et al. (2019) | `06 Geoparsing historical and contemporary literary text...` |
| 07 | Ezeani et al. (2023) | `07 Towards an Extensible Framework...` |
| 08 | Gurnee y Tegmark (2024) | `08 Language Models Represent Space and Time` |
| 09 | Bhandari et al. (2023) | `09 Are Large Language Models Geospatially Knowledgeable` |
| 10 | Luo et al. (2025) | `10 GeoJSON Agents...` |
| 11 | Piatti, Reuschel y Hurni (2011) | `11 A Literary Atlas of Europe` |
| 12 | Rizvi, Zhu y Gurevych (2024) | `12 SpaRC and SpaRP...` |
| 13 | Piatti y Hurni (2011) | `13 Cartographies of Fictional Worlds` |
| 14 | Hu et al. (2023) | `14 Location Reference Recognition from Texts...` |
| 15 | Kordjamshidi, Van Otterlo y Moens (2010) | `15 Spatial Role Labeling...` |
| 16 | Gritta, Pilehvar y Collier (2020) | `16 A pragmatic guide to geoparsing evaluation` |
| 17 | Khojasteh et al. (2026) | `17 Enhancing Structural Mapping...` |
| 18 | Yamada et al. (2024) | `18 Evaluating Spatial Understanding...` |
| 19 | Fulman, Memduhoglu y Zipf (2024) | `19 Evidence for Systematic Bias...` |

Reglas:

- **No existe numeración alternativa.** Se prohíbe usar los rótulos antiguos 02–20, la expresión "20 papers" o cualquier numeración paralela.
- En el informe se cita por **autor-año**, no por número. El número es una herramienta interna de organización.
- Al agregar un paper nuevo, se le asigna el siguiente número libre y se actualiza esta tabla y la de `04_Papers_y_referencias.md`.
- Los `.md` de `02_papers/` deben conservar como primera línea `## NN <título>.pdf (...)` con el mismo `NN` del archivo.

---

## 3. Flujo de trabajo del informe

```text
1. Editar 03_informe_actual/Informe_Avance.md
2. Verificar citas contra 02_papers/
3. Verificar formato contra 01_formato_informe/formato_ptici_cheatsheet.md
4. Exportar a .docx (formato PTICI)
5. Revisar el .docx (portada, índice, paginación, figuras)
6. Archivar la versión exportada
```

Reglas del flujo:

- El `.md` usa una estructura equivalente a la del `.docx` final: encabezados de capítulo, secciones y subsecciones.
- El índice del `.md` es una **referencia de trabajo**; el índice definitivo con paginación se genera en el `.docx`.
- Toda figura o tabla debe estar **referenciada en el texto** antes de aparecer.
- No se consideran terminadas las secciones que no hayan sido verificadas contra las fuentes primarias.

---

## 4. Citas y referencias

### 4.1. Estilo

- Norma **APA, sistema autor-fecha**.
- En el texto: `(Autor, año)` o `Autor (año)`; con dos autores, `Autor y Autor`; con tres o más, `Autor et al.` desde la primera cita.
- En español se usa **`y`** entre autores, no `&`.
- La lista de referencias va en **orden alfabético** y con sangría francesa en el `.docx`.

### 4.2. Reglas de integridad

- No se cita ningún trabajo que no haya sido consultado en su fuente primaria.
- No se atribuye a un autor un método, dataset, cifra o afirmación que no aparezca en su texto.
- Las cifras deben indicar su condición (por ejemplo, "Accuracy@10 km") y provenir del paper, no de una síntesis previa.
- Las referencias citadas en el texto y las listadas al final deben coincidir **exactamente** en conjunto.
- Las referencias complementarias que no forman parte del corpus (por ejemplo, Randell et al., 1992; Vaswani et al., 2017) deben estar efectivamente citadas en el texto para figurar en la lista.

### 4.3. Referencias problemáticas conocidas

Deben corregirse cuando se reescriba el informe:

| Referencia | Problema | Corrección |
|---|---|---|
| Khojasteh et al. (2026) | `arXiv:2026` es un identificador inválido | `arXiv:2603.29997` |
| Hu et al. (2024) | Año y volumen no coinciden (online 2024, edición 2026) | IJGIS 40(3), 670–697 (2026); decidir criterio y aplicarlo uniformemente |
| Yamada et al. (2024) | La selección lo registra como 2023 y con título "SpatialEval" | Año 2024; título "Evaluating Spatial Understanding of Large Language Models" |
| Fernando et al. (2026) | Año variable entre fichas (2025/2026) | 2026, arXiv:2512.14228 |
| Karabatis et al. (2025) | Citado en el informe pero **no está en `02_papers/`** | Incorporar el PDF al corpus o tratarlo como referencia externa explícita |

El detalle completo está en `04_Papers_y_referencias.md`.

---

## 5. Uso de herramientas de IA

- Las herramientas de IA se usan como **asistentes de redacción, organización y búsqueda**, nunca como autoridad de conocimiento.
- Toda afirmación técnica, cifra o referencia generada con apoyo de IA debe verificarse contra la fuente primaria.
- El informe debe declarar el uso de IA en su sección correspondiente (actualmente sección 7), indicando rol, herramientas y límites.
- No se incluye contenido generado por IA sin revisión, corrección y apropiación por parte del estudiante.
- El uso de LLMs es, además, **objeto de estudio** del proyecto; por ello su descripción técnica debe ser precisa y no confundirse con la declaración de uso.

---

## 6. Versionado y organización de archivos

- El repositorio **no usa git**. El versionado es por archivos y carpetas.
- Las versiones antiguas o superadas se mueven a `_fuentes/` o `_archivo/`; **no se eliminan**.
- Los nombres de archivo usan `snake_case` o `NN_Titulo.md`; se evita duplicar documentos con el mismo contenido.
- Cada carpeta tiene una responsabilidad única:

```text
00_instrucciones/   reglas y contexto
01_formato_informe/ plantilla y rúbrica
02_papers/          corpus primario (PDF + MD)
03_informe_actual/  informe vigente y fuentes históricas
04_diseno/          representación intermedia y decisiones de diseño
05_implementacion/  arquitectura de software y estado de implementación
```

- Los documentos de `04_diseno/` y `05_implementacion/` se actualizan cuando cambie una decisión técnica, no al final del proyecto.

---

## 7. Lista de verificación antes de dar por terminada una sección

- [ ] El contenido responde a lo exigido por la rúbrica y por `03_Estado_del_arte_y_marco_teorico.md` (si aplica).
- [ ] Cada afirmación atribuida a un paper aparece en el paper.
- [ ] Las cifras incluyen su métrica y condición.
- [ ] Las citas del texto coinciden con la lista de referencias.
- [ ] La sección está en estilo impersonal, tercera persona.
- [ ] Las figuras y tablas están referenciadas y numeradas.
- [ ] El formato cumple el cheatsheet PTICI.
- [ ] No se introdujeron rótulos de numeración antiguos (02–20, "20 papers").
