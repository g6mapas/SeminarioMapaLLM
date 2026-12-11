# Prueba de anotación con 3 oraciones

> **Objetivo:** comprobar el flujo completo de anotación —INCEpTION → TSV → JSON → validación → acuerdo— con tres oraciones del piloto antes de anotar las 50.
>
> **Importante:** esta prueba **no produce gold**. Sus anotaciones son un ensayo de fontanería y no deben mezclarse con `06_corpus/piloto/anotaciones/json/A` ni con `.../B`.

---

## 1. Qué contiene este paquete

| Archivo | Contenido |
|---|---|
| `oraciones_prueba.jsonl` | las 3 oraciones con todos sus metadatos |
| `oraciones_prueba.csv` | la misma información en CSV |
| `documentos/P01.txt`, `P31.txt`, `P41.txt` | una oración por documento |
| `fichas/P01.md`, `P31.md`, `P41.md` | contexto anterior y posterior |
| `anotaciones/tsv/A`, `.../B` | carpetas para los TSV exportados |
| `anotaciones/json/A`, `.../B` | carpetas para los JSON convertidos |

Las tres oraciones cubren fenómenos distintos:

| doc_id | Estrato | Qué prueba |
|---|---|---|
| `P01` | S1 (texto propio) | lugares reales, ruta lineal que cruza una ciudad, relación de dirección |
| `P31` | S3 (ficción) | lugares de un mundo inventado, direcciones cardinales, landmark elidido y anáfora |
| `P41` | S4 (crónica) | ruta histórica, topónimos y variación ortográfica |

Si el paquete no existe o quedó incompleto, se regenera con:

```powershell
python -X utf8 06_corpus/herramientas/preparar_prueba_anotacion.py
```

El script no borra anotaciones: solo copia documentos, fichas y metadatos.

---

## 2. Antes de empezar

1. Haber leído `04_diseno/Guia_Anotacion.md` §1–§11.
2. Haber resuelto los casos C1–C10 en `06_corpus/piloto/calibracion_respuestas.csv`.
3. Tener INCEpTION configurado según `06_corpus/plantillas/configuracion_incepcion.md`.
4. Tener a mano `06_corpus/plantillas/guia_rapida_anotador.md` y `06_corpus/plantillas/checklist_anotador.md`.

---

## 3. Crear el proyecto de prueba

1. En INCEpTION, crear un proyecto nuevo: `SeminarioMapaLLM-Prueba`.
2. Crear las mismas capas y features del proyecto real (sección 3 de `configuracion_incepcion.md`).
3. Importar los 13 tag sets (sección 4 de `configuracion_incepcion.md`).
4. Importar como **Plain Text** solo estos tres archivos:
   - `06_corpus/piloto/prueba_anotacion/documentos/P01.txt`
   - `06_corpus/piloto/prueba_anotacion/documentos/P31.txt`
   - `06_corpus/piloto/prueba_anotacion/documentos/P41.txt`
5. Añadir al anotador A y, si se va a probar el acuerdo, al anotador B.

No importar las fichas ni el CSV como documentos.

---

## 4. Anotar la pasada A

Anotar los tres documentos siguiendo la guía rápida. Puntos de atención:

### P01 — lugares reales y una línea de tren

- Oración: «La ciudad de Quilpué se extiende a lo largo de la línea del Tren Limache–Puerto, que la cruza de oeste a este por el norte de su centro.»
- Marca tres entidades reales: la ciudad de Quilpué (`GPE`, área), la línea del Tren Limache–Puerto (`ROUTE`, línea) y «su centro» (`REGION`).
- «se extiende a lo largo de» no tiene predicado propio: usa `adjacent_to` y explícalo en `notes`.
- «que la cruza» es `crosses`; «por el norte de su centro» es `north_of`. El sentido «de oeste a este» queda en `notes`.
- La evidencia de cada relación es el predicado con su argumento contiguo, no la oración completa.

### P31 — ficción, direcciones y referencias

- Oración: «Saliendo por la salida sur de Hogwarts se encontraba el lago, al suroeste estaba el campo de quiditch, …».
- Hay cinco lugares: Hogwarts, el lago, el campo de quiditch, la cabaña de Hagrid y el sauce boxeador. Son de un mundo inventado conocido, así que `place_class = fictional`.
- No hay ruta: «Saliendo» no tiene actor; ubica el lago, no narra un viaje.
- «al suroeste» no dice respecto de qué (landmark elidido): decide el landmark, baja la confianza y explícalo en `notes`.
- «esta última» es una anáfora de «la cabaña de Hagrid»: la relación apunta a la cabaña.
- Las salidas («la salida sur», «la salida oeste») son evidencia de la dirección, no entidades.
- Se conserva la grafía del texto («quiditch»).

### P41 — crónica histórica

- Hay topónimos históricos y variación ortográfica; no corrijas el texto.
- La ruta declara la salida («salimos de la Habana») y el embarque en Jaruco, pero no una llegada explícita: deja `destination` en `null` salvo que el texto la declare.
- Revisa si el primer paso es `depart` antes de rellenar `origin`; no rellenes `destination` por suposición.
- La evidencia debe copiar el fragmento tal como aparece, aunque tenga formas antiguas.

### Cerrar

- Marcar cada documento como **Finished**.
- Exportar **WebAnno TSV 3.3** a:
  `06_corpus/piloto/prueba_anotacion/anotaciones/tsv/A/`

---

## 5. Convertir y validar A

Desde la raíz del repositorio:

```powershell
python -X utf8 06_corpus/herramientas/convertir_incepcion.py tsv-a-json `
  --entrada 06_corpus/piloto/prueba_anotacion/anotaciones/tsv/A `
  --salida 06_corpus/piloto/prueba_anotacion/anotaciones/json/A `
  --oraciones 06_corpus/piloto/prueba_anotacion/oraciones_prueba.jsonl `
  --anotador A
```

```powershell
python -X utf8 06_corpus/herramientas/validar_anotaciones.py `
  --anotaciones 06_corpus/piloto/prueba_anotacion/anotaciones/json/A `
  --textos 06_corpus/piloto/prueba_anotacion/documentos
```

**Criterio de aceptación:** 3 documentos convertidos, 0 errores de validación. Las advertencias se revisan una por una; no se ignoran.

---

## 6. Anotar la pasada B

1. B anota los mismos tres documentos **sin ver** la anotación de A.
2. B exporta su TSV a:
   `06_corpus/piloto/prueba_anotacion/anotaciones/tsv/B/`
3. Convertir y validar B:

```powershell
python -X utf8 06_corpus/herramientas/convertir_incepcion.py tsv-a-json `
  --entrada 06_corpus/piloto/prueba_anotacion/anotaciones/tsv/B `
  --salida 06_corpus/piloto/prueba_anotacion/anotaciones/json/B `
  --oraciones 06_corpus/piloto/prueba_anotacion/oraciones_prueba.jsonl `
  --anotador B
```

```powershell
python -X utf8 06_corpus/herramientas/validar_anotaciones.py `
  --anotaciones 06_corpus/piloto/prueba_anotacion/anotaciones/json/B `
  --textos 06_corpus/piloto/prueba_anotacion/documentos
```

---

## 7. Calcular el acuerdo de la prueba

```powershell
python -X utf8 06_corpus/herramientas/acuerdo.py `
  --a 06_corpus/piloto/prueba_anotacion/anotaciones/json/A `
  --b 06_corpus/piloto/prueba_anotacion/anotaciones/json/B `
  --oraciones 06_corpus/piloto/prueba_anotacion/oraciones_prueba.jsonl `
  --json 06_corpus/registros/acuerdo_prueba.json
```

**Interpretación:** con tres documentos, el acuerdo es una prueba de fontanería, no una estimación. Los umbrales de la guía §13 no se aplican a esta muestra. Lo que se comprueba es que:

- El script encuentra los documentos de A y B.
- Empareja entidades por spans aunque los IDs sean distintos.
- Calcula F1, kappa, rutas e intervalos sin fallar.
- El código de salida es 0 o 1, y el motivo es interpretable.

Si el script falla, el problema es de formato o de emparejamiento, no de calidad de la anotación.

---

## 8. Criterios de aceptación de la prueba

- [ ] Los 3 documentos se importaron en INCEpTION sin errores.
- [ ] A exportó 3 TSV y B exportó 3 TSV.
- [ ] El conversor produjo 3 JSON por anotador.
- [ ] El validador devolvió 0 errores en A y 0 en B.
- [ ] `acuerdo.py` se ejecutó y generó `acuerdo_prueba.json`.
- [ ] Se identificaron al menos una duda de guía o un error frecuente.
- [ ] Las dudas se registraron en `notes` o en el canal de coordinación.
- [ ] Las anotaciones de prueba no se mezclaron con las 50 reales.

---

## 9. Qué hacer con el resultado

1. Si el flujo funciona, anotar las 50 oraciones reales.
2. Si algo falla, corregir la configuración o la guía **antes** de empezar.
3. Registrar en `06_corpus/registros/change_log.md`:
   - fecha de la prueba,
   - documentos usados,
   - errores encontrados,
   - cambios de guía o de configuración.
4. Borrar o archivar las anotaciones de prueba si se quiere evitar confusión. No se usan para el gold.

---

## 10. Errores frecuentes en la prueba

| Síntoma | Causa probable | Solución |
|---|---|---|
| El conversor no encuentra el TSV | Ruta o nombre de archivo distinto | Revisar la carpeta `tsv/A` y el nombre `Pxx.tsv` |
| El validador rechaza un span | El span incluye un espacio o una preposición | Ajustar el span en INCEpTION y volver a exportar |
| Las entidades no se emparejan en el acuerdo | Los spans son distintos entre A y B | Revisar la regla de span con determinante |
| `acuerdo.py` devuelve código 1 | Algún umbral no se cumple | Con 3 documentos no es concluyente; revisar el reporte |
| Faltan relaciones | No se enlazaron `source` y `target` | Revisar las capas de relación en INCEpTION |
| `position` aparece rellena | Se anotó una coordenada | Dejarla vacía; el anclaje es otra fase |

---

## 11. Referencias

- `04_diseno/Guia_Anotacion.md`
- `06_corpus/plantillas/guia_rapida_anotador.md`
- `06_corpus/plantillas/checklist_anotador.md`
- `06_corpus/plantillas/configuracion_incepcion.md`
- `06_corpus/piloto/calibracion.csv`
- `06_corpus/piloto/calibracion_respuestas.csv`
