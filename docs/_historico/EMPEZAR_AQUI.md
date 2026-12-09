# Empezar aquí (documento histórico)

> **Aviso:** este documento se conserva como referencia histórica de la versión
> del 2026-11-15. Las instrucciones vigentes están en `docs/instalacion.md`,
> `docs/ejecucion.md` y `04_diseno/Guia_Anotacion.md`. No lo uses como guía
> principal: algunas rutas cambiaron y el estado del proyecto ya no es el mismo.

> **Para quién:** autor del proyecto, anotadores A y B, adjudicador y coordinador.
>
> **Qué resuelve:** cómo arrancar INCEpTION, cómo anotar como humano, cómo ejecutar las pruebas del código y qué resultados preliminares se pueden mostrar en el informe sin exagerar lo que ya está hecho.
>
> **Estado:** 2026-11-15. El kit del piloto está terminado; la ampliación está seleccionada y pendiente de revisión humana.

---

## 0. Mapa mínimo de archivos

| Necesidad | Archivo |
|---|---|
| Reglas completas de anotación | `04_diseno/Guia_Anotacion.md` |
| Versión operativa de las reglas | `06_corpus/plantillas/guia_rapida_anotador.md` |
| Lista de comprobación por documento | `06_corpus/plantillas/checklist_anotador.md` |
| Capas, features y tag sets de INCEpTION | `06_corpus/plantillas/configuracion_incepcion.md` |
| Casos de calibración C1–C10 | `06_corpus/piloto/calibracion.csv` |
| Plantilla de respuestas de calibración | `06_corpus/piloto/calibracion_respuestas.csv` |
| Prueba de 3 oraciones | `06_corpus/piloto/prueba_anotacion/README.md` |
| Qué documentos anota también B | `06_corpus/piloto/asignacion_doble_anotacion.md` |
| Estado del código y comandos | `05_implementacion/README.md` |
| Alcance geográfico y ejes v0.3 (borrador) | `04_diseno/Nota_Alcance_Geografico.md` |
| Admisión de lugares sobre una salida | `05_implementacion/extraccion/portero.py` |
| Resultados que se pueden mostrar | `03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md` |

---

## 1. Situación en una tabla

| | Piloto | Ampliación |
|---|---|---|
| Tamaño | 50 oraciones | 450 oraciones (500 con el piloto) |
| Estado | Kit terminado y verificado | Selección provisional terminada |
| Falta | Anotación humana | Revisión humana de la selección |
| Bloqueo | Personas e INCEpTION | Personas |

La ampliación **no se anota todavía**. Primero se cierra el piloto, se calcula el acuerdo y se congela el esquema. La selección ampliada se revisa después.

Además, «El Principito» está segmentado en 305 ventanas de cinco oraciones con solape de uno para probar el pipeline sobre un libro completo. Esa salida tampoco es gold: sirve para comprobar validez, cobertura y trazabilidad de offsets.

---

## 2. INCEpTION en diez minutos

### 2.1. Lo que ya está hecho

- JAR descargado: `C:\Users\<tu_usuario>\Downloads\incepcion\inception-app-webapp-42.3-standalone.jar` (358 MB, versión 42.3).
- Java 24.0.1 instalado. INCEpTION exige Java 21 o superior.
- Arranque probado: inicia en unos 14 segundos y responde en `http://localhost:8080/`.
- Los datos se guardan en `C:\Users\<tu_usuario>\.inception`. **No borrar esa carpeta.**

No hace falta Docker ni MariaDB. La base de datos embebida alcanza para 50 oraciones.

### 2.2. Arrancar el servidor

Abrir PowerShell y ejecutar:

```powershell
cd "C:\Users\<tu_usuario>\Downloads\incepcion"
java -jar inception-app-webapp-42.3-standalone.jar
```

Esperar el mensaje:

```text
You can now access INCEpTION at http://localhost:8080/
```

Abrir **Chrome** en `http://localhost:8080/`.

- La ventana de PowerShell es el servidor: debe quedar abierta mientras se anota.
- `Ctrl+C` detiene el servidor. Los datos quedan guardados.
- Si el puerto 8080 está ocupado, arrancar con otro puerto:

```powershell
java -Dserver.port=8081 -jar inception-app-webapp-42.3-standalone.jar
```

El puerto se indica con `-Dserver.port=...` **antes** de `-jar`. Pasarlo después del nombre del JAR hace que INCEpTION lo interprete como un comando y termine.

### 2.3. Primera vez

1. Abrir `http://localhost:8080/`. Aparece la página de inicio de sesión.
2. Entrar con el usuario `admin`. La primera vez INCEpTION pide establecer la contraseña del administrador. Anotarla: no hay recuperación automática.
3. Ir a **Settings > Users** y crear `anotadorA`, `anotadorB` y `adjudicador`.
4. Cuando el proyecto exista (sección 3), abrir **Permissions** y añadir cada usuario con su rol: `anotadorA` y `anotadorB` como anotadores, `adjudicador` como curador.

### 2.4. Si algo falla

| Síntoma | Causa probable | Solución |
|---|---|---|
| `java` no se reconoce | Java no está en el `PATH` | Usar la ruta completa a `java.exe` o reinstalar Java 21+ |
| La página no carga | El servidor todavía arranca | Esperar 15 segundos y recargar |
| El puerto 8080 está ocupado | Otro proceso | Arrancar con `java -Dserver.port=8081 -jar ...` |
| Se cierra la ventana de PowerShell | Se cerró el servidor | Volver a ejecutar el comando |
| No aparecen las anotaciones de otro usuario | Es el comportamiento esperado | No activar la vista de anotaciones ajenas antes de terminar |

---

## 3. Crear el proyecto

### 3.1. Proyecto y documentos

1. **Projects > Create new project**. Nombre: `SeminarioMapaLLM-Piloto`.
2. **Documents > Import**. Formato **Plain Text**.
3. Importar `06_corpus/piloto/documentos/P01.txt` … `P50.txt`.
4. No importar las fichas ni los CSV: el contexto se consulta aparte, en `06_corpus/piloto/fichas/Pxx.md`.

Cada documento contiene **una sola oración**. Los spans y las evidencias se refieren a esa oración.

### 3.2. Capas

En **Settings > Layers** se crean cuatro capas de span y seis capas de relación. La tabla completa de features está en `06_corpus/plantillas/configuracion_incepcion.md` §3.

| Capas de span | Features principales |
|---|---|
| `entity` | `type`, `place_class`, `mention_type`, `named`, `geometry_type`, `head`, `confidence`, `notes` |
| `spatial_relation` | `predicate`, `category`, `frame`, `polarity`, `modality`, `explicit`, `value`, `unit`, `distance_type`, `confidence`, `notes` |
| `route` | `actor`, `origin`, `destination`, `direction`, `means`, `confidence`, `notes` |
| `route_step` | `order`, `action`, `explicit`, `confidence`, `notes` |

La capa `spatial_relation` se dibuja sobre el predicado y su argumento contiguo: ese span **es** la evidencia. No existe un feature `evidence`; el conversor lo rellena desde los offsets de la anotación.

| Capas de relación | Origen | Destino |
|---|---|---|
| `role_source` | `spatial_relation` | `entity` |
| `role_target` | `spatial_relation` | `entity` |
| `role_target_2` | `spatial_relation` | `entity` |
| `has_step` | `route` | `route_step` |
| `step_landmark` | `route_step` | `entity` |
| `step_path` | `route_step` | `entity` |

### 3.3. Tag sets

1. **Settings > Tagsets > Import**.
2. Importar los 13 archivos de `06_corpus/plantillas/tagsets/`.
3. Asignar cada tag set a su feature en **Settings > Layers**.

La lista exacta de archivos y features está en `configuracion_incepcion.md` §4.

### 3.4. Comprobación rápida

- [ ] El proyecto tiene 50 documentos.
- [ ] Existen las 4 capas de span y las 6 capas de relación.
- [ ] Los 13 tag sets están importados y asignados.
- [ ] `anotadorA` y `anotadorB` pueden abrir el proyecto.

---

## 4. Anotar como humano

### 4.1. Antes de tocar el proyecto real (30–45 minutos)

1. Leer `04_diseno/Guia_Anotacion.md` §1–§11.
2. Resolver los 10 casos C1–C10 de `06_corpus/piloto/calibracion.csv` **sin mirar las respuestas del otro anotador**.
3. Registrar las decisiones en `06_corpus/piloto/calibracion_respuestas.csv`.
4. Comparar con el otro anotador y discutir solo las diferencias. Si hay más de dos diferencias, avisar al coordinador antes de seguir.
5. Revisar los ejemplos resueltos de la guía §11.

### 4.2. Prueba de 3 oraciones (1–2 horas)

Sirve para comprobar la fontanería, no para producir gold. Seguir `06_corpus/piloto/prueba_anotacion/README.md`.

| doc_id | Estrato | Qué prueba |
|---|---|---|
| `P01` | S1 | lugares reales y relación de localización |
| `P31` | S3 | ruta, lugares inventados y movimiento |
| `P41` | S4 | ruta histórica, topónimos y ortografía antigua |

Pasos:

1. Crear un proyecto aparte: `SeminarioMapaLLM-Prueba`.
2. Importar solo `P01.txt`, `P31.txt` y `P41.txt`.
3. Anotar con la guía rápida.
4. Marcar cada documento como **Finished**.
5. Exportar **WebAnno TSV 3.3** a `06_corpus/piloto/prueba_anotacion/anotaciones/tsv/A/`.
6. Convertir, validar y calcular el acuerdo con los comandos de la sección 5.

Las anotaciones de prueba **no se mezclan** con las 50 reales.

### 4.3. Anotar las 50 oraciones reales

Tiempo estimado: 5–10 minutos por oración; 6–8 horas en total, en sesiones de 45–60 minutos.

Por cada documento:

1. Leer `Pxx.txt` y la ficha `Pxx.md`. Los spans se refieren al texto, nunca a la ficha.
2. Marcar **entidades** con la capa `entity`.
3. Marcar **relaciones** con `spatial_relation` y enlazar `role_source` y `role_target`.
4. Marcar **rutas** con `route`, los pasos con `route_step` y enlazar `has_step`, `step_landmark` y `step_path`.
5. Revisar evidencia, offsets y confianza con el checklist.
6. Marcar **Finished**.

Cómo se dibuja en la interfaz:

- Seleccionar la capa en el panel derecho y arrastrar sobre el texto para crear un span.
- Para una relación, seleccionar la capa de relación, hacer clic en la anotación de origen y luego en la entidad de destino.
- Los features se completan en el panel derecho de la anotación seleccionada.

Reglas que más errores causan:

| Regla | Correcto | Incorrecto |
|---|---|---|
| Span de entidad | «la laguna Galletué» | «de la laguna Galletué» |
| Artículo fusionado | «río» en «del río» | «del río» |
| Evidencia de relación | «nace en la ribera» | la oración completa |
| Lugar concreto sin nombre | `literal` | `generic` |
| Lugar sin indicios de ficción | `unknown` | `fictional` |
| Origen y destino de ruta | solo con `depart` y `arrive` | rellenar por suposición |
| Coordenadas | `position` vacía | inventar una posición |

### 4.4. Doble anotación

B anota **solo** estos 10 documentos, sin ver la anotación de A:

| Estrato | Documentos |
|---|---|
| S1 | P03, P08, P13 |
| S2 | P18, P23, P28 |
| S3 | P33, P38 |
| S4 | P43, P48 |

B exporta a `06_corpus/piloto/anotaciones/tsv/B/`. El resto de los documentos queda solo con la pasada A.

### 4.5. Regla de oro

Si la guía no resuelve un caso, se toma la opción más conservadora, se escribe la duda en `notes` y se avisa al coordinador. No se inventa una regla ni se cambia el esquema a mitad de la anotación.

---

## 5. Exportar, convertir, validar y calcular el acuerdo

Todos los comandos se ejecutan desde la raíz del proyecto.

### 5.1. Convertir TSV a JSON

```powershell
python -X utf8 06_corpus/herramientas/convertir_incepcion.py tsv-a-json `
  --entrada 06_corpus/piloto/anotaciones/tsv/A `
  --salida 06_corpus/piloto/anotaciones/json/A `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --anotador A
```

Para B, cambiar `A` por `B` en las tres rutas y en `--anotador`.

### 5.2. Validar

```powershell
python -X utf8 06_corpus/herramientas/validar_anotaciones.py `
  --anotaciones 06_corpus/piloto/anotaciones/json/A `
  --textos 06_corpus/piloto/documentos
```

Criterio de aceptación: **50 documentos, 0 errores**. Las advertencias se revisan una por una; no se ignoran.

### 5.3. Calcular el acuerdo

Solo cuando existan las dos pasadas:

```powershell
python -X utf8 06_corpus/herramientas/acuerdo.py `
  --a 06_corpus/piloto/anotaciones/json/A `
  --b 06_corpus/piloto/anotaciones/json/B `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --json 06_corpus/registros/acuerdo_piloto.json
```

El código de salida es 0 solo si se cumplen los umbrales de la guía §13. Un código 1 obliga a revisar la guía y adjudicar antes de continuar.

### 5.4. Si el exportador cambia los nombres

El conversor espera archivos `Pxx.tsv`. Si la exportación produce otro nombre, renombrar el archivo antes de convertir. No se editan offsets a mano.

### 5.5. Estado del documento (`status`)

Cada JSON lleva un campo `status` que el conversor deriva del contenido; no se anota a mano en INCEpTION:

| Valor | Cuándo aparece | Consecuencia |
|---|---|---|
| `ok` | Hay al menos una entidad, relación o ruta | El documento entra en las métricas con normalidad |
| `no_spatial_content` | Las tres listas están vacías | Se cuenta como oración legítimamente sin información espacial |
| `error` | La extracción falló y dejó una advertencia `error_llm:*` | El documento se excluye del cómputo y se revisa |

Un documento con `status = ok` y las tres listas vacías no valida: así un fallo silencioso no puede confundirse con una oración sin contenido espacial. El validador lo reporta como `A026` y el reporte de evaluación muestra el conteo de estados y los «vacíos inesperados» (predicción sin contenido cuando la referencia sí lo tiene).

---

## 6. Correr las pruebas del código

### 6.1. Suite completa

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM\05_implementacion"
cmd /c "python -X utf8 -m unittest discover -s pruebas"
```

Resultado esperado: `Ran 188 tests ... OK` y código de salida 0.

### 6.2. Verificaciones del corpus y del kit

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM"
python -X utf8 06_corpus/herramientas/verificar_paquete.py
python -X utf8 06_corpus/herramientas/verificar_ejemplos_diseno.py
python -X utf8 06_corpus/herramientas/verificar_particiones.py
```

Resultados esperados:

| Comando | Resultado |
|---|---|
| `verificar_paquete.py` | 7 comprobaciones, 0 fallos |
| `verificar_ejemplos_diseno.py` | 3 comprobaciones, 0 fallos |
| `verificar_particiones.py` | 7 comprobaciones, 0 avisos, 0 errores |

### 6.3. Validar la salida del baseline determinista

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM\05_implementacion"
python -X utf8 ..\06_corpus\herramientas\validar_anotaciones.py `
  --anotaciones datos\salidas\b0 `
  --excluir "_*.json"
```

Resultado esperado: `50 documentos, 50 OK, 0 con errores, 0 errores, 0 advertencias`.

### 6.4. Regenerar el baseline y su reporte

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM\05_implementacion"
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0

python -X utf8 -m evaluacion.evaluar `
  --gold datos\salidas\b0 `
  --pred datos\salidas\b0 `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --json datos\reportes\b0_autoevaluacion.json `
  --markdown datos\reportes\b0_autoevaluacion.md `
  --iteraciones 200 `
  --sistema b0_reglas
```

Advertencia: esa evaluación compara B0 **contra sí mismo**. Sirve para comprobar que el arnés funciona, no para medir calidad.

### 6.5. Reproducir B4 sin red

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM\05_implementacion"
python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b4_demo `
  --proveedor guion `
  --guion datos\pruebas\guion_b0.json `
  --sin-cache
```

Resultado esperado: `Entidades: 109  Relaciones: 18  Rutas: 23`, `Reparaciones: 0`, `Inconsistentes: 0`, `Documentos inválidos: 0`.

El guion `guion_b0.json` se deriva de la salida de B0; por eso esta ejecución prueba que las etapas de normalización, reparación y validación no alteran una entrada ya válida. No prueba el desempeño con un modelo real.

### 6.6. Demostración con Gemini sobre un cuento corto

La demo usa `06_corpus/demo/`, un cuento original de 16 oraciones con licencia CC BY 4.0, más ocho controles negativos intercalados. **No forma parte del corpus de 500 ni tiene gold**: sirve para mostrar cobertura, validez, estabilidad, concordancia y rechazo de oraciones sin contenido geográfico, nunca precisión.

Guardar la clave fuera del repositorio:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.config" | Out-Null
Set-Content -Path "$env:USERPROFILE\.config\gemini_api_key.txt" -Value "LA_CLAVE" -NoNewline
```

Ejecutar la demo completa (B0, B1, B1 repetido, B2 y B4) y generar el informe:

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM"
python -X utf8 05_implementacion\demo\ejecutar_demo.py `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt"
```

Para revisar los comandos sin gastar llamadas: añadir `--simular`.

Salidas:

| Ruta | Contenido |
|---|---|
| `05_implementacion/datos/salidas/demo/b0/` | B0 sobre el cuento |
| `05_implementacion/datos/salidas/demo/b1_gemini/` | B1 zero-shot |
| `05_implementacion/datos/salidas/demo/b1_gemini_r2/` | B1 zero-shot repetido sin caché |
| `05_implementacion/datos/salidas/demo/b2_gemini/` | B2 few-shot |
| `05_implementacion/datos/salidas/demo/b4_gemini/` | B4 con validadores |
| `05_implementacion/datos/reportes/demo_gemini.md` | Informe sin gold |

La clave también se lee de `GEMINI_API_KEY` o `GOOGLE_API_KEY`. Nunca debe escribirse en el repositorio ni en un archivo versionado.

### 6.7. Segmentador de textos largos y «El Principito»

El pipeline consume una fila por documento. Para un libro completo se agrupan las oraciones en ventanas de cinco con solape de uno, sin cruzar capítulos. Cada ventana guarda `base_offset` y las oraciones con offsets relativos, de modo que un span del modelo se proyecta al libro sumando `base_offset`.

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM"
python -X utf8 06_corpus\herramientas\segmentar_ventanas.py `
  --entrada 06_corpus/principito/fuentes/El_principito_texto_completo.txt `
  --salida-dir 06_corpus\principito `
  --ventana 5 --solape 1 --prefijo PRI --text-id principito `
  --titulo "El Principito" --autor "Antoine de Saint-Exupéry" --anio 1943 `
  --licencia "pendiente de confirmación" --verificar
```

Resultado: 1 206 oraciones, 28 bloques, 305 ventanas (283 de cinco oraciones y 22 colas cortas), 0 problemas de verificación. El detalle y el SHA-256 están en `06_corpus/principito/README.md` y `resumen.json`.

B0 sobre las ventanas:

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM\05_implementacion"
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\salidas\principito\b0
```

B0 extrae 61 entidades, 0 relaciones y 44 rutas; 80 ventanas quedan en `ok` y 225 en `no_spatial_content`, sin documentos inválidos. No hay gold: la cifra es descriptiva. La licencia del libro está pendiente de confirmación documental y el texto no se redistribuye.

B1 con Gemini (`gemini-3.1-flash-lite`, zero-shot) procesa las 305 ventanas en unos 71 minutos y extrae 424 entidades, 62 relaciones y 56 rutas; 204 ventanas quedan en `ok`, 98 en `no_spatial_content` y 3 en `error` (dos tiempos de espera y una cuota diaria agotada). En 17 ventanas el validador retira un elemento, pero el documento sigue siendo válido. La concordancia B0↔B1 es baja (F1 de spans 0,161), lo que refleja la cobertura limitada de B0.

B4 se ejecutó con la caché de B1 y completó las 305 ventanas con 433 entidades, 47 relaciones y 58 rutas; 207 `ok`, 98 `no_spatial_content` y 0 `error`, con 40 reparaciones deterministas y 17 ventanas con descartes. La concordancia B1↔B4 es alta: 0,985 en spans, 0,833 en relaciones y 0,978 en pasos de ruta. Es acuerdo entre sistemas, no calidad.

B4 puede reutilizar la caché de B1 porque 295 de las 305 ventanas tienen un prompt idéntico:

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM"
Copy-Item 05_implementacion\datos\cache\b1_zero_shot.json `
          05_implementacion\datos\cache\b4_desde_b1.json

cd 05_implementacion
python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\salidas\principito\b4_gemini `
  --modo zero-shot --proveedor gemini --modelo gemini-3.1-flash-lite `
  --cache datos\cache\b4_desde_b1.json `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt" `
  --guardar-crudas --pausa 5
```

> **Cuota:** el nivel gratuito permite 500 peticiones al día. B1 las agotó, así que B4 debe lanzarse cuando la cuota se restablezca (medianoche del Pacífico, hacia las 05:00 local). Solo necesita 10 llamadas reales.

El lanzador automatiza la espera, la copia de la caché y los reintentos:

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM"
python -X utf8 05_implementacion\demo\lanzar_b4_principito.py --hora 05:10
```

Escribe el progreso en `05_implementacion\datos\reportes\b4_lanzamiento.log`. Para ver el comando sin esperar ni llamar a la API: `--simular --sin-espera`.

El resumen se genera con:

```powershell
python -X utf8 05_implementacion\demo\resumir_libro.py
```

y se escribe en `05_implementacion\datos\reportes\principito.md` y `.json`. Incluye cobertura, validez, estados, descartes, errores, concordancia y una tabla por bloque; no calcula precisión.

Para inspeccionar qué hay dentro de las cifras se genera un visor HTML autocontenido y una auditoría en Markdown:

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM"
python -X utf8 05_implementacion\demo\visualizar_principito.py
```

El visor (`datos\reportes\principito_visor.html`) permite filtrar por sistema, tipo, clase de lugar, nombre propio, capítulo y texto, y descargar un CSV. La pestaña «Diagnóstico» separa **entidades** (objetos del JSON) de **menciones** (spans), muestra las cabezas más frecuentes y, para los lugares reales nombrados, añade la columna «En el libro» con sus apariciones literales en el texto canónico. La auditoría (`principito_auditoria.md`) explica por qué 433 entidades no equivalen a 433 lugares: 440 spans, 141 cabezas únicas y un factor de repetición de 3,12. Ninguna de las dos salidas mide precisión.

### 6.8. Portero de admisión geográfica

El portero aplica la prueba de admisión de `04_diseno/Nota_Alcance_Geografico.md` sobre una salida ya extraída. Decide `lugar`, `marco`, `generico`, `no_lugar` o `dudoso`, registra el motivo de cada decisión y filtra relaciones y rutas que dependen de un no-lugar. No modifica los documentos de entrada.

```powershell
cd "D:\Equipo\Documents\SeminarioMapaLLM\05_implementacion"
python -X utf8 -m extraccion.portero `
  --entrada datos\salidas\principito\b4_gemini `
  --ventanas ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\reportes `
  --json portero_b4.json --md portero_b4.md `
  --sistema b4_gemini
```

Sobre B4, el resultado es 128 `lugar`, 149 `marco`, 37 `generico`, 88 `no_lugar` y 31 `dudoso`; se conservan 20 de 47 relaciones y 47 de 58 rutas. Los casos ambiguos (`tierra` posesiva, `muro`, `farol`, deícticos sin antecedente) quedan como `dudoso` para adjudicación humana. El portero no mide precisión y la v0.3 sigue siendo un borrador.

---

## 7. Qué resultados preliminares se pueden mostrar

### 7.1. Afirmaciones respaldadas por artefactos

| Afirmación | Cifra | Fuente |
|---|---|---|
| Corpus total seleccionado | 500 oraciones | `06_corpus/ampliacion/seleccion/corpus_500.csv` |
| Distribución por estrato | S1 150, S2 150, S3 100, S4 100 | ídem |
| Distribución por partición | piloto 50, dev 150, test 300 | ídem |
| Extensión | 19.070 palabras; media 38,1; máximo 80 por oración | ídem |
| Fuentes registradas | 54 (25 de dominio público, 23 CC BY-SA 4.0, 6 CC BY 4.0) | `06_corpus/ampliacion/fuentes.csv` |
| Candidatas extraídas | 9.456 | `06_corpus/ampliacion/candidatas.jsonl` |
| Candidatas fuertes y ancladas | 3.154 | ídem |
| Oraciones de la ampliación seleccionadas | 450, todas fuertes y ancladas | `corpus_500.csv` |
| Cobertura de fenómenos | 6 fenómenos, entre 64 y 85 oraciones cada uno | ídem |
| Esquema ejecutable | v0.2 validado con JSON Schema 2020-12 | `06_corpus/esquema/spatial-annotation-0.2.json` |
| Reglas de validación | 27 (A000–A026), 26 automatizadas y A011 manual | `validar_anotaciones.py` |
| Cobertura del baseline determinista en el piloto | 109 entidades, 18 relaciones, 23 rutas | `datos/salidas/b0/_resumen.json` |
| Validez de formato del baseline | 50 de 50 documentos válidos, 0 advertencias | `_validacion.json` |
| Reproducibilidad del pipeline B4 | 109/18/23, 0 reparaciones, 0 inconsistencias | `datos/salidas/b4_demo/` |
| Demostración sobre el cuento (B0) | 16 oraciones narrativas: 17 entidades, 1 relación, 5 rutas; 16/16 válidos | `datos/salidas/demo/b0/` |
| Demostración sobre el cuento (B1, B2, B4) | 16 oraciones narrativas: 33/10/8, 31/11/8 y 33/8/8; 16/16 válidos; B4 con 7 reparaciones | `datos/salidas/demo/` |
| Estabilidad de B1 | repetición sin caché idéntica (33/10/8); concordancia 1,000 | `datos/reportes/demo_gemini.md` |
| Controles negativos de la demo | 0/8 falsos positivos en B0, B1, B1 repetido, B2 y B4 | ídem |
| «El Principito» · B0 | 305 ventanas: 61 entidades, 0 relaciones, 44 rutas; 80 `ok`, 225 `no_spatial_content` | `datos/salidas/principito/b0/` |
| «El Principito» · B1 | 424 entidades, 62 relaciones, 56 rutas; 204 `ok`, 98 `no_spatial_content`, 3 `error`; 305/305 esquema OK | `datos/salidas/principito/b1_gemini/` |
| «El Principito» · B4 | 433 entidades, 47 relaciones, 58 rutas; 207 `ok`, 98 `no_spatial_content`, 0 `error`; 40 reparaciones | `datos/salidas/principito/b4_gemini/` |
| «El Principito» · auditoría | 440 spans y 141 cabezas en B4; 55 menciones `real`; 54 con nombre propio | `datos/reportes/principito_auditoria.md` |
| «El Principito» · portero | B4: 128 `lugar`, 149 `marco`, 37 `generico`, 88 `no_lugar`, 31 `dudoso`; 20/47 relaciones y 47/58 rutas conservadas | `datos/reportes/portero_b4.md` |
| Pruebas automatizadas | 277, todas correctas | suite `unittest` |

### 7.2. Afirmaciones que todavía no se pueden hacer

- Precisión, exhaustividad o F1 de cualquier baseline contra el gold humano.
- Una tasa de falsos positivos representativa del corpus: los controles de la demo son pocos y fáciles.
- Acuerdo entre anotadores.
- Superioridad del extractor Actor–Crítico.
- Calidad de los mapas generados.
- Que el corpus de 500 esté cerrado: la ampliación es una **selección provisional** pendiente de revisión.

El F1 = 1.000 de `b0_autoevaluacion.md` es B0 contra B0. No es una medida de calidad y no debe presentarse como resultado.

### 7.3. Borrador de capítulo

El texto base para el informe está en `03_informe_actual/_fuentes/Cap08_Resultados_Preliminares.md`. Es un borrador: no está insertado en `Informe_Avance.md` y no modifica el documento congelado.

---

## 8. Orden recomendado de trabajo

1. Arrancar INCEpTION y crear el proyecto de prueba.
2. Resolver C1–C10 y comparar entre anotadores.
3. Anotar P01, P31 y P41; exportar, convertir y validar.
4. Corregir la configuración o la guía si algo falla.
5. Anotar las 50 oraciones reales (A).
6. Anotar los 10 documentos de doble anotación (B).
7. Calcular el acuerdo y adjudicar las diferencias.
8. Congelar esquema v1.0 y corpus piloto v1.0.
9. Revisar la selección de la ampliación con `revision_prioritaria.md`.
10. Ejecutar los baselines contra el gold del piloto cuando esté anotado y reportar métricas de extracción.

---

## 9. Problemas frecuentes

| Problema | Solución |
|---|---|
| No sé qué capa usar para la evidencia de una relación | La capa `spatial_relation` **es** la evidencia: se dibuja sobre el predicado con su argumento contiguo |
| El validador rechaza un span | Suele incluir un espacio o una preposición; ajustar en INCEpTION y volver a exportar |
| Las entidades no se emparejan en el acuerdo | Los spans de A y B difieren; revisar la regla del determinante |
| Faltan relaciones | No se enlazaron `role_source` y `role_target` |
| `position` aparece rellena | Se anotó una coordenada; debe quedar vacía |
| El conversor no encuentra el TSV | Revisar la carpeta `tsv/A` y que el archivo se llame `Pxx.tsv` |
| El acuerdo devuelve código 1 | Algún umbral de la guía §13 no se cumple; revisar el reporte antes de continuar |

---

## 10. Referencias internas

- `04_diseno/Guia_Anotacion.md`
- `04_diseno/Esquema_Anotacion_v0.2.md`
- `06_corpus/README.md`
- `06_corpus/ampliacion/README.md`
- `05_implementacion/README.md`
- `06_corpus/registros/change_log.md`
