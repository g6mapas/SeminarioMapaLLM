# 05 — Implementación

> **Propósito:** documentar la arquitectura de software, el estado real del código y los procedimientos de reproducción del prototipo.
>
> **Estado (2026-11-18):** implementados el arnés de evaluación, los baselines B0, B1, B2 y B4, el segmentador de textos largos y el prototipo de portero de admisión geográfica. El ajuste ligero B3, el extractor Actor–Crítico B5 y los módulos M2–M5 siguen pendientes. La guía operativa de arranque está en `docs/instalacion.md` y `docs/ejecucion.md`.
>
> **Alcance vigente (propuesta en revisión):** el núcleo es la extracción robusta, trazable y evaluable de información espacial desde textos en español. El motor determinista, el solver y la visualización se conservan como demostración mínima de extremo a extremo y como evaluación secundaria. El contrato de datos es `04_diseno/Esquema_Anotacion_v0.2.md` y su forma ejecutable es `06_corpus/esquema/spatial-annotation-0.2.json`.
>
> **Dependencia:** las decisiones abiertas de `04_diseno/README.md` y la aprobación de `04_diseno/Propuesta_Extraccion_Robusta.md` condicionan la fase del extractor iterativo. El arnés y los baselines no dependen de esa aprobación.

---

## 1. Estado de implementación

| Componente | Estado | Ubicación |
|---|---|---|
| Esquema de anotación v0.2 | Borrador validado | `04_diseno/Esquema_Anotacion_v0.2.md`, `06_corpus/esquema/spatial-annotation-0.2.json` |
| Corpus piloto | 50 oraciones seleccionadas y documentadas | `06_corpus/piloto/` |
| Herramientas de anotación | Validador, conversor INCEpTION y acuerdo | `06_corpus/herramientas/` |
| Arnés de evaluación | Implementado y probado | `05_implementacion/evaluacion/` |
| Baseline B0 (reglas) | Implementado y validado | `05_implementacion/baselines/b0_reglas.py` |
| Baselines B1/B2 (LLM) | Implementados con clientes OpenAI, Gemini, Ollama y guion | `05_implementacion/baselines/llm/` |
| Baseline B4 (lineal + reglas) | Implementado y probado de extremo a extremo | `05_implementacion/baselines/b4_lineal.py` |
| Demostración sin gold | Cuento de 16 oraciones, orquestador y resumen | `05_implementacion/demo/` |
| Segmentador de textos largos | Ventanas de 5 oraciones con solape 1 y offsets | `06_corpus/herramientas/segmentar_ventanas.py`, `06_corpus/principito/` |
| Portero de admisión geográfica | Prototipo determinista, 5 decisiones y filtros | `05_implementacion/extraccion/portero.py` |
| Suite de pruebas | 277 pruebas `unittest`, todas correctas | `05_implementacion/pruebas/` |
| Extractor Actor–Crítico (M1) | No iniciado | — |
| M2–M5 (clasificación, anclaje, validación, mapa) | No iniciados | — |

**Resultado de la autoevaluación de B0 sobre el piloto:** 50 documentos, 109 entidades, 18 relaciones y 23 rutas; 0 documentos inválidos; F1 = 1,000 en todas las métricas, EGR = 1,000, EM = 1,000 y SVR = 1,000. Esta cifra es una prueba de humo del arnés (B0 contra sí mismo), no una medida de calidad: la evaluación real requiere las anotaciones humanas.

**Resultado de la prueba de fontanería de B4:** con un guion derivado de B0, las 50 oraciones producen los mismos 109/18/23 elementos, 0 documentos inválidos y 50/50 documentos correctos en el validador de invariantes. La salida reproducible está en `datos/salidas/b4_demo/` y el guion en `datos/pruebas/guion_b0.json`. Al inyectar 50 incoherencias reparables (origen/destino invertidos, relaciones duplicadas y reflexivas), B4 las corrige todas y vuelve a F1 = 1,000 frente a B0; sin reparaciones, detecta 15 documentos inconsistentes. Esto verifica el flujo, no la calidad del extractor con un modelo real.

**Resultado de la segmentación de «El Principito»:** 1 206 oraciones en 28 bloques, agrupadas en 305 ventanas de cinco oraciones con solape de uno, sin cruzar capítulos y con 0 problemas de verificación de offsets. B0 sobre las ventanas produce 61 entidades, 0 relaciones y 44 rutas; 80 ventanas quedan en `ok` y 225 en `no_spatial_content`, sin documentos inválidos. La salida local está en `datos/salidas/principito/b0/` (no versionada); para reproducirla, ver `06_corpus/principito/README.md`. No hay gold y la licencia del texto está pendiente de confirmación.

**Resultado de B1 sobre «El Principito»:** 305 ventanas en 71,4 minutos; 424 entidades, 62 relaciones y 56 rutas; 204 `ok`, 98 `no_spatial_content` y 3 `error` (dos tiempos de espera y una cuota diaria agotada); tasa de extracción del 67,9 %. Los 305 documentos cumplen el esquema. En 17 ventanas el validador retiró un elemento; el runner ahora los cuenta como `con descartes` y no como inválidos, de modo que un descarte no aborta la ejecución. La concordancia B0↔B1 es baja (F1 de spans 0,161).

**Resultado de B4 sobre «El Principito»:** 433 entidades, 47 relaciones y 58 rutas; 207 `ok`, 98 `no_spatial_content` y 0 `error`; 305/305 documentos con esquema válido, 17 con descartes y 40 reparaciones deterministas. La concordancia B1↔B4 es alta (spans 0,985; relaciones 0,833; pasos 0,978), lo que indica que el pipeline apenas altera la salida del modelo. La auditoría muestra que las 433 entidades son 440 spans y 141 cabezas únicas: 334 menciones `fictional`, 55 `real` y 51 `unknown`, con solo 54 nombres propios. El visor `datos/reportes/principito_visor.html` y la auditoría `datos/reportes/principito_auditoria.md` permiten revisar mención por mención y comparar los topónimos con sus apariciones literales en el libro; no miden precisión.

**Resultado del portero sobre B4:** de las 433 entidades, 128 se proponen como `lugar`, 149 como `marco`, 37 como `generico`, 88 como `no_lugar` y 31 como `dudoso`. Se conservan 20 de 47 relaciones y 47 de 58 rutas. El portero no mide precisión ni modifica los documentos: registra cada decisión con su motivo y deja los casos ambiguos (`tierra` posesiva, `muro`, `farol`, deícticos sin antecedente) para adjudicación humana.

> **Material local:** el texto de «El Principito» y sus salidas/reportes no se
> publican en el repositorio. Los comandos de las secciones 6.10 y 6.11 siguen
> siendo válidos si el texto está en local; ver `06_corpus/principito/README.md`.

---

## 2. Principio de arquitectura

El sistema se organiza en dos capas con responsabilidades separadas.

1. **Capa de extracción y evaluación (fase actual).** Convierte oraciones en documentos conformes al esquema v0.2 y mide la calidad de esa conversión. Es determinista en la evaluación y reproducible en los baselines.
2. **Capa de demostración de extremo a extremo (fase secundaria).** Toma la representación extraída, la clasifica, la ancla, valida su coherencia y genera un mapa.

```text
Texto
  ↓
[M1] Extractor (lineal primero; Actor–Crítico después)  → documento v0.2
  ↓
[Evaluación] gold vs. pred  → métricas, intervalos bootstrap, ablaciones
  ↓
[M2] Clasificador de lugares  → real / histórico / ficticio / mixto / desconocido
  ↓
[M3] Anclaje espacial         → geocoding (real) + solver (ficticio)
  ↓
[M4] Validador de coherencia  → conflictos y posiciones corregidas
  ↓
[M5] Generador cartográfico   → GeoJSON + visualización
```

**Reglas de diseño:**

- Ningún módulo de cálculo geométrico puede depender de un LLM.
- La extracción debe conservar evidencia textual y offsets verificables.
- La evaluación no comparte código con los sistemas evaluados salvo las utilidades de carga y normalización.
- Los errores se propagan como `warnings`, descartes registrados o conflictos; no se silencian.

---

## 3. Estructura de directorios

```text
05_implementacion/
  README.md
  baselines/
    __init__.py
    comun.py                  # carga, documento base, limpieza y normalización
    gazetteer.json            # 112 lugares reales e históricos con alias
    b0_reglas.py              # baseline determinista B0
    b4_lineal.py              # baseline B4: pipeline lineal + validadores
    llm/
      __init__.py
      cliente.py              # clientes OpenAI-compatible, Gemini, Ollama y guion
      prompts.py              # prompts zero-shot y few-shot
      ejemplos_fewshot.json   # 5 ejemplos sintéticos validados
      runner.py               # runner B1/B2 con reanudación y sidecar
  demo/
    ejecutar_demo.py          # orquesta B0, B1, B1 repetido, B2 y B4 con Gemini
    resumir_demo.py           # cobertura, validez, estados y concordancia sin gold
    resumir_libro.py          # resumen de B0/B1/B4 sobre «El Principito»
    visualizar_principito.py  # visor HTML y auditoría de menciones del libro
    lanzar_b4_principito.py   # espera a la cuota y lanza B4 con la caché de B1
  evaluacion/
    __init__.py
    metricas.py               # métricas por documento y agregación micro/macro
    bootstrap.py              # intervalos bootstrap y comparación pareada
    evaluar.py                # CLI del arnés
  pruebas/
    __init__.py
    ayudas.py                 # fixtures sintéticos compartidos
    test_metricas.py
    test_bootstrap.py
    test_comun.py
    test_b0.py
    test_b4.py
    test_llm.py
    test_evaluar.py
    test_ampliacion.py
    test_demo.py              # orquestador y resumen sin gold
    test_segmentador.py       # ventanas, offsets y regresión del libro
    test_visualizacion.py     # visor HTML y auditoría de menciones
  datos/
    pruebas/guion_demo.json   # respuesta de ejemplo para el cliente guion
    pruebas/guion_b0.json     # guion derivado de B0 para reproducir B4
    salidas/b0/               # 50 documentos de B0 + _validacion.json + _resumen.json
    salidas/b4_demo/          # 50 documentos de B4 con guion derivado de B0
    salidas/demo/             # B0, B1, B1 repetido, B2 y B4 sobre el cuento
    salidas/principito/       # local, no versionado: B0, B1 y B4 sobre el libro
    reportes/                 # reportes de evaluación, visor y auditoría
```

Los artefactos de `datos/` son reproducibles y no forman parte del código. Las salidas de demostración de B1/B2 se generan bajo demanda y no se versionan.

---

## 4. Arnés de evaluación

### 4.1 Entradas

- `--gold DIR`: directorio con un `.json` por documento de referencia.
- `--pred DIR`: directorio con un `.json` por documento predicho.
- `--oraciones JSONL|CSV`: metadatos opcionales de `doc_id` y `estrato` para el desglose por estrato.
- `--esquema RUTA`: JSON Schema alternativo; por defecto usa `06_corpus/esquema/spatial-annotation-0.2.json`.
- `--excluir PATRON`: excluye archivos de la predicción por patrón glob; se puede repetir.

El `doc_id` se toma del contenido del documento, no del nombre del archivo. Si hay `doc_id` duplicados o falta el campo, el arnés falla con código 2.

### 4.2 Regímenes de coincidencia

| Elemento | Estricto | Relajado |
|---|---|---|
| Entidades | Spans idénticos | Spans con solapamiento, emparejamiento greedy uno a uno por mayor solapamiento |
| Relaciones | Entidades de origen y destino emparejadas, predicado y categoría iguales, evidencia solapada | Igual que el estricto, sin exigir la categoría |
| Rutas | Actor, secuencia de acciones y landmarks emparejados por span | — |

Las relaciones y los *landmarks* de las rutas se comparan en el espacio de entidades de la referencia, no por ID. Así, dos sistemas pueden numerar las entidades de forma distinta sin que ello cuente como error. Una relación cuyas entidades no se emparejan no es comparable y no entra en el cálculo. Una ruta sin pareja cuenta como desacuerdo total.

### 4.3 Métricas

- **Spans exactos y relajados:** precisión, recall y F1.
- **Tipos:** exactitud, F1 y macro-F1 por tipo de entidad.
- **Clase de lugar y tipo de mención:** exactitud sobre entidades emparejadas.
- **Relaciones:** F1 laxa, F1 estricta y macro-F1 por predicado y por categoría.
- **Rutas:** F1 de pasos, similitud media de secuencia y tasa de rutas exactas.
- **EGR (*Evidence Grounding Rate*):** proporción de elementos predichos con evidencia textual válida.
- **EM (*Exact Match*):** proporción de documentos idénticos al gold en su forma canónica.
- **SVR (*Schema Validity Rate*):** proporción de predicciones válidas contra el esquema.

Un F1 sin casos reales ni predichos es indefinido (`None`) y no entra en el bootstrap. Si hay casos reales pero ningún acierto, el F1 es 0.

### 4.4 Bootstrap

`evaluacion/bootstrap.py` remuestrea por documento, no por elemento, porque los documentos son la unidad independiente del corpus. Para cada réplica recalcula todas las métricas desde los conteos por documento, de modo que la micro-agregación se mantiene coherente. También implementa una comparación pareada entre dos sistemas con intervalo y valor `p`.

### 4.5 SVR y sidecar

La tasa de validez de esquema se lee del sidecar `_validacion.json` que generan los baselines. Si no existe, el arnés valida directamente cada predicción. El sidecar registra `schema_ok`, errores, descartes y avisos por documento; un payload puede producir un documento final válido y, aun así, quedar marcado como `schema_ok=False` si el normalizador descartó elementos estructurales.

### 4.6 Salidas

- Informe JSON con metadatos, agregado global, desglose por estrato, métricas por documento, errores de esquema, conteo de `status` e intervalos bootstrap.
- Informe Markdown con tablas legibles para revisión, incluida la sección «Estado de los documentos» y el conteo de vacíos inesperados.
- Código de salida 0 si la evaluación se completa; 2 si no hay documentos comunes o las entradas son inválidas.

---

## 5. Baselines

### 5.1 B0 — reglas deterministas

B0 es la cota inferior del protocolo. No usa modelos de lenguaje. Detecta menciones con un gazetteer curado de 112 lugares reales e históricos y con patrones de sustantivos espaciales; extrae relaciones y rutas con patrones léxicos.

- **Entidades:** gazetteer, tipos por cabeza nominal, detección de nombres propios y filtros de solapamiento.
- **Relaciones:** dirección, distancia, topología y conectividad a partir de preposiciones y locuciones.
- **Rutas:** verbos de movimiento (`depart`, `arrive`, `cross`, `follow`, `return`, etc.), actor y medio.
- **Origen y destino:** solo se declaran cuando el primer paso es `depart` y el último es `arrive`; si la ruta continúa, el extremo queda indeterminado. Esto mantiene la coherencia con la invariante A016.
- **Gazetteer honesto:** no contiene lugares ficticios propios del corpus (Vardhal, Bruma, Alderán, Elyria, etc.) para no inflar artificialmente el baseline.

Salida: un `.json` por oración, `_validacion.json` y `_resumen.json`.

### 5.2 B1 y B2 — extracción con LLM

- **B1:** prompt zero-shot con el contrato de salida y el esquema.
- **B2:** prompt few-shot con cinco ejemplos sintéticos validados.
- **Clientes:** OpenAI-compatible (`--proveedor openai`), Gemini nativo (`--proveedor gemini`), Ollama (`--proveedor ollama`) y guion offline (`--proveedor guion`).
- **Gemini:** usa `generateContent` con `responseMimeType = application/json`. La clave se lee de `GEMINI_API_KEY`, `GOOGLE_API_KEY` o `--api-key-file`; el modelo por defecto es `gemini-3.1-flash-lite`.
- **Caché:** persistente por hash de los mensajes; evita repetir llamadas idénticas.
- **Reanudación:** omite documentos ya escritos salvo `--sobrescribir`.
- **Robustez:** limpia cercas Markdown y prosa alrededor del JSON, valida y normaliza el payload, reasigna IDs duplicados, corrige textos de spans y descarta elementos inválidos con registro.
- **Realineación de spans:** si una mención de entidad está desplazada, se busca la forma más específica (`surface_forms`, `head`, `attributes.name`) y se incluye el determinante independiente. Si la evidencia de una relación o de un paso no contiene el predicado o la acción, se busca la pista léxica correspondiente; en todos los casos, si el fragmento queda corto, se extiende hasta el argumento ancla sin cruzar puntuación. Cada ajuste queda como advertencia `span realineado de (a, b) a (c, d)`.
- **Crudas:** `--guardar-crudas` conserva la respuesta original por documento para auditoría.
- **Errores:** una respuesta no interpretable produce un documento con `status = "error"` y `warning` `error_llm:*`, se registra en `_resumen.json` y el runner devuelve código 1.

El cliente guion permite probar todo el flujo sin red ni credenciales.

### 5.3 B4 — pipeline lineal con validadores deterministas

B4 implementa el Hito A de la propuesta: `preprocesar → extraer → validar esquema → reparar → validar reglas → finalizar`, sin bucle de crítica ni de reparación con LLM. La numeración sigue la propuesta canónica, donde B3 está reservado para LoRA/QLoRA.

- **Preprocesamiento:** detecta candidatos del gazetteer y los inyecta en el prompt como notas orientativas. No impone spans ni tipos: el modelo decide. Se desactiva con `--sin-candidatos`.
- **Extracción:** reutiliza el cliente y los prompts de B1/B2; acepta `zero-shot` y `few-shot`.
- **Validación de esquema:** el normalizador de `comun.py` limpia el payload, reasigna IDs, corrige textos de spans y descarta elementos inválidos con registro.
- **Reparaciones deterministas:** elimina relaciones reflexivas (R002) y duplicadas (R003); ajusta `origin` y `destination` a los extremos de la ruta solo si el primer paso es `depart` y el último `arrive` (P004/P005). No repara casos ambiguos. Se desactivan con `--sin-reparaciones`.
- **Validación de reglas:** comprueba spans (E001–E002), entidades e IDs (E003–E005), referencias, reflexividad, duplicados, evidencia, ciclos direccionales, distancias, `between` y relaciones inferidas (R001–R008), y rutas, pasos, extremos y actor (P001–P008).
- **Ciclos:** se detectan por proyección de los predicados cardinales sobre los ejes norte-sur y este-oeste; `A north_of B` y `B south_of A` son coherentes, mientras que dos aristas opuestas en el mismo eje forman un ciclo. Los ciclos se conservan como advertencia R005, no se reparan.

Salida: un `.json` por oración, `_validacion.json`, `_reglas.json`, `_resumen.json` y, con `--guardar-crudas`, `crudas/<doc_id>.txt`. Cada documento incluye `status` (`ok`, `no_spatial_content` o `error`), derivado del contenido final. El sidecar `_reglas.json` registra por documento el estado (`valid`, `valid_with_warnings`, `inconsistent`, `error_llm`), los problemas con código y ruta, y las reparaciones aplicadas. El runner devuelve código 1 si hay errores de comunicación o de formato.

### 5.4 Utilidades compartidas

`baselines/comun.py` concentra la carga de oraciones (JSONL/CSV), la construcción del documento base, la limpieza de JSON y la normalización de payloads. El normalizador es estricto: descarta explícitamente payloads donde `entities`, `relations` o `routes` no son listas, aunque sean valores vacíos o `null`, y lo registra como descarte.

### 5.5 Portero de admisión geográfica (prototipo)

`extraccion/portero.py` aplica la prueba de admisión de `04_diseno/Nota_Alcance_Geografico.md` sobre documentos ya extraídos. Es determinista, no llama a ningún modelo y no modifica los documentos de entrada: escribe únicamente un informe agregado en JSON y Markdown.

- **Decisiones:** `lugar`, `marco`, `generico`, `no_lugar` y `dudoso`. La decisión se acompaña de un motivo (`lugar`, `marco`, `tipo_geografico`, `no_lugar:animales`, `tierra_posesiva`, `deictico_sin_antecedente`, etc.) y de las reglas aplicadas.
- **Léxico:** `extraccion/lexico_portero.json` reúne 274 entradas de no-lugar en siete categorías (personas, animales, plantas, vehículos, objetos, sustancias y abstractos), 35 marcos, 54 lugares explícitos, genéricos, vagos, deícticos, ambiguos y contextos.
- **Reglas contextuales:** `tierra` mayúscula o con contexto de planeta es `marco`; con posesivo es `dudoso`; con indicios de suelo o material es `no_lugar`. «Todo el mundo» es `generico`, salvo en «por todo el mundo», que es `marco`.
- **Sugerencias v0.3:** cada entidad recibe una propuesta de `geographic_scope`, `map_role`, `mappable` y `sense`. `mappable` es relativa a `--marco` (`world` por defecto) y no se escribe en los documentos v0.2.
- **Relaciones y rutas:** una relación se descarta si depende de un no-lugar o de un genérico; `contains` exige que el destino sea `lugar` y el origen `lugar` o `marco`. En las rutas se retiran los pasos con landmark no-lugar y la ruta se conserva si queda al menos un paso (`motivo = pasos_descartados`).
- **Casos dudosos:** no se resuelven automáticamente. El informe los lista para que la adjudicación humana decida.

El prototipo no está conectado al validador A000–A026 ni al conversor de INCEpTION, y no produce gold.

---

## 6. Reproducción

Todos los comandos se ejecutan desde `05_implementacion`. En Windows con PowerShell conviene fijar `PYTHONIOENCODING=utf-8` y usar `cmd /c` cuando se necesite comprobar el código de salida real de la suite.

### 6.1 B0 sobre el piloto

```powershell
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0
```

### 6.2 Autoevaluación de B0

```powershell
python -X utf8 -m evaluacion.evaluar `
  --gold datos\salidas\b0 `
  --pred datos\salidas\b0 `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --json datos\reportes\b0_autoevaluacion.json `
  --markdown datos\reportes\b0_autoevaluacion.md `
  --iteraciones 200 `
  --sistema b0_reglas
```

### 6.3 Validación de invariantes

```powershell
python -X utf8 ..\06_corpus\herramientas\validar_anotaciones.py `
  --anotaciones datos\salidas\b0 `
  --excluir "_*.json"
```

Resultado esperado: `50 documentos, 50 OK, 0 con errores, 0 errores, 0 advertencias`.

### 6.4 B1/B2 con un LLM real

```powershell
python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b1 `
  --modo zero-shot `
  --proveedor openai `
  --modelo gpt-4o-mini `
  --guardar-crudas
```

Para B2, cambiar `--modo few-shot`. Para un modelo local, usar `--proveedor ollama --modelo <nombre> --base-url http://localhost:11434`.

Para Gemini:

```powershell
python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\demo\oraciones_demo.jsonl `
  --salida datos\salidas\demo\b1_gemini `
  --modo zero-shot `
  --proveedor gemini `
  --modelo gemini-3.1-flash-lite `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt"
```

`--api-key-file` evita escribir la clave en el historial de comandos. También se aceptan `GEMINI_API_KEY` y `GOOGLE_API_KEY`.

### 6.5 B1/B2 sin red

```powershell
python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b1_demo `
  --proveedor guion `
  --guion datos\pruebas\guion_demo.json
```

### 6.6 B4 con un LLM real

```powershell
python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b4 `
  --modo zero-shot `
  --proveedor openai `
  --modelo gpt-4o-mini `
  --guardar-crudas
```

Para B4 few-shot, añadir `--modo few-shot`. Para la ablación sin preprocesamiento, `--sin-candidatos`; para la ablación sin reparaciones, `--sin-reparaciones`.

### 6.7 B4 sin red

```powershell
python -X utf8 -m baselines.b4_lineal `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b4_demo `
  --proveedor guion `
  --guion datos\pruebas\guion_b0.json `
  --sin-cache
```

Resultado esperado: `Entidades: 109  Relaciones: 18  Rutas: 23`, `Reparaciones: 0`, `Inconsistentes: 0`, `Documentos inválidos: 0`.

El guion `guion_b0.json` se deriva de la salida de B0 y cubre las 50 oraciones. Para una prueba rápida de dos documentos, usar `guion_demo.json` con otro directorio de salida.

### 6.8 Suite de pruebas

```powershell
cmd /c "python -X utf8 -m unittest discover -s pruebas"
```

Resultado esperado: `Ran 277 tests ... OK` y código de salida 0. En un clon sin el texto de «El Principito» aparecen 6 pruebas omitidas (`OK (skipped=6)`): son la regresión sobre ese libro.

### 6.9 Demostración sin gold

```powershell
python -X utf8 05_implementacion\demo\ejecutar_demo.py `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt"
```

El orquestador ejecuta B0, B1, una repetición de B1 sin caché, B2 y B4 sobre `06_corpus/demo/oraciones_demo.jsonl` —16 oraciones narrativas y 8 controles negativos—, y escribe `datos/reportes/demo_gemini.md`. El informe reporta cobertura, validez, estados, estabilidad, concordancia y rechazo de los controles; **no calcula precisión** porque el cuento no tiene gold. En la última ejecución, los cinco sistemas rechazaron los 8 controles (0/8 falsos positivos), todos con `status = no_spatial_content`.

### 6.10 Visor y auditoría de «El Principito»

```powershell
python -X utf8 05_implementacion\demo\visualizar_principito.py
```

Genera `datos/reportes/principito_visor.html` —autocontenido, sin dependencias externas— y `datos/reportes/principito_auditoria.md`. El visor permite filtrar por sistema, tipo, clase de lugar, nombre propio, capítulo y búsqueda libre; tiene pestañas de entidades, relaciones, rutas, repeticiones y diagnóstico, y descarga CSV. La pestaña de diagnóstico separa **entidades** (objetos del JSON) de **menciones** (spans), muestra las cabezas más frecuentes y añade la columna «En el libro» para los lugares reales nombrados, con sus apariciones literales en el texto canónico.

El diagnóstico de la última ejecución muestra que las 433 entidades de B4 son 440 spans y 141 cabezas únicas (factor 3,12), con 334 menciones `fictional`, 55 `real` y 51 `unknown`; solo 54 tienen nombre propio. Las cabezas más frecuentes son «planeta» (68), «tierra» (30) y «estrellas» (29). Todos los spans coinciden con el recorte exacto del texto, de modo que el problema no es de offsets sino de qué se considera entidad geográfica. El visor no mide precisión: no hay gold.

### 6.11 Portero de admisión sobre «El Principito»

```powershell
python -X utf8 -m extraccion.portero `
  --entrada datos\salidas\principito\b4_gemini `
  --ventanas ..\06_corpus\principito\ventanas.jsonl `
  --salida datos\reportes `
  --json portero_b4.json --md portero_b4.md `
  --sistema b4_gemini
```

Produce `datos/reportes/portero_b4.json` y `portero_b4.md`. Con `--entrada datos\salidas\principito\b0` se obtiene el informe equivalente para B0 (`portero_b0.json`). `--marco narrative` permite sugerir mapeabilidad de lugares ficticios nombrados; el valor por defecto es `world`. El comando no altera los documentos de entrada.

---

## 7. Pruebas

La suite usa `unittest` de la biblioteca estándar; no requiere `pytest` ni `requests`. Cubre:

| Archivo | Cobertura |
|---|---|
| `test_metricas.py` | Spans exactos y relajados, relaciones por span, rutas, EGR, EM, SVR, F1 indefinido |
| `test_bootstrap.py` | Percentiles, intervalos, métricas indefinidas, comparación pareada y determinismo |
| `test_comun.py` | Limpieza de JSON, carga JSONL/CSV, `source`, documento base, normalización, descartes y realineación de spans |
| `test_b0.py` | Entidades, gazetteer, relaciones, rutas, coherencia origen/destino, CLI |
| `test_b4.py` | Candidatos del gazetteer, prompt, reparaciones, ciclos, rutas y CLI |
| `test_llm.py` | Cliente guion, caché, creación de clientes, Gemini, prompts, ejemplos, runner y reanudación |
| `test_evaluar.py` | Carga de directorios, estratos, esquema, CLI, sidecar y Markdown |
| `test_ampliacion.py` | Cuotas, fuentes, patrones espaciales, calidad y anclaje, particiones, selección, priorización y aplicación de la revisión |
| `test_demo.py` | Orquestador de la demo, clave ausente, comandos, resumen sin gold y controles negativos |
| `test_segmentador.py` | Canonicalización, cortes de oración, diálogos, ventanas, offsets y regresión del libro |
| `test_visualizacion.py` | Construcción de menciones, diagnóstico, duplicados, HTML y auditoría |
| `test_portero.py` | Léxico, decisiones, reglas contextuales, relaciones, rutas, CLI, determinismo y no modificación |

Las pruebas usan fixtures sintéticos y clientes guion. No crean un gold ficticio ni dependen de las anotaciones humanas.

---

## 8. Contratos entre módulos

Cada módulo consume y produce JSON validado contra el esquema v0.2.

```text
M1 → evaluación:  { entities[], relations[], routes[] }
M1 → M2:          { entities[].place_class, entities[].mention_type }
M2 → M3:          { entities[].place_class, entities[].mention_type }
M3 → M4:          { entities[].position, uncertainty }
M4 → M5:          { status, conflicts[], entities[].position_final }
M5 → salida:      FeatureCollection
```

Reglas:

- Ningún módulo modifica campos que no le corresponden.
- Los errores se propagan como `warnings` o `conflicts`, no se silencian.
- Cada transformación debe ser reproducible y quedar registrada en `metadata`.
- Durante la extracción, `position` es nula; solo M3 la asigna.

---

## 9. Configuración prevista

```yaml
llm:
  provider: local | api | guion
  model: string
  temperature: 0
  structured_output: true
  cache: true

geocoding:
  order: [geonames, nominatim, arcgis]
  timeout_s: 10

solver:
  method: least_squares
  max_iterations: 1000

validation:
  check_direction_cycles: true
  check_rcc8: true
  check_distance: true
  check_duplicates: true

output:
  format: geojson
  include_uncertainty: true
  include_evidence: true
```

La configuración todavía no se carga desde archivo; los parámetros se pasan por línea de comandos.

---

## 10. Hoja de ruta

1. Anotar manualmente las 50 oraciones del piloto y doble-anotar el 20 % para calcular el acuerdo real.
2. Ajustar la guía si no se alcanzan los umbrales de `04_diseno/Guia_Anotacion.md` §13; adjudicar y congelar el esquema v1.0.
3. Ejecutar B0, B1, B2 y B4 contra el gold humano y comparar con intervalos bootstrap.
4. Implementar el ajuste ligero LoRA/QLoRA y medirlo como B3.
5. Implementar el grafo Actor–Crítico sobre LangGraph y medirlo como B5.
6. Ejecutar las ablaciones A1–A7.
7. Implementar M2–M5 para la demostración de extremo a extremo.
8. Revisar la selección de la ampliación (450 oraciones) y cerrar el corpus de 500.

---

## 11. Riesgos y mitigaciones

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Alucinación del LLM | Alto | Esquema estricto, evidencia obligatoria, validadores deterministas |
| Auto-corrección poco fiable | Alto | El Crítico combina reglas y verificación semántica acotada; no depende solo de otro LLM |
| Ambigüedad de topónimos | Alto | Geocoding secuencial y desambiguación contextual |
| Contradicciones en ficción | Medio | Registro de conflictos y relajación controlada |
| Dependencia de APIs | Medio | Caché local, cliente Ollama y cliente guion |
| Costo de invocación | Medio | Modelos abiertos, caché por hash y lotes pequeños |
| Evaluación sin referencia | Alto | Anotación humana, doble anotación y acuerdo interanotador |
| Fuga entre particiones | Alto | Partición por documento, no por oración |

---

## 12. Limitaciones conocidas

- No existe todavía un gold humano: la única evaluación ejecutada es B0 contra sí mismo.
- El corpus suma 500 oraciones seleccionadas (50 piloto, 150 desarrollo y 300 prueba), particionadas por documento. Las 450 de la ampliación están pendientes de revisión humana y no se anotan todavía.
- B0 no detecta menciones discontinuas ni correferencia; su cobertura depende del gazetteer y de los patrones léxicos.
- B1 y B4 se han ejecutado con `gemini-3.1-flash-lite` sobre «El Principito»; el nivel gratuito impone 15 peticiones por minuto y 500 por día, de modo que las tandas grandes dependen de la caché y de reintentos.
- B4 repara solo casos no ambiguos; los ciclos y las referencias dudosas se reportan, no se corrigen.
- La suite no mide calidad lingüística ni acuerdo humano; solo verifica el comportamiento del código.
- El portero es un prototipo léxico: no resuelve la ambigüedad semántica fina (`tierra`, `muro`, `campo`, `banco`) y difiere esos casos a `dudoso`. No está integrado con el validador, el conversor ni el paquete de anotación, y la v0.3 sigue siendo un borrador.
- La licencia de «El Principito» no está confirmada documentalmente; el usuario asume su gestión.
- Los módulos M2–M5 y el extractor Actor–Crítico no están implementados.
