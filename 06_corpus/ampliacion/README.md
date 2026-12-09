# Ampliación del corpus a 500 oraciones

> **Estado:** andamiaje operativo. La selección es **provisional** y no se
> anota hasta cerrar el piloto. El plan completo está en
> `04_diseno/Plan_Ampliacion_Corpus.md`.

---

## 1. Archivos

| Archivo | Contenido |
|---|---|
| `fuentes.csv` | registro de 54 fuentes con licencia, URL, estrato, partición y hash |
| `cuotas.csv` | cuotas por estrato y partición |
| `fuentes/` | textos descargados o escritos para el proyecto |
| `candidatas.jsonl` | pool de oraciones candidatas con contexto, fenómeno, `calidad` y `anclaje` |
| `particiones.csv` | asignación de cada fuente a `dev` o `test` |
| `particiones.md` | informe legible de cobertura y avisos |
| `seleccion/oraciones_ampliacion.csv` / `.jsonl` | 450 oraciones nuevas previstas |
| `seleccion/documentos/` | un archivo de texto por oración |
| `seleccion/fichas/` | contexto anterior y posterior |
| `seleccion/revision.csv` | hoja de revisión manual |
| `seleccion/revision_prioritaria.csv` / `.md` | priorización de la revisión por motivos léxicos |
| `seleccion/seleccion.md` | resumen de la selección |
| `seleccion/corpus_500.csv` | piloto + ampliación en un solo listado |

## 2. Comandos

Desde la raíz del repositorio:

```bash
python -X utf8 06_corpus/herramientas/descargar_ampliacion.py
python -X utf8 06_corpus/herramientas/extraer_candidatas_ampliacion.py
python -X utf8 06_corpus/herramientas/asignar_particiones.py
python -X utf8 06_corpus/herramientas/seleccionar_corpus.py
python -X utf8 06_corpus/herramientas/priorizar_revision.py
python -X utf8 06_corpus/herramientas/aplicar_revision.py --simular
python -X utf8 06_corpus/herramientas/verificar_particiones.py
```

Para descargar una sola fuente:

```bash
python -X utf8 06_corpus/herramientas/descargar_ampliacion.py --solo wiki_nilo
```

Para comprobar el andamiaje con un pool reducido:

```bash
python -X utf8 06_corpus/herramientas/seleccionar_corpus.py --limite 5
```

## 3. Estados de las fuentes

| Estado | Significado |
|---|---|
| `existente` | el archivo está descargado y su hash registrado |
| `pendiente` | la fuente está planificada y todavía no se descargó |
| `por_escribir` | es un texto ficticio propio que debe redactarse |

`descargar_ampliacion.py` omite las fuentes `por_escribir` y actualiza hash,
fecha y estado de las demás. No sobrescribe archivos existentes.

## 4. Decisiones

- **Unidad de fuga:** `grupo_fuga`. Un grupo entero va a una sola partición.
- **Piloto fijo:** las 12 fuentes del piloto quedan en `particion=piloto` y no se
  reutilizan.
- **Determinismo:** la asignación depende del SHA-256 del grupo, no del orden de
  descarga.
- **Cuotas:** S1 150, S2 150, S3 100, S4 100; dev 150 y test 300; doble anotación
  100.
- **Selección:** cuota por estrato y partición, prioridad de candidatas `fuerte`
  con `anclaje=concreto`, deduplicación, round-robin por fenómeno y tope del 30 %
  por texto. Las débiles o sin anclaje solo entran como relleno y se informa.
- **Fenómeno `otro`:** el round-robin solo reparte entre los seis fenómenos
  nombrados; `otro` entra como último recurso y se informa cuántas oraciones
  aportó. La selección actual no contiene `otro`.
- **Ruido:** se descartan referencias bibliográficas, ilustraciones, URL y
  fragmentos casi todo en mayúsculas antes de formar el pool.
- **Carácter provisional:** si el pool no alcanza, se selecciona lo disponible y
  se registra el déficit; no se inventan oraciones.
- **Sin anotación:** la carpeta de selección no contiene archivos de anotación.

## 5. Estado actual (2026-11-15)

| Indicador | Valor |
|---|---:|
| Fuentes registradas | 54 |
| Fuentes existentes | 54 (12 del piloto + 42 nuevas) |
| Fuentes pendientes | 0 |
| Textos S3 escritos | 5 |
| Candidatas del pool (sin piloto) | 8356 |
| Candidatas `fuerte` | 4592 |
| Candidatas `fuerte` con anclaje `concreto` | 2693 |
| Grupos en dev o test | 42 |
| Oraciones seleccionadas | 450 |
| Seleccionadas `fuerte` con anclaje `concreto` | 450 |

Las cuotas están completas: S1 45 dev + 90 test, S2 45 + 90, S3 30 + 60 y S4
30 + 60. Solo se relaja el tope del 30 % en S3/dev, S3/test y S4/dev, porque esas
particiones tienen dos o tres textos. No se usó relleno débil ni sin anclaje. El
round-robin reparte la cuota entre los seis fenómenos nombrados y `otro` queda
como último recurso: la selección final no contiene oraciones `otro`.
`verificar_particiones.py` termina con 7 comprobaciones y 0 errores.

## 6. Próximos pasos

1. Revisar `seleccion/revision.csv`: el filtro léxico no distingue metáforas ni
   apellidos de topónimos. Empezar por las 12 filas de prioridad alta y las 18
   de prioridad media de `seleccion/revision_prioritaria.md`; después recorrer el
   resto. Marcar `anotar`, `excluir` o `sustituir` en la columna `decision` y
   aplicar la revisión con `aplicar_revision.py` (primero con `--simular`). No
   volver a ejecutar `seleccionar_corpus.py` después de revisar: sobrescribe
   `revision.csv` y perdería las decisiones.
2. Confirmar licencias y autoría de las cinco fuentes S3 antes de congelar. Las
   seis fuentes sintéticas ya declaran autoría del proyecto, año y CC BY 4.0 en
   `fuentes.csv`.
3. Congelar la selección solo después de cerrar el piloto y su adjudicación.
