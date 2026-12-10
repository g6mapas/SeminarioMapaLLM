# Cómo contribuir

> **Para quién:** colaboradores nuevos, ayudantes, tesistas y cualquier persona
> que modifique código, corpus, esquema o documentación.
>
> **Antes de empezar:** sigue [`docs/instalacion.md`](docs/instalacion.md) y
> [`docs/ejecucion.md`](docs/ejecucion.md). Si solo vas a leer o ejecutar, no
> necesitas este documento.

---

## 1. Principios del proyecto

1. **Trazabilidad antes que cobertura.** Toda anotación y toda extracción debe
   poder rastrearse a un fragmento exacto del texto.
2. **El LLM extrae; el código verifica.** Ningún cálculo geométrico ni ninguna
   decisión de validez puede depender de un modelo de lenguaje.
3. **No se inventan datos.** Si algo no está en el texto, se marca `unknown` o
   se deja fuera. No se completa con conocimiento externo.
4. **La evaluación no comparte código con lo evaluado.** Salvo utilidades de
   carga y normalización.
5. **Los errores se hacen visibles.** Se registran como `warnings`, descartes o
   conflictos; no se silencian.

---

## 2. Preparar el entorno

```powershell
git clone <URL-DEL-REPOSITORIO>
cd SeminarioMapaLLM
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

En macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Comprueba que todo funciona antes de cambiar nada:

```powershell
cd 05_implementacion
cmd /c "python -X utf8 -m unittest discover -s pruebas"
```

Resultado esperado: `Ran 277 tests ... OK`. En un clon sin el texto de «El Principito» verás `OK (skipped=6)`; las omitidas son solo la regresión sobre ese libro.

---

## 3. Flujo de trabajo con Git

El repositorio usa ramas cortas y *pull requests*.

```powershell
git switch -c feat/mi-cambio
# editar archivos
git add -A
git commit -m "feat: describe el cambio en imperativo"
git push -u origin feat/mi-cambio
```

Convención de nombres de rama:

| Prefijo | Uso |
|---|---|
| `feat/` | funcionalidad nueva |
| `fix/` | corrección de un error |
| `docs/` | solo documentación |
| `corpus/` | cambios en textos, selección o anotaciones |
| `refactor/` | reorganización sin cambio de comportamiento |
| `test/` | pruebas nuevas o corregidas |

Convención de mensajes de commit:

```text
feat: agrega validación de rutas sin actor
fix: corrige offset UTF-16 en el conversor
docs: explica cómo regenerar el informe
corpus: sustituye P17 por una oración con contenido espacial
test: cubre relaciones between con tres landmarks
```

Un commit debe poder revertirse sin arrastrar cambios no relacionados. Si tocas
código y documentación, sepáralos en commits distintos cuando sea posible.

---

## 4. Antes de abrir un pull request

Marca cada casilla:

- [ ] La suite completa pasa (`Ran 277 tests ... OK`, código de salida 0).
- [ ] Si cambié una ruta, actualicé todos los enlaces y comandos que la usan.
- [ ] Si cambié el esquema, actualicé el JSON Schema, la guía y los ejemplos.
- [ ] Si agregué una salida o un reporte, expliqué cómo regenerarlo.
- [ ] No incluí claves, tokens, contraseñas ni datos personales.
- [ ] No incluí `__pycache__`, `.venv`, cachés ni archivos temporales.
- [ ] No incluí textos de terceros cuya licencia no permita redistribución.
- [ ] Actualicé `06_corpus/registros/change_log.md` si cambié el corpus o la guía.
- [ ] Verifiqué que los enlaces Markdown relativos existen.
- [ ] El cambio está descrito en el pull request: qué, por qué y cómo probarlo.

Comandos útiles:

```powershell
# Desde 05_implementacion
cmd /c "python -X utf8 -m unittest discover -s pruebas"

# Desde la raíz: verificación del paquete de anotación
python -X utf8 06_corpus/herramientas/verificar_paquete.py
python -X utf8 06_corpus/herramientas/verificar_ejemplos_diseno.py

# Buscar posibles secretos antes de subir
git grep -n -I -E "(api[_-]?key|secret|token|password|passwd|BEGIN .*PRIVATE KEY)"
```

La última búsqueda produce falsos positivos (por ejemplo, la palabra
«configuration» contiene «api»); revísalos uno por uno.

---

## 5. Dónde va cada cosa

| Si vas a cambiar… | Hazlo en… |
|---|---|
| Contexto, reglas o estructura del informe | `00_instrucciones/` |
| Formato PTICI, rúbrica o logo | `01_formato_informe/` |
| Papers del marco teórico | `02_papers/` (solo local; no se publica; no los edites sin registrar la fuente) |
| Informe vigente | `03_informe_actual/Informe_Avance.md` |
| Esquema, guía de anotación o notas de diseño | `04_diseno/` |
| Código, pruebas, baselines o evaluación | `05_implementacion/` |
| Corpus, plantillas, herramientas o anotaciones | `06_corpus/` |
| Presentaciones | `07_presentaciones/` (solo local; no se publica) |
| Guías para personas nuevas | `docs/` |

Reglas específicas:

- **El informe** se edita en `03_informe_actual/Informe_Avance.md`. El `.docx`
  es un producto derivado; si difieren, prevalece el `.md`.
- **Los capítulos sueltos** de `03_informe_actual/_fuentes/` son históricos.
  No son la fuente vigente.
- **La síntesis obsoleta** `_fuentes/00_Sintesis_20_Papers_obsoleta.md` no debe
  citarse ni actualizarse.
- **El corpus** se numera 01–19 en `02_papers/`; no renombres un paper sin
  actualizar sus referencias.
- **Los papers y las presentaciones** están fuera de Git: no los agregues con
  `git add -f`. Si los necesitas, mantenlos en tu copia local.
- **Las salidas** de `05_implementacion/datos/` son reproducibles. No las
  edites a mano: regenera el comando que las produce.
- **Los archivos de `docs/_historico/`** no se actualizan salvo para corregir
  una ruta rota; son referencia histórica.

---

## 6. Reglas para cambios de código

- Sigue el estilo existente: Python 3.11+, `from __future__ import annotations`,
  tipos explícitos, nombres en español para el dominio y en inglés para las
  claves del esquema.
- No agregues dependencias nuevas sin justificarlo en el pull request. La suite
  debe seguir funcionando solo con la biblioteca estándar.
- Toda función nueva de extracción o validación necesita pruebas en
  `05_implementacion/pruebas/`.
- No cambies el contrato del esquema v0.2 sin una decisión registrada. La v0.3
  sigue siendo un borrador.
- No uses un LLM para calcular geometría, distancias ni validar topología.
- Los mensajes de error deben ser accionables y en español, salvo las claves
  del esquema.
- Mantén la compatibilidad con Windows y macOS/Linux: usa `pathlib`, no rutas
  absolutas ni separadores `\\` hardcodeados.

---

## 7. Reglas para cambios de corpus o anotación

- No edites offsets a mano. Exporta desde INCEpTION y usa el conversor.
- Toda anotación nueva debe pasar el validador A000–A026.
- No mezcles anotaciones de prueba con anotaciones reales.
- No veas la anotación del otro anotador antes de terminar la tuya.
- Registra cada decisión ambigua en `notes`; no inventes una regla.
- Si cambias la guía, actualiza `04_diseno/Guia_Anotacion.md`,
  `06_corpus/plantillas/guia_rapida_anotador.md` y el *change log*.
- Si agregas un texto, registra autor, año, URL y licencia en el `fuentes.csv`
  correspondiente.

---

## 8. Reglas para documentación

- Escribe en español, con frases cortas y ejemplos ejecutables.
- Usa rutas relativas a la raíz del repositorio.
- No escribas rutas absolutas de tu máquina (`C:\Users\...`, `/home/...`).
  Usa `$env:USERPROFILE`, `~` o marcadores como `<tu_usuario>`.
- Todo bloque de comandos debe indicar desde qué carpeta se ejecuta.
- Si un resultado es una prueba de fontanería y no una medida de calidad,
  dilo explícitamente.
- Actualiza el índice del `README.md` si agregas una guía nueva.

---

## 9. Seguridad y datos

- **Nunca** hagas commit de una API key, contraseña, token o archivo `.env`.
- Usa variables de entorno o `--api-key-file` con un archivo fuera del repo.
- Si una clave se filtró: revócala, genera otra y limpia el historial de Git.
  Borrar el archivo en un commit posterior no es suficiente.
- No subas datos personales, textos con licencia incompatible ni material de
  terceros sin permiso.
- El repositorio excluye por defecto `02_papers/`, `07_presentaciones/` y el
  texto de «El Principito» con sus derivados. No los fuerces con `git add -f`.
- Antes de publicar, revisa [`docs/datos_licencias_seguridad.md`](docs/datos_licencias_seguridad.md).

---

## 10. Comunicación

- Abre un *issue* para discutir un cambio grande antes de implementarlo.
- En el pull request, explica el problema, la solución, las alternativas
  descartadas y cómo verificarlo.
- Si el cambio afecta el alcance del proyecto, el esquema o las métricas,
  avisa al coordinador y al profesor guía.
