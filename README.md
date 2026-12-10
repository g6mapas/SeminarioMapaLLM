# SeminarioMapaLLM

**Extracción robusta, trazable y evaluable de información espacial desde textos en español, con modelos de lenguaje (LLM) y validación determinista.**

Este repositorio reúne el corpus, el esquema de anotación, las herramientas, los baselines y la documentación de un proyecto de título de Ingeniería Civil Informática. El objetivo final es transformar narraciones y textos históricos o geográficos en una representación espacial estructurada que pueda convertirse en un mapa, sin delegar los cálculos geométricos al LLM.

> **Estado (diciembre de 2026):** el paquete del piloto, el esquema v0.2, las herramientas de anotación, los baselines B0/B1/B2/B4, el segmentador de textos largos y el prototipo de portero geográfico están implementados y probados. **La anotación humana de las 50 oraciones del piloto todavía no se ha ejecutado**, por lo que no existe un *gold* humano ni métricas de precisión. Las cifras que se muestran son de cobertura, validez, estabilidad y concordancia, no de calidad.

---

## 1. Qué puedes hacer con este repositorio

| Quiero… | Empieza por… |
|---|---|
| Entender el proyecto y su alcance | [`00_instrucciones/00_Contexto_y_alcance.md`](00_instrucciones/00_Contexto_y_alcance.md) |
| Instalar todo desde cero | [`docs/instalacion.md`](docs/instalacion.md) |
| Ejecutar lo que ya está hecho y ver resultados | [`docs/ejecucion.md`](docs/ejecucion.md) |
| Anotar el corpus como humano | [`docs/guia_anotacion_detallada.md`](docs/guia_anotacion_detallada.md) (guía extensa) y [`04_diseno/Guia_Anotacion.md`](04_diseno/Guia_Anotacion.md) (referencia normativa) |
| Saber qué falta y en qué orden | [`docs/siguientes_pasos.md`](docs/siguientes_pasos.md) |
| Entender la organización de carpetas | [`docs/estructura_repositorio.md`](docs/estructura_repositorio.md) |
| Revisar licencias, privacidad y manejo de claves | [`docs/datos_licencias_seguridad.md`](docs/datos_licencias_seguridad.md) |
| Contribuir con cambios | [`CONTRIBUTING.md`](CONTRIBUTING.md) |

---

## 2. Inicio rápido (5 minutos, sin red ni claves)

Requisitos: **Python 3.11 o superior** y **Git** (opcionales para esta prueba: Java e INCEpTION). Si no los tienes, sigue [`docs/instalacion.md`](docs/instalacion.md).

```powershell
# 1. Clonar y entrar al repositorio
git clone <URL-DEL-REPOSITORIO>
cd SeminarioMapaLLM

# 2. Crear un entorno virtual e instalar dependencias
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 3. Comprobar que todo está instalado
python -c "import jsonschema, matplotlib, docx, PIL; print('dependencias OK')"

# 4. Ejecutar la suite de pruebas (no requiere red)
cd 05_implementacion
cmd /c "python -X utf8 -m unittest discover -s pruebas"
cd ..

# 5. Ejecutar el baseline determinista B0 sobre el piloto
cd 05_implementacion
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0
cd ..
```

Resultado esperado del paso 4: `Ran 277 tests ... OK (skipped=6)` si no está el texto de «El Principito». Resultado esperado del paso 5: 50 documentos, 109 entidades, 18 relaciones y 23 rutas; los detalles quedan en `05_implementacion/datos/salidas/b0/`.

> En macOS/Linux, activa el entorno con `source .venv/bin/activate` y usa `python -X utf8 -m ...` con las rutas en `/`. Los comandos completos están en [`docs/ejecucion.md`](docs/ejecucion.md).

---

## 3. Mapa del repositorio

```text
SeminarioMapaLLM/
├── README.md                     ← este archivo
├── CONTRIBUTING.md               ← cómo colaborar
├── requirements.txt              ← dependencias de Python
├── .env.example                  ← variables de entorno (sin claves reales)
├── docs/                         ← guías operativas para personas nuevas
│   ├── instalacion.md
│   ├── ejecucion.md
│   ├── guia_anotacion_detallada.md
│   ├── siguientes_pasos.md
│   ├── estructura_repositorio.md
│   ├── datos_licencias_seguridad.md
│   └── _historico/               ← documentos antiguos, solo referencia
├── 00_instrucciones/             ← contexto, reglas de trabajo, estructura del informe
├── 01_formato_informe/           ← plantilla PTICI, rúbrica y logo
├── 02_papers/                    ← local, no versionado (licencias de terceros)
├── 03_informe_actual/            ← informe de avance, fuentes, figuras y respaldos
├── 04_diseno/                    ← esquema de anotación, guía y notas de diseño
├── 05_implementacion/            ← código: baselines, evaluación, pruebas, salidas
├── 06_corpus/                    ← corpus piloto, ampliación, demo y herramientas
│   └── principito/               ← local, no versionado (solo README)
└── 07_presentaciones/            ← local, no versionado (material de difusión)
```

La explicación detallada de cada carpeta y de las convenciones de nombres está en [`docs/estructura_repositorio.md`](docs/estructura_repositorio.md).

> **Material no distribuido:** por licencias y tamaño, el repositorio **no incluye**
> `02_papers/`, `07_presentaciones/` ni el texto de «El Principito» con sus
> derivados (`06_corpus/principito/` y las salidas/reportes del libro). Se
> conservan en la copia local de trabajo y están cubiertos por `.gitignore`. Los
> comandos para regenerar lo que dependa de ellos están en
> [`docs/ejecucion.md`](docs/ejecucion.md); el detalle legal, en
> [`docs/datos_licencias_seguridad.md`](docs/datos_licencias_seguridad.md).

---

## 4. Qué está implementado y qué no

### Implementado y probado

- **Esquema de anotación v0.2** y su JSON Schema ejecutable (`06_corpus/esquema/spatial-annotation-0.2.json`).
- **Corpus piloto** de 50 oraciones en español, con fichas de contexto.
- **Herramientas de anotación**: conversor INCEpTION ↔ JSON, validador de invariantes A000–A026, cálculo de acuerdo interanotador.
- **Baselines**:
  - **B0**: reglas deterministas + gazetteer, sin LLM.
  - **B1**: extracción *zero-shot* con LLM.
  - **B2**: extracción *few-shot* con LLM.
  - **B4**: pipeline lineal con preprocesamiento, reparaciones y validadores deterministas.
- **Arnés de evaluación**: métricas por documento, micro/macro, bootstrap e intervalos de confianza.
- **Segmentador de textos largos** en ventanas de oraciones con offsets, aplicado a «El Principito».
- **Demostración sin gold** sobre un cuento corto con controles negativos.
- **Prototipo de portero de admisión geográfica** (v0.3 en borrador).
- **Suite de pruebas**: 277 pruebas `unittest`.

### Pendiente

- **Anotación humana del piloto** y doble anotación del 20 %.
- **Cálculo del acuerdo real** y adjudicación.
- **Congelamiento del esquema v1.0** y del corpus piloto v1.0.
- **Revisión humana de la ampliación** de 450 oraciones.
- **Evaluación de los baselines contra gold humano** (precisión, recall, F1).
- **Módulos M2–M5** (clasificación de lugares, anclaje, validación de coherencia y mapa).
- **Baseline B3** (ajuste ligero LoRA/QLoRA) y **B5** (extractor Actor–Crítico).

El detalle priorizado, con criterios de aceptación, está en [`docs/siguientes_pasos.md`](docs/siguientes_pasos.md).

---

## 5. Resultados que existen (y cómo interpretarlos)

Estas cifras están respaldadas por artefactos del repositorio, pero **no miden precisión** porque no hay gold humano:

| Resultado | Cifra | Dónde verlo |
|---|---|---|
| Corpus total seleccionado | 500 oraciones (50 piloto + 450 ampliación) | `06_corpus/ampliacion/seleccion/corpus_500.csv` |
| Baseline B0 sobre el piloto | 109 entidades, 18 relaciones, 23 rutas | `05_implementacion/datos/salidas/b0/` |
| Validez de formato de B0 | 50 de 50 documentos válidos | `05_implementacion/datos/salidas/b0/_validacion.json` |
| B4 sin red (guion derivado de B0) | 109/18/23, 0 reparaciones, 0 inconsistencias | `05_implementacion/datos/salidas/b4_demo/` |
| Demo con Gemini (16 oraciones + 8 controles) | 33/10/8 en B1; 0/8 falsos positivos | `05_implementacion/datos/reportes/demo_gemini.md` |
| «El Principito» · B4 (local) | 433 entidades, 47 relaciones, 58 rutas; 305/305 válidos | `05_implementacion/datos/salidas/principito/b4_gemini/` (no versionado) |
| «El Principito» · portero (local) | 128 `lugar`, 149 `marco`, 37 `generico`, 88 `no_lugar`, 31 `dudoso` | `05_implementacion/datos/reportes/portero_b4.md` (no versionado) |
| Pruebas automatizadas | 277 pruebas correctas | `05_implementacion/pruebas/` |

> **Advertencia:** el F1 = 1,000 de `b0_autoevaluacion.md` es B0 contra B0. Es una prueba de humo del arnés, no una medida de calidad. No debe presentarse como resultado de investigación.

> **Filas de «El Principito»:** solo se pueden reproducir si el texto está en tu copia local. Sus salidas, reportes y visor no se publican en el repositorio.

---

## 6. Seguridad, claves y datos

- **Nunca** escribas una API key, contraseña o token en un archivo versionado. Usa variables de entorno o un archivo local fuera del repositorio.
- El repositorio **no contiene claves reales**. `.gitignore` excluye `.env`, `*.key`, `gemini_api_key.txt` y archivos similares.
- Para Gemini, el código lee `GEMINI_API_KEY`, `GOOGLE_API_KEY` o `--api-key-file`. Instrucciones exactas en [`docs/instalacion.md`](docs/instalacion.md) y [`docs/ejecucion.md`](docs/ejecucion.md).
- El repositorio excluye por defecto `02_papers/`, `07_presentaciones/` y el texto de «El Principito» con sus derivados. Si agregas material de terceros, revisa su licencia antes de publicarlo. Ver [`docs/datos_licencias_seguridad.md`](docs/datos_licencias_seguridad.md).
- Si una clave se filtró por accidente: revócala, genera una nueva y limpia el historial de Git. No basta con borrar el archivo en un commit posterior.

---

## 7. Cómo colaborar

1. Lee [`docs/instalacion.md`](docs/instalacion.md) y [`docs/ejecucion.md`](docs/ejecucion.md).
2. Crea una rama por cambio: `feat/...`, `fix/...`, `docs/...`.
3. No subas claves, datos personales ni archivos generados innecesarios.
4. Ejecuta la suite de pruebas antes de abrir un *pull request*.
5. Actualiza la documentación cuando cambies una ruta, un comando o un contrato de datos.
6. Sigue [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## 8. Licencia

El código original se comparte para colaboración académica. Los textos, papers, imágenes y presentaciones de terceros conservan sus propias licencias y **no** se relicencian por este repositorio. Lee [`docs/datos_licencias_seguridad.md`](docs/datos_licencias_seguridad.md) antes de reutilizar o publicar cualquier material.

---

## 9. Contacto y contexto académico

Proyecto de título de Ingeniería Civil Informática. La información de autores, profesores guía y correferente está en la portada del informe (`03_informe_actual/Informe_Avance.md`) y en la documentación de contexto (`00_instrucciones/00_Contexto_y_alcance.md`).
