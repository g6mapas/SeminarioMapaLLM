# Evaluación de b0_reglas

- **Referencia:** `datos\salidas\b0`
- **Predicción:** `datos\salidas\b0`
- **Documentos comunes:** 50
- **Fecha:** 2026-11-17T18:13:01Z
- **Bootstrap:** 200 réplicas, semilla 13

## Métricas globales

| Métrica | Valor | IC 95 % |
|---|---:|---:|
| Spans exactos (F1) | 1.000 | 1.000–1.000 |
| Spans relajados (F1) | 1.000 | 1.000–1.000 |
| Tipos de entidad (F1) | 1.000 | 1.000–1.000 |
| Tipos (macro-F1) | 1.000 | 1.000–1.000 |
| Exactitud de tipo | span exacto | 1.000 | 1.000–1.000 |
| Exactitud de clase | span exacto | 1.000 | 1.000–1.000 |
| Exactitud de mención | span exacto | 1.000 | 1.000–1.000 |
| Relaciones (F1) | 1.000 | 1.000–1.000 |
| Relaciones estrictas (F1) | 1.000 | 1.000–1.000 |
| Predicado (macro-F1) | 1.000 | 1.000–1.000 |
| Categoría (macro-F1) | 1.000 | 1.000–1.000 |
| Pasos de ruta (F1) | 1.000 | 1.000–1.000 |
| Similitud de rutas | 1.000 | 1.000–1.000 |
| Rutas exactas (tasa) | 1.000 | 1.000–1.000 |
| Evidencia anclada (EGR) | 1.000 | 1.000–1.000 |
| Documentos exactos (EM) | 1.000 | 1.000–1.000 |
| Validez de esquema (SVR) | 1.000 | 1.000–1.000 |

## Por estrato

| Estrato | Docs | F1 exacto | F1 relajado | F1 tipos | F1 relaciones | EGR |
|---|---:|---:|---:|---:|---:|---:|
| S1 | 15 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| S2 | 15 | 1.000 | 1.000 | 1.000 | — | 1.000 |
| S3 | 10 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| S4 | 10 | 1.000 | 1.000 | 1.000 | — | 1.000 |

## Conteos

- Entidades: gold 109, pred 109
- Relaciones: gold 18, pred 18
- Rutas: gold 23, pred 23
- Documentos exactos: 50 de 50
- Predicciones válidas: 50 de 50

## Estado de los documentos

| Conjunto | ok | sin contenido | error | desconocido |
|---|---:|---:|---:|---:|
| Gold | 44 | 6 | 0 | 0 |
| Pred | 44 | 6 | 0 | 0 |

- **Vacíos inesperados** (predicción sin contenido con referencia no vacía): 0

## Notas

- El emparejamiento estricto exige spans idénticos; el relajado admite solapamiento.
- Las relaciones y los landmarks de las rutas se comparan en el espacio de entidades
  de la referencia, no por ID.
- EGR es la proporción de elementos predichos cuya evidencia se solapa con la
  evidencia de la referencia. No sustituye la tasa de alucinación por adjudicación humana.
- EM compara la forma canónica completa (entidades, relaciones y rutas) e ignora
  IDs, confianza y notas.
