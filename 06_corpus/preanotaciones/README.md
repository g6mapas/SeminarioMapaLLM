# Preanotaciones

> **No son gold.** Esta carpeta guarda anotaciones hechas por un modelo para
> ayudar a anotar más rápido. La anotación oficial sigue siendo la humana, en
> `piloto/anotaciones/json/A` y `.../B`.

## Contenido

```text
preanotaciones/
└── claude/
    ├── piloto/
    │   ├── json/P31.json … P38.json   # esquema v0.2
    │   └── tsv/P31.tsv … P38.tsv      # WebAnno TSV 3.3, para importar en INCEpTION
    └── ampliacion/
        ├── json/D001–D024, D091–D108
        └── tsv/D001–D024, D091–D108
```

| Documentos | Fuente | Texto |
|---|---|---|
| P01–P03 y D001–D012 | `quilpue_mapa_propio` (S1) | Quilpué descrito a partir de un mapa |
| P04–P06 y D013–D024 | `vina_mapa_propio` (S1) | Viña del Mar descrita a partir de un mapa |
| P31–P32 | `hogwarts_propio` | alrededores de Hogwarts |
| P33 | `fnaf_mapa_propio` | mapa de cámaras de FNAF |
| P34–P36 | `re2_recorrido_propio` | salida de Racoon City (Resident Evil 2) |
| P37–P38 | `mitchell_propio` | los viajes de Mitchell |
| D091–D097 | `quilpue_propio` | el regreso de P a Quilpué |
| D098–D108 | `camaras_propio` | red de cámaras, pasillos y ventilaciones |

Las hizo Claude (`claude-opus-5-5`) en una conversación de apoyo, el
2026-12-10 y el 2026-12-11. Cada JSON lo indica en `metadata`:

```json
"annotator": "claude_preanotacion",
"extractor": "claude_chat",
"model": "claude-opus-5-5"
```

Las decisiones dudosas están en el campo `notes` de cada entidad, relación o
paso, y el resumen de cada documento en `uncertainty`.

## Cómo usarlas

1. Importar el TSV en INCEpTION con el formato **WebAnno TSV 3.3**.
2. Revisar cada entidad, relación y paso y corregir lo que haga falta.
3. Exportar la versión revisada a `piloto/anotaciones/tsv/A/` y convertirla
   con `convertir_incepcion.py`, como cualquier anotación humana.

Reglas, según `04_diseno/Propuesta_Extraccion_Robusta.md`:

- La anotación humana es la que vale. La preanotación solo es una ayuda.
- **El anotador B no ve estas preanotaciones** ni la anotación de A.
- Hay que comparar el acuerdo con y sin preanotación para medir si sesgó el
  resultado.
- Los documentos D001–D024 y D091–D108 son de la partición **dev**. La carpeta
  `ampliacion/seleccion/` no debe tener anotaciones (`verificar_particiones.py`
  lo comprueba), por eso viven aquí.

## Comprobar

```bash
python -X utf8 06_corpus/herramientas/validar_anotaciones.py \
  --anotaciones 06_corpus/preanotaciones/claude/piloto/json \
  --textos 06_corpus/piloto/documentos

python -X utf8 06_corpus/herramientas/validar_anotaciones.py \
  --anotaciones 06_corpus/preanotaciones/claude/ampliacion/json \
  --textos 06_corpus/ampliacion/seleccion/documentos
```

Resultado esperado: 14 y 42 documentos OK, 0 errores, 0 advertencias.

## Decisiones que conviene revisar primero

| Documento | Decisión |
|---|---|
| P33, D098–D108 | Las cámaras se anotan como lugares (la zona que vigila cada una). |
| D099, D108 | «el protagonista» se anota como lugar por metonimia (confianza 0.70). |
| D102, D103 | No existe `perpendicular_to`; la perpendicularidad queda en `notes`. |
| D092 | Creencia falsa («juraba que iba al sur»): no se anota; el documento queda sin contenido espacial. |
| P36 | Los trenes se anotan como líneas (`ROUTE`), no como vehículos. |
| P35 | «La RPD tenía un estacionamiento» se interpreta como `contains` (confianza 0.60). |
| D093 | Quilpué es `mixed`: ciudad real transformada por la ficción. |
| P01–P06, D001–D024 | Lugares reales (`real`) descritos a partir de un mapa; los sectores urbanos se anotan como `REGION`. «a lo largo de» y «frente a» no tienen predicado propio (`adjacent_to`, `facing`). |
