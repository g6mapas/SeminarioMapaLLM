# Instalación desde cero

> **Para quién:** una persona nueva que nunca ha ejecutado el proyecto.
>
> **Objetivo:** dejar el repositorio listo para correr pruebas, baselines,
> evaluación y, si se necesita, INCEpTION para anotar.
>
> **No asumas nada instalado.** Cada paso indica cómo comprobar que funcionó.

---

## 1. Qué necesitas

### Obligatorio para ejecutar el código

| Herramienta | Versión mínima | Para qué |
|---|---|---|
| Python | 3.11 o superior | todo el código y las pruebas |
| Git | cualquiera reciente | clonar, versionar y colaborar |
| pip | incluido con Python | instalar dependencias |

Probado con **Python 3.13.5** en Windows 11. El código usa `pathlib`, tipos
modernos y `unittest`; no requiere `pytest`.

### Opcional según lo que quieras hacer

| Herramienta | Versión | Para qué |
|---|---|---|
| Java | 21 o superior | ejecutar INCEpTION |
| INCEpTION | 42.x o superior | anotación humana con interfaz |
| Ollama | reciente | LLM local sin API |
| Cuenta Gemini / OpenAI | — | baselines B1, B2 y B4 con modelo real |
| Microsoft Word o LibreOffice | — | abrir el informe `.docx` |
| Git LFS | reciente | publicar archivos grandes |

### Espacio en disco

El repositorio completo ronda los **170 MB**, principalmente por los papers y
las presentaciones. El entorno virtual y las dependencias agregan unos
**200–400 MB**. Deja al menos **1 GB libre**.

---

## 2. Instalar Python

### Windows

1. Descarga Python 3.11 o superior desde <https://www.python.org/downloads/>.
2. En el instalador, marca **«Add python.exe to PATH»**.
3. Instala y abre una terminal nueva (PowerShell).
4. Comprueba:

```powershell
python --version
python -m pip --version
```

Si `python` abre la Microsoft Store o no existe, usa el lanzador:

```powershell
py --version
py -m pip --version
```

En ese caso, reemplaza `python` por `py` en los comandos de este documento.

> **Consejo:** evita instalar Python desde la Microsoft Store si puedes usar el
> instalador oficial; algunas herramientas de compilación se comportan distinto.

### macOS

Con Homebrew:

```bash
brew install python@3.13 git
python3 --version
python3 -m pip --version
```

Sin Homebrew, descarga el instalador desde <https://www.python.org/downloads/>.

### Linux (Debian/Ubuntu)

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
python3 --version
python3 -m pip --version
```

En Fedora:

```bash
sudo dnf install -y python3 python3-pip git
```

---

## 3. Instalar Git

### Windows

Descarga Git desde <https://git-scm.com/download/win>, instala con las opciones
por defecto y comprueba en una terminal nueva:

```powershell
git --version
```

### macOS

```bash
git --version
```

Si no está, macOS ofrece instalarlo; también puedes usar `brew install git`.

### Linux

```bash
sudo apt install -y git      # Debian/Ubuntu
sudo dnf install -y git      # Fedora
git --version
```

Configura tu identidad una sola vez:

```powershell
git config --global user.name "Tu Nombre"
git config --global user.email "tu.correo@ejemplo.cl"
```

En Windows, si trabajas con rutas largas, puedes habilitar:

```powershell
git config --global core.longpaths true
```

---

## 4. Obtener el repositorio

### Si ya está en GitHub

```powershell
git clone <URL-DEL-REPOSITORIO>
cd SeminarioMapaLLM
```

### Si te pasaron un ZIP

1. Descomprime el ZIP.
2. Abre una terminal dentro de la carpeta `SeminarioMapaLLM`.
3. Comprueba que ves `README.md`, `requirements.txt` y las carpetas `00_…` a
   `07_…`.

---

## 5. Crear el entorno virtual

Un entorno virtual evita mezclar las dependencias del proyecto con las de tu
sistema.

### Windows PowerShell

```powershell
cd RUTA\A\SeminarioMapaLLM
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

Si PowerShell bloquea el script de activación:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

Alternativa sin cambiar la política:

```powershell
.\.venv\Scripts\activate.bat
```

### macOS / Linux

```bash
cd /ruta/a/SeminarioMapaLLM
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Sabrás que el entorno está activo porque el prompt muestra `(.venv)`.

> **Importante:** cada vez que abras una terminal nueva, vuelve a activar el
> entorno antes de ejecutar el proyecto.

---

## 6. Instalar las dependencias

Con el entorno activo y desde la raíz del repositorio:

```powershell
python -m pip install -r requirements.txt
```

Contenido de `requirements.txt`:

| Paquete | Uso |
|---|---|
| `jsonschema` | validar documentos contra el esquema v0.2 |
| `matplotlib` | figuras del informe |
| `python-docx` | generar el informe `.docx` |
| `Pillow` | procesamiento de imágenes |

La suite de pruebas y los baselines deterministas **no** necesitan nada más.
No se usa `requests`: el cliente HTTP emplea `urllib` de la biblioteca estándar.

Comprueba la instalación:

```powershell
python -c "import jsonschema, matplotlib, docx, PIL; print('dependencias OK')"
```

---

## 7. Verificar que todo funciona

Desde `05_implementacion`:

```powershell
cd 05_implementacion
cmd /c "python -X utf8 -m unittest discover -s pruebas"
cd ..
```

Resultado esperado:

```text
Ran 277 tests in ...s

OK (skipped=6)
```

Las seis pruebas omitidas son la regresión sobre el texto de «El Principito»:
se ejecutan solo si ese archivo existe en tu copia local.

El código de salida debe ser `0`. Si ves `OK` pero quieres confirmar el código:

```powershell
cmd /c "python -X utf8 -m unittest discover -s pruebas"
"codigo=$LASTEXITCODE"
```

También puedes ejecutar la prueba de humo del baseline determinista:

```powershell
cd 05_implementacion
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --salida datos\salidas\b0
cd ..
```

Resultado esperado: 50 documentos, 109 entidades, 18 relaciones y 23 rutas. Los
detalles están en [`docs/ejecucion.md`](ejecucion.md).

---

## 8. Opcional: INCEpTION para anotar

Solo lo necesitas si vas a anotar a mano. Para ejecutar el código no hace falta.

### 8.1. Instalar Java 21 o superior

Comprueba:

```powershell
java -version
```

Debe mostrar una versión `21` o superior. Si no está:

- **Windows/macOS:** descarga un JDK 21+ (por ejemplo, Eclipse Temurin:
  <https://adoptium.net/>).
- **Debian/Ubuntu:** `sudo apt install -y openjdk-21-jre`
- **Fedora:** `sudo dnf install -y java-21-openjdk`

### 8.2. Descargar INCEpTION

1. Entra a <https://inception-project.github.io/>.
2. Descarga el **standalone JAR** de la versión 42.3 o superior.
3. Guárdalo fuera del repositorio, por ejemplo en
   `%USERPROFILE%\Downloads\incepcion\`.

El nombre típico es:

```text
inception-app-webapp-42.3-standalone.jar
```

> El JAR pesa cientos de MB y **no** se versiona en el repositorio.

### 8.3. Ejecutarlo

```powershell
cd "$env:USERPROFILE\Downloads\incepcion"
java -Xmx4g -jar .\inception-app-webapp-42.3-standalone.jar
```

En macOS/Linux:

```bash
cd ~/Downloads/incepcion
java -Xmx4g -jar ./inception-app-webapp-42.3-standalone.jar
```

Abre <http://localhost:8080> en el navegador.

- La primera vez se crea un usuario `admin`.
- Establece una contraseña y **anótala**: no hay recuperación automática.
- Los datos se guardan en `%USERPROFILE%\.inception` (Windows) o
  `~/.inception` (macOS/Linux). **No borres esa carpeta** si quieres conservar
  los proyectos.
- Para detenerlo, usa `Ctrl+C` en la terminal.

### 8.4. Crear el proyecto de anotación

Sigue [`06_corpus/plantillas/configuracion_incepcion.md`](../06_corpus/plantillas/configuracion_incepcion.md).
Resumen:

1. Crear un proyecto llamado `SeminarioMapaLLM-Piloto`.
2. Importar `06_corpus/piloto/documentos/P01.txt` … `P50.txt` como *Plain Text*.
3. Importar los 13 tag sets de `06_corpus/plantillas/tagsets/`.
4. Crear las capas y features indicados en la configuración.
5. Anotar siguiendo [`docs/guia_anotacion_detallada.md`](guia_anotacion_detallada.md).

### 8.5. Exportar

Desde INCEpTION, exporta cada documento como **WebAnno TSV 3.3**. Luego
convierte a JSON y valida con los comandos de
[`docs/ejecucion.md`](ejecucion.md#9-anotación-humana).

---

## 9. Opcional: claves de API

Solo las necesitas para ejecutar B1, B2 o B4 con un modelo real. Los comandos con
`--proveedor guion` funcionan sin red ni claves.

### Gemini

1. Obtén una clave en Google AI Studio.
2. Guárdala en un archivo **fuera del repositorio**:

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.config" | Out-Null
Set-Content -Path "$env:USERPROFILE\.config\gemini_api_key.txt" `
  -Value "TU_CLAVE_AQUI" -NoNewline
```

3. Úsala con `--api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt"` o
   exporta `GEMINI_API_KEY`.

### OpenAI o compatible

```powershell
$env:OPENAI_API_KEY = "TU_CLAVE_AQUI"
# Opcional, para un endpoint compatible:
$env:OPENAI_BASE_URL = "https://api.openai.com/v1"
```

### Ollama local

1. Instala Ollama desde <https://ollama.com/>.
2. Descarga un modelo:

```powershell
ollama pull llama3.1
```

3. Verifica que responde en <http://localhost:11434>.

> **Nunca** escribas una clave en un archivo versionado ni en el historial de
> comandos. Lee [`docs/datos_licencias_seguridad.md`](datos_licencias_seguridad.md).

---

## 10. Problemas frecuentes

| Síntoma | Causa probable | Solución |
|---|---|---|
| `python: command not found` | Python no está en PATH | reinstala marcando «Add to PATH» o usa `py` |
| `Activate.ps1 cannot be loaded` | política de ejecución | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `No module named jsonschema` | entorno no activo o falta instalar | activa `.venv` y ejecuta `pip install -r requirements.txt` |
| `No module named docx` | falta `python-docx` | `python -m pip install python-docx` |
| `pip` falla por SSL | proxy o certificados | configura el proxy o usa otro índice autorizado |
| `python3-venv` no existe (Linux) | paquete del sistema ausente | `sudo apt install python3-venv` |
| `UnicodeEncodeError` en Windows | consola con codificación antigua | usa `python -X utf8 ...` |
| `java: command not found` | falta Java | instala JDK/JRE 21+ |
| INCEpTION no abre | puerto ocupado o poca memoria | cambia `--server.port=8081` o sube `-Xmx` |
| GitHub rechaza un archivo >100 MB | límite de GitHub | usa Git LFS o publica solo el PDF |
| Las pruebas dicen `OK` pero el shell devuelve 1 | canalización de PowerShell | ejecuta con `cmd /c ...` y revisa `$LASTEXITCODE` |

Si el error persiste, copia el mensaje completo, el sistema operativo y la
versión de Python al abrir un *issue*.

---

## 11. Lista de verificación final

- [ ] `python --version` muestra 3.11 o superior.
- [ ] `git --version` funciona.
- [ ] El entorno `.venv` existe y está activo.
- [ ] `python -m pip install -r requirements.txt` terminó sin errores.
- [ ] `python -c "import jsonschema, matplotlib, docx, PIL"` no falla.
- [ ] `Ran 277 tests ... OK` con código de salida 0 (en un clon sin el libro: `OK (skipped=6)`).
- [ ] B0 sobre el piloto produce 109 entidades, 18 relaciones y 23 rutas.
- [ ] (Opcional) Java 21+ y INCEpTION arrancan en <http://localhost:8080>.
- [ ] (Opcional) La clave de Gemini está fuera del repositorio.

Cuando termines, continúa con [`docs/ejecucion.md`](ejecucion.md).
