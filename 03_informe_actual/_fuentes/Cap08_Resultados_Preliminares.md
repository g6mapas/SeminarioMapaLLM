# 7. Resultados preliminares

> **Advertencia metodológica.** Los resultados de este capítulo describen la construcción del corpus, la validez formal del esquema y la cobertura de los componentes implementados. No constituyen una medición de calidad de extracción: el gold humano no está anotado y ningún baseline se ha evaluado contra él. Las cifras de entidades, relaciones y rutas miden cobertura y validez, no precisión ni exhaustividad.

## 7.1. Construcción del corpus

Se construyó una selección provisional de 500 oraciones en español con información espacial, distribuida en cuatro estratos y tres particiones. Las 50 oraciones del piloto están seleccionadas y listas para la anotación humana; las 450 restantes constituyen una ampliación seleccionada de forma determinista y pendiente de revisión humana.

**Tabla 7.1.** Composición del corpus por estrato y partición.

| Estrato | Piloto | Desarrollo | Prueba | Total |
|---|---:|---:|---:|---:|
| S1 — textos enciclopédicos | 15 | 45 | 90 | 150 |
| S2 — narrativa | 15 | 45 | 90 | 150 |
| S3 — ficción con geografía inventada | 10 | 30 | 60 | 100 |
| S4 — crónicas históricas | 10 | 30 | 60 | 100 |
| **Total** | **50** | **150** | **300** | **500** |

La extensión total es de 19 070 palabras, con una media de 38,1 palabras por oración y un máximo de 80. Las 500 oraciones provienen de 49 textos distintos, registrados en 54 fuentes: 25 de dominio público, 23 con licencia CC BY-SA 4.0 y 6 con licencia CC BY 4.0 correspondientes a textos sintéticos elaborados por el proyecto.

La asignación de particiones se realizó por grupo de fuga —entendido como el texto completo— y no por oración. Cada grupo se asigna íntegramente a una sola partición, de modo que ninguna oración de un texto aparece simultáneamente en desarrollo y en prueba. La partición se determinó mediante un hash SHA-256 del identificador del grupo, con un reparto proporcional de grupos por partición y un ajuste posterior para cubrir las cuotas por estrato. El resultado son 42 grupos: 14 en desarrollo y 28 en prueba.

La ampliación se obtuvo de un conjunto de 9456 oraciones candidatas extraídas con patrones deterministas. Cada candidata se clasificó según dos atributos: la fuerza de la señal espacial (`fuerte` o `débil`) y la presencia de anclaje léxico (`concreto` o `sin_anclaje`). La selección agotó primero las candidatas fuertes y ancladas —3154 disponibles— y descartó el resto por cuota, deduplicación y tope del 30 % por texto. Las 450 oraciones seleccionadas son, en su totalidad, fuertes y ancladas.

**Tabla 7.2.** Distribución de las 450 oraciones de la ampliación por fenómeno.

| Fenómeno | Oraciones |
|---|---:|
| Topología | 85 |
| Ruta | 81 |
| Dirección | 79 |
| Orientación | 75 |
| Distancia | 66 |
| Conectividad | 64 |
| **Total** | **450** |

La revisión humana de esta selección está pendiente. Se priorizaron 30 oraciones —12 de prioridad alta y 18 de prioridad media— por indicios léxicos de abstracción, uso de «lejos de» y presencia de apellidos que podrían confundirse con topónimos.

## 7.2. Esquema de anotación y validación

El contrato de datos es el esquema v0.2, cuya forma ejecutable es un JSON Schema 2020-12. El esquema define entidades espaciales, relaciones n-arias, rutas y pasos de ruta, e incorpora evidencia obligatoria, polaridad, modalidad, deixis, genericidad y una posición nula durante la fase de extracción. La evidencia de una entidad es la mención mínima con determinante y sin preposición; la de una relación es el predicado con su argumento contiguo.

El esquema se acompaña de 27 reglas de validación (A000–A026). Veintiséis se aplican de forma automática y una —la negación no marcada, A011— queda como revisión manual. Las reglas cubren la coherencia de offsets, la existencia de las entidades referidas, la ausencia de tripletas duplicadas, la coherencia entre pasos y extremos de ruta, la validez de los enums, la correspondencia entre evidencia y texto y la coherencia del campo `status`, que distingue un vacío legítimo (`no_spatial_content`) de un fallo de extracción (`error`).

La cadena de anotación se implementó con la plataforma INCEpTION 42.3 (Klie et al., 2018). Un conversor traduce la exportación WebAnno TSV 3.3 —con offsets en unidades UTF-16— al JSON del esquema —con offsets en code points Unicode— y realiza el camino inverso. El *round-trip* semántico es exacto en los ejemplos de referencia; las pruebas cubren además caracteres fuera del plano básico y spans apilados.

La versión 0.3 del esquema se encuentra en estado de borrador. Añade `geographic_scope`, `map_role`, `mappable` y `sense`, y responde al hallazgo de que las menciones espaciales no equivalen a lugares. Su ejemplo de referencia está validado contra el JSON Schema, pero la versión no se ha aplicado todavía a documentos reales ni está conectada al validador, al conversor o al paquete de anotación. Por esa razón, los resultados de este capítulo se reportan sobre la versión 0.2 y la versión 0.3 se presenta como trabajo en curso.

## 7.3. Arnés de evaluación y baselines

El arnés de evaluación calcula métricas estrictas y relajadas de spans, tipos de entidad, relaciones, pasos de ruta y similitud de rutas, junto con la tasa de evidencia anclada (EGR), la coincidencia exacta de documento (EM) y la validez de esquema (SVR). Los intervalos de confianza se estiman por bootstrap con semilla fija. Las relaciones y los *landmarks* de las rutas se comparan en el espacio de entidades emparejadas por spans, no por identificador, de modo que dos anotadores pueden usar identificadores distintos y aun así ser comparables.

Se implementaron cuatro baselines: un extractor de reglas deterministas (B0), dos configuraciones de extracción con LLM en modo *zero-shot* y *few-shot* (B1 y B2) y un pipeline lineal con preprocesamiento, reparaciones deterministas y validadores (B4). El ajuste ligero con LoRA/QLoRA (B3) y el extractor iterativo Actor–Crítico (B5) permanecen pendientes.

La suite automatizada comprende 277 pruebas y cubre métricas, bootstrap, normalización de *payloads*, reglas del baseline, reparaciones, cliente LLM con caché, prompts, estados del documento, evaluación, la demostración sin gold, la segmentación de textos largos y el portero de admisión geográfica. Todas las pruebas se ejecutan sin red y sin anotaciones humanas, mediante *fixtures* sintéticos y clientes guion. La suite se ejecuta con `python -X utf8 -m unittest discover -s pruebas` y finaliza con 277 pruebas correctas.

## 7.4. Cobertura del baseline determinista

El baseline B0 se ejecutó sobre las 50 oraciones del piloto. Produjo 109 entidades, 18 relaciones y 23 rutas. Los 50 documentos resultaron válidos contra el esquema y el validador no registró errores ni advertencias.

**Tabla 7.3.** Salida de B0 sobre el piloto.

| Elemento | Cantidad |
|---|---:|
| Documentos procesados | 50 |
| Documentos válidos contra el esquema | 50 |
| Entidades extraídas | 109 |
| Relaciones extraídas | 18 |
| Rutas extraídas | 23 |
| Errores de validación | 0 |
| Advertencias de validación | 0 |

Estas cifras deben interpretarse con precisión. Miden la **cobertura del conjunto de reglas** sobre el piloto y la **validez formal** de la salida; no miden precisión ni exhaustividad, porque no existe todavía una referencia humana contra la cual comparar. La evaluación de B0 contra su propia salida arroja F1 = 1,000 por construcción y se conserva únicamente como prueba de fontanería del arnés.

El pipeline B4, alimentado con la salida de B0 como guion, reprodujo los mismos 109/18/23 con cero reparaciones y cero inconsistencias. Este resultado verifica que las etapas de normalización, reparación y validación son deterministas y no alteran una entrada ya válida; tampoco constituye una medida de calidad. Al inyectar 50 incoherencias reparables —origen y destino invertidos, relaciones duplicadas y reflexivas—, B4 las corrigió todas y volvió a F1 = 1,000 frente a B0; sin reparaciones, detectó 15 documentos inconsistentes. Esta prueba aísla la capacidad de reparación del pipeline y confirma que las reglas detectan los conflictos para los que fueron diseñadas.

## 7.5. Ejemplo resuelto

El ejemplo de referencia de la propuesta se validó contra el esquema y se convirtió a TSV y de vuelta a JSON sin pérdida semántica. La relación de localización usa como evidencia el fragmento «al norte del río» (offsets 19–35), no la oración completa, y la entidad «río» se marca sin la contracción «del», conforme a la convención de spans adoptada. El ejemplo se conserva como referencia reproducible del flujo completo.

## 7.6. Demostración con un modelo real sobre un texto corto

Para comprobar el funcionamiento de extremo a extremo con un modelo real se construyó un cuento original de 16 oraciones, «El mapa de Tomás», con lugares ficticios y licencia CC BY 4.0, más ocho controles negativos. El texto no pertenece al corpus de 500 oraciones ni al piloto, y no dispone de anotación humana. Por esa razón, la demostración no mide precisión: informa cobertura, validez de esquema, estabilidad entre ejecuciones, concordancia entre sistemas y rechazo de oraciones sin contenido geográfico.

**Tabla 7.4.** Cobertura y validez de los sistemas sobre el cuento.

| Sistema | Documentos | Entidades | Relaciones | Rutas | `ok` | Sin contenido | Válidos | Con descartes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 · reglas + gazetteer | 16 | 17 | 1 | 5 | 13 | 3 | 16/16 | 0 |
| B1 · Gemini zero-shot | 16 | 33 | 10 | 8 | 16 | 0 | 16/16 | 2 |
| B1 · repetición sin caché | 16 | 33 | 10 | 8 | 16 | 0 | 16/16 | 2 |
| B2 · Gemini few-shot | 16 | 31 | 11 | 8 | 16 | 0 | 16/16 | 0 |
| B4 · pipeline lineal + validadores | 16 | 33 | 8 | 8 | 16 | 0 | 16/16 | 2 |

El modelo empleado fue `gemini-3.1-flash-lite`. Las cinco configuraciones produjeron documentos válidos contra el esquema. B0 reconoció únicamente los lugares presentes en su gazetteer y marcó tres oraciones como `no_spatial_content`; al tratarse de topónimos inventados, esa diferencia es esperable y no debe leerse como un fallo del baseline.

Para comprobar si los sistemas inventan contenido espacial, se añadieron ocho oraciones de control sin nombres de lugar ni relaciones espaciales, intercaladas en la lista de documentos. La etiqueta esperada se deduce por construcción, no de una anotación humana: cualquier entidad, relación o ruta en ellas cuenta como falso positivo. La Tabla 7.5 resume el resultado.

**Tabla 7.5.** Rechazo de los controles negativos.

| Sistema | Controles | `no_spatial_content` | `ok` | Con extracción | Tasa de FP |
|---|---:|---:|---:|---:|---:|
| B0 · reglas + gazetteer | 8 | 8 | 0 | 0/8 | 0 % |
| B1 · Gemini zero-shot | 8 | 8 | 0 | 0/8 | 0 % |
| B1 · repetición sin caché | 8 | 8 | 0 | 0/8 | 0 % |
| B2 · Gemini few-shot | 8 | 8 | 0 | 0/8 | 0 % |
| B4 · pipeline lineal + validadores | 8 | 8 | 0 | 0/8 | 0 % |

Los cinco sistemas rechazaron los ocho controles: todos quedaron con `status = no_spatial_content` y las tres listas vacías. La tasa observada fue, por tanto, 0/8 (0 %) en cada configuración. Esta cifra es una señal de sanidad acotada, no una medida de precisión: los controles son pocos y fáciles, porque no contienen vocabulario espacial. Una prueba más exigente, pendiente para la siguiente fase, consistiría en añadir negativos con palabras espaciales usadas de forma no espacial.

La repetición de B1 sin caché reprodujo exactamente los mismos 33/10/8, con concordancia de 1,000 en spans, relaciones y pasos de ruta. Esta cifra mide estabilidad, no corrección. La comparación entre sistemas arrojó los siguientes valores, tomando siempre el primer sistema de cada pareja como referencia: B1 frente a B2, 0,781 en spans, 0,857 en relaciones y 0,632 en pasos; B1 frente a B4, 1,000, 0,889 y 1,000; B0 frente a B1, 0,560, 0,000 y 0,267.

B4 aplicó siete reparaciones deterministas sobre la salida del modelo: eliminó dos relaciones reflexivas y corrigió extremos de ruta incoherentes con sus pasos. Ninguna reparación alteró los spans de entidad, que se normalizan antes de la validación. Este resultado ilustra el papel del Crítico determinista: el modelo puede producir relaciones bien tipadas pero semánticamente inválidas, y las reglas las detectan sin intervención humana.

En el plano cualitativo, la realineación de spans corrigió menciones desplazadas o truncadas. En la primera oración, «Villa Roble» y «río Claro» quedaron con sus límites exactos y la evidencia de la relación pasó de un fragmento incompleto a «al norte del río Claro». En la segunda, la evidencia se completó como «Al este de la villa». Estos ajustes son deterministas, se registran como advertencias en `metadata.warnings` y no dependen del modelo.

La demostración también expuso límites que el gold deberá medir: dos documentos de B1 —y de B4, que hereda la normalización— perdieron relaciones por descartes estructurales —dos relaciones `between` sin argumentos y una referencia a una entidad inexistente—, y una ruta conservó solo el paso `follow`, sin `depart` ni `arrive`. El pipeline detectó los casos reparables, pero no puede inventar los pasos que el modelo no produjo.

## 7.7. Prueba sobre un libro completo

Para comprobar que el pipeline no depende de textos de una sola oración, se segmentó *El Principito* en ventanas de cinco oraciones con solape de uno. El segmentador descarta el encabezado editorial, detecta los 27 capítulos y no permite que una ventana cruce de un capítulo a otro. El texto canónico conserva 75 708 caracteres y 13 030 palabras, y su SHA-256 queda registrado para que la segmentación sea reproducible. La Tabla 7.6 resume el resultado de la segmentación.

**Tabla 7.6.** Segmentación de *El Principito* en ventanas.

| Métrica | Valor |
|---|---|
| Bloques | 28 (Preliminar y 27 capítulos) |
| Oraciones | 1 206 |
| Ventanas | 305 |
| Ventanas de cinco oraciones | 283 |
| Ventanas cortas (2–4 oraciones) | 22 |
| Media de oraciones por ventana | 3,95 |
| Media de palabras por ventana | 52,03 |
| Problemas de verificación de offsets | 0 |

Cada ventana guarda `base_offset`, el recorte exacto y los offsets relativos de sus oraciones, de modo que cualquier span devuelto por un modelo se proyecta al libro sumando `base_offset`. Las ventanas comparten la última oración con la siguiente, lo que mantiene la correferencia local sin duplicar el coste de una oración por petición.

El baseline determinista B0 se ejecutó sobre las 305 ventanas. Extrajo 61 entidades, ninguna relación y 44 rutas; 80 ventanas quedaron en `ok` y 225 en `no_spatial_content`, sin documentos inválidos. El 26,2 % de las ventanas produjo alguna extracción. Las menciones más frecuentes fueron «desierto» (15), «montaña» (6), «pueblo» (5), «océano» (4), «Francia» (4) y «África» (4).

El baseline B1, con `gemini-3.1-flash-lite` en modo *zero-shot*, procesó las 305 ventanas en 71,4 minutos. Extrajo 424 entidades, 62 relaciones y 56 rutas. Dejó 204 ventanas en `ok`, 98 en `no_spatial_content` y 3 en `error`; la tasa de extracción fue del 67,9 %. Los 305 documentos satisfacen el esquema y las invariantes. En 17 ventanas el validador retiró un elemento —una relación con predicado inválido, una `distance_of` incompleta, una entidad inexistente, una relación sin evidencia o un paso de ruta inválido—, pero el documento siguió siendo válido. Los 3 errores fueron dos tiempos de espera agotados y una petición rechazada por cuota diaria del nivel gratuito; quedan registrados con `status = error` y una advertencia `error_llm:*`, sin inventar contenido.

El pipeline B4 se ejecutó después, reutilizando la caché de B1: 295 de las 305 ventanas compartían *prompt* y solo fue necesario realizar diez llamadas reales. Extrajo 433 entidades, 47 relaciones y 58 rutas, con 207 ventanas en `ok`, 98 en `no_spatial_content` y ninguna en `error`. Los 305 documentos satisfacen el esquema, 17 conservan descartes del validador y se registraron 40 reparaciones deterministas —realineación de spans y extensión de evidencias hasta el argumento ancla—.

**Tabla 7.7.** Cobertura y validez de los sistemas sobre *El Principito*.

| Sistema | Ventanas | Entidades | Relaciones | Rutas | `ok` | `no_spatial_content` | `error` | Esquema OK | Con descartes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 · reglas + gazetteer | 305 | 61 | 0 | 44 | 80 | 225 | 0 | 305/305 | 0 |
| B1 · Gemini zero-shot | 305 | 424 | 62 | 56 | 204 | 98 | 3 | 305/305 | 17 |
| B4 · pipeline lineal | 305 | 433 | 47 | 58 | 207 | 98 | 0 | 305/305 | 17 |

![Cobertura de los sistemas sobre El Principito](../figuras/figura_7_1_cobertura_principito.png)

**Figura 7.1.** Cobertura de B0, B1 y B4 sobre las 305 ventanas de *El Principito*. Las cifras miden elementos extraídos, no lugares distintos ni calidad de extracción.

La concordancia entre B0 y B1 es baja —F1 de spans 0,161, de relaciones 0,000 y de pasos de ruta 0,018—, lo que refleja que B0 solo reconoce su gazetteer y rutas simples. La concordancia entre B1 y B4 es alta: 0,985 en spans, 0,833 en relaciones y 0,978 en pasos de ruta. Esa cifra mide acuerdo entre sistemas, no calidad; indica que el pipeline apenas altera lo que el modelo devuelve y que sus reparaciones son conservadoras.

Las cifras de entidades no equivalen a lugares distintos. Un análisis de menciones mostró que las 433 entidades de B4 contienen 440 spans y 141 cabezas únicas, con un factor de repetición de 3,12 por el solape de ventanas y la recurrencia léxica del libro. De esas menciones, 334 son lugares ficticios, 55 reales y 51 de clase desconocida; solo 54 corresponden a nombres propios. Por número de entidades, las cabezas más frecuentes son «planeta» (66), «tierra» (27), «estrellas» (27), «desierto» (14) y «casa» (12). Los topónimos reales son una minoría y su conteo de menciones no coincide con sus apariciones literales en el libro —«Tierra» aparece 11 veces como mención extraída frente a 27 apariciones en el texto, y «Francia» 5 frente a 4—, porque las ventanas solapadas repiten menciones y el modelo no etiqueta todas las ocurrencias. Todos los spans del visor coinciden exactamente con el recorte del texto canónico, de modo que la discrepancia no proviene de offsets mal calculados, sino de qué se decide considerar una entidad geográfica.

Estas cifras son descriptivas y no miden calidad. El libro contiene mucho vocabulario espacial usado de forma no geográfica —desierto, pozo, planeta, asteroide, viaje—, por lo que funciona mejor como banco de negativos difíciles que como corpus de positivos geográficos. La fusión de entidades entre ventanas solapadas todavía no está implementada: una misma entidad puede aparecer con dos identificadores distintos. La licencia del texto está pendiente de confirmación documental y se usa como material de trabajo para los resultados preliminares.

## 7.8. Portero de admisión geográfica

El análisis de *El Principito* mostró que el esquema v0.2 registra bien la evidencia y la procedencia, pero no distingue con suficiente nitidez entre un lugar localizable, un marco espacial, una clase genérica y un no lugar. Para explorar esa distinción se implementó un prototipo determinista de portero de admisión geográfica. El portero no modifica los documentos, no produce gold y no mide precisión: recibe una salida ya extraída, asigna a cada entidad una decisión (`lugar`, `marco`, `generico`, `no_lugar` o `dudoso`) con su motivo, y conserva o descarta relaciones y rutas según la decisión de sus argumentos.

**Tabla 7.8.** Decisiones del portero sobre la salida de B4 para *El Principito*.

| Decisión | Entidades | Porcentaje |
|---|---:|---:|
| `lugar` | 128 | 29,6 % |
| `marco` | 149 | 34,4 % |
| `generico` | 37 | 8,5 % |
| `no_lugar` | 88 | 20,3 % |
| `dudoso` | 31 | 7,2 % |
| **Total** | **433** | **100 %** |

De las 47 relaciones de B4, el portero conservó 20 y descartó 27; de las 58 rutas, conservó 47 y descartó 11. La diferencia entre «entidad extraída» y «lugar mapeable» es, por tanto, sustancial: solo el 29,6 % de las entidades se propone como lugar, y algo más de un tercio se clasifica como marco espacial. La Tabla 7.9 muestra las decisiones más frecuentes.

**Tabla 7.9.** Cabezas más frecuentes y decisión del portero.

| Cabeza | Decisión | Motivo | Menciones |
|---|---|---|---:|
| planeta | `marco` | marco | 66 |
| estrellas | `marco` | marco | 28 |
| desierto | `lugar` | lugar | 15 |
| tierra | `marco` | tierra_planeta | 13 |
| casa | `lugar` | lugar | 12 |
| volcanes | `lugar` | tipo_geografico | 12 |
| arena | `no_lugar` | sustancias | 9 |
| cielo | `marco` | marco | 9 |
| pozo | `lugar` | lugar | 9 |
| tierra | `dudoso` | tierra_posesiva | 9 |
| avión | `no_lugar` | vehículos | 8 |
| estrella | `marco` | marco | 8 |
| flor | `no_lugar` | plantas | 8 |
| aquí | `dudoso` | deíctico sin antecedente | 7 |
| farol | `dudoso` | ambiguo por contexto | 7 |

El conteo de la tabla corresponde a las cabezas normalizadas por el portero —minúsculas y artículo inicial suprimido—, de modo que algunos valores difieren en una unidad respecto del conteo directo de entidades.

![Decisiones del portero sobre las entidades de B4](../figuras/figura_7_2_portero.png)

**Figura 7.2.** Distribución de las decisiones del portero sobre las 433 entidades de B4 en *El Principito*. El portero es un prototipo determinista y no una anotación de referencia.

El portero también se aplicó a la salida de B0. De sus 61 entidades, 49 se propusieron como `lugar`, 9 como `generico` y 3 como `no_lugar`; se conservaron 43 de 44 rutas. La diferencia con B4 es coherente con la naturaleza de cada baseline: B0 solo reconoce los lugares de su gazetteer y no produce entidades para marcos o clases genéricas, mientras que B4, alimentado por el LLM, extrae muchas más menciones y requiere una distinción más fina.

El portero no resuelve la ambigüedad por sí solo. Marca como `dudoso` los casos en que la evidencia contextual no alcanza —«tierra» posesiva, «muro», «farol», deícticos sin antecedente— y los deja para adjudicación humana. Su valor es doble: hace explícita la diferencia entre mención y lugar, y proporciona una señal que el esquema v0.3 podrá incorporar como `geographic_scope`, `map_role` y `mappable`. Su limitación es igualmente clara: es un prototipo basado en léxico y reglas, no una anotación de referencia, y su acuerdo con un anotador humano aún no se ha medido.

## 7.9. Limitaciones y trabajo pendiente

Los resultados presentados tienen cuatro limitaciones principales.

Primera, el gold humano no está anotado. Sin él no es posible calcular precisión, exhaustividad, F1 ni acuerdo entre anotadores, y cualquier cifra de calidad sería prematura. Las métricas de cobertura, validez y concordancia que se reportan no sustituyen esa medición.

Segunda, la ampliación del corpus es una selección provisional. Las 450 oraciones deben someterse a revisión humana antes de considerarse definitivas; la revisión puede retirar o sustituir oraciones y alterar la composición final.

Tercera, la demostración con Gemini se ejecutó sobre un texto corto y ficticio, no sobre el corpus. Sus cifras verifican cobertura, validez, estabilidad y concordancia, pero no sustituyen una evaluación contra anotación humana. Los controles negativos añaden una señal de rechazo, pero son pocos y fáciles; no permiten estimar la tasa de falsos positivos sobre el corpus. La prueba sobre *El Principito* amplía la escala a un libro completo, pero tampoco tiene gold y su principal hallazgo es negativo: el esquema admite como entidades lugares ficticios y sustantivos comunes, de modo que las cifras altas describen menciones, no lugares distintos.

Cuarta, el esquema v0.3 y el portero son borradores. El primero no se ha aplicado a documentos reales ni está conectado al validador, al conversor o al paquete de anotación; el segundo no se ha validado contra adjudicación humana. La fusión de entidades entre ventanas solapadas tampoco está implementada, de modo que una misma entidad puede aparecer con dos identificadores distintos.

El trabajo inmediato comprende: completar la prueba de anotación con tres oraciones, anotar las 50 oraciones del piloto, doble-anotar el 20 %, calcular el acuerdo, adjudicar las diferencias y congelar el esquema v1.0 y el corpus piloto v1.0. Solo después de ese cierre tendrá sentido ejecutar los baselines contra el gold y reportar métricas de extracción. En paralelo, la fusión de entidades entre ventanas solapadas permitirá convertir menciones en lugares distintos, y la implementación del esquema v0.3 permitirá distinguir con más nitidez entre topónimo, lugar ficticio, marco y objeto del entorno.

## 7.10. Síntesis

La fase actual deja cinco aportes verificables. Primero, un corpus estratificado y particionado por documento, con fuentes y licencias registradas. Segundo, un esquema de anotación ejecutable con validación automatizada y conversión exacta entre la herramienta de anotación y el formato de intercambio. Tercero, un arnés de evaluación reproducible con baselines deterministas y baselines LLM, cubierto por 277 pruebas automatizadas. Cuarto, una demostración de extremo a extremo con un modelo real que verifica cobertura, validez, estabilidad, concordancia y rechazo de controles negativos, junto con una prueba de escala sobre un libro completo segmentado en ventanas con offsets verificados. Quinto, un prototipo de portero de admisión geográfica que hace explícita la diferencia entre mención y lugar y anticipa los campos del esquema v0.3.

La medición de calidad queda explícitamente aplazada hasta disponer del gold humano. Esa postergación no es una debilidad del informe: es la consecuencia metodológica de haber definido la extracción como el núcleo del proyecto y de negarse a reportar precisión sin una referencia. El capítulo 8 declara el uso de herramientas de inteligencia artificial; las referencias cierran el documento.
