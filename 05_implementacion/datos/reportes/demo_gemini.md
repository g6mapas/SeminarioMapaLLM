# Demostración con Gemini: resultados preliminares sin gold

- **Texto:** El mapa de Tomás (16 oraciones narrativas + 8 controles negativos)
- **Modelo:** `gemini-3.1-flash-lite`
- **Fecha:** 2026-11-18T00:48:08Z
- **Referencia humana:** no disponible. No se calcula precisión.

## Cobertura y validez

| Sistema | Docs | Entidades | Relaciones | Rutas | ok | sin contenido | error | Válidos | Con descartes | Reparaciones |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 · reglas + gazetteer | 16 | 17 | 1 | 5 | 13 | 3 | 0 | 16/16 | 0 | 0 |
| B1 · Gemini zero-shot | 16 | 33 | 10 | 8 | 16 | 0 | 0 | 16/16 | 2 | 0 |
| B1 · Gemini zero-shot (repetición) | 16 | 33 | 10 | 8 | 16 | 0 | 0 | 16/16 | 2 | 0 |
| B2 · Gemini few-shot | 16 | 31 | 11 | 8 | 16 | 0 | 0 | 16/16 | 0 | 0 |
| B4 · pipeline lineal + validadores | 16 | 33 | 8 | 8 | 16 | 0 | 0 | 16/16 | 2 | 7 |

## Controles negativos (oraciones sin información geográfica)

Se añadieron 8 oraciones construidas sin nombres de lugar ni relaciones espaciales. No son gold: son controles de sanidad. Cualquier extracción en ellas es un falso positivo por construcción.

| Sistema | Controles | Sin contenido | `ok` | Con extracción | Tasa de FP | Entidades | Relaciones | Rutas |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| B0 · reglas + gazetteer | 8 | 8 | 0 | 0/8 | 0 % | 0 | 0 | 0 |
| B1 · Gemini zero-shot | 8 | 8 | 0 | 0/8 | 0 % | 0 | 0 | 0 |
| B1 · Gemini zero-shot (repetición) | 8 | 8 | 0 | 0/8 | 0 % | 0 | 0 | 0 |
| B2 · Gemini few-shot | 8 | 8 | 0 | 0/8 | 0 % | 0 | 0 | 0 |
| B4 · pipeline lineal + validadores | 8 | 8 | 0 | 0/8 | 0 % | 0 | 0 | 0 |

### Detalle de los controles (B1, Gemini zero-shot)

| Oración | Estado | Entidades | Relaciones | Rutas |
|---|---|---|---|---|
| Tomás contó diez ovejas antes de dormirse. | no_spatial_content | — | — | — |
| Luna era una zorra curiosa y despierta. | no_spatial_content | — | — | — |
| La manzana estaba dulce y crujiente. | no_spatial_content | — | — | — |
| Aquella tarde, el abuelo le enseñó a silbar. | no_spatial_content | — | — | — |
| La zorra recordó el sabor de las moras. | no_spatial_content | — | — | — |
| Nadie supo nunca quién había escrito la canción. | no_spatial_content | — | — | — |
| El cajón estaba cerrado con llave. | no_spatial_content | — | — | — |
| Tomás se rió de la ocurrencia de la zorra. | no_spatial_content | — | — | — |

## Concordancia entre sistemas

Estas cifras **no son precisión**: miden cuánto coincide un sistema con otro. La referencia de cada fila es el primer sistema de la pareja.

| Pareja | Docs | F1 spans | F1 relaciones | F1 pasos | Lectura |
|---|---:|---:|---:|---:|---|
| B1 · Gemini zero-shot ↔ B1 · Gemini zero-shot (repetición) | 16 | 1.000 | 1.000 | 1.000 | Estabilidad: misma configuración, dos ejecuciones |
| B1 · Gemini zero-shot ↔ B2 · Gemini few-shot | 16 | 0.781 | 0.857 | 0.632 | Sensibilidad al prompt: zero-shot frente a few-shot |
| B1 · Gemini zero-shot ↔ B4 · pipeline lineal + validadores | 16 | 1.000 | 0.889 | 1.000 | Efecto del pipeline: B1 frente a B4 |
| B0 · reglas + gazetteer ↔ B1 · Gemini zero-shot | 16 | 0.560 | 0.000 | 0.267 | Concordancia con el baseline determinista |

## Anotación de las 16 oraciones narrativas (B1, Gemini zero-shot)

| Oración | Entidades | Relaciones | Rutas |
|---|---|---|---|
| Tomás vivía en Villa Roble, un pueblo pequeño al norte del río Claro. | Villa Roble [GPE]; río Claro [LOCATION] | Villa Roble —north_of→ río Claro («al norte del río Claro») | — |
| Al este de la villa se levantaba el cerro Alto, cubierto de pinos. | la villa [GPE]; el cerro Alto [LANDMARK] | el cerro Alto —east_of→ la villa («Al este de la villa») | — |
| Entre el pueblo y el cerro corría un sendero de tierra. | el pueblo [GPE]; el cerro [LANDMARK]; un sendero de tierra [ROUTE] | — | — |
| Al final del sendero había un puente de piedra sobre el río Claro. | sendero [ROUTE]; un puente [FACILITY]; el río Claro [LOCATION] | un puente —above→ el río Claro («sobre el río Claro») | — |
| Al otro lado del puente comenzaba el bosque de los Susurros. | puente [FACILITY]; el bosque de los Susurros [REGION] | el bosque de los Susurros —adjacent_to→ puente («Al otro lado del puente») | — |
| En el centro del bosque crecía un roble enorme, más alto que los demás árboles. | bosque [REGION]; un roble [LANDMARK]; árboles [LANDMARK] | un roble —contains→ bosque («el centro del bosque») | — |
| Bajo las raíces del roble vivía una zorra llamada Luna. | roble [LANDMARK] | roble —below→ roble («Bajo las raíces del roble») | — |
| Una mañana, Tomás salió de Villa Roble con su mochila y cruzó el puente. | Villa Roble [GPE]; el puente [FACILITY] | — | Villa Roble → —: depart Villa Roble; cross el puente |
| Siguió el sendero hacia el este durante dos horas. | el sendero [ROUTE] | — | — → —: follow el sendero |
| Al llegar al roble, dejó una manzana junto a una piedra blanca. | roble [LANDMARK]; una piedra blanca [LANDMARK] | una piedra blanca —adjacent_to→ una piedra blanca («junto a una piedra blanca») | — → roble: arrive roble |
| Luna salió de su madriguera y olfateó la manzana. | madriguera [FACILITY]; la manzana [LOCATION] | — | madriguera → —: depart madriguera |
| Después, la zorra corrió hacia el arroyo que nacía al sur del bosque. | el arroyo [LOCATION]; bosque [LOCATION] | el arroyo —south_of→ bosque («al sur del bosque») | — → el arroyo: move_towards el arroyo |
| Tomás la siguió hasta una cueva escondida detrás de una cascada. | una cueva [LANDMARK]; una cascada [LANDMARK] | una cueva —behind→ una cascada («detrás de una cascada») | — → una cueva: move_towards una cueva |
| Dentro de la cueva encontró un mapa dibujado en corteza de abedul. | la cueva [FACILITY] | — | — |
| El mapa mostraba un camino desde Villa Roble hasta la laguna Esmeralda, al oeste del cerro Alto. | un camino [ROUTE]; Villa Roble [GPE]; la laguna Esmeralda [LOCATION]; cerro Alto [LANDMARK] | la laguna Esmeralda —west_of→ cerro Alto («al oeste del cerro Alto») | Villa Roble → la laguna Esmeralda: follow un camino |
| Tomás volvió al pueblo antes del anochecer y guardó el mapa en un cajón. | pueblo [GPE] | — | — → pueblo: return pueblo |

## Cobertura diferencial frente a B0

**Menciones que Gemini encuentra y B0 no:** cerro alto, el arroyo, el bosque de los susurros, el cerro, el cerro alto, la cueva, la manzana, madriguera, roble, un roble, un sendero de tierra, una cascada, una cueva, una piedra blanca, villa roble, árboles

**Menciones que B0 encuentra y Gemini no:** el bosque, un pueblo, un sendero

## Lectura

- La validez de esquema y el estado de los documentos sí son resultados reales y verificables; no dependen de un gold.
- La columna «Con descartes» cuenta documentos donde el normalizador eliminó algún elemento; no implica que el documento final sea inválido.
- La realineación de spans es determinista: corrige menciones desplazadas o truncadas y deja constancia en `metadata.warnings`.
- La concordancia entre ejecuciones mide estabilidad, no corrección.
- Los controles negativos no son gold: son oraciones sin contenido geográfico por construcción. Un `ok` o una lista no vacía en ellos cuenta como falso positivo.
- La tasa de falsos positivos sobre controles es una señal acotada; no sustituye la precisión medida contra el gold del corpus.
- La diferencia con B0 es esperable: el gazetteer no contiene los lugares ficticios del cuento, mientras que el LLM puede reconocerlos por el contexto.
- Falta la anotación humana para convertir estas señales en precisión, recall y F1. Esa parte queda para la siguiente entrega.
