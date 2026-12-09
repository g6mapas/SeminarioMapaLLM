# Checklist del anotador

> Imprimir o mantener abierta durante la anotación. Marcar cada casilla antes de pasar al siguiente documento.
>
> Referencia completa: `04_diseno/Guia_Anotacion.md`. Versión operativa: `06_corpus/plantillas/guia_rapida_anotador.md`.

---

## Antes de la sesión

- [ ] Leí la oración y la ficha del documento que voy a anotar.
- [ ] Tengo abierta la guía rápida y el Anexo A de predicados.
- [ ] Sé qué documentos me corresponden (A: todos; B: los 10 de `asignacion_doble_anotacion.md`).
- [ ] No tengo abierta la anotación del otro anotador.
- [ ] La sesión será de 45–60 minutos como máximo.

---

## Durante el documento

### Entidades

- [ ] Cada mención espacial está marcada una sola vez.
- [ ] El span incluye determinante y modificadores, pero no la preposición que introduce el argumento. Si el artículo va fusionado («del», «al»), empieza en el sustantivo («del río» → «río»).
- [ ] `type` es uno de: `LOCATION`, `GPE`, `FACILITY`, `LANDMARK`, `ROUTE`, `REGION`, `BOUNDARY`, `UNKNOWN`.
- [ ] `place_class` es uno de: `real`, `historical`, `fictional`, `mixed`, `unknown`.
- [ ] `mention_type` es uno de: `literal`, `associative`, `deictic`, `generic`.
- [ ] `named` distingue nombre propio de descripción.
- [ ] `geometry_type` es uno de: `point`, `line`, `polygon`.
- [ ] `head` contiene el sustantivo cabeza.
- [ ] `confidence` está en la escala 0.00–1.00.
- [ ] `position` está vacío.
- [ ] No anoté personas, animales, objetos ni conceptos.

### Relaciones

- [ ] La relación está expresada o presupuesta por el texto.
- [ ] El span de evidencia es el predicado con su argumento contiguo, no la oración completa.
- [ ] `source` y `target` existen como entidades.
- [ ] `predicate` pertenece al inventario del Anexo A.
- [ ] `category` corresponde al predicado.
- [ ] `frame`, `polarity` y `modality` están marcados.
- [ ] `explicit=false` solo si hay `derived_from`.
- [ ] No hay tripletas duplicadas.
- [ ] No hay relaciones reflexivas.

### Rutas

- [ ] La ruta tiene actor.
- [ ] Los pasos tienen `order` 1, 2, 3… sin huecos.
- [ ] Cada paso tiene `action` válida y evidencia.
- [ ] `landmark` y `path` existen como entidades, si están rellenos.
- [ ] `origin` solo si el primer paso es `depart`.
- [ ] `destination` solo si el último paso es `arrive`.
- [ ] `means` es uno de: `walk`, `horse`, `ship`, `vehicle`, `unknown`.

### Evidencia y offsets

- [ ] Toda evidencia está dentro del texto.
- [ ] El texto del span coincide exactamente con `texto[start:end]`.
- [ ] No edité offsets a mano.
- [ ] Las inferencias usan la premisa como evidencia, no la conclusión.
- [ ] Las notas explican los casos `unknown` o ambiguos.

---

## Antes de cerrar el documento

- [ ] Ejecuté el validador y no reporta errores.
- [ ] Corregí los errores en INCEpTION, no en el JSON.
- [ ] El documento está marcado como **Finished**.
- [ ] Exporté el TSV a la carpeta correcta (`A` o `B`).

---

## Al terminar la sesión

- [ ] Anoté cuántos documentos terminé y cuántos quedan.
- [ ] Registré las dudas nuevas en `notes` o en el canal de coordinación.
- [ ] No dejé documentos a medio anotar sin marcar.
- [ ] Hice una copia o exportación de respaldo del TSV.
- [ ] Si encontré un error sistemático, lo reporté al coordinador.

---

## Señales de alarma

Detenerse y consultar si:

- [ ] No sé si una mención es `literal` o `generic`.
- [ ] No sé si un lugar es `fictional` o `unknown`.
- [ ] El texto expresa una relación que no aparece en el inventario.
- [ ] Hay más de dos interpretaciones razonables de la misma oración.
- [ ] El validador rechaza un span que parece correcto.
- [ ] La misma duda aparece en más de tres documentos.
