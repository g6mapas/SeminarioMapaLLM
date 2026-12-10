# Estructura del repositorio

> **Propósito:** explicar qué hay en cada carpeta, qué archivos son fuente de
> verdad, qué es generado y dónde debe ir un archivo nuevo.
>
> **Regla general:** las rutas de este documento son relativas a la raíz del
> repositorio (`SeminarioMapaLLM/`).

---

## 1. Vista general

```text
SeminarioMapaLLM/
├── README.md                         # puerta de entrada y resumen del proyecto
├── CONTRIBUTING.md                   # cómo colaborar y qué revisar antes de un PR
├── requirements.txt                  # dependencias de Python
├── .env.example                      # nombres de variables de entorno, sin claves
├── .gitignore                        # qué no se versiona
│
├── docs/                             # guías para personas nuevas
│   ├── instalacion.md                # instalar Python, Git, INCEpTION y claves
│   ├── ejecucion.md                  # ejecutar todo lo implementado
│   ├── guia_anotacion_detallada.md   # anotación humana paso a paso, con ejemplos
│   ├── siguientes_pasos.md           # hoja de ruta priorizada
│   ├── estructura_repositorio.md     # este documento
│   ├── datos_licencias_seguridad.md  # licencias, privacidad y manejo de claves
│   └── _historico/                   # documentos antiguos, solo referencia
│
├── 00_instrucciones/                 # contexto, reglas y estructura del informe
├── 01_formato_informe/               # plantilla PTICI, rúbrica y logo
├── 02_papers/                        # local, no versionado (licencias de terceros)
├── 03_informe_actual/                # informe vigente, fuentes, figuras y respaldos
├── 04_diseno/                        # esquema, guía de anotación y decisiones de diseño
├── 05_implementacion/                # código, pruebas, baselines y evaluación
├── 06_corpus/                        # corpus, plantillas, herramientas y demo
│   └── principito/                   # local, no versionado (solo README)
└── 07_presentaciones/                # local, no versionado (difusión)
```

---

## 2. Descripción de cada carpeta

### `docs/`

Guías operativas escritas para alguien que nunca ha visto el proyecto. No
contiene resultados de investigación ni decisiones de diseño: enlaza a las
carpetas que sí las contienen.

- `instalacion.md`: requisitos, instalación de Python/Git/INCEpTION y claves.
- `ejecucion.md`: comandos para reproducir cada resultado.
- `guia_anotacion_detallada.md`: versión extendida y con ejemplos de la guía de
  anotación.
- `siguientes_pasos.md`: qué falta, en qué orden y con qué criterio de cierre.
- `datos_licencias_seguridad.md`: qué se puede publicar y qué no.
- `_historico/`: documentos reemplazados. Se conservan para trazabilidad; no son
  la guía vigente.

### `00_instrucciones/`

Contexto y reglas de trabajo del seminario.

| Archivo | Contenido |
|---|---|
| `00_Contexto_y_alcance.md` | problema, objetivos, alcance, plan de seis etapas |
| `01_Reglas_de_trabajo.md` | fuente de verdad, convenciones, citas y control de cambios |
| `02_Estructura_del_informe.md` | capítulos y formato del informe |
| `03_Estado_del_arte_y_marco_teorico.md` | ejes teóricos y papers asociados |
| `04_Papers_y_referencias.md` | numeración y uso de las fuentes |
| `_archivo/` | instrucciones originales, solo históricas |

### `01_formato_informe/`

Plantilla y rúbrica del formato PTICI de la universidad, más el logo
institucional. `formato_ptici.md` es la referencia completa;
`formato_ptici_cheatsheet.md` es la versión rápida.

### `02_papers/` (local, no versionado)

19 papers del marco teórico, cada uno con su PDF y una transcripción o ficha en
Markdown. El prefijo numérico (`01`–`19`) es el identificador del paper y debe
coincidir con la primera línea del `.md`.

- **No se distribuyen en el repositorio.** Se conservan en la copia local de
  trabajo y `.gitignore` excluye la carpeta completa.
- `Seleccion Papers Principales.md`: justificación de la selección.
- Los PDF conservan la licencia original de sus autores. **No se relicencian**
  por este repositorio. Ver `docs/datos_licencias_seguridad.md`.

### `03_informe_actual/`

| Ruta | Tipo | Uso |
|---|---|---|
| `Informe_Avance.md` | **fuente de verdad** | informe vigente |
| `Informe_Avance.docx` | derivado | versión entregable; si difiere, prevalece el `.md` |
| `Referencias.md` | fuente | bibliografía |
| `Retroalimentacion_Avance.md` | fuente | comentarios del profesor guía |
| `_fuentes/` | histórico | capítulos sueltos y síntesis; no es la fuente vigente |
| `respaldos/` | histórico | copias fechadas del informe |
| `figuras/` | insumo | imágenes usadas por el informe |
| `herramientas/construir_informe.py` | código | ensambla el `.md` y genera el `.docx` |

> **Cuidado:** `construir_informe.py` **sobrescribe** `Informe_Avance.md` a
> partir de `_fuentes/`. No lo ejecutes si has editado el informe directamente
> sin haber respaldado o sincronizado los capítulos.

### `04_diseno/`

Decisiones de diseño y contratos de datos.

| Archivo | Contenido |
|---|---|
| `Esquema_Anotacion_v0.2.md` | contrato operativo de anotación |
| `Guia_Anotacion.md` | guía de referencia (resumen y reglas) |
| `Nota_Alcance_Geografico.md` | propuesta de portero geográfico y v0.3 |
| `Plan_Ampliacion_Corpus.md` | cómo pasar de 50 a 500 oraciones |
| `Propuesta_Extraccion_Robusta.md` | propuesta técnica y hoja de ruta |
| `README.md` | índice y decisiones abiertas |

La **guía extendida** para anotar está en
[`docs/guia_anotacion_detallada.md`](guia_anotacion_detallada.md). La guía de
`04_diseno/` sigue siendo la referencia normativa si hay contradicción.

### `05_implementacion/`

Todo el código ejecutable.

```text
05_implementacion/
├── baselines/          # B0, B4 y clientes/prompts LLM (B1/B2)
├── evaluacion/         # métricas, bootstrap y CLI del arnés
├── demo/               # orquestador, resumen, visor y lanzadores
├── extraccion/         # portero de admisión geográfica
├── pruebas/            # suite unittest (277 pruebas)
└── datos/
    ├── pruebas/        # guiones y fixtures de entrada
    ├── salidas/        # documentos JSON generados por los baselines
    ├── reportes/       # informes Markdown/JSON/HTML
    └── cache/          # caché de LLM (no se versiona)
```

Los artefactos de `datos/` son reproducibles. No los edites a mano: regenera el
comando que los produce. La caché y las respuestas crudas quedan fuera de Git.

### `06_corpus/`

El corpus y su paquete de anotación.

| Ruta | Contenido |
|---|---|
| `esquema/` | JSON Schema v0.2 (operativo), v0.3 (borrador) y ejemplo |
| `plantillas/` | documentos vacíos, ejemplos, tagsets, guía rápida y checklist |
| `herramientas/` | selección, conversión, validación, acuerdo y segmentación |
| `piloto/` | 50 oraciones, fichas de contexto y kit de anotación |
| `ampliacion/` | 450 oraciones planificadas y selección provisional |
| `demo/` | cuento original de 16 oraciones y 8 controles negativos |
| `principito/` | **local, no versionado**: solo el README que explica la ausencia |
| `registros/` | decisiones, composición del piloto y *change log* |

> El texto de «El Principito», sus ventanas y sus artefactos derivados no se
> publican por licencia sin confirmar. Ver `docs/datos_licencias_seguridad.md`.

Convenciones:

- Un documento del piloto es **una sola oración** (`P01.txt` … `P50.txt`).
- Los offsets del JSON son *code points* Unicode; los de WebAnno TSV son
  unidades UTF-16. El conversor traduce en ambos sentidos.
- Los IDs (`ent_NNN`, `rel_NNN`, `route_NNN`, `step_NNN`) se generan al exportar.
- `piloto/anotaciones/pruebas/` contiene fixtures: **no son gold**.

### `07_presentaciones/` (local, no versionado)

Presentaciones del proyecto en PDF y PowerPoint. Son material de difusión, no
fuente de verdad. **No se distribuyen en el repositorio**: se conservan en la
copia local y `.gitignore` excluye la carpeta completa.

---

## 3. Fuentes de verdad

| Tema | Fuente de verdad |
|---|---|
| Informe | `03_informe_actual/Informe_Avance.md` |
| Bibliografía | `02_papers/` (local, no versionado) + `03_informe_actual/Referencias.md` |
| Esquema de anotación | `04_diseno/Esquema_Anotacion_v0.2.md` y su JSON Schema |
| Reglas de anotación | `04_diseno/Guia_Anotacion.md` |
| Corpus piloto | `06_corpus/piloto/oraciones_piloto.jsonl` |
| Resultados de código | `05_implementacion/datos/` (regenerables) |
| Estado del código | `05_implementacion/README.md` |
| Plan de trabajo | `docs/siguientes_pasos.md` |

Si dos documentos difieren, gana la fuente de verdad de la tabla. Si el
desacuerdo es de alcance o método, se registra en
`06_corpus/registros/change_log.md` y se consulta al coordinador.

---

## 4. Convenciones de nombres

| Tipo | Convención | Ejemplo |
|---|---|---|
| Papers | `NN Título del paper.pdf` / `.md` | `08 Language Models Represent Space and Time.md` |
| Documentos del piloto | `Pnn.txt` / `Pnn.md` | `P17.txt` |
| Documentos de ampliación | `Dnnn.md` (desarrollo), `Tnnn.md` (prueba) | `D001.md` |
| Ventanas de texto largo | `PREnnn` con prefijo del texto | `PRI001` |
| Entidades | `ent_NNN` | `ent_004` |
| Relaciones | `rel_NNN` | `rel_002` |
| Rutas | `route_NNN` | `route_001` |
| Pasos | `step_NNN` (o `order` dentro de la ruta) | `order: 3` |
| Fechas de respaldo | `AAAA-MM-DD_descripcion` | `2026-11-18_informe_avance` |

No renombres archivos de `02_papers/` ni de `06_corpus/piloto/` sin actualizar
las referencias y volver a ejecutar las pruebas.

---

## 5. Dónde va un archivo nuevo

| Quiero agregar… | Va en… |
|---|---|
| Una guía para instalar o ejecutar | `docs/` |
| Un paper o su ficha | `02_papers/` (solo local; no se publica) |
| Una nota de diseño o un esquema nuevo | `04_diseno/` |
| Un script, módulo o prueba | `05_implementacion/` |
| Un texto, una oración o una plantilla | `06_corpus/` |
| Una presentación | `07_presentaciones/` (solo local; no se publica) |
| Un resultado generado | `05_implementacion/datos/` (y documenta el comando) |
| Un documento histórico | `docs/_historico/` o `03_informe_actual/respaldos/` |

No dejes archivos sueltos en la raíz. La raíz solo contiene el `README.md`,
`CONTRIBUTING.md`, `requirements.txt`, `.env.example` y `.gitignore`.

---

## 6. Qué se versiona y qué no

Se versiona:

- Código, pruebas, esquemas, plantillas, guías y configuración de ejemplo.
- El corpus piloto y los textos que permitan redistribución.
- Resultados pequeños que sirven como evidencia reproducible.
- El informe en Markdown y su `.docx` derivado.

No se versiona (ver `.gitignore`):

- `02_papers/` por licencias de terceros.
- `07_presentaciones/` por tamaño y material de difusión.
- El texto de «El Principito» y sus derivados (`06_corpus/principito/`,
  `05_implementacion/datos/salidas/principito/` y los reportes del libro).
- Entornos virtuales, `__pycache__`, `.pyc` y cachés de herramientas.
- `.env`, claves, tokens y credenciales.
- La caché de LLM, las respuestas crudas y los archivos temporales.
- El JAR de INCEpTION y su carpeta de datos.
- Archivos de sistema operativo y de editores.

---

## 7. Enlaces y rutas

- Usa rutas relativas a la raíz en la documentación.
- En código, usa `pathlib.Path` y calcula la raíz con
  `Path(__file__).resolve().parents[n]`.
- No escribas rutas absolutas de tu máquina.
- Si mueves una carpeta, actualiza los enlaces Markdown y vuelve a ejecutar la
  suite de pruebas y los verificadores del corpus.

Comprobaciones rápidas desde la raíz:

```powershell
# 1. Buscar rutas absolutas de una máquina concreta
Select-String -Path (Get-ChildItem -Recurse -Filter *.md).FullName `
  -Pattern 'C:\\Users\\|/home/|/Users/' -CaseSensitive

# 2. Verificar el paquete de anotación y los ejemplos de diseño
python -X utf8 06_corpus/herramientas/verificar_paquete.py
python -X utf8 06_corpus/herramientas/verificar_ejemplos_diseno.py
```

Para los enlaces Markdown, usa la vista previa de tu editor o una extensión de
verificación de enlaces. Los enlaces deben ser relativos a la raíz y usar `/`
aunque trabajes en Windows.
