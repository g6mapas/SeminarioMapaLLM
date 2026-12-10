# Ejecución y reproducción de resultados

> **Para quién:** alguien que ya instaló el proyecto y quiere ejecutar lo que
> está implementado.
>
> **Antes de empezar:** sigue [`docs/instalacion.md`](instalacion.md) y activa
> el entorno virtual.
>
> **Regla:** todos los comandos de este documento se ejecutan desde la raíz del
> repositorio (`SeminarioMapaLLM/`) salvo que se indique otra carpeta.

---

## 1. Convenciones de los comandos

Los ejemplos usan **PowerShell en Windows**. En macOS/Linux:

- Cambia `\` por `/` en las rutas.
- Cambia el acento grave `` ` `` de continuación de línea por `\`.
- Usa `python3` si `python` no existe.
- Activa el entorno con `source .venv/bin/activate`.

Ejemplo Windows:

```powershell
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0
```

Ejemplo macOS/Linux:

```bash
python3 -X utf8 -m baselines.b0_reglas \
  --oraciones ../06_corpus/piloto/oraciones_piloto.jsonl \
  --salida datos/salidas/b0
```

Siempre usa `-X utf8` en Windows para evitar errores con tildes y `ñ`.

---

## 2. Prueba de humo (5 minutos)

No requiere red ni claves.

```powershell
cd 05_implementacion

# 1. Suite completa
cmd /c "python -X utf8 -m unittest discover -s pruebas"

# 2. Baseline determinista
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0

# 3. Validador de invariantes
python -X utf8 ..\06_corpus\herramientas\validar_anotaciones.py `
  --anotaciones datos\salidas\b0 `
  --excluir "_*.json"

cd ..
```

Resultados esperados:

| Paso | Resultado |
|---|---|
| Suite | `Ran 277 tests ... OK`, código 0 (6 omitidas si falta el texto del libro) |
| B0 | 50 documentos, 109 entidades, 18 relaciones, 23 rutas |
| Validador | `50 documentos, 50 OK, 0 con errores, 0 errores, 0 advertencias` |

Los documentos quedan en `05_implementacion/datos/salidas/b0/`, junto con
`_validacion.json` y `_resumen.json`.

---

## 3. Mapa rápido: qué comando usar según tu objetivo

| Quiero… | Ve a la sección |
|---|---|
| Comprobar que el código funciona | §2 |
| Reproducir la selección del corpus | §4 |
| Ejecutar el baseline determinista B0 | §5 |
| Evaluar predicciones contra un gold | §6 |
| Validar anotaciones | §7 |
| Probar B1/B2 sin red | §8 |
| Ejecutar B1/B2 con un LLM real | §9 |
| Ejecutar B4 (pipeline con validadores) | §10 |
| Ver la demo del cuento | §11 |
| Segmentar «El Principito» y ejecutar B0/B1/B4 | §12 |
| Generar el visor y el portero geográfico | §13 |
| Regenerar el informe `.docx` | §14 |
| Anotar a mano y calcular acuerdo | §15 |
| Entender qué cifras son válidas | §16 |

---

## 4. Reproducir la selección del corpus

Desde la raíz:

```powershell
python -X utf8 06_corpus/herramientas/extraer_candidatas.py
python -X utf8 06_corpus/herramientas/seleccionar_piloto.py
```

Resultado:

- `06_corpus/piloto/candidatas.jsonl`: 763 oraciones candidatas.
- `06_corpus/piloto/oraciones_piloto.csv` y `.jsonl`: 50 oraciones.
- `06_corpus/piloto/documentos/P01.txt` … `P50.txt`.
- `06_corpus/piloto/fichas/P01.md` … `P50.md`.

La selección es determinista. El detalle de los estratos está en
`06_corpus/registros/seleccion_piloto.md`.

Para regenerar el kit de anotación:

```powershell
python -X utf8 06_corpus/herramientas/asignar_doble_anotacion.py
python -X utf8 06_corpus/herramientas/preparar_prueba_anotacion.py
```

---

## 5. Baseline B0 (reglas + gazetteer)

B0 no usa LLM. Es la cota inferior del protocolo.

```powershell
cd 05_implementacion
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0
```

Resultado esperado:

```text
Documentos: 50
Entidades: 109  Relaciones: 18  Rutas: 23
```

Salida:

```text
05_implementacion/datos/salidas/b0/
├── P01.json … P50.json
├── _validacion.json
└── _resumen.json
```

Opciones útiles:

```powershell
# Solo las primeras 5 oraciones
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0_5 `
  --limite 5

# Otro gazetteer
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0_alt `
  --gazetteer baselines\gazetteer.json
```

---

## 6. Arnés de evaluación

El arnés compara un directorio `--gold` con un directorio `--pred`. Cada
documento es un `.json` conforme al esquema v0.2.

### 6.1. Autoevaluación de B0 (prueba de humo)

```powershell
cd 05_implementacion
python -X utf8 -m evaluacion.evaluar `
  --gold datos\salidas\b0 `
  --pred datos\salidas\b0 `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --json datos\reportes\b0_autoevaluacion.json `
  --markdown datos\reportes\b0_autoevaluacion.md `
  --iteraciones 200 `
  --sistema b0_reglas
```

> **Advertencia:** esto es B0 contra sí mismo. El `F1 = 1.000` demuestra que el
> arnés funciona; **no** mide calidad. No lo presentes como resultado de
> investigación.

### 6.2. Evaluar dos sistemas reales

Cuando exista gold humano:

```powershell
python -X utf8 -m evaluacion.evaluar `
  --gold ..\06_corpus\piloto\anotaciones\gold `
  --pred datos\salidas\b1_gemini `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --json datos\reportes\b1_vs_gold.json `
  --markdown datos\reportes\b1_vs_gold.md `
  --iteraciones 1000 `
  --sistema b1_gemini
```

Opciones:

| Opción | Uso |
|---|---|
| `--esquema RUTA` | otro JSON Schema |
| `--excluir PATRON` | excluir archivos de la predicción (repetible) |
| `--iteraciones N` | réplicas bootstrap (por defecto 1000) |
| `--semilla N` | semilla reproducible del bootstrap |

Salidas:

- Informe JSON con agregado global, estratos, métricas por documento,
  intervalos bootstrap y conteo de estados.
- Informe Markdown con tablas legibles.
- Código 0 si la evaluación se completa; 2 si faltan documentos comunes o las
  entradas son inválidas.

---

## 7. Validar anotaciones

El validador comprueba el JSON Schema y las invariantes A000–A026 (salvo A011,
que requiere revisión manual).

```powershell
cd 05_implementacion

# Validar la salida de B0
python -X utf8 ..\06_corpus\herramientas\validar_anotaciones.py `
  --anotaciones datos\salidas\b0 `
  --excluir "_*.json"

# Validar anotaciones humanas (cuando existan)
python -X utf8 ..\06_corpus\herramientas\validar_anotaciones.py `
  --anotaciones ..\06_corpus\piloto\anotaciones\json\A `
  --textos ..\06_corpus\piloto\documentos
```

Opciones:

- `--estricto`: las advertencias cuentan como errores.
- `--json` / `--salida`: reporte JSON.
- `--excluir`: omite archivos auxiliares como `_validacion.json`.

Código de salida: `0` si no hay errores, `1` si hay alguno.

---

## 8. B1/B2 sin red (cliente guion)

El cliente `guion` devuelve respuestas predefinidas y permite probar todo el flujo
sin credenciales.

```powershell
cd 05_implementacion

python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b1_demo `
  --proveedor guion `
  --guion datos\pruebas\guion_demo.json
```

Para B2:

```powershell
python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b2_demo `
  --modo few-shot `
  --proveedor guion `
  --guion datos\pruebas\guion_demo.json
```

El guion de demostración cubre pocos documentos. Para recorrer las 50 oraciones
del piloto con B4, usa `guion_b0.json` (§10).

---

## 9. B1/B2 con un LLM real

### 9.1. Gemini

```powershell
cd 05_implementacion

python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b1_gemini `
  --modo zero-shot `
  --proveedor gemini `
  --modelo gemini-3.1-flash-lite `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt" `
  --guardar-crudas
```

Para B2, cambia `--modo few-shot` y el directorio de salida.

### 9.2. OpenAI o endpoint compatible

```powershell
python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b1_openai `
  --modo zero-shot `
  --proveedor openai `
  --modelo gpt-4o-mini `
  --guardar-crudas
```

La clave se lee de `OPENAI_API_KEY`; el endpoint, de `OPENAI_BASE_URL`.

### 9.3. Ollama local

```powershell
python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b1_ollama `
  --modo zero-shot `
  --proveedor ollama `
  --modelo llama3.1 `
  --base-url http://localhost:11434
```

### 9.4. Caché, reanudación y errores

| Opción | Efecto |
|---|---|
| `--cache DIR` | cambia la carpeta de caché |
| `--sin-cache` | no lee ni escribe caché |
| `--sobrescribir` | reprocesa documentos ya escritos |
| `--guardar-crudas` | guarda la respuesta original en `crudas/<doc_id>.txt` |
| `--pausa SEGUNDOS` | espera entre llamadas (útil con cuotas gratuitas) |
| `--limite N` | procesa solo N documentos |
| `--sin-formato-json` | no pide `response_format` a OpenAI |

La caché se guarda por hash de los mensajes. Si una ejecución se interrumpe,
vuelve a lanzarla: los documentos ya escritos se omiten y la caché evita repetir
llamadas idénticas.

Un documento con respuesta no interpretable queda con `status = "error"` y una
advertencia `error_llm:*`; el runner devuelve código 1.

---

## 10. B4 (pipeline lineal + validadores)

B4 ejecuta `preprocesar → extraer → validar esquema → reparar → validar reglas →
finalizar`. No usa un bucle de crítica con LLM.

### 10.1. B4 sin red (reproducible)

```powershell
cd 05_implementacion

python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b4_demo `
  --proveedor guion `
  --guion datos\pruebas\guion_b0.json `
  --sin-cache
```

Resultado esperado:

```text
Entidades: 109  Relaciones: 18  Rutas: 23
Reparaciones: 0
Inconsistentes: 0
Documentos inválidos: 0
```

Salida: 50 documentos, `_validacion.json`, `_reglas.json` y `_resumen.json`.

### 10.2. B4 con modelo real

```powershell
python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b4_gemini `
  --modo zero-shot `
  --proveedor gemini `
  --modelo gemini-3.1-flash-lite `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt" `
  --guardar-crudas
```

### 10.3. Ablaciones

```powershell
# Sin candidatos del gazetteer en el prompt
... --sin-candidatos

# Sin reparaciones deterministas (solo valida)
... --sin-reparaciones

# Few-shot
... --modo few-shot
```

Guarda cada ablación en un directorio distinto (`b4_sin_candidatos`,
`b4_sin_reparaciones`, etc.) para no sobrescribir.

---

## 11. Demostración con el cuento

La demo usa `06_corpus/demo/oraciones_demo.jsonl`: 16 oraciones narrativas y 8
controles negativos. **No tiene gold**, así que no calcula precisión.

### 11.1. Ver los comandos sin ejecutarlos

```powershell
python -X utf8 05_implementacion/demo/ejecutar_demo.py --simular
```

### 11.2. Ejecutarla con Gemini

```powershell
python -X utf8 05_implementacion/demo/ejecutar_demo.py `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt"
```

Ejecuta, en orden:

1. B0 con reglas.
2. B1 Gemini zero-shot.
3. B1 Gemini zero-shot, repetición sin caché (estabilidad).
4. B2 Gemini few-shot.
5. B4 Gemini.

Salidas en `05_implementacion/datos/salidas/demo/` y reporte en
`05_implementacion/datos/reportes/demo_gemini.md`.

En la última ejecución registrada, los cinco sistemas rechazaron los 8 controles
negativos (0/8 falsos positivos) y B1 produjo 33 entidades, 10 relaciones y 8
rutas. Son cifras descriptivas, no una medida de calidad.

### 11.3. Regenerar solo el resumen

```powershell
python -X utf8 05_implementacion/demo/resumir_demo.py
```

---

## 12. Textos largos: «El Principito» (material local)

> **No distribuido:** el texto del libro, las ventanas y las salidas de esta
> sección no se publican en el repositorio por licencia sin confirmar. Para
> reproducirla, coloca el texto en
> `06_corpus/principito/fuentes/El_principito_texto_completo.txt`. Si no lo
> tienes, sáltate la sección 12 y la parte del libro de la sección 13; el resto
> del repositorio funciona sin ella.

### 12.1. Segmentar en ventanas

```powershell
python -X utf8 06_corpus/herramientas/segmentar_ventanas.py `
  --entrada 06_corpus/principito/fuentes/El_principito_texto_completo.txt `
  --salida-dir 06_corpus/principito `
  --ventana 5 --solape 1 --prefijo PRI --text-id principito `
  --titulo "El Principito" --autor "Antoine de Saint-Exupéry" --anio 1943 `
  --licencia "pendiente de confirmación" --verificar
```

Resultado esperado:

- 1 206 oraciones en 28 bloques.
- 305 ventanas de 5 oraciones con solape de 1.
- 0 problemas de verificación de offsets.

Salidas (locales, ignoradas por Git): `06_corpus/principito/ventanas.jsonl`,
`.csv` y `resumen.json`.

### 12.2. B0 sobre las ventanas

```powershell
cd 05_implementacion
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\salidas\principito\b0
```

Resultado registrado (en la copia local): 61 entidades, 0 relaciones y 44
rutas; 80 ventanas `ok` y 225 `no_spatial_content`. La salida no se versiona.

### 12.3. B1 con Gemini sobre las ventanas

```powershell
python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\salidas\principito\b1_gemini `
  --modo zero-shot `
  --proveedor gemini `
  --modelo gemini-3.1-flash-lite `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt" `
  --pausa 4 --guardar-crudas
```

Resultado registrado: 305 ventanas en 71,4 minutos; 424 entidades, 62 relaciones
y 56 rutas; 204 `ok`, 98 `no_spatial_content` y 3 `error` (dos tiempos de espera
y una cuota agotada). El nivel gratuito impone 15 peticiones por minuto y 500 por
día; usa caché, pausas y reanudación.

### 12.4. B4 con Gemini sobre las ventanas

```powershell
python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\salidas\principito\b4_gemini `
  --modo zero-shot `
  --proveedor gemini `
  --modelo gemini-3.1-flash-lite `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt" `
  --pausa 4 --guardar-crudas
```

Resultado registrado: 433 entidades, 47 relaciones y 58 rutas; 207 `ok`, 98
`no_spatial_content` y 0 `error`; 305/305 documentos válidos.

### 12.5. Resumen comparativo del libro

```powershell
python -X utf8 05_implementacion/demo/resumir_libro.py
```

Salida: `05_implementacion/datos/reportes/principito.md` y
`principito.json`.

---

## 13. Visor y portero geográfico (requiere el material local del libro)

> Los comandos de esta sección leen las salidas de la sección 12. Sin el texto
> local de «El Principito», no hay nada que visualizar ni procesar. Los
> resultados se escriben en rutas ignoradas por Git.

### 13.1. Visor HTML y auditoría

```powershell
python -X utf8 05_implementacion/demo/visualizar_principito.py
```

Genera:

- `05_implementacion/datos/reportes/principito_visor.html`
- `05_implementacion/datos/reportes/principito_auditoria.md`

Abre el HTML en el navegador. Es autocontenido y no requiere servidor.

### 13.2. Portero de admisión geográfica

```powershell
cd 05_implementacion
python -X utf8 -m extraccion.portero `
  --entrada datos\salidas\principito\b4_gemini `
  --ventanas ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\reportes `
  --json portero_b4.json --md portero_b4.md `
  --sistema b4_gemini
```

Resultado registrado sobre B4:

| Decisión | Entidades |
|---|---|
| `lugar` | 128 |
| `marco` | 149 |
| `generico` | 37 |
| `no_lugar` | 88 |
| `dudoso` | 31 |

El portero no modifica los documentos ni mide precisión: registra decisiones y
deja los casos ambiguos para adjudicación humana.

Para B0:

```powershell
python -X utf8 -m extraccion.portero `
  --entrada datos\salidas\principito\b0 `
  --ventanas ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\reportes `
  --json portero_b0.json --md portero_b0.md `
  --sistema b0
```

---

## 14. Regenerar el informe

> **Cuidado:** `construir_informe.py` **sobrescribe**
> `03_informe_actual/Informe_Avance.md` a partir de los capítulos de
> `_fuentes/`. Si editaste el informe directamente, haz una copia o un commit
> antes.

```powershell
python -X utf8 03_informe_actual/herramientas/construir_informe.py
```

Genera:

- `03_informe_actual/Informe_Avance.md`
- `03_informe_actual/Informe_Avance.docx`

Requiere `python-docx`. El formato de referencia está en
`01_formato_informe/`.

---

## 15. Anotación humana

Sigue la guía detallada: [`docs/guia_anotacion_detallada.md`](guia_anotacion_detallada.md).

Resumen del flujo:

1. Preparar INCEpTION con `06_corpus/plantillas/configuracion_incepcion.md`.
2. Resolver los 10 casos de calibración (`06_corpus/piloto/calibracion.csv`).
3. Hacer la prueba de 3 oraciones (`06_corpus/piloto/prueba_anotacion/`).
4. Anotar las 50 oraciones.
5. Exportar WebAnno TSV 3.3 a `06_corpus/piloto/anotaciones/tsv/A/`.
6. Convertir a JSON:

```powershell
python -X utf8 06_corpus/herramientas/convertir_incepcion.py tsv-a-json `
  --entrada 06_corpus/piloto/anotaciones/tsv/A `
  --salida 06_corpus/piloto/anotaciones/json/A `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --anotador A
```

7. Validar:

```powershell
python -X utf8 06_corpus/herramientas/validar_anotaciones.py `
  --anotaciones 06_corpus/piloto/anotaciones/json/A `
  --textos 06_corpus/piloto/documentos
```

8. Calcular acuerdo cuando existan A y B:

```powershell
python -X utf8 06_corpus/herramientas/acuerdo.py `
  --a 06_corpus/piloto/anotaciones/json/A `
  --b 06_corpus/piloto/anotaciones/json/B `
  --oraciones 06_corpus/piloto/oraciones_piloto.jsonl `
  --json 06_corpus/registros/acuerdo_piloto.json
```

El código de salida es 0 solo si se cumplen los umbrales de la guía; 1 indica
que algún umbral no se alcanzó.

### 15.1. Verificar el paquete de anotación

```powershell
python -X utf8 06_corpus/herramientas/verificar_paquete.py
python -X utf8 06_corpus/herramientas/verificar_ejemplos_diseno.py
```

Ambos trabajan en directorios temporales y no modifican el repositorio.
`verificar_paquete.py` devuelve 0 si las siete comprobaciones pasan.

---

## 16. Qué significan los resultados

| Cifra | Qué mide | Qué **no** mide |
|---|---|---|
| 109/18/23 de B0 | cobertura del gazetteer y las reglas sobre el piloto | precisión contra gold |
| F1 = 1.000 de `b0_autoevaluacion.md` | que el arnés compara B0 consigo mismo | calidad del extractor |
| 433/47/58 de B4 en «El Principito» | volumen extraído y validez de formato | corrección semántica |
| 128 `lugar` del portero | decisiones léxicas del prototipo | verdad geográfica |
| Concordancia B1↔B4 = 0,985 | estabilidad del pipeline | precisión |
| 277 pruebas | comportamiento del código | calidad lingüística |

**No hay gold humano todavía.** La evaluación real (precisión, recall, F1)
requiere completar la anotación del piloto y adjudicar los desacuerdos.

---

## 17. Secuencia completa desde cero

Si quieres reproducir todo lo que no requiere claves:

```powershell
# 0. Entorno
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# 1. Pruebas
cd 05_implementacion
cmd /c "python -X utf8 -m unittest discover -s pruebas"

# 2. Selección del corpus (desde la raíz)
cd ..
python -X utf8 06_corpus/herramientas/extraer_candidatas.py
python -X utf8 06_corpus/herramientas/seleccionar_piloto.py

# 3. B0
cd 05_implementacion
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0

# 4. Autoevaluación
python -X utf8 -m evaluacion.evaluar `
  --gold datos\salidas\b0 `
  --pred datos\salidas\b0 `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --json datos\reportes\b0_autoevaluacion.json `
  --markdown datos\reportes\b0_autoevaluacion.md `
  --iteraciones 200 --sistema b0_reglas

# 5. Validación
python -X utf8 ..\06_corpus\herramientas\validar_anotaciones.py `
  --anotaciones datos\salidas\b0 --excluir "_*.json"

# 6. B4 sin red
python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b4_demo `
  --proveedor guion --guion datos\pruebas\guion_b0.json --sin-cache

# 7. Verificación del paquete de anotación
cd ..
python -X utf8 06_corpus/herramientas/verificar_paquete.py
python -X utf8 06_corpus/herramientas/verificar_ejemplos_diseno.py
```

Los pasos con LLM real y la demo con Gemini requieren clave y se ejecutan aparte
(§9–§12).

---

## 18. Limpieza

Puedes borrar sin miedo:

- `05_implementacion/datos/cache/` (se regenera).
- `05_implementacion/datos/salidas/demo/` y `.../principito/` si necesitas
  espacio; se regeneran con los comandos de este documento.
- `__pycache__/` y `*.pyc`.

No borres:

- `06_corpus/piloto/` ni sus anotaciones.
- `06_corpus/esquema/` ni `04_diseno/`.
- `05_implementacion/datos/pruebas/` (guiones y fixtures).
- Los reportes que cites en el informe, salvo que puedas regenerarlos.

---

## 19. Problemas frecuentes

| Síntoma | Solución |
|---|---|
| `ModuleNotFoundError: baselines` | ejecuta desde `05_implementacion` o agrega la raíz al `PYTHONPATH` |
| `FileNotFoundError` en una ruta relativa | revisa desde qué carpeta estás ejecutando |
| `UnicodeEncodeError` | usa `python -X utf8` |
| `ErrorLLM: falta GEMINI_API_KEY` | exporta la variable o usa `--api-key-file` |
| Gemini devuelve 429 | espera, usa `--pausa`, caché y reanudación |
| El validador marca `A019` | los offsets no coinciden con el texto; vuelve a exportar |
| El runner devuelve 1 | hubo documentos con `status = error`; revisa `_resumen.json` |
| `--sobrescribir` no cambia nada | la caché devuelve la misma respuesta; usa `--sin-cache` |
| El visor no muestra datos | faltan salidas en `datos/salidas/principito/` |
| `construir_informe.py` borró mis cambios | el script sobrescribe el `.md`; recupera con Git |

Si nada funciona, vuelve a [`docs/instalacion.md`](instalacion.md) y ejecuta la
prueba de humo.
