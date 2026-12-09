# Guía rápida del anotador

> **Para quién:** anotadores A y B, adjudicador y coordinador del piloto.
>
> **Qué complementa:** `04_diseno/Guia_Anotacion.md` contiene las reglas completas y los casos límite. Esta guía es la versión operativa para empezar a anotar sin releer todo cada vez.
>
> **Regla de oro:** si esta guía y la guía completa difieren, prevalece la guía completa. Si la guía completa no resuelve el caso, se anota la duda en `notes` y se consulta al coordinador; no se inventa una regla.

---

## 1. Qué vas a hacer

Anotar **50 oraciones en español** con el esquema v0.2. Cada documento es **una sola oración**. El contexto anterior y posterior está en una ficha aparte y sirve solo para desambiguar; no se anota como parte del documento.

El resultado es el **gold**: la referencia humana contra la que se medirá el extractor. No es una preanotación ni una salida de LLM. Si una decisión es dudosa, se marca `unknown` o se baja la confianza, pero no se inventa.

**Tiempo estimado:** 5–10 minutos por oración. Las 50 oraciones suponen unas 6–8 horas de trabajo, repartidas en sesiones de 45–60 minutos. La fatiga aumenta los errores de offsets y de evidencia.

---

## 2. Antes de empezar (30–45 minutos)

1. Leer `04_diseno/Guia_Anotacion.md` §1–§11. No hace falta memorizar el anexo de predicados; se consulta mientras se anota.
2. Resolver los **10 casos de calibración C1–C10** sin mirar las soluciones de otro anotador. Registrar las decisiones en `06_corpus/piloto/calibracion_respuestas.csv`.
3. Comparar las respuestas con el otro anotador y discutir solo las diferencias. Si hay más de dos diferencias, avisar al coordinador antes de seguir.
4. Revisar los ejemplos resueltos de la guía §11.
5. Configurar INCEpTION con `06_corpus/plantillas/configuracion_incepcion.md`.
6. Hacer la **prueba de 3 oraciones** de `06_corpus/piloto/prueba_anotacion/README.md`. No cuenta para el gold; sirve para comprobar que el flujo funciona.

---

## 3. Flujo por documento

```text
Pxx.txt + ficha Pxx.md
  ↓
[1] Leer la oración y el contexto
  ↓
[2] Marcar entidades
  ↓
[3] Marcar relaciones
  ↓
[4] Marcar rutas
  ↓
[5] Revisar evidencia, offsets y confianza
  ↓
[6] Marcar el documento como Finished
  ↓
[7] Exportar el TSV
```

### Paso 1 — Leer

Abrir `06_corpus/piloto/documentos/Pxx.txt` y `06_corpus/piloto/fichas/Pxx.md`. Leer la oración completa antes de marcar nada. La ficha da contexto, pero **los spans siempre se refieren al texto de `Pxx.txt`**, no a la ficha.

### Paso 2 — Entidades

Marcar solo lugares, construcciones, regiones, rutas y límites. **No** se anotan personas, animales, objetos ni conceptos, aunque se muevan.

| Campo | Qué poner |
|---|---|
| `type` | `LOCATION`, `GPE`, `FACILITY`, `LANDMARK`, `ROUTE`, `REGION`, `BOUNDARY` o `UNKNOWN` |
| `place_class` | `real`, `historical`, `fictional`, `mixed` o `unknown` |
| `mention_type` | `literal`, `associative`, `deictic` o `generic` |
| `named` | `true` si es nombre propio; `false` si es descripción |
| `geometry_type` | `point`, `line` o `polygon` |
| `head` | sustantivo cabeza de la mención |
| `confidence` | 0.90–1.00 claro; 0.70–0.89 ambigüedad menor; 0.40–0.69 inferido; 0.10–0.39 débil |
| `notes` | solo para dudas o decisiones que no cubre la guía |

**Span de entidad:** incluye determinante y modificadores, **no** la preposición. En “cerca de la laguna Galletué”, la mención es “la laguna Galletué”. Si el artículo va fusionado con la preposición (“del”, “al”), el span empieza en el sustantivo: en “al norte del río”, la mención es “río”.

### Paso 3 — Relaciones

Marcar la expresión que indica la relación y enlazarla con las entidades.

| Campo | Qué poner |
|---|---|
| `predicate` | uno del inventario del Anexo A de la guía |
| `category` | `direction`, `topology`, `distance`, `orientation` o `connectivity` |
| `frame` | `absolute`, `relative` o `intrinsic` |
| `polarity` | `positive` o `negative` |
| `modality` | `asserted`, `hypothetical` o `negated` |
| `explicit` | `true` si está en el texto; `false` solo si es inferida y tiene `derived_from` |
| `evidence` | el predicado con su argumento contiguo, no la oración completa |
| `confidence` | misma escala que las entidades |

**No crear una relación por cada par de lugares.** Solo si el texto expresa una relación espacial entre ellos.

### Paso 4 — Rutas

Marcar la cláusula de la ruta, el actor y los pasos.

| Campo | Qué poner |
|---|---|
| `actor` | quien se mueve (“protagonista”, “los viajeros”, “don Quijote”) |
| `steps` | pasos ordenados con `order` 1, 2, 3… |
| `action` | `depart`, `arrive`, `cross`, `pass_through`, `return`, `move_towards`, `stop` o `follow` |
| `landmark` | entidad de referencia del paso, si existe |
| `path` | entidad que se recorre, si existe |
| `evidence` | verbo y argumentos del paso (“cruzó el bosque”) |
| `means` | `walk`, `horse`, `ship`, `vehicle` o `unknown` |

**Origen y destino:** solo se declaran si el primer paso es `depart` y el último es `arrive`. Si la ruta continúa, el extremo queda indeterminado.

### Paso 5 — Revisar

- Toda entidad, relación y paso tiene evidencia dentro del texto.
- Los offsets no se editan a mano: el conversor traduce UTF-16 ↔ code points.
- No hay relaciones con entidades inexistentes.
- No hay tripletas duplicadas.
- Las negaciones e hipótesis están marcadas.
- `position` queda vacío.
- El validador no reporta errores.

### Paso 6 — Cerrar y exportar

Marcar el documento como **Finished** y exportar **WebAnno TSV 3.3** a `06_corpus/piloto/anotaciones/tsv/A/` (o `/B/`).

---

## 4. Reglas de decisión rápida

### 4.1. ¿Es entidad?

| Texto | ¿Entidad? | Por qué |
|---|---|---|
| “el río Biobío” | Sí, `LOCATION` | lugar |
| “la ciudad de Alderán” | Sí, `GPE` | lugar |
| “la torre de Obsidiana” | Sí, `FACILITY` | construcción |
| “el bosque de Ceniza” | Sí, `LOCATION` | lugar |
| “los viajeros” | No | persona; va en `route.actor` |
| “el sol” | No | astro; no es lugar narrativo |
| “el camino de Vardhal” | Sí, `ROUTE` | ruta |

### 4.2. ¿Literal, asociativa, deíctica o genérica?

| Caso | `mention_type` | Ejemplo |
|---|---|---|
| Designa un lugar concreto | `literal` | “Santiago”, “la laguna Galletué”, “la torre” |
| Gentilicio, institución o metonimia | `associative` | “los santiaguinos”, “la corona” |
| Depende de un antecedente | `deictic` | “allí”, “más arriba”, “a la derecha” |
| Clase sin referente único | `generic` | “cualquier montaña”, “los ríos de la región” |

Un lugar narrativo concreto pero sin nombre es `literal`, no `generic`.

### 4.3. ¿Real, histórico, ficticio, mixto o desconocido?

| Caso | `place_class` |
|---|---|
| Existe hoy en un gazetteer | `real` |
| Existió o cambió de nombre o límites | `historical` |
| Mundo inventado o geografía imposible | `fictional` |
| Lugar real transformado por la ficción | `mixed` |
| No se puede decidir con el texto | `unknown` |

No marcar `fictional` solo porque el texto sea narrativo. Hacen falta indicios claros: nombres inventados, geografía imposible, mundo secundario.

### 4.4. ¿Qué no se anota?

- Personas, animales, objetos y conceptos, aunque se muevan.
- Relaciones que el texto no dice ni presupone.
- Coordenadas o posiciones geográficas.
- Emociones, intenciones o valoraciones.
- Una relación por cada par de entidades de la oración.

---

## 5. Evidencia y offsets

| Elemento | Evidencia |
|---|---|
| Entidad | mención con determinante, sin preposición |
| Relación | predicado y argumentos contiguos, o predicado + argumentos separados |
| Paso de ruta | verbo y argumentos |
| Inferencia | premisa, no conclusión |

- Los offsets del JSON son **code points Unicode**; los del TSV de INCEpTION son **UTF-16**. El conversor traduce. **No se editan offsets a mano.**
- `start` es inclusivo y `end` es exclusivo.
- Si el span no coincide exactamente con el texto, el validador lo rechaza.

---

## 6. Errores frecuentes

| Error | Corrección |
|---|---|
| Incluir la preposición en el span de la entidad | Empezar en el determinante si es palabra aparte («la laguna») o en el sustantivo si va fusionado («del río» → «río») |
| Anotar toda la oración como evidencia | Usar el predicado o la mención mínima |
| Usar `generic` para un lugar concreto sin nombre | Usar `literal` |
| Marcar `fictional` sin indicios | Usar `unknown` y justificar en `notes` |
| Crear relaciones sin evidencia | No anotar la relación |
| Duplicar tripletas | Una sola relación por fuente, destino y predicado |
| Declarar origen/destino sin `depart`/`arrive` | Dejar el extremo en `null` |
| No marcar negación o hipótesis | Revisar `polarity` y `modality` |
| Rellenar `position` | Dejarlo `null`; el anclaje es otra fase |
| Cambiar offsets a mano | Usar el conversor |

---

## 7. Exportar, convertir y validar

Todos los comandos se ejecutan desde la raíz del repositorio. En Windows conviene usar `python -X utf8`.

### 7.1. Convertir TSV a JSON

```powershell
python -X utf8 06_corpus/herramientas/convertir_incepcion.py tsv-a-json `
  --entrada 06_corpus/piloto/anotaciones/tsv/A `
  --salida 06_corpus/piloto/anotaciones/json/A `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --anotador A
```

Para el anotador B, cambiar `A` por `B` en las tres rutas y en `--anotador`.

### 7.2. Validar

```powershell
python -X utf8 06_corpus/herramientas/validar_anotaciones.py `
  --anotaciones 06_corpus/piloto/anotaciones/json/A `
  --textos 06_corpus/piloto/documentos
```

El validador devuelve 0 si no hay errores y 1 si hay alguno. Corregir los errores en INCEpTION y volver a exportar; no se edita el JSON a mano salvo para `notes`, `events` o `uncertainty`.

### 7.3. Calcular acuerdo (solo cuando existan A y B)

```powershell
python -X utf8 06_corpus/herramientas/acuerdo.py `
  --a 06_corpus/piloto/anotaciones/json/A `
  --b 06_corpus/piloto/anotaciones/json/B `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --json 06_corpus/registros/acuerdo_piloto.json
```

El código de salida es 0 solo si se cumplen los umbrales de la guía §13. Un código 1 obliga a revisar la guía antes de continuar.

---

## 8. Checklist por documento

Antes de marcar **Finished**:

- [ ] Leí la oración y la ficha completas.
- [ ] Cada entidad tiene `type`, `place_class`, `mention_type`, `named`, `geometry_type`, `head` y `confidence`.
- [ ] Cada relación tiene `source`, `target`, `predicate`, `category`, `frame`, `polarity`, `modality`, `explicit`, `evidence` y `confidence`.
- [ ] Cada ruta tiene `actor`, `steps`, `means` y `confidence`.
- [ ] Los pasos tienen `order` consecutivo y `action` válida.
- [ ] Toda evidencia está dentro del texto y contiene la mención.
- [ ] No hay referencias a entidades inexistentes.
- [ ] No hay tripletas duplicadas.
- [ ] Las relaciones inferidas tienen `derived_from`.
- [ ] Las negaciones e hipótesis están marcadas.
- [ ] `position` está vacío.
- [ ] Las notas explican los casos `unknown` o ambiguos.

---

## 9. Dudas y registro

- Si un caso no está cubierto por la guía, anotarlo con la opción más conservadora, escribir la duda en `notes` y avisar al coordinador.
- No cambiar la guía durante la anotación sin registrarlo en `06_corpus/registros/change_log.md`.
- Si se descubre un error sistemático, se corrige la guía, se revisan los documentos afectados y se documenta la decisión.
- No comparar anotaciones entre A y B antes de terminar la pasada independiente.

---

## 10. Archivos de referencia

| Archivo | Para qué |
|---|---|
| `04_diseno/Guia_Anotacion.md` | reglas completas y casos límite |
| `04_diseno/Esquema_Anotacion_v0.2.md` | semántica de cada campo |
| `06_corpus/esquema/spatial-annotation-0.2.json` | contrato ejecutable |
| `06_corpus/plantillas/configuracion_incepcion.md` | capas, features y tag sets |
| `06_corpus/plantillas/checklist_anotador.md` | checklist imprimible |
| `06_corpus/piloto/calibracion.csv` | casos C1–C10 |
| `06_corpus/piloto/calibracion_respuestas.csv` | plantilla de respuestas de calibración |
| `06_corpus/piloto/prueba_anotacion/README.md` | prueba de 3 oraciones |
| `06_corpus/piloto/asignacion_doble_anotacion.md` | qué documentos anota B |
| `06_corpus/registros/change_log.md` | decisiones y cambios |
