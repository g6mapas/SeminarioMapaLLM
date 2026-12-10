# Siguientes pasos

> **Propósito:** convertir el estado actual del proyecto en un plan de trabajo
> priorizado, con criterios de cierre verificables.
>
> **Documentos relacionados:**
> [`05_implementacion/README.md`](../05_implementacion/README.md),
> [`06_corpus/README.md`](../06_corpus/README.md),
> [`04_diseno/Propuesta_Extraccion_Robusta.md`](../04_diseno/Propuesta_Extraccion_Robusta.md)
> y [`03_informe_actual/Retroalimentacion_Avance.md`](../03_informe_actual/Retroalimentacion_Avance.md).

---

## 1. Dónde estamos

### Implementado y probado

- Esquema v0.2 y JSON Schema ejecutable.
- Corpus piloto de 50 oraciones con fichas de contexto.
- Conversor INCEpTION ↔ JSON, validador A000–A026 y cálculo de acuerdo.
- Baselines B0, B1, B2 y B4; arnés de evaluación con bootstrap.
- Segmentador de textos largos y demo sin gold.
- Portero de admisión geográfica (prototipo v0.3).
- 277 pruebas `unittest`.

### Lo que falta y bloquea todo lo demás

**No existe gold humano.** Sin anotación adjudicada no se puede calcular
precisión, recall ni F1, y cualquier cifra de calidad sería inventada. Por eso la
prioridad 0 es anotar y adjudicar el piloto.

---

## 2. Prioridad 0 — Cerrar el gold del piloto

### Tareas

| # | Tarea | Responsable | Entregable |
|---|---|---|---|
| 0.1 | Resolver los 10 casos de calibración C1–C10 | anotadores A y B | `calibracion_respuestas.csv` completo |
| 0.2 | Hacer la prueba de 3 oraciones (P01, P31, P41) | A y B | configuración validada |
| 0.3 | Anotar las 50 oraciones | A | JSON de A validado |
| 0.4 | Doble anotar los 10 documentos asignados | B, sin ver A | JSON de B validado |
| 0.5 | Calcular acuerdo | coordinador | `acuerdo_piloto.json` |
| 0.6 | Adjudicar desacuerdos | adjudicador | gold del piloto |
| 0.7 | Congelar esquema y guía v1.0 | coordinador | `Esquema_Anotacion_v1.0.md` |

### Criterios de aceptación

- El validador A000–A026 no reporta errores en A ni en B.
- El acuerdo cumple los umbrales de la guía:

| Medida | Umbral |
|---|---|
| Kappa de tipo de entidad | ≥ 0,70 |
| Kappa de clase de lugar | ≥ 0,70 |
| Kappa de predicado | ≥ 0,60 |
| F1 de spans | ≥ 0,80 |
| Acuerdo de rutas | ≥ 0,60 |

- Cada desacuerdo adjudicado tiene una decisión y un motivo registrados.
- La guía se actualiza si aparece una regla faltante.
- El gold se guarda en `06_corpus/piloto/anotaciones/gold/` y **no** se mezcla
  con fixtures ni con anotaciones de prueba.

### Riesgos

- **Tiempo:** 50 oraciones × 5–10 min ≈ 6–8 horas por anotador, más
  adjudicación. Si el calendario aprieta, se reduce el test, no la calidad.
- **Acuerdo bajo:** puede revelar que la guía es ambigua. Se revisa la guía y se
  reanota la muestra; no se «ajusta» el resultado.
- **Fatiga:** sesiones de 45–60 minutos, con descansos y sin ver la anotación
  del otro.

**No avances a la prioridad 1 hasta cerrar la prioridad 0.**

---

## 3. Prioridad 1 — Evaluación real de los baselines

### Tareas

1. Ejecutar B0, B1, B2 y B4 sobre el piloto.
2. Evaluar cada sistema contra el gold con el arnés:

```powershell
cd 05_implementacion
python -X utf8 -m evaluacion.evaluar `
  --gold ..\06_corpus\piloto\anotaciones\gold `
  --pred datos\salidas\b1_gemini `
  --oraciones ..\06_corpus\piloto\oraciones_piloto.jsonl `
  --json datos\reportes\b1_vs_gold.json `
  --markdown datos\reportes\b1_vs_gold.md `
  --iteraciones 1000 --sistema b1_gemini
```

3. Repetir con B0, B2 y B4.
4. Comparar pares con bootstrap pareado (B0 vs B1, B1 vs B4, etc.).
5. Reportar medias, intervalos y tamaño del efecto; no solo un número puntual.
6. Hacer análisis de errores por tipo: span, tipo, clase, relación, ruta,
   evidencia, negación y deixis.

### Criterios de aceptación

- Todos los sistemas se evalúan contra el mismo gold y el mismo esquema.
- Los informes incluyen intervalos de confianza al 95 %.
- Las comparaciones indican si la diferencia es significativa.
- El análisis de errores tiene ejemplos textuales y frecuencias.
- Las cifras del informe se pueden regenerar con un comando documentado.
- No se presenta B0 contra B0 como resultado de calidad.

### Entregable

Un capítulo de resultados con:

- Tabla de sistemas × métricas (spans, tipos, relaciones, rutas, EGR, EM, SVR).
- Intervalos bootstrap.
- Comparaciones pareadas.
- Análisis de errores con ejemplos.
- Limitaciones y amenazas a la validez.

---

## 4. Prioridad 2 — Completar metodología y marco teórico

Responde directamente a la retroalimentación del profesor guía.

### 4.1. Metodología y plan de validación

- Cómo se construyó el corpus (fuentes, estratos, particiones, licencias).
- Cómo se anotó (guía, doble anotación, adjudicación, acuerdo).
- Qué baselines se comparan y por qué.
- Qué métricas se usan y cómo se calculan.
- Cronograma con hitos y contingencias.
- Amenazas a la validez y cómo se mitigan.

### 4.2. Métricas con fórmulas

Agregar al marco teórico:

- Precisión, recall y F1 para entidades, relaciones y rutas.
- Exactitud y macro-F1 por tipo.
- EGR, EM y SVR.
- Accuracy@161 km y error medio/mediano para geocodificación (fase
  secundaria).
- Correlación contra mapas de referencia para espacios ficticios (fase
  secundaria).
- Intervalos bootstrap y comparación pareada.

### 4.3. Formalización del solver

Definir, con notación matemática:

- Variables de posición para cada entidad.
- Restricciones duras (topología, direcciones, distancias).
- Restricciones blandas y pesos.
- Función objetivo.
- Tratamiento de infactibilidad y conflictos.
- Complejidad y método de resolución (mínimos cuadrados, optimización).

### 4.4. Ajustes de forma

- Agregar diagrama de arquitectura.
- Agregar índice de tablas y figuras.
- Consolidar el capítulo 2 en dos o tres secciones.
- Reorganizar el estado del arte en tres ejes.
- Eliminar RAG del relato del pipeline si no se usa.
- Corregir referencias, venues y erratas señaladas.

### Criterios de aceptación

- Cada objetivo específico tiene una métrica y un experimento asociado.
- Cada métrica tiene fórmula y unidad de análisis.
- El solver tiene variables, restricciones y objetivo explícitos.
- El cronograma tiene hitos, dependencias y contingencia.
- No hay afirmaciones sin cita o sin artefacto reproducible.

---

## 5. Prioridad 3 — Cerrar el corpus de 500 oraciones

### Tareas

1. Revisar la selección provisional de 450 oraciones en
   `06_corpus/ampliacion/seleccion/revision.csv`.
2. Sustituir las oraciones sin contenido espacial claro.
3. Verificar cuotas por estrato y partición.
4. Verificar que no hay fuga entre desarrollo y prueba (partición por documento,
   no por oración).
5. Confirmar licencias de todas las fuentes.
6. Congelar el corpus v1.0 y versionarlo.

### Criterios de aceptación

- 50 piloto + 150 desarrollo + 300 prueba = 500 oraciones.
- `verificar_particiones.py` termina con 0 errores.
- No hay oraciones duplicadas entre particiones ni grupos compartidos.
- Todas las fuentes tienen licencia y URL registradas.
- El esquema y la guía están congelados **antes** de anotar la ampliación.

### Comando de verificación

```powershell
python -X utf8 06_corpus/herramientas/verificar_particiones.py
```

---

## 6. Prioridad 4 — B3, B5 y ablaciones

### 6.1. B3 — ajuste ligero LoRA/QLoRA

- Evaluar viabilidad técnica y presupuesto.
- Si es viable, entrenar con el conjunto de desarrollo y evaluar en test.
- Si no es viable, documentar la decisión y no presentarlo como pendiente
  eterno.

**Criterio:** B3 solo se incluye si mejora de forma medible sobre B1/B2 con el
mismo presupuesto de datos y se puede reproducir.

### 6.2. B5 — extractor Actor–Crítico

- Implementar el grafo `extract → validate → critique → repair → finalize`.
- Usar LangGraph solo si aporta claridad; si no, implementar el bucle con código
  propio y reportar la decisión.
- Limitar iteraciones y costo.
- Comparar B5 contra B4 con el mismo modelo y el mismo gold.
- Reportar también resultados negativos: un bucle que no mejora es un hallazgo.

**Criterio:** B5 se evalúa con las mismas métricas y el mismo test que B4. No se
compara contra un baseline más débil para inflar la mejora.

### 6.3. Ablaciones A1–A7

Definir y ejecutar, como mínimo:

| Ablación | Qué elimina | Qué mide |
|---|---|---|
| A1 | candidatos del gazetteer en el prompt | aporte del preprocesamiento |
| A2 | reparaciones deterministas | aporte de las reparaciones |
| A3 | few-shot | aporte de los ejemplos |
| A4 | validadores de reglas | aporte de la validación |
| A5 | evidencia obligatoria | efecto en la trazabilidad |
| A6 | crítica semántica | aporte del Crítico |
| A7 | segunda iteración | ganancia marginal |

Cada ablación debe cambiar **una sola cosa** y reportarse con intervalos.

---

## 7. Prioridad 5 — Demostración de extremo a extremo (secundaria)

Solo después de cerrar la extracción y la evaluación.

### Módulos

| Módulo | Función | Estado |
|---|---|---|
| M2 | clasificación de lugares (real/histórico/ficticio/mixto) | no iniciado |
| M3 | anclaje espacial (geocoding + solver) | no iniciado |
| M4 | validación de coherencia | no iniciado |
| M5 | generación cartográfica (GeoJSON + visualización) | no iniciado |

### Criterios de aceptación

- 10–20 documentos de demostración, no las 500 oraciones.
- El pipeline produce un GeoJSON válido y una visualización reproducible.
- Los conflictos se registran; no se silencian.
- La demostración no se presenta como evaluación de calidad.
- Si el tiempo no alcanza, se conserva como trabajo futuro y se reporta.

---

## 8. Prioridad 6 — Higiene de ingeniería y publicación

### Tareas

1. Agregar un archivo `LICENSE` para el código original.
2. Configurar integración continua (GitHub Actions) que ejecute:
   - `python -m unittest discover -s pruebas`
   - `verificar_paquete.py`
   - `verificar_ejemplos_diseno.py`
3. Verificar que no hay secretos ni rutas absolutas.
4. Revisar licencias de papers, textos y presentaciones.
5. Decidir qué archivos grandes van a Git LFS y cuáles se excluyen.
6. Etiquetar una versión (`v0.1-piloto`, `v1.0-corpus`, etc.).
7. Publicar una release con instrucciones de reproducción.

### Criterios de aceptación

- El repositorio se clona y se ejecuta en una máquina limpia siguiendo
  `docs/instalacion.md`.
- La suite pasa en CI.
- No hay claves ni datos personales.
- Las licencias están documentadas.
- La release incluye resultados reproducibles y su comando.

### 8.1. Primer `push` a GitHub

El repositorio local ya tiene tres commits y no tiene remoto. Para publicarlo:

1. Crea un repositorio **vacío** en GitHub (sin README, sin `.gitignore`, sin
   licencia) y, si quieres revisar antes, márcalo como **privado**.
2. Conecta el remoto y sube la rama principal:

   ```powershell
   git remote add origin https://github.com/USUARIO/SeminarioMapaLLM.git
   git branch -M main
   git push -u origin main
   ```

3. En GitHub, comprueba que **no** aparecen `02_papers/`,
   `07_presentaciones/`, `06_corpus/principito/ventanas.jsonl` ni
   `05_implementacion/datos/reportes/principito*`. Solo debe estar
   `06_corpus/principito/README.md`.
4. Revisa que la página principal muestre el `README.md` y que los enlaces a
   `docs/` funcionen.
5. Cambia la visibilidad a pública solo después de la revisión y de decidir la
   licencia del código.

Si el remoto ya existe y cambiaste el historial local, usa `git push --force`
solo en una rama de prueba y avisa a los colaboradores.

---

## 9. Cronograma sugerido

El cronograma original de 16 semanas está en
`04_diseno/Propuesta_Extraccion_Robusta.md` §12. Como la anotación del piloto
todavía no se ha ejecutado, se propone este orden relativo:

| Semana | Foco | Entregable |
|---|---|---|
| S1 | calibración, prueba de 3 oraciones, ajuste de guía | guía calibrada |
| S2 | anotación del piloto y doble anotación | JSON A y B validados |
| S3 | acuerdo y adjudicación | gold del piloto |
| S4 | congelar esquema y guía v1.0 | D1, D2 |
| S5 | evaluación de B0/B1/B2/B4 contra gold | resultados preliminares |
| S6 | análisis de errores | D7 (borrador) |
| S7–S8 | metodología, métricas y solver en el informe | capítulo metodología |
| S9–S10 | revisión de 450 oraciones y corpus v1.0 | D3 |
| S11 | ablaciones A1–A7 | resultados de ablación |
| S12 | B5 Actor–Crítico (o decisión de no implementarlo) | D6 |
| S13 | B3 LoRA/QLoRA (si es viable) | resultados B3 |
| S14 | evaluación final en test e intervalos | D8 |
| S15 | demostración M2–M5 (10–20 documentos) | D9 |
| S16 | redacción, figuras, referencias y entrega | D10 |

**Contingencia:**

- Si la anotación se retrasa: reducir el test a 200 oraciones y eliminar B3.
- Si LangGraph falla: implementar el bucle con código propio y documentarlo.
- Si el acuerdo no alcanza el umbral: priorizar la calidad del corpus sobre el
  tamaño.
- Si el tiempo no alcanza para M2–M5: conservarlo como trabajo futuro, con un
  prototipo mínimo si es posible.

---

## 10. Qué no hacer todavía

- No calcular precisión ni F1 contra el propio B0.
- No presentar la concordancia B1↔B4 como calidad.
- No congelar el esquema v1.0 antes de la adjudicación.
- No anotar las 450 oraciones antes de cerrar el piloto.
- No implementar M2–M5 antes de cerrar la extracción y la evaluación.
- No agregar dependencias pesadas ni agentes autónomos sin justificarlo.
- No publicar textos o papers sin revisar su licencia.

---

## 11. Checklist de los próximos 7 días

- [ ] Confirmar que el entorno se instala desde cero con `docs/instalacion.md`.
- [ ] Ejecutar la suite y B0; comparar con los resultados esperados.
- [ ] Resolver C1–C10 con el anotador B.
- [ ] Hacer la prueba de 3 oraciones y corregir la configuración de INCEpTION.
- [ ] Agendar dos sesiones de anotación de 60 minutos.
- [x] Excluir «El Principito» del repositorio público (hecho en `.gitignore`).
- [ ] Confirmar la licencia solo si se quiere distribuir el texto en el futuro.
- [ ] Decidir la licencia del código.
- [ ] Crear el repositorio remoto y subir una rama de prueba.

---

## 12. Definición de «terminado» del proyecto

El proyecto puede considerarse cerrado cuando:

1. Existe un corpus gold v1.0 con acuerdo reportado y desacuerdos adjudicados.
2. Los baselines B0–B2, B4 y, si se implementó, B5 están evaluados contra ese
   gold con intervalos de confianza.
3. El informe incluye metodología, métricas, formalización del solver y
   análisis de errores.
4. Los resultados son reproducibles con comandos documentados.
5. Las licencias y la seguridad están resueltas.
6. Existe una demostración mínima de extremo a extremo o una justificación
   explícita de por qué no se hizo.
