# Datos, licencias y seguridad

> **Propósito:** dejar claro qué material puede publicarse, qué licencias tienen
> los textos y cómo manejar claves y credenciales sin filtrarlas.
>
> **Regla de oro:** si no sabes si puedes redistribuir un archivo, **no lo
> publiques** hasta confirmarlo.

---

## 1. Licencia del código y del repositorio

El repositorio **no tiene todavía un archivo `LICENSE`**. Eso significa que, por
defecto, el código original queda bajo derechos de autor de sus autores y **no**
es automáticamente software libre. Antes de publicarlo:

1. Decide una licencia para el código original (por ejemplo MIT o Apache 2.0).
2. Agrega `LICENSE` en la raíz y menciónala en el `README.md`.
3. Revisa que las dependencias y los materiales de terceros sean compatibles.

Los textos, papers, imágenes y presentaciones de terceros **no** se relicencian
por el simple hecho de estar en este repositorio. Conservan su licencia original.

---

## 2. Licencias de los materiales

### Corpus piloto (`06_corpus/piloto/`)

| Fuente | Licencia | Qué implica |
|---|---|---|
| Wikipedia en español (8 artículos) | CC BY-SA 4.0 | atribución y compartir igual |
| *Don Quijote de la Mancha* | dominio público | uso libre |
| *Verdadera historia…* (Bernal Díaz) | dominio público | uso libre |
| *Naufragios* (Cabeza de Vaca) | dominio público | uso libre |
| Texto sintético del proyecto | CC BY 4.0 | atribución |

El detalle por archivo está en `06_corpus/piloto/fuentes.csv`.

> **Ojo con CC BY-SA 4.0:** si redistribuyes esos textos o una adaptación,
> debes mantener la atribución y la misma licencia. Si el repositorio público
> mezcla CC BY-SA con otros materiales, revisa la compatibilidad antes de
> declarar una licencia única para todo el contenido.

### Corpus de ampliación (`06_corpus/ampliacion/`)

La selección provisional de 450 oraciones proviene de fuentes registradas en
`06_corpus/ampliacion/fuentes.csv`. **Todavía no ha sido revisada ni anotada.**
Antes de publicar:

- Verifica la licencia de cada fuente.
- Elimina o reemplaza las fuentes cuya licencia no permita redistribución.
- No publiques el texto completo si solo tienes permiso de uso académico.

### Demostración (`06_corpus/demo/`)

- Cuento original: **CC BY 4.0**, autoría del proyecto.
- Controles negativos: **CC BY 4.0**, autoría del proyecto.

### «El Principito» (`06_corpus/principito/`)

La licencia **no está confirmada documentalmente**. El texto se usa como
material de trabajo para resultados preliminares. Situación actual:

- El campo `license` de las ventanas dice `pendiente de confirmación`.
- El texto **no debe redistribuirse fuera del repositorio** hasta aclarar la
  licencia.
- Si el repositorio se hace público, la opción segura es **excluir**
  `06_corpus/principito/fuentes/El_principito_texto_completo.txt` y el texto
  canónico, y dejar solo las ventanas si su licencia lo permite. Si tienes
  dudas, excluye ambos.

### Papers (`02_papers/`)

Los 19 papers son obras de terceros. Muchos PDF están disponibles en abierto,
pero **abierto no significa redistribuible**. Antes de publicar el repositorio:

- Revisa la licencia de cada PDF.
- Si la licencia no permite redistribución, publica solo la ficha o el enlace,
  no el PDF.
- No apliques una licencia del proyecto a los papers.

### Presentaciones (`07_presentaciones/`)

Pueden contener imágenes, mapas o figuras de terceros. Verifica los créditos
antes de publicarlas. La presentación general en `.pptx` es grande; si GitHub
la rechaza, publica solo el PDF o usa Git LFS.

---

## 3. Claves y credenciales

### Qué nunca debe entrar al repositorio

- Claves de API (`GEMINI_API_KEY`, `GOOGLE_API_KEY`, `OPENAI_API_KEY`, etc.).
- Contraseñas, tokens de acceso, cookies de sesión.
- Claves privadas SSH o certificados.
- Archivos `.env`, `gemini_api_key.txt` o similares.
- Cadenas de conexión con usuario y contraseña.

### Cómo se leen las claves

El código lee las claves de variables de entorno o de un archivo local:

| Proveedor | Variables / opción |
|---|---|
| Gemini | `GEMINI_API_KEY`, `GOOGLE_API_KEY` o `--api-key-file` |
| OpenAI-compatible | `OPENAI_API_KEY`, `OPENAI_BASE_URL` o `--api-key` |
| Ollama | `OLLAMA_HOST` (sin clave por defecto) |

El archivo recomendado para Gemini es:

```powershell
# Windows PowerShell
New-Item -ItemType Directory -Force "$env:USERPROFILE\.config" | Out-Null
Set-Content -Path "$env:USERPROFILE\.config\gemini_api_key.txt" `
  -Value "TU_CLAVE_AQUI" -NoNewline
```

```bash
# macOS / Linux
mkdir -p ~/.config
printf '%s' 'TU_CLAVE_AQUI' > ~/.config/gemini_api_key.txt
chmod 600 ~/.config/gemini_api_key.txt
```

Ese archivo queda **fuera** del repositorio y está cubierto por `.gitignore`.
También puedes exportar la variable en la sesión:

```powershell
$env:GEMINI_API_KEY = "TU_CLAVE_AQUI"
```

No escribas la clave directamente en un comando que quede en el historial del
shell ni en un archivo versionado.

### Si una clave se filtró

1. **Revócala** en el panel del proveedor y genera una nueva.
2. Elimina la clave del archivo y de cualquier salida.
3. Limpia el historial de Git (por ejemplo, con `git filter-repo` o
   `BFG Repo-Cleaner`). Borrar el archivo en un commit posterior **no** elimina
   la clave del historial.
4. Fuerza la actualización del repositorio remoto y avisa a los colaboradores.
5. Revisa si la clave se usó de forma indebida.

---

## 4. Revisión antes de publicar

Ejecuta estas comprobaciones desde la raíz:

```powershell
# 1. ¿Hay archivos .env o claves con nombres sospechosos?
Get-ChildItem -Recurse -Force -File |
  Where-Object { $_.Name -match '\.env|key|secret|token|credential|password' } |
  Select-Object FullName

# 2. ¿Quedan rutas absolutas de una máquina concreta?
Select-String -Path (Get-ChildItem -Recurse -Filter *.md).FullName `
  -Pattern 'C:\\Users\\|/home/|/Users/' -CaseSensitive

# 3. ¿Quedan claves en el contenido?
git grep -n -I -E "(api[_-]?key|secret|token|password|passwd|BEGIN .*PRIVATE KEY)"

# 4. ¿Qué archivos grandes se van a subir?
Get-ChildItem -Recurse -File |
  Sort-Object Length -Descending |
  Select-Object -First 20 FullName, @{n='MB';e={[math]::Round($_.Length/1MB,2)}}
```

Revisa manualmente los resultados. La búsqueda de «api» produce falsos positivos
con palabras como «configuration»; no te preocupes por esos casos, pero sí por
cualquier cadena que parezca una credencial real.

Antes del primer `git push`:

- [ ] El repositorio no contiene `.env`, claves ni tokens.
- [ ] `.gitignore` cubre `.venv`, `__pycache__`, cachés y secretos.
- [ ] No hay rutas absolutas de tu máquina en la documentación.
- [ ] Las licencias de textos y papers están revisadas.
- [ ] Los archivos grandes tienen una estrategia (Git LFS, PDF o exclusión).
- [ ] La suite de pruebas pasa.
- [ ] Los enlaces Markdown relativos existen.
- [ ] El `README.md` describe el estado real del proyecto.

---

## 5. Datos personales y privacidad

- El corpus actual no contiene datos personales de personas reales.
- No agregues textos con información identificable de personas sin base legal y
  consentimiento.
- Si en el futuro se anotan entrevistas o documentos privados, seudonimiza antes
  de incorporarlos y documenta el tratamiento.
- Las respuestas crudas de un LLM pueden contener texto de entrada; no las
  publiques si el texto es privado.

---

## 6. Buenas prácticas para colaboradores

- Trabaja en una rama y revisa `git diff` antes de hacer commit.
- No uses `git add -A` sin mirar qué archivos entraron.
- No subas archivos generados que se puedan reproducir con un comando.
- Si necesitas compartir una credencial, usa un gestor de secretos, nunca el
  repositorio ni el chat del proyecto.
- Si detectas una fuga, avisa de inmediato; no esperes a terminar la tarea.
