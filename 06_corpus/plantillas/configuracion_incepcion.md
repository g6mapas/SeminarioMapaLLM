# Configuración de INCEpTION para el piloto

> **Objetivo:** reproducir el proyecto de anotación del piloto con las capas, features y tag sets del esquema v0.2.
>
> **Referencia:** `04_diseno/Esquema_Anotacion_v0.2.md` y `04_diseno/Guia_Anotacion.md`.

---

## 1. Crear el proyecto

1. Instalar INCEpTION 42.x o superior.
2. Crear un proyecto nuevo con nombre `SeminarioMapaLLM-Piloto`.
3. No usar la plantilla de entidades: se crean capas personalizadas.
4. Añadir los anotadores y el adjudicador en **Settings > Users**.

## 2. Importar los documentos

- Formato: **Plain Text**.
- Archivos: `06_corpus/piloto/documentos/P01.txt` … `P50.txt`.
- Cada archivo contiene **una sola oración**. El contexto anterior y siguiente está en `06_corpus/piloto/fichas/Pxx.md` y en `oraciones_piloto.csv`.
- No se importan las fichas ni los CSV como documentos.

**Decisión:** la unidad de anotación es la oración. La evidencia y los offsets se refieren al texto de esa oración. Para el piloto no se anotan documentos completos.

## 3. Crear las capas

Las capas se crean en **Settings > Layers**. Los nombres internos que exporta INCEpTION llevan el prefijo `webanno.custom.`; el conversor usa ese prefijo por defecto.

### 3.1. Capas de span

| Nombre en INCEpTION | Nombre interno esperado | Features |
|---|---|---|
| `entity` | `webanno.custom.entity` | `type`, `subtype`, `place_class`, `mention_type`, `named`, `geometry_type`, `referent`, `head`, `confidence`, `notes` |
| `spatial_relation` | `webanno.custom.spatial_relation` | `predicate`, `category`, `frame`, `polarity`, `modality`, `explicit`, `value`, `unit`, `distance_type`, `confidence`, `notes` |
| `route` | `webanno.custom.route` | `actor`, `actor_entity`, `origin`, `destination`, `direction`, `distance_total`, `distance_unit`, `means`, `confidence`, `notes` |
| `route_step` | `webanno.custom.route_step` | `order`, `action`, `explicit`, `confidence`, `notes` |

### 3.2. Features

| Capa | Feature | Tipo | Tag set |
|---|---|---|---|
| `entity` | `type` | Primitive: String | `Entidad_tipo` |
| `entity` | `subtype` | Primitive: String | — |
| `entity` | `place_class` | Primitive: String | `Lugar_clase` |
| `entity` | `mention_type` | Primitive: String | `Mencion_tipo` |
| `entity` | `named` | Primitive: Boolean | — |
| `entity` | `geometry_type` | Primitive: String | `Geometria` |
| `entity` | `referent` | Primitive: String | — |
| `entity` | `head` | Primitive: String | — |
| `entity` | `confidence` | Primitive: Number | — |
| `entity` | `notes` | Primitive: String | — |
| `spatial_relation` | `predicate` | Primitive: String | `Relacion_predicado` |
| `spatial_relation` | `category` | Primitive: String | `Relacion_categoria` |
| `spatial_relation` | `frame` | Primitive: String | `Marco_referencia` |
| `spatial_relation` | `polarity` | Primitive: String | `Polaridad` |
| `spatial_relation` | `modality` | Primitive: String | `Modalidad` |
| `spatial_relation` | `explicit` | Primitive: Boolean | — |
| `spatial_relation` | `value` | Primitive: Number | — |
| `spatial_relation` | `unit` | Primitive: String | — |
| `spatial_relation` | `distance_type` | Primitive: String | `Distancia_tipo` |
| `spatial_relation` | `confidence` | Primitive: Number | — |
| `spatial_relation` | `notes` | Primitive: String | — |
| `route` | `actor` | Primitive: String | — |
| `route` | `actor_entity` | Primitive: String | — |
| `route` | `origin` | Primitive: String | — |
| `route` | `destination` | Primitive: String | — |
| `route` | `direction` | Primitive: String | `Ruta_direccion` |
| `route` | `distance_total` | Primitive: Number | — |
| `route` | `distance_unit` | Primitive: String | — |
| `route` | `means` | Primitive: String | `Ruta_medio` |
| `route` | `confidence` | Primitive: Number | — |
| `route` | `notes` | Primitive: String | — |
| `route_step` | `order` | Primitive: Integer | — |
| `route_step` | `action` | Primitive: String | `Ruta_accion` |
| `route_step` | `explicit` | Primitive: Boolean | — |
| `route_step` | `confidence` | Primitive: Number | — |
| `route_step` | `notes` | Primitive: String | — |

### 3.3. Capas de relación

Crear una capa de relación por cada vínculo. Todas llevan un feature dummy `value` (Primitive: String), que se deja vacío; el rol se codifica en el nombre de la capa.

| Capa de relación | Capa origen (attach) | Capa destino (target) |
|---|---|---|
| `role_source` | `spatial_relation` | `entity` |
| `role_target` | `spatial_relation` | `entity` |
| `role_target_2` | `spatial_relation` | `entity` |
| `has_step` | `route` | `route_step` |
| `step_landmark` | `route_step` | `entity` |
| `step_path` | `route_step` | `entity` |

**Regla:** `role_target_2` se usa solo para el segundo landmark de `between`. Si hay más de dos landmarks, se añaden en `targets` y se documenta en `notes`.

## 4. Importar los tag sets

1. Ir a **Settings > Tagsets > Import**.
2. Importar los archivos de `06_corpus/plantillas/tagsets/`:
   - `Entidad_tipo.tsv`
   - `Lugar_clase.tsv`
   - `Mencion_tipo.tsv`
   - `Geometria.tsv`
   - `Relacion_predicado.tsv`
   - `Relacion_categoria.tsv`
   - `Marco_referencia.tsv`
   - `Polaridad.tsv`
   - `Modalidad.tsv`
   - `Distancia_tipo.tsv`
   - `Ruta_accion.tsv`
   - `Ruta_medio.tsv`
   - `Ruta_direccion.tsv`
3. Asignar cada tag set al feature correspondiente en **Settings > Layers**.
4. Verificar que los nombres de las etiquetas coinciden exactamente con los enums del esquema.

Los archivos TSV se generan desde `plantillas/tagsets.json` con:

```bash
python 06_corpus/herramientas/generar_tagsets.py
```

## 5. Anotar

- Seguir `04_diseno/Guia_Anotacion.md`.
- Cada documento es una oración; el contexto está en la ficha.
- La evidencia de una entidad es la mención mínima con determinante, sin preposición.
- La evidencia de una relación es el span del predicado con su argumento contiguo (`spatial_relation`), no la oración completa.
- La evidencia de un paso de ruta es la cláusula del paso (`route_step`).
- No se anotan coordenadas: `position` queda vacío.
- No se anotan relaciones inferidas salvo que sean imprescindibles; en ese caso, `explicit = false` y `derived_from` en el JSON.
- Marcar el documento como **Finished** al terminar.

## 6. Exportar

1. Ir a **Project > Export**.
2. Seleccionar **WebAnno TSV 3.3**.
3. Exportar los documentos anotados.
4. Guardar los `.tsv` en `06_corpus/piloto/anotaciones/tsv/A/` (o `.../tsv/B/`).
5. Convertir a JSON con:

```bash
python 06_corpus/herramientas/convertir_incepcion.py tsv-a-json \
  --entrada 06_corpus/piloto/anotaciones/tsv/A \
  --salida 06_corpus/piloto/anotaciones/json/A \
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl \
  --anotador A
```

6. Validar:

```bash
python 06_corpus/herramientas/validar_anotaciones.py \
  --anotaciones 06_corpus/piloto/anotaciones/json/A \
  --textos 06_corpus/piloto/documentos
```

## 7. Offsets

- **JSON del esquema:** offsets en **code points Unicode** (índices de `str` de Python).
- **WebAnno TSV 3.3:** offsets en **unidades UTF-16** (implementación Java).
- El conversor traduce entre ambos. No se editan offsets a mano.
- Si se usan emojis o caracteres fuera del plano básico, la traducción es obligatoria. En el piloto no se esperan, pero el conversor los soporta.

## 8. Limitaciones conocidas del conversor

- Un archivo TSV debe contener **una sola oración** (`#Text=` único). Los documentos del piloto cumplen esta condición.
- Los spans deben alinearse con tokens. Si un span empieza o termina en un espacio, el conversor lo recorta y registra una advertencia.
- Las relaciones ambiguas con múltiples spans apilados en el mismo token pueden requerir revisión manual. El conversor usa el primer span compatible y advierte.
- Los eventos (`events`) no se editan en INCEpTION en esta versión; se añaden después en el JSON si son necesarios.
- La incertidumbre global (`uncertainty`) se rellena en el JSON, no en INCEpTION.

## 9. Lista de verificación del proyecto

- [ ] 50 documentos importados como Plain Text.
- [ ] 4 capas de span creadas con todos sus features.
- [ ] 6 capas de relación creadas con el feature dummy `value`.
- [ ] 13 tag sets importados y asignados.
- [ ] Un documento de prueba anotado y exportado a TSV.
- [ ] El TSV se convierte a JSON sin errores.
- [ ] El JSON pasa `validar_anotaciones.py`.
- [ ] El acuerdo entre dos anotadores se calcula con `acuerdo.py`.
