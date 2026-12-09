# Asignación de particiones de la ampliación

Asignación determinista por grupo de fuga. Las fuentes del piloto no se
reutilizan. La cobertura se calcula con las candidatas ya extraídas; la
columna «estimadas» añade una estimación para las fuentes pendientes.

La cobertura indica cuántas candidatas aporta la partición. Un valor
superior a la cuota es normal: la selección recorta por cuota. Solo el
déficit se marca como problema.

| Estrato | Partición | Cuota | Grupos | Candidatas | Estimadas | Cobertura | Estado |
|---|---|---:|---:|---:|---:|---:|---|
| S1 | dev | 45 | 5 | 163 | 163 | +262% | OK |
| S1 | test | 90 | 10 | 698 | 698 | +676% | OK |
| S2 | dev | 45 | 4 | 2175 | 2175 | +4733% | OK |
| S2 | test | 90 | 8 | 2434 | 2434 | +2604% | OK |
| S3 | dev | 30 | 2 | 57 | 57 | +90% | OK |
| S3 | test | 60 | 3 | 82 | 82 | +37% | OK |
| S4 | dev | 30 | 3 | 1487 | 1487 | +4857% | OK |
| S4 | test | 60 | 7 | 1260 | 1260 | +2000% | OK |

## Cobertura global

- Cuota dev + test: 450 oraciones.
- Candidatas disponibles: 8356.
- Candidatas estimadas: 8356.

## Avisos

- Ninguno.

## Reglas

- Un grupo de fuga completo se asigna a una sola partición.
- Las fuentes del piloto quedan en `particion=piloto`.
- La asignación no selecciona oraciones; solo fija el marco de muestreo.
- La selección provisional se detiene si una partición no alcanza su cuota.
