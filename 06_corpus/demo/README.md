# Demostración con un cuento corto

Este directorio contiene un cuento original de 16 oraciones, ocho controles
negativos y su versión segmentada. Su único propósito es **mostrar el pipeline
de extracción con un texto real y legible** mientras la anotación humana del
piloto sigue pendiente.

- **No forma parte del corpus de 500 oraciones** ni del piloto.
- **No tiene anotación gold** y no se usa para calcular precisión.
- Autoría: Seminario Mapa LLM, 2026. Licencia: CC BY 4.0.
- El texto es ficticio; los lugares son inventados a propósito para que el
  gazetteer de B0 no pueda reconocerlos y se vea la diferencia con un LLM.
- Los **controles negativos** son oraciones sin nombres de lugar ni relaciones
  espaciales. No son gold: sirven para comprobar si un sistema inventa
  extracciones donde no las hay.

## Archivos

| Archivo | Contenido |
|---|---|
| `cuento_el_mapa_de_tomas.md` | Cuento completo, para leer o pegar en un chat |
| `oraciones_demo.jsonl` | 16 oraciones del cuento y 8 controles negativos, intercalados |
| `oraciones_demo.csv` | La misma información en CSV |
| `construir_demo.py` | Genera el cuento, las oraciones y los controles de forma reproducible |

## Por qué este texto

El cuento concentra fenómenos espaciales variados en pocas oraciones:

- direcciones absolutas («al norte del río Claro», «al este de la villa»);
- topología («entre el pueblo y el cerro», «sobre el río», «dentro de la cueva»);
- orientación intrínseca («al otro lado del puente», «detrás de una cascada»);
- distancia y tiempo de viaje («durante dos horas»);
- rutas con origen, destino y hitos («salió de Villa Roble», «cruzó el puente»,
  «siguió el sendero», «volvió al pueblo»).

Los lugares ficticios permiten comparar tres cosas sin gold:

1. **Cobertura**: cuántas entidades, relaciones y rutas extrae cada sistema.
2. **Validez**: si la salida cumple el esquema y las invariantes.
3. **Estabilidad y concordancia**: cuánto coinciden dos ejecuciones del mismo
   modelo y dos configuraciones de prompt distintas.

## Controles negativos

Ocho de las oraciones no describen ningún lugar ni relación espacial:

- «Tomás contó diez ovejas antes de dormirse.»
- «Luna era una zorra curiosa y despierta.»
- «La manzana estaba dulce y crujiente.»
- «Aquella tarde, el abuelo le enseñó a silbar.»
- «La zorra recordó el sabor de las moras.»
- «Nadie supo nunca quién había escrito la canción.»
- «El cajón estaba cerrado con llave.»
- «Tomás se rió de la ocurrencia de la zorra.»

Se intercalan en `oraciones_demo.jsonl` con la marca `control: "negativo"`.
Cada oración se procesa de forma independiente, así que el orden no afecta a la
extracción. La etiqueta esperada se deduce por construcción: si un sistema
devuelve una entidad, una relación o una ruta en alguna de ellas, cuenta como
falso positivo. No se trata de una anotación humana ni de un gold.

Estos controles son **fáciles**: no contienen vocabulario espacial. Una prueba
más exigente, pendiente, sería incluir negativos con palabras espaciales usadas
de forma no espacial.

## Cómo se usa

La forma más simple es ejecutar el orquestador desde la raíz del proyecto:

```powershell
python -X utf8 05_implementacion\demo\ejecutar_demo.py `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt"
```

El orquestador ejecuta B0, B1 zero-shot, una repetición de B1 sin caché, B2
few-shot y B4; después escribe `05_implementacion/datos/reportes/demo_gemini.md`.
Para ver los comandos sin ejecutarlos, añadir `--simular`.

También se puede ejecutar cada baseline por separado. Desde `05_implementacion`:

```powershell
python -X utf8 -m baselines.b0_reglas `
  --oraciones ..\06_corpus\demo\oraciones_demo.jsonl `
  --salida datos\salidas\demo\b0

python -X utf8 -m baselines.llm.runner `
  --oraciones ..\06_corpus\demo\oraciones_demo.jsonl `
  --salida datos\salidas\demo\b1_gemini `
  --modo zero-shot --proveedor gemini --modelo gemini-3.1-flash-lite `
  --api-key-file "$env:USERPROFILE\.config\gemini_api_key.txt"
```

La clave nunca se escribe en el repositorio. `--api-key-file` lee la primera
línea del archivo indicado; también se acepta la variable `GEMINI_API_KEY`.

## Resultados de la última ejecución

Con `gemini-3.1-flash-lite`, 16 oraciones narrativas y 8 controles negativos, la
ejecución completa produjo:

| Sistema | Entidades | Relaciones | Rutas | Válidos |
|---|---:|---:|---:|---:|
| B0 · reglas + gazetteer | 17 | 1 | 5 | 16/16 |
| B1 · Gemini zero-shot | 33 | 10 | 8 | 16/16 |
| B1 · repetición sin caché | 33 | 10 | 8 | 16/16 |
| B2 · Gemini few-shot | 31 | 11 | 8 | 16/16 |
| B4 · pipeline + validadores | 33 | 8 | 8 | 16/16 |

Los cinco sistemas rechazaron los ocho controles: todos quedaron con
`status = no_spatial_content` y las tres listas vacías. La tasa de falsos
positivos observada fue, por tanto, **0/8 (0 %)** en B0, B1, B1 repetido, B2 y
B4.

B4 aplicó siete reparaciones deterministas: dos relaciones reflexivas eliminadas
y cinco extremos de ruta ajustados. La repetición de B1 fue idéntica, con
concordancia de 1,000 en spans, relaciones y pasos.

Estas cifras **no son precisión**: miden cobertura, validez, estabilidad,
concordancia y rechazo de controles negativos. El detalle completo, con la tabla
de las 16 oraciones narrativas y el detalle de los controles, está en
`05_implementacion/datos/reportes/demo_gemini.md`.
