# Change log del corpus

Registro de decisiones, cambios y pruebas del paquete de anotación. Las entradas
se ordenan de la más antigua a la más reciente. Cada entrada indica qué se
decidió, por qué y qué archivos quedaron afectados.

---

## 2026-11-10 — Reorientación del proyecto

**Decisión.** La extracción de información espacial pasa a ser el núcleo del
trabajo. El motor determinista, el solver y la visualización se conservan como
demostración mínima de extremo a extremo, no como objetivo principal.

**Motivo.** La revisión del avance mostró que el esfuerzo estaba concentrado en
la representación y el razonamiento, mientras que la extracción —el paso del que
depende todo lo demás— carecía de corpus, protocolo y métricas.

**Archivos.** `04_diseno/Propuesta_Extraccion_Robusta.md`,
`00_Contexto_y_alcance.md`, `04_diseno/README.md`, `05_implementacion/README.md`.

---

## 2026-11-10 — Esquema de anotación v0.2

**Decisión.** Adoptar un esquema con evidencia obligatoria, polaridad,
modalidad, deixis, genericidad, relaciones n-arias y `position` nula durante la
extracción. La versión ejecutable es
`06_corpus/esquema/spatial-annotation-0.2.json` (JSON Schema 2020-12).

**Motivo.** El esquema anterior no distinguía entre mención literal, deíctica,
asociativa y genérica, ni entre relación afirmada, negada e hipotética. Sin esas
distinciones, la evaluación confunde errores de extracción con decisiones de
interpretación.

**Archivos.** `04_diseno/Esquema_Anotacion_v0.2.md`,
`06_corpus/esquema/spatial-annotation-0.2.json`.

---

## 2026-11-10 — Unidad de anotación del piloto

**Decisión.** La unidad es la oración. Cada documento del piloto es una sola
oración (`P01.txt` … `P50.txt`) y el contexto anterior y posterior se entrega en
fichas separadas (`fichas/Pxx.md`).

**Motivo.** Anotar documentos completos multiplica el coste y mezcla menciones
de oraciones distintas. Separar el contexto permite juzgar la deixis sin
introducir menciones que no pertenecen al documento anotado.

**Archivos.** `06_corpus/piloto/documentos/`, `06_corpus/piloto/fichas/`,
`06_corpus/plantillas/configuracion_incepcion.md`.

---

## 2026-11-10 — Fuentes y licencias del piloto

**Decisión.** Usar textos de dominio público (Quijote, Bernal Díaz, Cabeza de
Vaca), artículos de Wikipedia en español con CC BY-SA 4.0 y un texto ficticio
propio con CC BY 4.0.

**Motivo.** El corpus debe poder distribuirse con las anotaciones. Las crónicas
de Indias aportan español histórico y variación ortográfica; Wikipedia aporta
geografía descriptiva; el texto sintético cubre ficción con lugares inventados.

**Archivos.** `06_corpus/piloto/fuentes/`, `06_corpus/piloto/fuentes.csv`,
`06_corpus/piloto/oraciones_piloto.csv`.

---

## 2026-11-10 — Selección determinista del piloto

**Decisión.** Seleccionar 50 oraciones: 15 S1 (Wikipedia), 15 S2 (Quijote),
10 S3 (ficción propia) y 10 S4 (crónicas). S1, S2 y S4 se seleccionan por
`indice_estrato`; S3 se selecciona por prefijos textuales de
`sintetico_ficcion.txt`.

**Motivo.** Los índices hacen reproducible la selección. En S3 los índices del
pool no eran estables porque el texto sintético se procesa aparte; los prefijos
textuales sí lo son.

**Archivos.** `06_corpus/herramientas/seleccionar_piloto.py`,
`06_corpus/piloto/oraciones_piloto.csv`, `06_corpus/registros/seleccion_piloto.md`.

---

## 2026-11-10 — Offsets en code points y UTF-16

**Decisión.** El JSON usa offsets en code points Unicode. WebAnno TSV 3.3 usa
unidades UTF-16. El conversor traduce en ambos sentidos.

**Motivo.** Python indexa cadenas por code points; Java —y por tanto INCEpTION—
indexa por unidades UTF-16. Sin traducción, cualquier carácter fuera del plano
básico desplaza todos los spans siguientes.

**Archivos.** `06_corpus/herramientas/convertir_incepcion.py`,
`06_corpus/plantillas/configuracion_incepcion.md`.

**Prueba.** Round-trip con un emoji al inicio del texto: offsets correctos en
ambos sentidos.

---

## 2026-11-10 — Capas de relación y orientación

**Decisión.** Las relaciones se modelan como capas independientes
(`role_source`, `role_target`, `role_target_2`, `has_step`, `step_landmark`,
`step_path`) y el conversor detecta si la fila contiene el origen o el destino,
en lugar de asumir una orientación fija.

**Motivo.** La documentación de WebAnno TSV no garantiza que la relación se
escriba siempre en la fila del destino. Un conversor que asume una sola
orientación pierde relaciones cuando INCEpTION exporta la otra.

**Archivos.** `06_corpus/herramientas/convertir_incepcion.py`,
`06_corpus/plantillas/configuracion_incepcion.md`.

**Prueba.** Round-trip semántico de `ejemplo_relacion` y `ejemplo_ruta`: solo
difieren `source` (no provisto en la plantilla) y `uncertainty` (no anotada en
INCEpTION).

---

## 2026-11-10 — Spans apilados y multitoken

**Decisión.** Asignar ID de desambiguación a los spans multitoken y a los
apilados. El conversor agrupa por ID y conserva el orden real de columnas del
TSV, incluida la posición de `BT_`.

**Motivo.** Dos entidades pueden cubrir exactamente el mismo span (por ejemplo,
`Nueva España` como GPE y como REGION). Sin ID, el conversor las fusionaría o
perdería una.

**Archivos.** `06_corpus/herramientas/convertir_incepcion.py`.

**Prueba.** Dos entidades sobre el mismo span: round-trip correcto con IDs
`[1]` y `[2]`.

---

## 2026-11-10 — Validación e invariantes A000–A025

**Decisión.** El validador comprueba el JSON Schema y las invariantes A000–A025,
salvo A011 (negación no marcada), que requiere revisión semántica. Se añadió
`--excluir` para omitir archivos auxiliares y se documentaron los códigos en el
Anexo B de la guía y en la sección 10 del esquema.

**Motivo.** El esquema por sí solo no detecta referencias colgantes, IDs
duplicados, evidencia desalineada, rutas incoherentes ni relaciones reflexivas.
Estas comprobaciones son deterministas y no dependen de un LLM.

**Archivos.** `06_corpus/herramientas/validar_anotaciones.py`,
`04_diseno/Guia_Anotacion.md`.

**Prueba.** Documento roto con 19 errores y 2 advertencias: se activaron A000,
A004, A006, A007, A008, A009, A012, A013, A014, A015, A017, A018, A019, A020,
A022 y A025.

---

## 2026-11-10 — Acuerdo interanotador

**Decisión.** Calcular F1 de spans exactos y relajados, kappa de tipo, clase,
mención y predicado, F1 de relaciones, acuerdo de rutas por subsecuencia común
más larga e intervalos bootstrap por documento. Las rutas sin pareja cuentan
como desacuerdo total. El script devuelve código 1 si no se alcanza algún umbral
de la guía.

**Motivo.** El acuerdo no puede medirse solo con exactitud de spans: dos
anotadores pueden coincidir en la mención y discrepar en el tipo, o coincidir en
la relación y discrepar en el predicado. Las rutas no emparejadas no deben
desaparecer del denominador. Las relaciones y los landmarks de las rutas se
comparan en el espacio de entidades emparejadas, no por ID, para tolerar
numeraciones distintas entre anotadores.

**Archivos.** `06_corpus/herramientas/acuerdo.py`,
`04_diseno/Guia_Anotacion.md` §13.

**Prueba.** Fixtures A/B de 6 documentos con spans exactos y parciales,
relaciones coincidentes y discrepantes, una ruta con acción distinta, un
documento vacío en B y un documento vacío en ambos. Resultados: F1 exacto 0,737,
F1 relajado 0,842, kappa tipo 0,814, kappa clase 0,771, kappa predicado 0,333,
similitud de rutas 0,500. El bootstrap y el desglose por estrato funcionan con
entradas JSONL y CSV.

---

## 2026-11-10 — Decisión sobre `generic` y `literal`

**Decisión.** `generic` se reserva para clases sin referente específico en el
discurso. Un lugar narrativo concreto pero innombrado es `literal`.

**Motivo.** La distinción afecta a la evaluación: `generic` no debe exigir
anclaje geográfico, mientras que un lugar concreto sin nombre sí puede requerir
una entidad implícita. Mezclar ambos casos infla el acuerdo y oculta errores.

**Archivos.** `04_diseno/Guia_Anotacion.md`,
`04_diseno/Esquema_Anotacion_v0.2.md`.

---

## 2026-11-10 — Plantillas y fixtures

**Decisión.** Mantener `ejemplo_relacion` y `ejemplo_ruta` como casos de prueba
del validador y del conversor. `anotacion_vacia.json` usa `doc_id=plantilla`
para no confundirse con un documento del piloto.

**Motivo.** Los ejemplos permiten verificar el esquema y el round-trip sin
depender de anotaciones reales. Los fixtures del conversor se conservan en
`piloto/anotaciones/pruebas/` y se excluyen del acuerdo real.

**Archivos.** `06_corpus/plantillas/`, `06_corpus/piloto/anotaciones/pruebas/`.

---

## 2026-11-10 — Verificación de extremo a extremo

**Decisión.** Añadir `verificar_paquete.py`, que valida el esquema, las
plantillas, el round-trip JSON→TSV→JSON, el validador y el acuerdo entre el
original y el convertido en un solo comando.

**Motivo.** Las pruebas estaban repartidas en comandos manuales. Un script único
reduce el riesgo de dar por bueno un paquete que ya no se reproduce y deja una
puerta de entrada clara para futuras modificaciones del esquema o del conversor.

**Archivos.** `06_corpus/herramientas/verificar_paquete.py`,
`06_corpus/README.md`.

**Prueba.** Siete comprobaciones, cero fallos.

---

## 2026-11-10 — Arnés de evaluación

**Decisión.** Implementar un arnés que compara un directorio gold con un
directorio de predicciones y produce un informe JSON y otro Markdown. Calcula
spans exactos y relajados, tipos, clase de lugar, tipo de mención, relaciones
laxas y estrictas, rutas, EGR, EM y SVR, con agregación micro y macro, desglose
por estrato e intervalos bootstrap por documento.

**Motivo.** Sin un arnés único, cada baseline se evaluaría con criterios
distintos y los resultados no serían comparables. El remuestreo por documento
—no por elemento— respeta la unidad independiente del corpus y evita intervalos
demasiado estrechos. Las relaciones y los landmarks se comparan en el espacio de
entidades emparejadas por span, no por ID, para tolerar numeraciones distintas.

**Archivos.** `05_implementacion/evaluacion/metricas.py`,
`05_implementacion/evaluacion/bootstrap.py`,
`05_implementacion/evaluacion/evaluar.py`.

**Prueba.** B0 contra sí mismo sobre las 50 oraciones del piloto: F1 = 1,000 en
todas las métricas, EGR = 1,000, EM = 1,000, SVR = 1,000. La prueba demuestra
que el arnés es coherente, no que B0 sea correcto.

---

## 2026-11-10 — Baseline B0

**Decisión.** Implementar B0 con reglas deterministas, un gazetteer curado de
112 lugares reales e históricos y patrones léxicos de entidades, relaciones y
rutas. El gazetteer excluye los lugares ficticios propios del corpus para no
inflar artificialmente el baseline.

**Motivo.** B0 fija la cota inferior del protocolo y permite medir cuánto aporta
un extractor aprendido. Un baseline que conociera los topónimos inventados del
corpus obtendría una ventaja artificial y dejaría de ser una referencia honesta.

**Archivos.** `05_implementacion/baselines/b0_reglas.py`,
`05_implementacion/baselines/gazetteer.json`,
`05_implementacion/baselines/comun.py`.

**Prueba.** 50 oraciones: 111 entidades, 16 relaciones y 23 rutas; 0 documentos
inválidos. El validador de invariantes informa 50 documentos correctos y 0
errores.

---

## 2026-11-10 — Coherencia de origen y destino en B0

**Decisión.** Declarar `origin` solo cuando el primer paso es `depart` y
`destination` solo cuando el último paso es `arrive`. Si la ruta continúa tras
una llegada, el extremo queda nulo.

**Motivo.** La invariante A016 exige que `origin` coincida con el primer paso y
`destination` con el último. La lógica anterior tomaba el último `arrive` aunque
hubiera pasos posteriores, lo que producía un destino incoherente en rutas como
«llegó a un camino y siguió el sendero».

**Archivos.** `05_implementacion/baselines/b0_reglas.py`,
`05_implementacion/pruebas/test_b0.py`.

**Prueba.** P18 pasa de 1 error a 0; el piloto completo queda en 50 OK. Se añade
una prueba específica para rutas que continúan después de llegar.

---

## 2026-11-10 — Baselines B1 y B2

**Decisión.** Implementar B1 (zero-shot) y B2 (few-shot) con un cliente LLM
abstracto que admite OpenAI-compatible, Ollama y un guion offline, caché
persistente por hash de mensajes, reanudación, guardado de respuestas crudas y
normalización estricta de payloads.

**Motivo.** Los baselines deben poder ejecutarse sin red y sin credenciales para
probar el flujo completo, y con un modelo real cuando haya acceso. La caché
reduce costo y ruido entre ejecuciones. La normalización estricta registra los
descartes en lugar de aceptar silenciosamente payloads mal formados.

**Archivos.** `05_implementacion/baselines/llm/cliente.py`,
`05_implementacion/baselines/llm/prompts.py`,
`05_implementacion/baselines/llm/ejemplos_fewshot.json`,
`05_implementacion/baselines/llm/runner.py`,
`05_implementacion/baselines/comun.py`.

**Prueba.** Runner con cliente guion: escritura de documentos, sidecar de
validación, respuestas crudas, reanudación y registro de errores. Los cinco
ejemplos few-shot validan contra el esquema y sus offsets caben en el texto.

---

## 2026-11-10 — Suite de pruebas del arnés y los baselines

**Decisión.** Añadir una suite `unittest` con fixtures sintéticos que cubre
métricas, bootstrap, utilidades compartidas, B0, clientes LLM, prompts, runner y
CLI de evaluación. No se usa `pytest` ni `requests` porque no están instalados.

**Motivo.** El arnés y los baselines son infraestructura de medida: un fallo
silencioso en el emparejamiento o en la normalización alteraría todos los
resultados posteriores. Las pruebas fijan el comportamiento sin depender de las
anotaciones humanas ni de la red.

**Archivos.** `05_implementacion/pruebas/`.

**Prueba.** `Ran 100 tests ... OK`, código de salida 0.

---

## 2026-11-12 — Integración de B1/B2 sobre el piloto

**Prueba.** Se ejecutaron B1 (zero-shot) y B2 (few-shot) sobre las 50 oraciones
del piloto con un guion offline construido a partir de las salidas de B0. Ambos
modos procesaron 50 documentos, con 0 inválidos y 0 errores; el validador de
invariantes informó 50 documentos correctos y la comparación frente a B0 dio
F1 = 1,000 en todas las métricas.

**Motivo.** Verificar el flujo completo del runner —prompts, cliente, caché,
normalización, escritura, sidecar y reanudación— a escala del piloto antes de
gastar llamadas a un modelo real. La prueba demuestra que la infraestructura es
coherente; no mide la calidad de un extractor aprendido.

**Alcance.** No hay credenciales de API ni servidor Ollama disponibles en el
entorno, por lo que la ejecución con un modelo real queda pendiente. Los
artefactos de la prueba se generaron en un directorio temporal y se eliminaron;
no se añadieron salidas al repositorio.

---

## 2026-11-12 — Baseline B4: pipeline lineal con validadores deterministas

**Decisión.** Implementar el Hito A de la propuesta como baseline B4:
`preprocesar → extraer → validar esquema → reparar → validar reglas →
finalizar`, sin bucle de crítica. Se mantiene la numeración canónica de la
propuesta, donde B3 corresponde a LoRA/QLoRA.

**Componentes.** `baselines/b4_lineal.py` reutiliza el cliente y los prompts de
B1/B2, detecta candidatos del gazetteer y los inyecta como notas orientativas,
normaliza el payload, aplica reparaciones conservadoras y valida reglas. El
sidecar `_reglas.json` registra por documento el estado, los problemas con
código y ruta, y las reparaciones. Códigos: E001–E005 (spans, IDs y entidades
asociativas), R001–R008 (referencias, reflexividad, duplicados, evidencia,
ciclos, distancias, `between` e inferidas) y P001–P008 (rutas, pasos, extremos
y actor).

**Reparaciones.** Solo se corrigen casos sin ambigüedad: se eliminan relaciones
reflexivas y duplicadas, y se ajustan `origin`/`destination` a los extremos de
la ruta cuando el primer paso es `depart` y el último `arrive`. Los ciclos se
conservan como advertencia R005 y no se reparan. Las reparaciones y los
candidatos se pueden desactivar con `--sin-reparaciones` y `--sin-candidatos`
para las ablaciones.

**Prueba.** 18 pruebas nuevas (`pruebas/test_b4.py`); la suite completa pasa a
118 pruebas, todas correctas. En la prueba de extremo a extremo con un guion
derivado de B0, B4 procesó las 50 oraciones con 0 inválidos y 0 errores, y
reprodujo los 111/16/23 elementos de B0. Al inyectar 50 incoherencias reparables
(12 rutas con extremos invertidos, 13 relaciones duplicadas y 13 reflexivas), B4
aplicó 50 reparaciones y volvió a F1 = 1,000 frente a B0; sin reparaciones,
detectó 15 documentos inconsistentes y la F1 de relaciones bajó a 0,552. La
prueba verifica el flujo, no la calidad con un modelo real.

**Archivos.** `05_implementacion/baselines/b4_lineal.py`,
`05_implementacion/baselines/llm/prompts.py`,
`05_implementacion/pruebas/test_b4.py`, `05_implementacion/README.md`.

---

## 2026-11-12 — Kit de inicio y prueba de anotación

**Decisión.** Cerrar un kit operativo para que los anotadores puedan empezar sin
releer la guía completa ni improvisar la configuración. El kit incluye una guía
rápida, una lista de verificación, una plantilla de calibración, la asignación
determinista de la doble anotación y un paquete de prueba con tres oraciones.

**Componentes.** `06_corpus/plantillas/guia_rapida_anotador.md` resume el flujo
por documento, las reglas de decisión, la evidencia, los errores frecuentes y los
comandos de conversión y validación. `checklist_anotador.md` es la versión
imprimible. `calibracion_respuestas.csv` registra las decisiones de A y B sobre
los diez casos C1–C10. `asignar_doble_anotacion.py` selecciona 10 de 50
documentos (20 %) de forma estratificada y equiespaciada: 3 de S1, 3 de S2, 2 de
S3 y 2 de S4. `preparar_prueba_anotacion.py` genera el paquete de prueba con P01
(S1), P31 (S3) y P41 (S4), copia documentos y fichas, y crea las carpetas de
anotación.

**Prueba.** La asignación produjo P03, P08, P13, P18, P23, P28, P33, P38, P43 y
P48. El paquete de prueba se generó con tres documentos y sus metadatos; las
carpetas de TSV y JSON quedaron vacías, sin anotaciones ficticias. La prueba
manual de INCEpTION queda pendiente de ejecución por los anotadores; el README
de `piloto/prueba_anotacion/` define los criterios de aceptación.

**Corrección.** La sección 15 de `Guia_Anotacion.md` apuntaba a un comando
inexistente (`python -m src.annotation.validate`). Se reemplazó por el flujo real
—exportar WebAnno TSV 3.3, convertir con `convertir_incepcion.py` y validar con
`validar_anotaciones.py`— y se añadió un enlace a la guía rápida.

**Archivos.** `06_corpus/plantillas/guia_rapida_anotador.md`,
`06_corpus/plantillas/checklist_anotador.md`,
`06_corpus/piloto/calibracion_respuestas.csv`,
`06_corpus/piloto/asignacion_doble_anotacion.csv`,
`06_corpus/piloto/asignacion_doble_anotacion.md`,
`06_corpus/piloto/prueba_anotacion/`,
`06_corpus/herramientas/asignar_doble_anotacion.py`,
`06_corpus/herramientas/preparar_prueba_anotacion.py`,
`04_diseno/Guia_Anotacion.md`, `06_corpus/README.md`.

---

## 2026-11-12 — Convención de spans y ajuste de B0

**Decisión.** Fijar una única convención de span de entidad antes de la
anotación: se incluye el determinante cuando es una palabra independiente («el
castillo», «la laguna Galletué») y nunca la preposición. Si el artículo va
fusionado con la preposición («del», «al»), el span empieza en el sustantivo:
«al norte del río» → «río». La convención coincide con el ejemplo resuelto
`ejemplo_relacion.json` y con la regla «sin preposición» de la guía.

**Motivo.** El prompt del LLM decía «del río» y B0 producía spans con «del» y
«al», mientras que el ejemplo validado usaba «río». Esa divergencia habría
producido desacuerdos artificiales entre anotadores y entre el gold y los
baselines.

**Cambios.** `prompts.py` (regla 2), `Guia_Anotacion.md` §8.1, la guía rápida y
la checklist se alinearon con la convención. En B0 se excluyen «del» y «al» del
span, la expansión izquierda ya no atraviesa preposiciones ni conjunciones
(«del sur de Chile» → «Chile»; «… hasta la cordillera» no se absorbe) y
`PATRON_NOMBRE` admite nombres de varias palabras («San Rosendo»). También se
corrigió `_despues` para no reutilizar una entidad anterior al predicado en
relaciones como `between`, y `targets` ya no repite el `target` principal
(invariante A023).

**Resultado.** B0 sobre las 50 oraciones: 109 entidades, 18 relaciones y 23
rutas; 50/50 documentos válidos, 0 errores y 0 advertencias; autoevaluación con
F1 = 1,000. La prueba de fontanería de B4 con un guion regenerado desde B0
reproduce 109/18/23 y F1 = 1,000. Los conteos anteriores (111/16/23)
corresponden a la versión previa del baseline y quedan como registro histórico.

**Archivos.** `05_implementacion/baselines/b0_reglas.py`,
`05_implementacion/baselines/llm/prompts.py`,
`05_implementacion/pruebas/test_b0.py`, `05_implementacion/README.md`,
`04_diseno/Guia_Anotacion.md`,
`06_corpus/plantillas/guia_rapida_anotador.md`,
`06_corpus/plantillas/checklist_anotador.md`,
`06_corpus/piloto/prueba_anotacion/README.md`.

---

## 2026-11-12 — Alineación de los documentos de diseño

**Decisión.** Alinear el ejemplo del Anexo A de la propuesta y la sección de
evidencia del esquema con la convención de spans y la regla de evidencia mínima
ya fijadas en la guía y en el prompt.

**Cambios.** En el Anexo A, los spans de entidad incluyen el determinante («El
castillo», «un bosque», «una aldea») y excluyen la preposición fusionada («del
río» → «río»); `surface_forms` ya no contiene «del río»; las evidencias de
`rel_001` y `rel_002` se reducen al predicado con su argumento contiguo («al
norte del río», «Al este del castillo»), no a la oración completa; y las
entidades usan `place_class = unknown` con una nota, porque el texto no ofrece
indicios de ficción. En `Esquema_Anotacion_v0.2.md` §3 se añadió la convención de
spans y en §7 se ajustó el ejemplo a la evidencia mínima (`19–35`); además, se
explicitaron la exclusión del artículo fusionado y la preferencia por la cláusula
mínima frente a la oración completa. La propuesta §5.1 y §5.2 ahora declara la
convención de offsets en code points y la convención de spans. La guía §8.1
alineó el ejemplo de evidencia de relación con esa misma regla.
En `04_diseno/README.md` se añadió una nota que distingue los ejemplos históricos
de la v0.1 de la forma vigente de la v0.2.

**Verificación.** El bloque JSON del Anexo A valida contra
`spatial-annotation-0.2.json` con 0 errores, sus offsets coinciden con el texto y
el validador de invariantes lo acepta (`1 documento, 1 OK, 0 errores, 0
advertencias`).

**Archivos.** `04_diseno/Propuesta_Extraccion_Robusta.md`,
`04_diseno/Esquema_Anotacion_v0.2.md`, `04_diseno/README.md`.

---

## 2026-11-13 — Ejemplo resuelto y material del anotador alineados

**Decisión.** Llevar la regla de evidencia mínima al ejemplo resuelto y al
material operativo del anotador, para que ningún documento del kit muestre una
evidencia de relación distinta de la convención vigente.

**Cambios.** En `06_corpus/plantillas/ejemplo_relacion.json` la evidencia de
`rel_001` pasa de la oración completa (`0–36`, «El castillo estaba al norte del
río.») al predicado con su argumento contiguo (`19–35`, «al norte del río»). El
fixture equivalente de `06_corpus/piloto/anotaciones/pruebas/` se actualizó y su
TSV se regeneró con el conversor. En la guía rápida, la checklist, la
configuración de INCEpTION, el README del corpus y el protocolo de la prueba de
anotación, la fórmula «la evidencia es el predicado» se precisó como «el
predicado con su argumento contiguo», que es la regla de la guía §8.1 y del
esquema §7.

**Motivo.** El ejemplo resuelto se presenta al anotador como referencia; si
mostraba la oración completa, contradecía la guía y podía inducir anotaciones
inconsistentes en la prueba de calibración.

**Verificación.** El ejemplo actualizado conserva offsets coherentes con el
texto, valida contra el esquema y contra el validador de invariantes, y el
round-trip JSON → TSV → JSON es exacto. `verificar_paquete.py` sigue en 7
comprobaciones con 0 fallos. Para que la alineación no dependa de una revisión
manual, se añadió `verificar_ejemplos_diseno.py`, que valida el bloque del
Anexo A, comprueba sus offsets y rechaza una evidencia de relación que cubra la
oración completa (3 comprobaciones, 0 fallos).

**Archivos.** `06_corpus/plantillas/ejemplo_relacion.json`,
`06_corpus/piloto/anotaciones/pruebas/json/ejemplo_relacion.json`,
`06_corpus/piloto/anotaciones/pruebas/tsv/ejemplo_relacion.tsv`,
`06_corpus/plantillas/guia_rapida_anotador.md`,
`06_corpus/plantillas/checklist_anotador.md`,
`06_corpus/plantillas/configuracion_incepcion.md`, `06_corpus/README.md`,
`06_corpus/herramientas/verificar_ejemplos_diseno.py`,
`06_corpus/piloto/prueba_anotacion/README.md`.

---

## 2026-11-13 — Andamiaje de la ampliación a 500 oraciones

**Decisión.** Preparar la ampliación con un flujo determinista de registro de
fuentes, extracción de candidatas, asignación de particiones por grupo de fuga,
selección provisional y verificación, sin anotar todavía.

**Motivo.** El piloto de 50 oraciones no alcanza para comparar baselines con
intervalos de confianza ni para cubrir los cuatro estratos con volumen
suficiente. La ampliación necesitaba una base reproducible antes de depender de
anotadores humanos.

**Cambios.**

- `06_corpus/ampliacion/fuentes.csv` registra 54 fuentes: 12 del piloto, 37
  pendientes de descarga y 5 textos S3 por escribir. Se añadieron
  `marco_referencia` y `modo_espacial` para que la selección herede los metadatos
  de anotación.
- `06_corpus/ampliacion/cuotas.csv` fija las cuotas por estrato y partición.
- `corpus_comun.py` concentra lectura de CSV/JSONL, hashes, cuotas,
  clasificación de fenómenos y un patrón espacial ampliado. Se conservó
  `SPATIAL` intacto para no alterar la selección fija del piloto.
- `descargar_ampliacion.py` descarga Gutenberg y Wikipedia, actualiza hash y
  fecha, y omite los textos por escribir.
- `extraer_candidatas_ampliacion.py` genera el pool con contexto y fenómeno.
- `asignar_particiones.py` reparte los grupos de fuga entre dev y test con
  cuotas, tolerancia y mínimo de dos grupos cuando el estrato lo permite.
- `seleccionar_corpus.py` selecciona las 450 oraciones nuevas con deduplicación,
  round-robin por fenómeno y tope por texto; escribe documentos, fichas,
  `revision.csv`, `seleccion.md` y `corpus_500.csv`.
- `verificar_particiones.py` comprueba unicidad de grupo, cuotas, hashes,
  deduplicación y coherencia de documentos y fichas.
- `05_implementacion/pruebas/test_ampliacion.py` añade 13 pruebas con fixtures
  temporales.

**Verificación.** El pool tiene 1068 candidatas (S1 452, S2 475, S3 9, S4 132).
La asignación cubre 42 grupos; la selección provisional alcanza 55 oraciones de
S1/test porque solo `wiki_nilo` está descargada entre las fuentes nuevas.
`verificar_particiones.py` termina con 7 comprobaciones y 0 errores; los déficits
de cuota quedan como avisos. La suite completa pasa de 121 a 134 pruebas, todas
correctas.

**Archivos.** `04_diseno/Plan_Ampliacion_Corpus.md`,
`06_corpus/ampliacion/README.md`, `06_corpus/ampliacion/fuentes.csv`,
`06_corpus/ampliacion/cuotas.csv`, `06_corpus/ampliacion/particiones.csv/.md`,
`06_corpus/ampliacion/candidatas.jsonl`, `06_corpus/ampliacion/seleccion/`,
`06_corpus/herramientas/corpus_comun.py`,
`06_corpus/herramientas/descargar_ampliacion.py`,
`06_corpus/herramientas/extraer_candidatas_ampliacion.py`,
`06_corpus/herramientas/asignar_particiones.py`,
`06_corpus/herramientas/seleccionar_corpus.py`,
`06_corpus/herramientas/verificar_particiones.py`,
`05_implementacion/pruebas/test_ampliacion.py`, `06_corpus/README.md`.

---

## 2026-11-14 — Calidad y anclaje en la selección de la ampliación

**Decisión.** La extracción de candidatas etiqueta cada oración con `calidad`
(`fuerte`/`debil`) y `anclaje` (`concreto`/`sin_anclaje`). La selección agota
primero las fuertes con anclaje concreto, después las fuertes sin anclaje y solo
usa las débiles como relleno. Las etiquetas son un filtro provisional, no una
decisión de anotabilidad.

**Motivo.** El filtro espacial amplio dejaba pasar metáforas («frente a la
muerte»), usos sociales («lejos de prevenir») y referencias bibliográficas. Con
la prioridad por calidad y anclaje, las 450 oraciones seleccionadas contienen una
relación espacial explícita y un lugar, accidente geográfico o topónimo; el
relleno débil queda registrado si alguna cuota no se cubre.

**Cambios.**

- `corpus_comun.py` añade `SPATIAL_FUERTE`, `SUSTANTIVOS_ESPACIALES` y
  `anclaje()`. Los patrones aceptan contracciones (`del`, `al`) para no perder
  «junto al puente», «sale del puerto» o «llega al faro».
- `extraer_candidatas_ampliacion.py` escribe `calidad` y `anclaje`, y descarta
  referencias, ilustraciones, URL y fragmentos casi todo en mayúsculas.
- `seleccionar_corpus.py` prioriza los cuatro grupos
  (`fuerte`+`concreto`, `fuerte`+`sin_anclaje`, `debil`+`concreto`,
  `debil`+`sin_anclaje`), informa del relleno y propaga `calidad` y `anclaje` a
  documentos, fichas, `revision.csv`, `seleccion.md` y `corpus_500.csv`.
- `test_ampliacion.py` añade siete pruebas de prioridad, relleno, anclaje y ruido.

**Verificación.** El pool sin piloto tiene 8356 candidatas (S1 861, S2 4609,
S3 139, S4 2747), de las cuales 4592 son `fuerte` y 2693 son `fuerte` con anclaje
`concreto`. La selección cubre las 450 cuotas exactas y las 450 son fuertes con
anclaje concreto. Solo se relaja el tope del 30 % en S3/dev, S3/test y S4/dev por
tener dos o tres textos. `verificar_particiones.py`: 7 comprobaciones, 0 errores.
Suite completa: 142 pruebas OK.

**Archivos.** `06_corpus/herramientas/corpus_comun.py`,
`06_corpus/herramientas/extraer_candidatas_ampliacion.py`,
`06_corpus/herramientas/seleccionar_corpus.py`,
`06_corpus/ampliacion/candidatas.jsonl`,
`06_corpus/ampliacion/particiones.csv/.md`,
`06_corpus/ampliacion/seleccion/`,
`04_diseno/Plan_Ampliacion_Corpus.md`, `06_corpus/ampliacion/README.md`,
`06_corpus/README.md`, `05_implementacion/pruebas/test_ampliacion.py`.

---

## 2026-11-15 — `otro` como último recurso en la selección

**Decisión.** El round-robin de `seleccionar_corpus.py` reparte la cuota entre
los seis fenómenos espaciales nombrados (`direccion`, `distancia`, `orientacion`,
`topologia`, `ruta`, `conectividad`). El fenómeno `otro` solo entra cuando esos
seis no alcanzan la cuota, y el aviso indica cuántas oraciones aportó.

**Motivo.** El round-robin anterior recorría los siete fenómenos por igual, así
que `otro` ocupaba cerca del 7 % de la selección aunque solo representa el 1–3 %
de las candidatas fuertes. Esas oraciones son justamente las que el clasificador
no supo etiquetar; darles el mismo peso que a un fenómeno nombrado desequilibraba
la diversidad que la regla pretendía proteger.

**Cambios.**

- `seleccionar_corpus.py`: `_ronda()` acepta un `orden` de fenómenos; se añade
  `NOMBRADOS` y el auxiliar `_fenomeno()`; `seleccionar()` agota los seis
  fenómenos antes de recurrir a `otro` y avisa del relleno.
- `test_ampliacion.py`: nueva prueba `test_otro_solo_entra_como_relleno`.
- `seleccion.md` generado: explica la regla de `otro`.

**Verificación.** La selección mantiene las 450 cuotas exactas, las 450 son
`fuerte` con anclaje `concreto`, y `otro` baja de 33 a 0 oraciones. Los seis
fenómenos quedan entre 64 y 85 oraciones. `verificar_particiones.py`: 7
comprobaciones, 0 errores. Suite completa: 143 pruebas OK.

**Archivos.** `06_corpus/herramientas/seleccionar_corpus.py`,
`05_implementacion/pruebas/test_ampliacion.py`,
`06_corpus/ampliacion/seleccion/`, `04_diseno/Plan_Ampliacion_Corpus.md`,
`06_corpus/ampliacion/README.md`, `06_corpus/README.md`.

---

## 2026-11-15 — Revisión prioritaria y metadatos de las fuentes S3

**Decisión.** Añadir `priorizar_revision.py` como ayuda para la revisión humana
de las 450 oraciones seleccionadas. El script no anota ni valida: ordena la
revisión con reglas léxicas y deja la decisión en `revision.csv`. También se
verificó que las seis fuentes sintéticas tengan autoría, año y licencia.

**Motivo.** Revisar 450 oraciones sin orden es costoso y fácil de abandonar. Las
reglas concentran la atención en los casos con más probabilidad de ser metáforas
(«lejos de prevenir»), usos figurados («frente al amor») o apellidos tratados
como topónimos («junto al señor Lorry»).

**Cambios.**

- `priorizar_revision.py` calcula tres motivos: `abstracto` (sustantivo
  abstracto a menos de 45 caracteres de una relación espacial), `lejos_de`
  (preposición de distancia con infinitivo) y `apellido` (nombre propio tras un
  cargo). Escribe `seleccion/revision_prioritaria.csv` y `.md`.
- `test_ampliacion.py` añade cinco pruebas de motivos, prioridad y escritura.
- `fuentes.csv`: las seis fuentes sintéticas declaran `autor`, `anio` y
  `licencia=CC BY 4.0`, y sus notas indican que son textos propios que no
  reproducen obras protegidas.

**Verificación.** De las 450 oraciones, 11 quedan en prioridad alta, 18 en media
y 421 sin marcar. La revisión manual sigue pendiente: el script solo ordena.
Suite completa: 148 pruebas OK. `verificar_particiones.py`: 7 comprobaciones, 0
errores.

**Archivos.** `06_corpus/herramientas/priorizar_revision.py`,
`05_implementacion/pruebas/test_ampliacion.py`,
`06_corpus/ampliacion/seleccion/revision_prioritaria.csv` / `.md`,
`06_corpus/ampliacion/README.md`, `04_diseno/Plan_Ampliacion_Corpus.md`,
`06_corpus/README.md`.

---

## 2026-11-15 — Revisión aplicable: listado medio y `aplicar_revision.py`

**Decisión.** Cerrar el circuito de revisión humana con dos cambios: el listado
prioritario incluye también las oraciones de prioridad media y un script nuevo
traduce las decisiones de `revision.csv` a la selección.

**Motivo.** El encabezado del listado anunciaba 18 oraciones medias, pero el
cuerpo solo desarrollaba las altas; la revisión indicada en `README.md` no se
podía seguir con ese archivo. Además, la documentación pedía «sustituir» las
oraciones dudosas, pero no había ninguna herramienta que aplicara esa decisión:
regenerar la selección reasignaba todos los `doc_id` y perdía la revisión.

**Cambios.**

- `priorizar_revision.py` recorre las prioridades `alta` y `media` y escribe una
  sección por estrato para cada una. La regla `lejos_de` acepta pronombres
  enclíticos («lejos de considerarme»), que antes se escapaban.
- `aplicar_revision.py`: `pendiente` y `anotar` conservan la oración, `excluir`
  la retira y `sustituir` busca un reemplazo del mismo estrato y partición. Los
  reemplazos priorizan el mismo fenómeno y la misma calidad, respetan el tope por
  texto y descartan las candidatas de prioridad alta. Los `doc_id` revisados no
  cambian; los reemplazos reciben un identificador nuevo al final de su
  partición. `--simular` muestra el resultado sin escribir.
- `test_ampliacion.py`: prueba de escritura con una oración media, prueba de
  `lejos de` con enclítico y cinco pruebas de aplicación de la revisión.

**Verificación.** El Markdown contiene 12 altas (S2 9, S3 1, S4 2) y 18 medias
(S1 2, S2 10, S4 6). Una prueba de extremo a extremo sobre una copia de la
selección sustituyó D054 por D151 y `verificar_particiones.py` siguió dando 7
comprobaciones, 0 avisos y 0 errores. Suite completa: 155 pruebas OK.

**Archivos.** `06_corpus/herramientas/priorizar_revision.py`,
`06_corpus/herramientas/aplicar_revision.py`,
`05_implementacion/pruebas/test_ampliacion.py`,
`06_corpus/ampliacion/seleccion/revision_prioritaria.csv` / `.md`,
`06_corpus/ampliacion/README.md`, `04_diseno/Plan_Ampliacion_Corpus.md`.

---

## 2026-11-15 — Guía de arranque y borrador de resultados preliminares

**Decisión.** Cerrar la distancia entre el kit entregado y su uso real con una
guía operativa única, y separar en un borrador las cifras que el informe puede
mostrar hoy de las que todavía no puede afirmar.

**Motivo.** El kit estaba terminado y verificado, pero el usuario no tenía un
punto de entrada que explicara cómo instalar INCEpTION, cómo anotar, cómo correr
las pruebas y qué resultados son legítimos. Sin esa separación, el riesgo era
presentar la autoevaluación de B0 —B0 contra sí mismo— como una medida de
calidad.

**Cambios.**

- `EMPEZAR_AQUI.md` reúne el arranque de INCEpTION, la creación del proyecto, el
  flujo de anotación, la doble anotación, los comandos de conversión, validación
  y acuerdo, la suite de pruebas y una tabla de afirmaciones respaldadas.
- Se descargó y probó INCEpTION 42.3 standalone
  (`inception-app-webapp-42.3-standalone.jar`, 358 MB) con Java 24.0.1. Arranca
  en unos 14 segundos en `http://localhost:8080/` y guarda los datos en
  `%USERPROFILE%\.inception`.
- `03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md` es un borrador de
  capítulo, no insertado en `Informe_Avance.md`. Distingue los resultados de
  construcción y validez formal de las métricas de calidad, que siguen
  bloqueadas por la falta de gold humano.
- Se generó `05_implementacion/datos/pruebas/guion_b0.json` a partir de las
  salidas de B0 y se guardó la salida reproducible de B4 en
  `05_implementacion/datos/salidas/b4_demo/`.
- `05_implementacion/README.md` se actualizó: 155 pruebas, `test_ampliacion.py`,
  particiones de desarrollo y prueba existentes y enlaces a la guía de arranque.
- `06_corpus/README.md` enlaza la guía de arranque.

**Verificación.** Suite completa: 155 pruebas OK. `verificar_paquete.py`: 7
comprobaciones, 0 fallos. `verificar_ejemplos_diseno.py`: 3 comprobaciones, 0
fallos. `verificar_particiones.py`: 7 comprobaciones, 0 avisos, 0 errores.
Validador sobre B0: 50 documentos, 50 OK, 0 errores, 0 advertencias. B4 con guion
derivado de B0: 109 entidades, 18 relaciones, 23 rutas, 0 reparaciones, 0
inconsistencias y 50/50 documentos válidos.

**Archivos.** `EMPEZAR_AQUI.md`,
`03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md`,
`05_implementacion/README.md`, `06_corpus/README.md`,
`05_implementacion/datos/pruebas/guion_b0.json`,
`05_implementacion/datos/salidas/b4_demo/`,
`05_implementacion/datos/reportes/b0_autoevaluacion.json` / `.md`.

---

## 2026-11-17 — Campo `status` en el documento

**Decisión.** Añadir `status` (`ok`, `no_spatial_content`, `error`) al esquema
v0.2 y derivarlo del contenido en todos los generadores. Un documento con
`status = ok` y las tres listas vacías es inválido; `no_spatial_content` exige
listas vacías; `error` exige una advertencia `error_llm:*`.

**Motivo.** Un vacío legítimo y un fallo de extracción producían el mismo JSON.
Sin un campo explícito, la trazabilidad dependía de mirar el sidecar y un fallo
silencioso podía contarse como una oración sin contenido espacial.

**Archivos.** `06_corpus/esquema/spatial-annotation-0.2.json`,
`05_implementacion/baselines/comun.py`, `b0_reglas.py`, `b4_lineal.py`,
`llm/runner.py`, `05_implementacion/evaluacion/evaluar.py`,
`06_corpus/herramientas/convertir_incepcion.py`,
`06_corpus/herramientas/validar_anotaciones.py` (A026),
`04_diseno/Esquema_Anotacion_v0.2.md`, `04_diseno/Guia_Anotacion.md`,
`06_corpus/plantillas/ejemplo_relacion.json`,
`06_corpus/plantillas/ejemplo_ruta.json` y sus copias en
`06_corpus/piloto/anotaciones/pruebas/json/`.

**Verificación.** Suite completa: 163 pruebas OK. `verificar_paquete.py`: 7
comprobaciones, 0 fallos. `verificar_ejemplos_diseno.py`: 3 comprobaciones, 0
fallos. `verificar_particiones.py`: 7 comprobaciones, 0 avisos, 0 errores. B0 y
B4 regenerados: 50/50 documentos válidos, 109 entidades, 18 relaciones y 23
rutas; 44 `ok` y 6 `no_spatial_content`. La autoevaluación de B0 reporta 0
vacíos inesperados.

---

## 2026-11-17 — Demostración con Gemini y realineación de spans

**Decisión.** Mostrar el pipeline con un modelo real sobre un cuento original de
16 oraciones, «El mapa de Tomás», sin crear un gold ficticio. La demostración
informa cobertura, validez de esquema, estabilidad y concordancia entre
sistemas; no calcula precisión. Además, se añade una realineación determinista
de spans compartida por B1, B2 y B4.

**Motivo.** La anotación humana del piloto sigue pendiente y se difiere a la
siguiente entrega. Hacía falta una evidencia real de funcionamiento de extremo a
extremo que no se confundiera con una evaluación de calidad. La realineación
corrige menciones desplazadas o truncadas del modelo sin depender de otra
llamada al LLM.

**Archivos.** `06_corpus/demo/` (cuento, oraciones, constructor y README),
`05_implementacion/demo/ejecutar_demo.py`, `resumir_demo.py`,
`05_implementacion/baselines/comun.py` (realineación de entidades y evidencia),
`baselines/llm/cliente.py` (`ClienteGemini`),
`baselines/llm/runner.py` y `baselines/b4_lineal.py` (`--proveedor gemini`),
`05_implementacion/pruebas/test_comun.py`, `test_demo.py`,
`05_implementacion/datos/reportes/demo_gemini.json` / `.md`,
`03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md`, `EMPEZAR_AQUI.md`,
`05_implementacion/README.md` y `06_corpus/README.md`.

**Verificación.** Suite completa: 184 pruebas OK. `verificar_paquete.py`: 7
comprobaciones, 0 fallos. `verificar_ejemplos_diseno.py`: 3 comprobaciones, 0
fallos. `verificar_particiones.py`: 7 comprobaciones, 0 avisos, 0 errores. Con
`gemini-3.1-flash-lite`: B0 17 entidades, 1 relación y 5 rutas; B1 33/10/8;
B2 31/11/8; B4 33/8/8 con 7 reparaciones; 16/16 documentos válidos en los cinco
sistemas. La repetición de B1 sin caché fue idéntica (concordancia 1,000).

---

## 2026-11-18 — Controles negativos en la demo

**Decisión.** Añadir ocho oraciones sin contenido geográfico a la lista de la
demo, intercaladas y marcadas con `control: "negativo"`, para comprobar si los
sistemas inventan entidades, relaciones o rutas donde no las hay.

**Motivo.** Sin gold, la cobertura por sí sola no distingue entre extraer de más
y extraer bien. Los controles ofrecen una señal acotada de falsos positivos. No
son una anotación humana: su etiqueta esperada (`no_spatial_content`) se deduce
por construcción.

**Archivos.** `06_corpus/demo/construir_demo.py`,
`06_corpus/demo/oraciones_demo.jsonl` / `.csv`,
`06_corpus/demo/README.md`, `05_implementacion/demo/resumir_demo.py`,
`05_implementacion/pruebas/test_demo.py`,
`05_implementacion/datos/reportes/demo_gemini.json` / `.md`,
`03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md`, `EMPEZAR_AQUI.md`,
`05_implementacion/README.md` y `06_corpus/README.md`.

**Verificación.** Suite completa: 188 pruebas OK. `verificar_paquete.py`: 7
comprobaciones, 0 fallos. `verificar_ejemplos_diseno.py`: 3 comprobaciones, 0
fallos. `verificar_particiones.py`: 7 comprobaciones, 0 avisos, 0 errores. Con
`gemini-3.1-flash-lite`, los cinco sistemas rechazaron los ocho controles:
0/8 falsos positivos, todos con `status = no_spatial_content`. Las cifras del
cuento no cambiaron: B1 33/10/8, B2 31/11/8 y B4 33/8/8 con 7 reparaciones.

---

## 2026-11-19 — Segmentador de textos largos y «El Principito»

**Decisión.** Añadir un segmentador que agrupa oraciones en ventanas de cinco
con solape de uno y conserva offsets absolutos y relativos. Las ventanas no
cruzan capítulos. El texto canónico se escribe junto a la salida y su SHA-256
queda en `resumen.json`.

**Motivo.** El pipeline consume una fila por documento. Un libro completo no
cabe en una sola llamada y una oración por fila multiplica las peticiones y
rompe la correferencia. Las ventanas solapadas mantienen el contexto local sin
perder la trazabilidad al libro.

**Cortes.** Se descartan los segmentos sin puntuación de cierre y el encabezado
editorial del bloque preliminar. Las abreviaturas, las siglas y los decimales
no cortan. Una raya seguida de minúscula es acotación del hablante y no abre
turno. Los puntos suspensivos seguidos de `¿` o `¡` con minúscula inicial son
una pausa, no un final; con mayúscula sí cierran oración.

**Resultado.** «El Principito»: 1 206 oraciones, 28 bloques (Preliminar y 27
capítulos), 305 ventanas (283 de cinco oraciones, 9 de cuatro, 6 de tres y 7 de
dos), media de 3,95 oraciones y 52,03 palabras. SHA-256 del canónico:
`25ed173cda459e72527ac1bd85041e7708015628422fc7687f068521e98f8e9b`. Cero
problemas de verificación. B0 sobre las 305 ventanas: 61 entidades, 0
relaciones, 44 rutas, 80 `ok` y 225 `no_spatial_content`, sin documentos
inválidos.

**Archivos.** `06_corpus/herramientas/segmentar_ventanas.py`,
`06_corpus/principito/` (`ventanas.jsonl`, `ventanas.csv`, `resumen.json`,
texto canónico y `README.md`), `05_implementacion/pruebas/test_segmentador.py`,
`05_implementacion/demo/resumir_libro.py`,
`05_implementacion/datos/salidas/principito/b0/`, `06_corpus/README.md`.

**Verificación.** Suite completa: 223 pruebas OK, incluidas las 33 de
`test_segmentador.py` y las 16 de `test_demo.py`. `verificar_paquete.py`: 7
comprobaciones, 0 fallos. `verificar_ejemplos_diseno.py`: 3 comprobaciones, 0
fallos. `verificar_particiones.py`: 7 comprobaciones, 0 avisos, 0 errores.

**Licencia.** El texto se usa como material de trabajo para los resultados
preliminares. La confirmación documental corresponde al autor del proyecto; el
campo `license` queda como `pendiente de confirmación`.

---

## 2026-11-18 — B1 sobre «El Principito» y descartes frente a inválidas

**Decisión.** Ejecutar B1 con `gemini-3.1-flash-lite` sobre las 305 ventanas y
distinguir en el runner un **descarte** (una relación o un paso que el validador
retira) de un documento **inválido** (fallo de esquema o error del modelo). Un
descarte ya no hace que la ejecución devuelva código 1.

**Motivo.** B1 produjo 20 marcas `[INVÁLIDA]` que en realidad eran 17 ventanas
con un descarte y 3 errores del modelo. El runner las mezclaba, abortaba la
ejecución y habría detenido B4. El informe, en cambio, contaba 305/305
documentos válidos: dos criterios incompatibles para el mismo dato.

**Resultado de B1.** 305 ventanas procesadas en 71,4 minutos; 424 entidades, 62
relaciones y 56 rutas; 204 `ok`, 98 `no_spatial_content` y 3 `error`; tasa de
extracción del 67,9 %. Los 3 errores son dos tiempos de espera y una petición
rechazada por cuota diaria (HTTP 429, 500 peticiones al día). En 17 ventanas se
descartó un elemento: 6 `distance_of` incompletas, 5 predicados inválidos, 3
entidades inexistentes, 2 relaciones sin evidencia, 2 pasos con acción inválida
y 2 rutas sin pasos válidos. Concordancia B0↔B1: F1 de spans 0,161, relaciones
0,000 y pasos de ruta 0,018.

**B4 pendiente.** La cuota diaria se agotó durante B1, así que B4 no se lanzó.
295 de las 305 ventanas tienen un prompt byte a byte idéntico al de B1; B4
necesita 10 llamadas reales y puede reutilizar la caché de B1 copiándola a
`datos/cache/b4_desde_b1.json`. La reutilización es auditable porque la clave es
el SHA-256 del modelo, el prompt de sistema y el prompt de usuario.

**Archivos.** `05_implementacion/baselines/llm/runner.py` (contadores
`invalidas` y `con_descartes`, etiquetas `[ERROR]`, `[INVÁLIDA]` y
`[CON DESCARTES]`, código de salida), `05_implementacion/pruebas/test_llm.py`,
`05_implementacion/demo/resumir_demo.py` (`descartes_motivos` y `errores_llm`),
`05_implementacion/demo/resumir_libro.py` (columna «Esquema OK», sección de
descartes y errores, aviso de sistemas sin salida),
`05_implementacion/datos/salidas/principito/b1_gemini/`,
`05_implementacion/datos/reportes/principito.json` / `.md`,
`06_corpus/principito/README.md`, `EMPEZAR_AQUI.md`,
`03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md` (§8.7 y §8.8).

**Verificación.** Suite completa: 227 pruebas OK. `verificar_paquete.py`: 7
comprobaciones, 0 fallos. `verificar_ejemplos_diseno.py`: 3 comprobaciones, 0
fallos. `verificar_particiones.py`: 7 comprobaciones, 0 avisos, 0 errores.

---

## 2026-11-18 — Lanzador de B4 y criterio de descartes en B4

**Decisión.** Programar B4 con `05_implementacion/demo/lanzar_b4_principito.py`,
que espera al restablecimiento de la cuota de Gemini, copia la caché de B1,
ejecuta B4, reintenta si la cuota sigue agotada y regenera el informe. B4
también informa `con_descartes` y no lo mezcla con documentos inválidos.

**Motivo.** B1 agotó la cuota diaria de 500 peticiones (HTTP 429) y B4 no podía
ejecutarse hasta la medianoche del Pacífico. La espera manual era frágil; el
lanzador la deja registrada en `datos/reportes/b4_lanzamiento.log`, con
reintentos y limpieza de salidas parciales.

**Detalle.** El lanzador comprueba que la salida no esté ya completa, copia
`b1_zero_shot.json` a `b4_desde_b1.json`, ejecuta B4 con `--pausa 5` y
`--guardar-crudas`, y solo reintenta cuando el resumen contiene un error 429.
Antes de cada reintento elimina la salida parcial; la caché se conserva, de modo
que las 295 ventanas ya resueltas no vuelven a consumir cuota. El proceso se
lanzó en segundo plano a las 01:47 local con hora objetivo 05:10.

**Archivos.** `05_implementacion/demo/lanzar_b4_principito.py`,
`05_implementacion/pruebas/test_demo.py` (8 pruebas nuevas),
`05_implementacion/baselines/b4_lineal.py` (contador `con_descartes`),
`06_corpus/principito/README.md`, `EMPEZAR_AQUI.md`,
`05_implementacion/README.md` y `06_corpus/README.md`.

**Verificación.** Suite completa: 235 pruebas OK. `verificar_paquete.py`: 7
comprobaciones, 0 fallos. `verificar_ejemplos_diseno.py`: 3 comprobaciones, 0
fallos. `verificar_particiones.py`: 7 comprobaciones, 0 avisos, 0 errores.

---

## 2026-11-18 — B4 completo sobre «El Principito» y auditoría de menciones

**Decisión.** Cerrar la comparación B1/B4 sobre las 305 ventanas y añadir un
visor HTML y una auditoría en Markdown para revisar qué hay dentro de las
cifras, sin presentarlas como precisión.

**Motivo.** B4 terminó el 2026-11-18 a las 05:36 con código 0 en el primer
intento. Sus cifras —433 entidades, 47 relaciones y 58 rutas— parecían altas
para el libro, y era necesario distinguir entre entidades del JSON, menciones
repetidas en ventanas solapadas y lugares distintos.

**Detalle.** B4 reutilizó la caché de B1: 295 aciertos y 10 llamadas reales.
Dejó 207 ventanas en `ok`, 98 en `no_spatial_content` y 0 en `error`, con
305/305 documentos válidos, 17 con descartes y 40 reparaciones deterministas.
La concordancia B1↔B4 es 0,985 en spans, 0,833 en relaciones y 0,978 en pasos
de ruta. El visor cuenta 440 spans y 141 cabezas únicas (factor 3,12); 334
menciones son `fictional`, 55 `real` y 51 `unknown`, y solo 54 tienen nombre
propio. La columna «En el libro» compara los topónimos con sus apariciones
literales en el texto canónico; «Tierra» acumula 11 menciones frente a 27
apariciones y «Francia» 5 frente a 4. Los 440 spans coinciden exactamente con
el recorte del texto.

**Archivos.** `05_implementacion/demo/visualizar_principito.py`,
`05_implementacion/datos/reportes/principito_visor.html`,
`05_implementacion/datos/reportes/principito_auditoria.md`,
`05_implementacion/pruebas/test_visualizacion.py`,
`03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md` (§8.7–§8.9),
`06_corpus/principito/README.md`, `EMPEZAR_AQUI.md` y
`05_implementacion/README.md`.

**Verificación.** Suite completa: 244 pruebas OK. El visor se validó con Node
y un stub de DOM: las cinco pestañas renderizan sin errores y la tabla de
lugares reales incluye «En el libro».

---

## 2026-11-18 — Nota de alcance, esquema v0.3 y portero de admisión

**Decisión.** Separar «entidad extraída» de «lugar geográfico» antes de anotar
el piloto. Se añaden una nota de alcance, un borrador de esquema v0.3 y un
prototipo determinista que aplica la prueba de admisión sobre documentos ya
extraídos.

**Motivo.** Las 433 entidades de B4 sobre «El Principito» incluían planetas,
porciones de suelo, personas, animales, plantas y objetos. Contarlas como
lugares inflaba cualquier cifra de cobertura. La v0.2 registra bien la evidencia
y la procedencia, pero no distingue con suficiente nitidez entre un lugar
localizable, un marco espacial, una clase genérica y un no-lugar.

**Detalle.** `Nota_Alcance_Geografico.md` fija la cadena mención → entidad →
lugar canónico → lugar mapeable, una prueba de admisión y tres ejes
ortogonales: `geographic_scope` (`local` a `cosmological`), `map_role`
(`marker`, `area`, `route`, `frame`, `container`, `none`) y `mappable`, relativo
a `metadata.map_frame` (`world`, `regional`, `local`, `narrative`, `none`).
`sense` documenta lemas ambiguos como `tierra`. El esquema
`spatial-annotation-0.3.json` valida el ejemplo `ejemplo_v0.3.json` y rechaza
siete casos incoherentes. El portero `extraccion/portero.py` decide `lugar`,
`marco`, `generico`, `no_lugar` o `dudoso`, registra el motivo, filtra
relaciones y rutas dependientes de no-lugares y no modifica los documentos
originales.

**Resultados del portero.** Sobre B4: 128 `lugar`, 149 `marco`, 37 `generico`,
88 `no_lugar` y 31 `dudoso`; 20 de 47 relaciones y 47 de 58 rutas conservadas.
Sobre B0: 49 `lugar`, 9 `generico` y 3 `no_lugar`; 43 de 44 rutas conservadas.
Los casos ambiguos (`tierra` posesiva, `muro`, `farol`, deícticos sin
antecedente) quedan como `dudoso` para adjudicación humana.

**Archivos.** `04_diseno/Nota_Alcance_Geografico.md`,
`06_corpus/esquema/spatial-annotation-0.3.json`,
`06_corpus/esquema/ejemplo_v0.3.json`,
`05_implementacion/extraccion/portero.py`,
`05_implementacion/extraccion/lexico_portero.json`,
`05_implementacion/pruebas/test_portero.py`,
`05_implementacion/datos/reportes/portero_b4.json` y `.md`,
`05_implementacion/datos/reportes/portero_b0.json` y `.md`,
`04_diseno/README.md` y `05_implementacion/README.md`.

**Verificación.** Suite completa: 277 pruebas OK. El esquema v0.3 pasa
`check_schema`, el ejemplo valida y los siete casos negativos se rechazan. El
portero es determinista y las pruebas comprueban que no altera los documentos
de entrada.

---

## 2026-12-11 — Textos propios S3 en el piloto y la ampliación (rama `Branch-Jean`)

**Decisión.** Reemplazar casos S3 (ficción, texto propio) del piloto y de la
ampliación por seis textos escritos por el autor del proyecto, y añadir sus
preanotaciones como apoyo, no como gold.

| Posiciones | Antes | Ahora | Texto |
|---|---|---|---|
| P31–P32 | `sintetico_ficcion` | `hogwarts_propio` | alrededores de Hogwarts |
| P33 | `sintetico_ficcion` | `fnaf_mapa_propio` | mapa de cámaras de FNAF |
| P34–P36 | `sintetico_ficcion` | `re2_recorrido_propio` | salida de Racoon City (Resident Evil 2) |
| P37–P38 | `sintetico_ficcion` | `mitchell_propio` | los viajes de Mitchell |
| D091–D097 (dev) | `sintetico_desierto_vidrio` | `quilpue_propio` | el regreso de P a Quilpué |
| D098–D108 (dev) | `sintetico_desierto_vidrio` | `camaras_propio` | red de cámaras, pasillos y ventilaciones |

P39 y P40 siguen saliendo de `sintetico_ficcion`.

**Motivo.** Los textos cubren fenómenos que el texto sintético no tenía: marco
relativo de un mapa (arriba, abajo, izquierda, derecha), redes de conexión con
pasillos y ventilaciones, lugar real transformado por la ficción (`mixed`),
creencia falsa sobre una dirección, distancias en tiempo de viaje, anáforas y
landmarks elididos.

**Criterios.**

- Cada texto queda completo en una sola partición: los cuatro primeros
  (8 oraciones) en el piloto y los dos últimos (18 oraciones) en dev. Así
  ninguna fuente del piloto aparece en la ampliación ni al revés. Por eso el
  piloto recibe 8 y no 10 oraciones.
- Las 18 oraciones de dev ocupan las 18 primeras S3 de la ampliación, que eran
  todas de `sintetico_desierto_vidrio`. Esa fuente sigue registrada en
  `particiones.csv`, pero ya no aporta oraciones a la selección.
- El texto de cámaras se dividió en 11 oraciones (solo cambios de puntuación,
  más la palabra «pasillo» dos veces en D103) para que cada documento se pueda
  anotar sin cadenas de referencias de más de una oración.
- La grafía de los textos se conserva («quiditch», «Hogsmade», «Racoon»,
  «sotano», «pásillo», «traves», «kilometros»).
- D092 («aunque él juraba que los estaba llevando al sur…») queda como `debil` /
  `sin_anclaje`: su única información espacial es una creencia que el texto
  declara falsa.

**Preanotaciones.** `06_corpus/preanotaciones/claude/` guarda JSON y TSV de las
26 oraciones hechos por Claude en una conversación de apoyo
(`metadata.annotator = "claude_preanotacion"`). No son gold: sirven para
importarlas en INCEpTION y revisarlas, siguiendo las reglas de preanotación de
`04_diseno/Propuesta_Extraccion_Robusta.md` (el anotador B no las ve). La carpeta
de la selección sigue sin anotaciones.

**Derivados regenerados.** `asignacion_doble_anotacion.*`, el paquete
`piloto/prueba_anotacion/` (P31 ahora es la oración de Hogwarts; se actualizó su
README) y `revision_prioritaria.*`. B0 sobre el piloto pasa de 109/18/23 a
**98 entidades, 11 relaciones y 22 rutas**: el gazetteer no contiene los lugares
de los textos nuevos. Se actualizaron las salidas de P31–P38 en `salidas/b0/` y
`salidas/b4_demo/`, `guion_b0.json`, `b0_autoevaluacion.*` y las cifras de
`README.md`, `05_implementacion/README.md`, `docs/ejecucion.md` y
`docs/instalacion.md`. El informe y los registros históricos no se tocaron.

**Advertencia.** `seleccionar_piloto.py` y `seleccionar_corpus.py` no conocen
este reemplazo: si se vuelven a ejecutar, P31–P38 y D091–D108 vuelven a la
selección automática. Ambos scripts tienen un aviso en el código.

**Pendiente de decidir.** Los textos de Hogwarts, FNAF y Resident Evil 2 son
propios, pero usan nombres de lugares de obras de terceros. No copian texto de
esas obras; conviene confirmar con el profesor guía si se aceptan en el corpus.

**Verificación.** `validar_anotaciones.py` sobre las preanotaciones: 8 + 18
documentos OK, 0 errores, 0 advertencias. Conversión JSON → TSV → JSON idéntica
en los paquetes originales. Suite: 277 pruebas OK (6 omitidas).
`verificar_paquete.py`: 7 comprobaciones, 0 fallos.
`verificar_ejemplos_diseno.py`: 3 comprobaciones, 0 fallos.
`verificar_particiones.py`: los mismos 74 errores de hash que antes del cambio
(fuentes de la ampliación cuyo archivo local difiere del registro), ninguno
nuevo; las dos fuentes nuevas pasan la comprobación de hash. Validador sobre B0:
50 documentos OK.

**Archivos.** `piloto/` (documentos, fichas, `oraciones_piloto.*`, `fuentes.csv`,
`fuentes/` + 4 textos, `asignacion_doble_anotacion.*`, `prueba_anotacion/`),
`ampliacion/` (`fuentes.csv`, `particiones.csv`, `candidatas.jsonl`,
`fuentes/` + 2 textos, `seleccion/`), `preanotaciones/`,
`registros/seleccion_piloto.md`, `herramientas/seleccionar_piloto.py`,
`herramientas/seleccionar_corpus.py`, `README.md`, y en
`05_implementacion/datos/` las salidas de B0/B4, el guion y la autoevaluación.

---

## 2026-12-11 — Texto propio S1 a partir de un mapa de Quilpué (rama `Branch-Jean`)

**Decisión.** Añadir un texto propio del estrato S1 (`quilpue_mapa_propio`, 15
oraciones) escrito a partir de un mapa de Quilpué. Sus 3 primeras oraciones
reemplazan P01–P03 del piloto (antes `wiki_biobio`, que deja de aportar
oraciones) y las 12 restantes reemplazan D001–D012 de la ampliación, partición
dev (antes `wiki_altiplano`; D013–D014 siguen siendo de esa fuente).

**Excepción aceptada.** El mismo texto aporta oraciones al piloto y a la
ampliación, contra la regla de no reutilizar fuentes del piloto. Lo decidió el
autor del proyecto para que esas 12 oraciones terminen en el gold de dev. El
riesgo es que los anotadores calibran la guía con oraciones de un texto que
después se usa para ajustar el sistema. Para que la excepción quede visible,
`verificar_particiones.py` ahora detecta cualquier texto con oraciones en el
piloto y en la selección: es un error salvo que esté en
`TEXTOS_COMPARTIDOS_ACEPTADOS`, donde se informa como aviso. La fuente se
registra una sola vez en `ampliacion/fuentes.csv` (partición dev) y el archivo
está en `piloto/fuentes/` y en `ampliacion/fuentes/`.

**Fuente del mapa.** Se asume que el mapa es de OpenStreetMap (datos ©
colaboradores de OpenStreetMap, licencia ODbL); está anotado en las notas de la
fuente. El texto solo describe lo que se ve en el mapa, sin datos añadidos de
memoria.

**Etiquetas de la ampliación.** D001–D012: direccion 7, topologia 3,
orientacion 1, conectividad 1; todas `fuerte` y `concreto`.

**Preanotaciones.** P01–P03 y D001–D012 en `preanotaciones/claude/`, con
`place_class = real`. Los sectores urbanos se anotan como `REGION` y las
estaciones como `FACILITY`. Tres casos usan `between` con `targets`.

**Derivados regenerados.** Doble anotación, prueba de 3 oraciones (P01 cambia;
se actualizó su README), revisión prioritaria, salidas de P01–P03 en
`salidas/b0/` y `salidas/b4_demo/`, `guion_b0.json` y `b0_autoevaluacion.*`.
B0 sobre el piloto pasa de 98/11/22 a **87 entidades, 8 relaciones y 23 rutas**;
se actualizaron las cifras de `README.md`, `05_implementacion/README.md`,
`docs/ejecucion.md` y `docs/instalacion.md`.

**Verificación.** Preanotaciones: 11 + 30 documentos OK, 0 errores, 0
advertencias. Conversión JSON → TSV → JSON idéntica. `verificar_particiones.py`:
los mismos 74 errores de hash previos, ninguno nuevo, y 1 aviso por la excepción.
Suite: 278 pruebas OK (6 omitidas), con una prueba nueva para la comprobación de
textos compartidos.

**Archivos.** `piloto/` (P01–P03, `oraciones_piloto.*`, `fuentes.csv`, `fuentes/`,
`asignacion_doble_anotacion.*`, `prueba_anotacion/`), `ampliacion/`
(`fuentes.csv`, `particiones.csv`, `candidatas.jsonl`, `fuentes/`, `seleccion/`),
`preanotaciones/`, `registros/seleccion_piloto.md`,
`herramientas/verificar_particiones.py`, `herramientas/seleccionar_piloto.py`,
`herramientas/seleccionar_corpus.py`, `05_implementacion/pruebas/test_ampliacion.py`,
`README.md` y los derivados de `05_implementacion/datos/`.

---

## 2026-12-11 — Texto propio S1 a partir de un mapa de Viña del Mar (rama `Branch-Jean`)

**Decisión.** Añadir `vina_mapa_propio` (15 oraciones, S1), escrito a partir de
un mapa de Viña del Mar, con el mismo criterio que `quilpue_mapa_propio`: las
oraciones 1–3 reemplazan P04–P06 del piloto (antes `wiki_geografia_chile`; P07
sigue siendo de esa fuente) y las 4–15 reemplazan D013–D024 de dev (antes
D013–D014 de `wiki_altiplano`, que deja de aportar oraciones, y D015–D024 de
`wiki_himalaya`, que conserva D025–D028).

**Excepción aceptada.** Igual que en la entrada anterior: el texto está en el
piloto y en dev. Se añadió a `TEXTOS_COMPARTIDOS_ACEPTADOS` en
`verificar_particiones.py`, que lo informa como aviso.

**Fuente del mapa.** Se asume OpenStreetMap (© colaboradores de OpenStreetMap,
ODbL). El texto solo describe lo que se ve en el mapa. Canal Chacao y Villa Paso
Hondo aparecen en el borde este de este mapa y en el borde oeste del de Quilpué:
los dos textos se tocan ahí.

**Etiquetas de la ampliación.** D013–D024: direccion 8, conectividad 4; todas
`fuerte` y `concreto`.

**Preanotaciones.** P04–P06 y D013–D024 en `preanotaciones/claude/`, con
`place_class = real`.

**Derivados regenerados.** Doble anotación, revisión prioritaria, salidas de
P04–P06 en `salidas/b0/` y `salidas/b4_demo/`, `guion_b0.json` y
`b0_autoevaluacion.*` (la prueba de 3 oraciones no cambia). B0 sobre el piloto
pasa de 87/8/23 a **78 entidades, 7 relaciones y 23 rutas**; se actualizaron las
cifras de `README.md`, `05_implementacion/README.md`, `docs/ejecucion.md` y
`docs/instalacion.md`.

**Verificación.** Preanotaciones: 14 + 42 documentos OK, 0 errores, 0
advertencias; conversión JSON → TSV → JSON idéntica. `verificar_particiones.py`:
los 74 errores de hash previos, ninguno nuevo, y 2 avisos (las dos excepciones).
Suite: 278 pruebas OK (6 omitidas).

---

## Pendientes

- Ejecutar la prueba manual de 3 oraciones en INCEpTION y corregir la configuración si falla.
- Ejecutar la anotación manual del piloto y calcular el acuerdo real.
- Revisar en INCEpTION las preanotaciones de `preanotaciones/claude/` (P01–P06, P31–P38, D001–D024 y D091–D108).
- Proponer `perpendicular_to` y polaridad en rutas para el esquema v1.0 (casos D102 y D092).
- Ajustar la guía si no se alcanzan los umbrales de §13.
- Adjudicar desacuerdos y congelar el esquema v1.0.
- Revisar las 450 oraciones de la ampliación, empezando por
  `ampliacion/seleccion/revision_prioritaria.md`, aplicar las decisiones con
  `aplicar_revision.py` y congelar la selección tras cerrar el piloto.
- Ejecutar B1/B2/B4 contra el gold del piloto cuando esté anotado.
- Implementar la fusión de entidades entre ventanas solapadas.
- Aprobar la nota de alcance y decidir si la v0.3 sustituye a la v0.2 para el piloto.
- Conectar el portero con el validador y el paquete de anotación, o mantenerlo como diagnóstico externo.
- Revisar si el esquema necesita distinguir con más nitidez entre topónimo real,
  lugar ficticio y objeto del entorno.
- Diseñar controles negativos duros con vocabulario espacial no geográfico.
- Implementar el ajuste ligero B3 y el grafo Actor–Crítico B5.
- Ejecutar las ablaciones A1–A7.
- Implementar M2–M5 para la demostración de extremo a extremo.

