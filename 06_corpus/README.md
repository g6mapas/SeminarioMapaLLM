# Corpus y paquete de anotación

Este directorio contiene el corpus piloto en español, el esquema ejecutable, las
plantillas de INCEpTION y las herramientas de selección, conversión, validación y
cálculo de acuerdo. Es el soporte operativo de `04_diseno/Propuesta_Extraccion_Robusta.md`,
`04_diseno/Esquema_Anotacion_v0.2.md` y `04_diseno/Guia_Anotacion.md`.

> **Guías operativas:** `docs/instalacion.md` (qué instalar), `docs/ejecucion.md`
> (cómo ejecutar y reproducir resultados) y `04_diseno/Guia_Anotacion.md`
> (anotación humana detallada). El antiguo `EMPEZAR_AQUI.md` se conserva como
> referencia histórica en `docs/_historico/`.

> **Estado:** paquete del piloto completo y probado con fixtures. El kit de
> inicio —guía rápida, checklist, calibración, asignación de doble anotación y
> prueba de 3 oraciones— está listo. La anotación manual de las 50 oraciones
> todavía no se ha ejecutado; por tanto, no hay cifras de acuerdo reales ni un
> corpus gold v1.0. El segmentador de textos largos está implementado y se ha
> aplicado a «El Principito» (305 ventanas, 1 206 oraciones); esa salida sirve
> para probar el pipeline, no como gold. **El texto del libro y sus derivados no
> se distribuyen en el repositorio** (licencia sin confirmar): solo se versiona
> `06_corpus/principito/README.md`, que explica cómo regenerarlos en local.

---

## 1. Estructura

```text
06_corpus/
├── esquema/
│   ├── spatial-annotation-0.2.json   # JSON Schema 2020-12 ejecutable (operativo)
│   ├── spatial-annotation-0.3.json   # borrador: alcance, rol y mapeabilidad
│   └── ejemplo_v0.3.json             # ejemplo validado del borrador v0.3
├── plantillas/
│   ├── anotacion_vacia.json          # documento mínimo válido
│   ├── ejemplo_relacion.json/.txt    # ejemplo resuelto: entidades y relación
│   ├── ejemplo_ruta.json/.txt        # ejemplo resuelto: ruta y pasos
│   ├── tagsets.json                  # fuente de los 13 tag sets
│   ├── tagsets/*.tsv                 # tag sets importables en INCEpTION
│   ├── configuracion_incepcion.md    # capas, features y flujo de exportación
│   ├── guia_rapida_anotador.md       # versión operativa de la guía
│   └── checklist_anotador.md         # lista de verificación imprimible
├── herramientas/
│   ├── descargar_fuentes.py          # descarga y registro de fuentes
│   ├── extraer_candidatas.py         # pool de oraciones candidatas
│   ├── seleccionar_piloto.py         # selección determinista de las 50
│   ├── generar_tagsets.py            # tagsets.json -> TSV
│   ├── convertir_incepcion.py        # WebAnno TSV 3.3 <-> JSON v0.2
│   ├── validar_anotaciones.py        # JSON Schema + invariantes A000–A026
│   ├── acuerdo.py                    # F1, kappa, rutas y bootstrap
│   ├── asignar_doble_anotacion.py    # selección estratificada del 20 %
│   ├── preparar_prueba_anotacion.py  # paquete de prueba con 3 oraciones
│   ├── verificar_paquete.py          # verificación de extremo a extremo
│   ├── verificar_ejemplos_diseno.py  # coherencia de los ejemplos de diseño
│   ├── corpus_comun.py               # utilidades de la ampliación
│   ├── descargar_ampliacion.py       # descarga de las fuentes pendientes
│   ├── extraer_candidatas_ampliacion.py  # pool de la ampliación
│   ├── asignar_particiones.py        # reparto por grupo de fuga
│   ├── seleccionar_corpus.py         # selección provisional de dev y test
│   ├── priorizar_revision.py         # priorización de la revisión humana
│   ├── verificar_particiones.py      # coherencia de particiones y selección
│   └── segmentar_ventanas.py         # textos largos en ventanas con offsets
├── ampliacion/
│   ├── fuentes.csv                   # registro de 62 fuentes planificadas
│   ├── cuotas.csv                    # cuotas por estrato y partición
│   ├── fuentes/                      # textos descargados o escritos
│   ├── candidatas.jsonl              # pool de oraciones candidatas
│   ├── particiones.csv/.md           # asignación por grupo de fuga
│   └── seleccion/                    # selección provisional, sin anotar
├── piloto/
│   ├── fuentes/                      # textos de dominio público y CC BY-SA
│   ├── fuentes.csv                   # 18 fuentes con licencia y URL
│   ├── candidatas.jsonl              # 763 oraciones candidatas con contexto
│   ├── revision/                     # volcados legibles del pool por género
│   ├── oraciones_piloto.csv/.jsonl   # las 50 oraciones seleccionadas
│   ├── calibracion.csv               # 10 casos C1–C10
│   ├── calibracion_respuestas.csv    # plantilla de respuestas de calibración
│   ├── asignacion_doble_anotacion.*  # qué 10 documentos anota también B
│   ├── prueba_anotacion/             # prueba de flujo con P01, P31 y P41
│   ├── documentos/P01.txt … P50.txt  # un documento = una oración
│   ├── fichas/P01.md … P50.md        # contexto anterior y posterior
│   └── anotaciones/pruebas/          # fixtures del conversor (no son gold)
├── preanotaciones/claude/           # preanotaciones de P01–P06, P31–P38, D001–D024 y D091–D108 (no son gold)
├── demo/
│   ├── cuento_el_mapa_de_tomas.md    # cuento original de 16 oraciones (CC BY 4.0)
│   ├── oraciones_demo.jsonl/.csv     # 16 oraciones + 8 controles negativos
│   └── construir_demo.py             # generación reproducible del cuento y controles
├── principito/                       # local, no versionado (solo README)
└── registros/
    ├── seleccion_piloto.md           # composición y criterios del piloto
    └── change_log.md                 # decisiones y cambios del paquete
```

---

## 2. Flujo de trabajo

### 2.1. Reproducir la selección

```bash
python 06_corpus/herramientas/extraer_candidatas.py
python 06_corpus/herramientas/seleccionar_piloto.py
```

La selección es determinista. S1 y S2 usan índices de `indice_estrato` en
`candidatas.jsonl`; S3 usa prefijos textuales de `fuentes/sintetico_ficcion.txt`;
S4 usa índices del estrato histórico. El detalle está en
`registros/seleccion_piloto.md`.

### 2.2. Preparar INCEpTION

1. Seguir `plantillas/configuracion_incepcion.md`.
2. Importar los 50 documentos como *Plain Text*.
3. Importar los 13 tag sets de `plantillas/tagsets/`.
4. Anotar con `04_diseno/Guia_Anotacion.md`.

### 2.3. Exportar y convertir

Exportar **WebAnno TSV 3.3** desde INCEpTION y convertir a JSON:

```bash
python 06_corpus/herramientas/convertir_incepcion.py tsv-a-json \
  --entrada 06_corpus/piloto/anotaciones/tsv/A \
  --salida 06_corpus/piloto/anotaciones/json/A \
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl \
  --anotador A
```

Para el anotador B, cambia `A` por `B` en las tres rutas y en `--anotador`.

El conversor también funciona en sentido inverso, para generar TSV de prueba o
reimportar anotaciones:

```bash
python 06_corpus/herramientas/convertir_incepcion.py json-a-tsv \
  --entrada 06_corpus/piloto/anotaciones/json/A \
  --salida 06_corpus/piloto/anotaciones/tsv/A \
  --textos 06_corpus/piloto/documentos
```

### 2.4. Validar

```bash
python 06_corpus/herramientas/validar_anotaciones.py \
  --anotaciones 06_corpus/piloto/anotaciones/json/A \
  --textos 06_corpus/piloto/documentos
```

El validador comprueba el JSON Schema y las invariantes A000–A026, salvo A011
(negación no marcada), que requiere revisión manual. Devuelve código 0 si no hay
errores y 1 si hay alguno. `--excluir` permite omitir archivos auxiliares;
`--estricto` convierte las advertencias en errores.

### 2.5. Calcular acuerdo

```bash
python 06_corpus/herramientas/acuerdo.py \
  --a 06_corpus/piloto/anotaciones/json/A \
  --b 06_corpus/piloto/anotaciones/json/B \
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl \
  --json 06_corpus/registros/acuerdo_piloto.json
```

El informe incluye F1 de spans exactos y relajados, kappa de tipo, clase,
mención y predicado, F1 de relaciones, acuerdo de rutas, intervalos bootstrap y
el resultado frente a los umbrales de la guía. Devuelve código 1 si algún umbral
no se cumple.

### 2.6. Kit de inicio y prueba de 3 oraciones

Antes de anotar las 50 oraciones, el anotador dispone de un kit operativo:

| Archivo | Uso |
|---|---|
| `plantillas/guia_rapida_anotador.md` | reglas prácticas, flujo por documento y errores frecuentes |
| `plantillas/checklist_anotador.md` | lista de verificación imprimible |
| `piloto/calibracion.csv` | 10 casos C1–C10 para calibrar criterios |
| `piloto/calibracion_respuestas.csv` | plantilla para registrar las decisiones de A y B |
| `piloto/asignacion_doble_anotacion.md` | qué 10 documentos anota también B |
| `piloto/prueba_anotacion/README.md` | prueba del flujo con P01, P31 y P41 |

La asignación de la doble anotación es determinista y estratificada: 3 documentos
de S1, 3 de S2, 2 de S3 y 2 de S4. Se regenera con:

```bash
python 06_corpus/herramientas/asignar_doble_anotacion.py
```

El paquete de prueba se regenera con:

```bash
python 06_corpus/herramientas/preparar_prueba_anotacion.py
```

**Orden recomendado:** leer la guía rápida → resolver C1–C10 → hacer la prueba de
3 oraciones → corregir la configuración o la guía → anotar las 50. La prueba no
produce gold y sus anotaciones no se mezclan con las reales.

### 2.7. Textos largos: ventanas de oraciones

El pipeline consume una fila por documento. Para un libro completo, una oración
por fila multiplica las llamadas al modelo y rompe la correferencia. El
segmentador agrupa oraciones en ventanas solapadas y conserva los offsets:

```bash
python 06_corpus/herramientas/segmentar_ventanas.py \
  --entrada 06_corpus/principito/fuentes/El_principito_texto_completo.txt \
  --salida-dir 06_corpus/principito \
  --ventana 5 --solape 1 --prefijo PRI --text-id principito \
  --titulo "El Principito" --autor "Antoine de Saint-Exupéry" --anio 1943 \
  --licencia "pendiente de confirmación" --verificar
```

Las ventanas no cruzan capítulos. Cada fila guarda `base_offset`, el recorte
exacto y las oraciones con offsets relativos, de modo que cualquier span del
modelo se proyecta al libro sumando `base_offset`. La salida de «El Principito»
—305 ventanas de 1 206 oraciones, con 0 problemas de verificación— se reproduce
con el comando anterior, pero **el texto, las ventanas y los artefactos derivados
no se versionan**: ver `principito/README.md`. La fusión de entidades entre
ventanas todavía no está implementada.

---

## 3. Convenciones

- **Unidad del piloto:** la oración. Cada `Pxx.txt` contiene una sola oración y
  el contexto se consulta en `fichas/Pxx.md`. Esto evita que la ventana de
  contexto introduzca menciones que no están en el documento.
- **Offsets:** code points Unicode en el JSON; unidades UTF-16 en WebAnno TSV.
  El conversor traduce en ambos sentidos. No se editan offsets a mano.
- **IDs:** `ent_NNN`, `rel_NNN`, `route_NNN`, `step_NNN`. Son únicos dentro del
  documento y no se reutilizan al borrar una anotación.
- **Evidencia:** toda entidad, relación y paso de ruta necesita al menos un span.
  La evidencia de una relación es el predicado con su argumento contiguo, no la
  oración completa.
- **Posición:** `position` queda `null` durante la extracción. El anclaje
  geográfico es una fase posterior y no forma parte del piloto.
- **Relaciones inferidas:** `explicit=false` exige `derived_from` con relaciones
  existentes. El validador lo comprueba.
- **Ficción:** `place_class=fictional` solo se usa cuando el texto da indicios de
  ficción. Un lugar narrativo concreto pero innombrado es `literal`, no `generic`.
- **Licencias:** los textos del piloto son de dominio público o CC BY-SA 4.0; el
  texto sintético es CC BY 4.0. El detalle está en `piloto/fuentes.csv`.

---

## 4. Estado de las pruebas

### 4.1. Verificación automática

```bash
python 06_corpus/herramientas/verificar_paquete.py
python 06_corpus/herramientas/verificar_ejemplos_diseno.py
```

El primer script valida el esquema, las plantillas, el round-trip
JSON→TSV→JSON, el validador y el acuerdo entre el original y el convertido.
Trabaja en un directorio temporal y no modifica el repositorio. Devuelve 0 si
las siete comprobaciones pasan.

El segundo comprueba que el bloque JSON del Anexo A de la propuesta valida
contra el esquema y que sus spans coinciden con el texto; además, verifica que
el ejemplo de evidencia de la sección 7 del esquema apunta al fragmento
declarado y que ninguna evidencia de relación cubre la oración completa. No
modifica los documentos.

### 4.2. Pruebas registradas

| Componente | Prueba | Resultado |
|---|---|---|
| JSON Schema | `Draft202012Validator.check_schema` | OK |
| Plantillas | validación de `ejemplo_relacion` y `ejemplo_ruta` | 0 errores |
| Conversor JSON→TSV→JSON | round-trip semántico | OK salvo `source` y `uncertainty` |
| Conversor con emoji | offsets UTF-16 ↔ code points | OK |
| Spans apilados | dos entidades sobre el mismo span | OK con IDs de desambiguación |
| Validador | documento roto | 19 errores y 2 advertencias, códigos esperados |
| Acuerdo | fixtures A/B de 6 documentos | F1, kappa, rutas y bootstrap OK |
| Acuerdo | entrada CSV y JSONL | OK en ambos formatos |
| Acuerdo | IDs de entidad distintos entre A y B | relaciones y rutas emparejadas por spans |
| Ampliación | asignación por grupo de fuga, determinismo y mínimo de grupos | OK |
| Ampliación | selección, deduplicación, round-robin y tope por texto | OK |
| Ampliación | prioridad `fuerte` + `anclaje=concreto`, relleno y ruido | OK |
| Ampliación | `otro` como último recurso del round-robin | OK |
| Ampliación | priorización de la revisión por motivos léxicos | OK |
| Ampliación | aplicación de la revisión: conservar, excluir y sustituir | OK |
| Ampliación | verificación de particiones, cuotas, hashes y documentos | OK |
| Segmentador | canonicalización, abreviaturas, diálogos y puntos suspensivos | OK |
| Segmentador | bloques, ventanas 5/1, offsets y verificación | OK |
| Segmentador | regresión sobre «El Principito»: 305 ventanas y 1 206 oraciones | OK (se omite si falta el texto local) |
| Visor y auditoría | menciones, cabezas, lugares reales y columna «En el libro» | OK |
| Portero | léxico, decisiones, relaciones, rutas, CLI y no modificación | OK |

La suite `unittest` de `05_implementacion/pruebas/` reúne 277 pruebas, incluidas
las 34 de `test_ampliacion.py`, las 27 de `test_demo.py`, las 27 de
`test_llm.py`, las 33 de `test_segmentador.py`, las 9 de
`test_visualizacion.py` y las 33 de `test_portero.py`. Los fixtures de
`piloto/anotaciones/pruebas/` se conservan como casos de prueba. No son
anotaciones gold ni deben incluirse en el cálculo del acuerdo real.

---

## 5. Limitaciones conocidas

- El conversor asume un `#Text=` por archivo TSV. Los documentos del piloto
  cumplen esta condición; para documentos multi-oración reconstruye el texto con
  espacios de relleno, pero no se usa en el piloto.
- Los spans deben alinearse con tokens. El conversor recorta espacios en los
  extremos y registra una advertencia.
- Si hay varios spans apilados en el mismo token, el conversor usa el primero
  compatible y advierte; los casos ambiguos se revisan a mano.
- Los eventos y la incertidumbre global se editan en el JSON, no en INCEpTION.
- El acuerdo de rutas usa la subsecuencia común más larga sobre `(acción, landmark)`;
  no evalúa la corrección semántica de la ruta, solo su coincidencia.
- El cálculo de spans usa el primer segmento de cada entidad. Las menciones
  discontinuas con varios `spans` se evalúan solo por su primer segmento.
- No se ha ejecutado todavía la anotación manual, así que los umbrales de la
  guía siguen sin validación empírica.
- El segmentador no fusiona entidades entre ventanas solapadas; la misma
  entidad puede aparecer con dos `ent_NNN` distintos. La fusión por `text_id` y
  offsets absolutos queda pendiente.
- Los offsets de «El Principito» solo son válidos contra el texto canónico, no
  contra el archivo original.
- El esquema v0.3 y el portero de admisión son borradores: no se conectan al
  validador A000–A026, al conversor ni al paquete de anotación. La v0.2 sigue
  siendo el contrato operativo.
- El portero resuelve ambigüedades léxicas con reglas y contexto local; los
  casos finos (`tierra`, `muro`, `campo`, `banco`) quedan como `dudoso` y
  requieren adjudicación humana.

---

## 6. Próximos pasos

1. Anotar las 50 oraciones y doble-anotar el 20 % para calcular el acuerdo.
2. Calcular el acuerdo y ajustar la guía si no se alcanzan los umbrales.
3. Adjudicar los desacuerdos y congelar el esquema v1.0.
4. Revisar la selección provisional de 450 oraciones (150 dev + 300 test) en
   `06_corpus/ampliacion/seleccion/revision.csv` y sustituir las que no tengan
   contenido espacial claro.
5. Ejecutar B2 con Gemini sobre las 305 ventanas de «El Principito» para
   completar la comparación de cobertura, validez, estabilidad y concordancia
   sin gold (B0, B1 y B4 ya están ejecutados).
6. Implementar la fusión de entidades entre ventanas solapadas.
7. Ejecutar B0, B1, B2 y B4 contra el gold humano y comparar con intervalos bootstrap.
8. Implementar el ajuste ligero B3 y el grafo Actor–Crítico B5.
9. Ejecutar las ablaciones A1–A7.
10. Implementar M2–M5 para la demostración de extremo a extremo.
