# 02 — Estructura del informe

> **Propósito:** definir la estructura obligatoria del informe, su relación con la rúbrica de evaluación y con el formato PTICI, y las figuras y tablas que deben incorporarse.
>
> **Referencias:** `01_formato_informe/formato_ptici_cheatsheet.md`, `01_formato_informe/rubrica.xlsx`, `03_informe_actual/Informe_Avance.md`.

---

## 1. Orden del documento (formato PTICI)

1. **Portada** (formato institucional: texto a la derecha, azul #4471C4, logo abajo a la izquierda).
2. **Resumen + Abstract** en la misma página, con palabras clave (4–6) y keywords.
3. **Índice general** (y, si corresponde, lista de figuras y tablas).
4. **Cuerpo:** Introducción → Conclusiones.
5. **Referencias** y **Anexos**.

Reglas de paginación:

- Todas las páginas numeradas excepto la portada.
- Sección previa a la Introducción: números romanos minúsculos (i, ii, iii...).
- Desde la Introducción: números arábigos (1, 2, 3...).
- Número en el pie, abajo a la derecha.

---

## 2. Estructura de capítulos del informe

### Informe de avance (vigente)

```text
Resumen / Abstract
Índice general
1. Introducción
2. Descripción del problema
   2.1 Información espacial en lenguaje natural
   2.2 Información explícita e implícita
   2.3 Lugares reales y ficticios
   2.4 Rutas y movimiento
   2.5 Ambigüedad y necesidad de coherencia espacial
   2.6 Limitaciones de los LLMs para razonamiento espacial
   2.7 Síntesis del problema
3. Objetivos
   3.1 Objetivo general
   3.2 Objetivos específicos
4. Estado del arte
   4.1 Frameworks de GeoAI y mapeo narrativo automatizado
   4.2 Evaluación de LLMs en razonamiento espacial y cognición
   4.3 Geoparsing literario e histórico con incertidumbre temporal
   4.4 Modelamiento y construcción de espacios ficticios o no georreferenciables
   4.5 Matriz comparativa del estado del arte
   4.6 Identificación de la brecha (gap tecnológico)
5. Marco teórico
   5.1 Modelos de lenguaje de gran escala (LLMs) y NLP
   5.2 Extracción de información lingüística
   5.3 Procesamiento del lenguaje espacial (Spatial NLP)
   5.4 Razonamiento espacial
   5.5 Ciencias de la información geográfica (GIS) y geoparsing
6. Propuesta de solución
   6.1 Visión general
   6.2 Fase 1: Extracción de información espacial
   6.3 Fase 2: Clasificación de lugares
   6.4 Fase 3: Anclaje espacial determinista
   6.5 Fase 4: Validación de coherencia espacial
   6.6 Fase 5: Generación de la representación cartográfica
   6.7 Limitaciones y alcance
7. Uso de herramientas de IA
Referencias
```

### Informe final (proyección)

El informe final conserva la estructura anterior y agrega:

```text
8. Metodología de implementación
9. Experimentos y resultados
10. Discusión
11. Conclusiones
12. Trabajo futuro
Anexos (esquemas JSON, prompts, datasets, resultados extendidos)
```

Los experimentos **no** forman parte del informe de avance. No deben adelantarse resultados no obtenidos.

---

## 3. Mapeo secciones ↔ rúbrica

La rúbrica pondera: **Contenido 40%**; **Resumen, Estructura, Presentación, Redacción y estilo, Citas y Contribución, 10% cada uno**.

| Criterio (peso) | Qué evalúa | Dónde se evidencia |
|---|---|---|
| Contenido (40%) | Dominio del tema, profundidad, pertinencia, coherencia técnica y metodológica | Capítulos 2, 4, 5 y 6; especialmente la propuesta de solución y la brecha |
| Resumen (10%) | Síntesis autónoma del problema, método, propuesta y aporte | Resumen y Abstract |
| Estructura (10%) | Organización lógica, jerarquía, correspondencia índice-contenido | Capítulos y secciones; índice |
| Presentación (10%) | Formato PTICI, portada, tipografía, figuras y tablas | Todo el documento |
| Redacción y estilo (10%) | Claridad, precisión, estilo impersonal, ortografía | Todo el documento |
| Citas (10%) | APA correcta, correspondencia texto-referencias, fuentes verificables | Citas y lista de referencias |
| Contribución (10%) | Originalidad, valor del aporte, justificación de la brecha | Sección 4.6 y capítulo 6 |

**Prioridad práctica:** el 40% de Contenido se concentra en la calidad del estado del arte, del marco teórico y de la propuesta. La rúbrica valora explícitamente la **metodología explícita** y el uso de **figuras y tablas**.

---

## 4. Figuras y tablas

El informe actual contiene una sola tabla (4.1) y ningún diagrama. La rúbrica valora la presentación visual, por lo que se recomienda incorporar:

| ID | Tipo | Contenido | Sección sugerida |
|---|---|---|---|
| Tabla 2.1 | Tabla | Información espacial explícita vs. implícita, con ejemplos | 2.2 |
| Figura 2.1 | Figura | Ejemplo texto → entidades → relaciones → ruta | 2.1 o 2.4 |
| Tabla 4.1 | Tabla | Matriz comparativa del estado del arte (obligatoria) | 4.5 |
| Figura 4.1 | Figura | Mapa de los cuatro ejes temáticos y papers asociados | 4.0 (apertura) |
| Tabla 5.1 | Tabla | Componentes de SpRL (Trajector, Landmark, Spatial Indicator) con ejemplo | 5.3 |
| Tabla 5.2 | Tabla | Relaciones RCC8 y su interpretación | 5.4 |
| Figura 6.1 | Figura | Pipeline de cinco fases (diagrama de bloques) | 6.1 |
| Tabla 6.1 | Tabla | Esquema de la representación intermedia (campos y tipos) | 6.2 |
| Tabla 6.2 | Tabla | Estrategia de anclaje según tipo de lugar | 6.4 |
| Figura 6.2 | Figura | Ejemplo de salida GeoJSON / mapa de prueba | 6.6 |

Reglas:

- Numeración `capítulo.número` (Figura 6.1, Tabla 4.1).
- **Tablas:** leyenda arriba, justificada a la izquierda.
- **Figuras:** leyenda abajo, justificada a la izquierda.
- Toda figura o tabla debe estar referenciada en el texto.
- Las figuras deben ser legibles en blanco y negro o escala de grises.

---

## 5. Correspondencia con el formato PTICI

| Elemento | Regla |
|---|---|
| Papel y márgenes | Carta; 2,5 cm en los cuatro lados |
| Fuente | Times New Roman |
| Texto | 12 pt, justificado, interlineado sencillo, sangría de 1 cm |
| Capítulos | Mayúsculas, negrita 14, página nueva |
| Secciones (X.Y) | Negrita 14 |
| Subsecciones (X.Y.Z) | Negrita 12 |
| Leyendas de figuras y tablas | 10 pt |
| Referencias | 12 pt, justificadas, sangría 1,2 cm |
| Estilo | Impersonal, tercera persona singular |
| Niveles | Máximo tres (X, X.Y, X.Y.Z) |
| Similitud | Máximo 25% |

---

## 6. Resumen y Abstract

Deben ser autónomos y contener, en orden:

1. problema y contexto;
2. limitación central de los LLM;
3. propuesta (sistema híbrido LLM-determinista);
4. fases del pipeline;
5. aporte esperado.

Extensión objetivo: 150–250 palabras. Deben incluir palabras clave y keywords (4–6), coincidentes en ambos idiomas.

---

## 7. Informe de avance vs. informe final

| Elemento | Avance | Final |
|---|---|---|
| Introducción | Sí | Sí, ampliada |
| Descripción del problema | Sí | Sí |
| Objetivos | Sí | Sí, con objetivos cumplidos |
| Estado del arte | Sí | Sí, actualizado |
| Marco teórico | Sí | Sí |
| Propuesta de solución | Sí (diseño) | Sí (diseño + implementación) |
| Metodología de implementación | No | Sí |
| Experimentos y resultados | No | Sí |
| Discusión | No | Sí |
| Conclusiones | No | Sí |
| Trabajo futuro | No | Sí |
| Uso de IA | Sí | Sí |
| Anexos | No | Sí |

**Regla:** el informe de avance no debe declarar resultados experimentales ni validaciones que aún no se hayan realizado. La propuesta se describe en futuro o en presente de diseño.

---

## 8. Lista de verificación de estructura

- [ ] Portada con formato institucional y logo.
- [ ] Resumen y Abstract en la misma página, con palabras clave.
- [ ] Índice coherente con los títulos reales.
- [ ] Capítulos en página nueva y numerados con arábigos.
- [ ] Máximo tres niveles de jerarquía.
- [ ] Al menos una tabla por capítulo técnico y una figura de arquitectura.
- [ ] Todas las figuras y tablas referenciadas en el texto.
- [ ] Referencias en APA y coincidentes con las citas.
- [ ] Numeración romana antes de la Introducción y arábiga después.
- [ ] Estilo impersonal y tercera persona.
