# Selección provisional de la ampliación

Selección determinista y **sin anotar**. Las oraciones se eligen del pool
de candidatas según las particiones fijadas en `particiones.csv`. El
listado combinado `corpus_500.csv` añade las 50 oraciones del piloto.

Tope por texto: 30% de la cuota de la partición.

La selección prioriza candidatas `fuerte` con `anclaje=concreto`. Las
débiles o sin anclaje solo se usan como relleno y se informan en los avisos.
Dentro de cada grupo, el round-robin reparte la cuota entre los seis
fenómenos espaciales nombrados; `otro` queda como último recurso.

> **Reemplazo manual (2026-12-11, rama `Branch-Jean`).** D001–D012 (antes
> `wiki_altiplano`) son las oraciones 4–15 de `quilpue_mapa_propio`, texto propio S1
> cuyas oraciones 1–3 están en el piloto (P01–P03). Es una excepción aceptada a la
> regla de no reutilizar fuentes del piloto; `verificar_particiones.py` la informa
> como aviso. D013–D014 siguen siendo de `wiki_altiplano`.
>
> **Reemplazo manual (2026-12-11, rama `Branch-Jean`).** D013–D024 (antes D013–D014
> de `wiki_altiplano` y D015–D024 de `wiki_himalaya`) son las oraciones 4–15 de
> `vina_mapa_propio`, con la misma excepción que `quilpue_mapa_propio`.
>
> **Reemplazo manual (2026-12-11, rama `Branch-Jean`).** D091–D108 (antes
> `sintetico_desierto_vidrio`) se reemplazaron por dos textos propios S3 de la
> partición dev: `quilpue_propio` (D091–D097) y `camaras_propio` (D098–D108).
> D092 es débil y sin anclaje (creencia falsa, sin lugares). `seleccionar_corpus.py`
> no conoce este reemplazo: si se vuelve a ejecutar, D091–D108 vuelven a la
> selección automática. Detalle en `06_corpus/registros/change_log.md`.

| Estrato | Partición | Cuota | Seleccionadas | Fuertes | Débiles | Con anclaje | Déficit | Fenómenos | Textos |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|
| S1 | dev | 45 | 45 | 45 | 0 | 45 | 0 | conectividad: 9, direccion: 19, distancia: 3, orientacion: 4, ruta: 5, topologia: 5 | 6 |
| S1 | test | 90 | 90 | 90 | 0 | 90 | 0 | conectividad: 15, direccion: 16, distancia: 15, orientacion: 14, ruta: 15, topologia: 15 | 9 |
| S2 | dev | 45 | 45 | 45 | 0 | 45 | 0 | conectividad: 6, direccion: 8, distancia: 8, orientacion: 8, ruta: 7, topologia: 8 | 4 |
| S2 | test | 90 | 90 | 90 | 0 | 90 | 0 | conectividad: 16, direccion: 6, distancia: 17, orientacion: 17, ruta: 17, topologia: 17 | 6 |
| S3 | dev | 30 | 30 | 29 | 1 | 29 | 0 | conectividad: 8, direccion: 5, orientacion: 6, ruta: 6, topologia: 5 | 3 |
| S3 | test | 60 | 60 | 60 | 0 | 60 | 0 | conectividad: 6, direccion: 14, orientacion: 13, ruta: 13, topologia: 14 | 3 |
| S4 | dev | 30 | 30 | 30 | 0 | 30 | 0 | conectividad: 4, direccion: 6, distancia: 6, orientacion: 5, ruta: 4, topologia: 5 | 3 |
| S4 | test | 60 | 60 | 60 | 0 | 60 | 0 | conectividad: 8, direccion: 11, distancia: 11, orientacion: 10, ruta: 10, topologia: 10 | 6 |

## Avisos

- se relajó el tope de 9 oraciones por texto para completar la cuota de 30
- se relajó el tope de 18 oraciones por texto para completar la cuota de 60
- se relajó el tope de 9 oraciones por texto para completar la cuota de 30

## Carácter provisional

La selección no es el corpus definitivo. Antes de anotar hay que:

1. Revisar `revision.csv`: el filtro léxico no distingue metáforas ni
   apellidos de topónimos.
2. Sustituir las oraciones sin contenido espacial claro.
3. Congelar el corpus solo después de cerrar el piloto y su adjudicación.
