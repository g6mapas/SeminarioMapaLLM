# Plan de ampliación del corpus a 500 oraciones

> **Propósito:** fijar cómo se pasa del piloto de 50 oraciones al corpus de 500,
> con fuentes registradas, particiones sin fuga y una selección trazable.
>
> **Estado:** borrador operativo. La ampliación es **provisional** hasta cerrar
> el piloto, calcular el acuerdo real y adjudicar los desacuerdos. La selección
> de la ampliación **no se anota todavía**.
>
> **Documentos relacionados:** `04_diseno/Propuesta_Extraccion_Robusta.md`
> (§6), `04_diseno/Esquema_Anotacion_v0.2.md`, `04_diseno/Guia_Anotacion.md`,
> `06_corpus/README.md` y `06_corpus/ampliacion/README.md`.

---

## 1. Composición

El corpus final se compone de 500 oraciones: las 50 del piloto más 450 nuevas.

| Estrato | Género | Total | Piloto | Dev | Test | Doble anotación |
|---|---|---:|---:|---:|---:|---:|
| S1 | Geográfico y de viaje (Wikipedia) | 150 | 15 | 45 | 90 | 30 |
| S2 | Literario clásico (dominio público) | 150 | 15 | 45 | 90 | 30 |
| S3 | Ficción inventada (texto propio) | 100 | 10 | 30 | 60 | 20 |
| S4 | Histórico (crónicas y relatos de viaje) | 100 | 10 | 30 | 60 | 20 |
| **Total** | | **500** | **50** | **150** | **300** | **100** |

La proporción 1:2 entre desarrollo y test se mantiene en los cuatro estratos.
La doble anotación del 20 % se asignará de forma estratificada cuando el corpus
esté congelado; no se hereda la asignación del piloto.

## 2. Unidad de fuga y particiones

La unidad de fuga es el **grupo de fuga** (`grupo_fuga`), no la oración. Un grupo
reúne todas las oraciones de una misma obra o artículo; el grupo completo se
asigna a una sola partición.

- Las 12 fuentes del piloto quedan fijas en `particion=piloto` y no se reutilizan
  en desarrollo ni en test.
- Cada fuente nueva pertenece a un único grupo. Si dos tomos de una misma obra se
  usan como fuentes separadas, comparten `grupo_fuga` para que no se repartan
  entre particiones.
- La asignación se hace antes de seleccionar oraciones y se conserva en
  `06_corpus/ampliacion/particiones.csv`.
- La asignación es determinista: depende del SHA-256 del `grupo_fuga`, no del
  orden del registro ni del momento de descarga.
- Se garantizan al menos dos grupos por estrato y partición cuando el estrato
  tiene cuatro grupos o más. Con menos grupos, el mínimo no es exigible y se
  informa.

## 3. Fuentes y licencias

El registro `06_corpus/ampliacion/fuentes.csv` contiene 54 filas: las 12 del
piloto y 42 nuevas. Cada fila declara título, autor, año, género, estrato, marco
de referencia, modo espacial, licencia, URL, ruta, estado, partición y hash.

| Tipo | Estrato | Licencia | Estado esperado |
|---|---|---|---|
| Artículos de Wikipedia en español | S1 | CC BY-SA 4.0 | descarga por API |
| Narrativa de Project Gutenberg | S2 | dominio público | descarga de `pg<id>.txt` |
| Textos ficticios propios | S3 | CC BY 4.0 | redacción para el proyecto |
| Crónicas y relatos de viaje | S4 | dominio público | descarga de `pg<id>.txt` |

Reglas de licencia:

- Las traducciones de Gutenberg se revisan antes de usarlas: el dominio público
  de la obra original no implica que la traducción lo esté.
- Wikipedia exige atribución y compartir igual; la ficha de cada oración
  conserva título, URL y licencia.
- Los textos S3 son propios y no reproducen obras protegidas.
- Una fuente sin licencia verificada no entra en el corpus, aunque el texto esté
  disponible.

## 4. Flujo de trabajo

Todos los comandos se ejecutan desde la raíz del repositorio.

```bash
# 1. Descargar las fuentes pendientes (omite las de estado por_escribir).
python -X utf8 06_corpus/herramientas/descargar_ampliacion.py

# 2. Extraer el pool de candidatas con contexto.
python -X utf8 06_corpus/herramientas/extraer_candidatas_ampliacion.py

# 3. Asignar los grupos de fuga a dev y test.
python -X utf8 06_corpus/herramientas/asignar_particiones.py

# 4. Seleccionar provisionalmente las 450 oraciones nuevas.
python -X utf8 06_corpus/herramientas/seleccionar_corpus.py

# 5. Ordenar la revisión humana y aplicarla cuando esté hecha.
python -X utf8 06_corpus/herramientas/priorizar_revision.py
python -X utf8 06_corpus/herramientas/aplicar_revision.py --simular

# 6. Verificar particiones, cuotas, hashes y documentos.
python -X utf8 06_corpus/herramientas/verificar_particiones.py
```

El paso 3 debe repetirse solo si cambia el registro de fuentes o las cuotas. El
paso 4 es reproducible: con el mismo pool y las mismas particiones produce la
misma selección. El paso 5 no modifica archivos.

## 5. Reglas de selección

1. **Cuota por estrato y partición.** Se selecciona el número exacto de
   `cuotas.csv`; si el pool no alcanza, se selecciona lo disponible y se registra
   el déficit.
2. **Calidad léxica y anclaje.** Cada candidata recibe dos etiquetas
   automáticas: `calidad` (`fuerte` si contiene una relación espacial explícita;
   `debil` si solo activa un patrón ambiguo) y `anclaje` (`concreto` si nombra un
   lugar, un accidente geográfico o un topónimo precedido de preposición;
   `sin_anclaje` en caso contrario). La selección agota primero las fuertes con
   anclaje, después las fuertes sin anclaje, y solo usa las débiles como relleno.
   Las etiquetas son un filtro provisional, no una decisión de anotabilidad.
3. **Deduplicación.** Dos oraciones con el mismo texto normalizado no pueden
   entrar en la selección, ni dentro de una partición ni entre particiones.
4. **Diversidad de fenómenos.** Las candidatas se agrupan por fenómeno
   (`direccion`, `distancia`, `orientacion`, `topologia`, `ruta`,
   `conectividad`, `otro`) y se recorren en round-robin. Así no se concentra la
   selección en un solo tipo de expresión. El round-robin reparte la cuota entre
   los seis fenómenos nombrados; `otro` solo entra como último recurso y se
   informa cuántas oraciones aportó.
5. **Tope por texto.** Ningún texto aporta más del 30 % de la cuota de una
   partición. Si el pool no alcanza, el tope se relaja y se informa.
6. **Longitud y ruido.** Se conservan las candidatas de 15 a 80 palabras. Antes
   de seleccionar se descartan referencias bibliográficas, ilustraciones, URL y
   fragmentos con más de la mitad de las letras en mayúscula.
7. **Contexto.** Cada oración conserva la oración anterior y la siguiente en su
   ficha. El contexto no se anota; solo ayuda a interpretar la deixis.
8. **Sin anotación.** La selección no genera archivos de anotación. El gold se
   produce después, con el esquema y la guía vigentes.

## 6. Verificación

`verificar_particiones.py` comprueba:

- unicidad del grupo de fuga y ausencia de grupos del piloto en dev o test;
- correspondencia entre `fuentes.csv` y `particiones.csv`;
- hashes de los archivos existentes;
- cuotas por estrato y partición (solo el déficit se considera problema);
- mínimo de dos grupos por estrato y partición cuando procede;
- deduplicación de la selección, coherencia de partición y estrato, y valores
  válidos de `calidad` y `anclaje`;
- existencia y contenido de documentos y fichas;
- coherencia de `revision.csv` y de `corpus_500.csv`;
- ausencia de anotaciones en la carpeta de selección.

Los déficits de cuota son avisos mientras falten fuentes. Con `--estricto` se
convierten en errores. Los hashes, los grupos mezclados y los documentos
incoherentes son siempre errores.

La revisión humana se apoya en `priorizar_revision.py`, que no valida nada: lee
`seleccion/revision.csv`, marca con reglas léxicas las oraciones que pueden ser
metáforas, usos figurados o apellidos tomados por topónimos, y escribe
`revision_prioritaria.csv` y `.md`. La prioridad es una ayuda de orden, no una
decisión: la anotabilidad la determina el anotador.

Una vez revisada la hoja, `aplicar_revision.py` traduce las decisiones a la
selección sin reasignar los `doc_id` ya revisados: `pendiente` y `anotar`
conservan la oración, `excluir` la retira y `sustituir` busca un reemplazo del
mismo estrato y partición, primero con el mismo fenómeno. Los reemplazos evitan
las candidatas de prioridad alta y reciben un `doc_id` nuevo al final de su
partición; si no hay reemplazo, se informa del déficit. El comando admite
`--simular` para revisar el resultado antes de escribir.

## 7. Estado actual (2026-11-15)

| Indicador | Valor |
|---|---:|
| Fuentes registradas | 54 |
| Fuentes del piloto | 12 |
| Fuentes nuevas existentes | 42 |
| Fuentes pendientes de descarga | 0 |
| Textos S3 escritos | 5 |
| Candidatas del pool (sin piloto) | 8356 |
| Candidatas `fuerte` | 4592 |
| Candidatas `fuerte` con anclaje `concreto` | 2693 |
| Grupos asignados a dev o test | 42 |
| Oraciones seleccionadas (provisional) | 450 |
| Seleccionadas `fuerte` con anclaje `concreto` | 450 |
| Déficit de cuota | 0 |

El pool se reparte en S1 861, S2 4609, S3 139 y S4 2747 candidatas. Las 450
oraciones seleccionadas cubren las cuotas exactas (S1 45 dev + 90 test, S2 45 +
90, S3 30 + 60, S4 30 + 60). Las tres únicas relajaciones del tope por texto se
deben a que S3/dev, S3/test y S4/dev tienen dos o tres textos; no hay relleno con
candidatas débiles ni sin anclaje.

La selección sigue siendo provisional: el anclaje léxico no distingue usos
metafóricos («frente a la muerte», «lejos de prevenir») ni separa topónimos de
apellidos. Esa revisión es humana y se hace en `revision.csv` antes de congelar.
`priorizar_revision.py` reduce el trabajo: de las 450 oraciones, 12 quedan en
prioridad alta, 18 en media y 420 sin marcar.

## 8. Riesgos y contingencias

| Riesgo | Efecto | Contingencia |
|---|---|---|
| Gutenberg no responde o tarda | menos fuentes S2/S4 | reintentar por lotes y sustituir por otra obra del mismo género |
| Traducción con licencia dudosa | fuente no utilizable | buscar edición en dominio público o descartar la obra |
| Artículos de Wikipedia demasiado cortos | pool S1 insuficiente | añadir artículos de geografía regional y de rutas |
| Textos S3 insuficientes | déficit en S3 | escribir cinco pasajes nuevos con rutas, topología y deixis |
| Una sola fuente domina una partición | sesgo de estilo | tope por texto y round-robin por fenómeno |
| Fuga entre dev y test | métricas infladas | asignación por `grupo_fuga` y verificación automática |

## 9. Criterios para congelar el corpus v1.0

El corpus se congela cuando se cumplen todas estas condiciones:

1. Las 500 oraciones están seleccionadas y revisadas en `revision.csv`.
2. Las cuotas por estrato y partición se cumplen sin déficit.
3. `verificar_particiones.py` termina con 0 errores.
4. No hay oraciones duplicadas entre particiones ni grupos compartidos.
5. Las licencias de todas las fuentes están verificadas.
6. El piloto está cerrado, con acuerdo calculado y desacuerdos adjudicados.
7. La doble anotación del 20 % está asignada de forma estratificada.
8. El esquema v1.0 y la guía están congelados antes de anotar la ampliación.

Hasta entonces, la selección es una hipótesis de trabajo y no el corpus de
evaluación.

## 10. Relación con el piloto y el informe

La ampliación no reemplaza al piloto: lo extiende. El piloto sigue siendo la
prueba de fontanería y el primer gold. La ampliación aporta volumen y variedad
para comparar baselines con intervalos de confianza.

El informe de avance no se reescribe hasta que el alcance revisado esté aprobado.
Este plan no altera esa condición; solo deja preparado el trabajo que puede
ejecutarse sin anotadores humanos.
