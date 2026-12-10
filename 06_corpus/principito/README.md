# «El Principito»: material local, no distribuido

> **Este directorio está vacío en un clon del repositorio.** El texto de
> «El Principito», sus ventanas y los artefactos derivados **no se publican**
> porque la licencia no está confirmada documentalmente. En la copia local de
> trabajo se conservan, pero `.gitignore` los excluye.

---

## 1. Qué se excluye y por qué

| Material | Motivo |
|---|---|
| `fuentes/El_principito_texto_completo.txt` | obra de terceros; licencia sin confirmar |
| `El_principito_texto_completo_canonico.txt` | copia normalizada del mismo texto |
| `ventanas.jsonl` / `ventanas.csv` | contienen oraciones literales del libro |
| `resumen.json` | metadatos y hashes de los archivos anteriores |
| `05_implementacion/datos/salidas/principito/` | salidas de B0/B1/B4 sobre el libro |
| `05_implementacion/datos/reportes/principito*` | informes, auditoría y visor del libro |
| `05_implementacion/datos/reportes/portero_b0.*` y `portero_b4.*` | portero aplicado a las salidas del libro |

La decisión legal está documentada en
[`../../docs/datos_licencias_seguridad.md`](../../docs/datos_licencias_seguridad.md).

---

## 2. Cómo reproducirlo en tu copia local

Si confirmas que puedes usar el texto, colócalo en:

```text
06_corpus/principito/fuentes/El_principito_texto_completo.txt
```

Después genera las ventanas:

```powershell
python -X utf8 06_corpus/herramientas/segmentar_ventanas.py `
  --entrada 06_corpus/principito/fuentes/El_principito_texto_completo.txt `
  --salida-dir 06_corpus/principito `
  --ventana 5 --solape 1 --prefijo PRI --text-id principito `
  --titulo "El Principito" --autor "Antoine de Saint-Exupéry" --anio 1943 `
  --licencia "pendiente de confirmación" `
  --verificar
```

Resultado esperado: 1 206 oraciones en 28 bloques, 305 ventanas de cinco
oraciones con solape de uno y 0 problemas de verificación de offsets.

Los comandos de B0, B1, B4, del resumen, del visor y del portero están en
[`../../docs/ejecucion.md`](../../docs/ejecucion.md), sección 12. Las salidas se
escriben en rutas ignoradas por Git.

---

## 3. Dónde está la documentación que sí se publica

- Resultados y limitaciones del segmentador: `05_implementacion/README.md`.
- Comandos reproducibles: `docs/ejecucion.md`.
- Licencias y publicación: `docs/datos_licencias_seguridad.md`.
- Segmentador genérico: `06_corpus/herramientas/segmentar_ventanas.py`.

El segmentador **no depende** de este libro: acepta cualquier texto en español y
es la pieza reutilizable. Lo que no se distribuye es el contenido de la obra y
los artefactos que lo reproducen.
