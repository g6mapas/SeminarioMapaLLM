# Selección del piloto

Selección fijada a partir del pool de 763 oraciones candidatas y del texto
ficticio propio. La selección es determinista: los índices se refieren a
`indice_estrato` en `06_corpus/piloto/candidatas.jsonl` y, para S3, a prefijos
textuales del archivo `sintetico_ficcion.txt`.

> **Reemplazo manual (2026-12-11, rama `Branch-Jean`).** P01–P03 ya no salen de
> `wiki_biobio`: son las tres primeras oraciones de `quilpue_mapa_propio`, un texto
> propio S1 escrito a partir de un mapa de Quilpué. Las otras 12 oraciones de ese
> texto están en la ampliación (D001–D012), como excepción aceptada a la regla de
> no reutilizar fuentes del piloto. `seleccionar_piloto.py` no conoce este reemplazo.

> **Reemplazo manual (2026-12-11, rama `Branch-Jean`).** P04–P06 ya no salen de
> `wiki_geografia_chile` (P07 sí): son las tres primeras oraciones de
> `vina_mapa_propio`, texto propio S1 escrito a partir de un mapa de Viña del Mar.
> Las otras 12 oraciones están en la ampliación (D013–D024), con la misma excepción
> que `quilpue_mapa_propio`.

> **Reemplazo manual (2026-12-11, rama `Branch-Jean`).** P31–P38 ya no salen de
> `sintetico_ficcion.txt`: se reemplazaron por cuatro textos propios del estrato S3
> (`hogwarts_propio`, `fnaf_mapa_propio`, `re2_recorrido_propio` y `mitchell_propio`).
> P39 y P40 siguen saliendo de `sintetico_ficcion.txt`. `seleccionar_piloto.py` no
> conoce este reemplazo: si se vuelve a ejecutar, P31–P38 vuelven al texto sintético.
> Detalle en `registros/change_log.md`.

| ID | Estrato | Fuente | Palabras | Oración |
|---|---|---|---|---|
| P01 | S1 | quilpue_mapa_propio.txt | 28 | La ciudad de Quilpué se extiende a lo largo de la línea del Tren Limache–Puerto, que la cruza de oeste a este por el norte de su centro. |
| P02 | S1 | quilpue_mapa_propio.txt | 24 | La estación Quilpué se encuentra junto al centro de la ciudad, entre la estación Valencia, al oeste, y la estación El Sol, al este. |
| P03 | S1 | quilpue_mapa_propio.txt | 18 | Más al este, la misma línea llega a la estación El Belloto, en el sector del mismo nombre. |
| P04 | S1 | vina_mapa_propio.txt | 24 | Viña del Mar se encuentra en la costa, y su centro está al sur del Estero Marga-Marga, cerca de su desembocadura en el mar. |
| P05 | S1 | vina_mapa_propio.txt | 23 | Al norte del estero se extiende Población Vergara, cruzada de oeste a este por las calles numeradas desde 1 Norte hasta 8 Norte. |
| P06 | S1 | vina_mapa_propio.txt | 30 | La línea del Tren Limache–Puerto atraviesa el centro de oeste a este, con la estación Miramar al oeste de la estación Viña del Mar y la estación Hospital al este. |
| P07 | S1 | wiki_geografia_chile.txt | 38 | Hacia el sur, el río Biobío fluye a lo largo de 380 km, recorriendo un centenar de poblados junto a sus múltiples afluentes y alimentando importantes centrales hidroeléctricas que abastecen a gran parte de la población del país. |
| P08 | S1 | wiki_camino_santiago.txt | 46 | Históricamente se ha conocido como «Camino de Santiago» (hoy denominado «Camino de Santiago francés») al itinerario principal que, partiendo de los Pirineos occidentales, recorre España hasta llegar a la ciudad gallega; no obstante, actualmente el término se utiliza para referirse a todas las rutas jacobeas existentes. |
| P09 | S1 | wiki_camino_santiago.txt | 37 | Este lugar fue creado ex novo en el siglo I junto a un cruce de caminos donde se unían calzadas que conectaban Bracara Augusta (Braga) con Lucus Augusti (Lugo) y el puerto de Flavium Brigantium (La Coruña). |
| P10 | S1 | wiki_camino_santiago.txt | 50 | Desde esta ciudad continuaba hacia el oeste por los valles de los ríos Araquil y Zadorra, después llegaba a la actual Miranda para franquear el río Ebro y proseguía hasta el importante cruce de Briviesca, donde se unía a la calzada que venía desde Zaragoza discurriendo al sur del Ebro. |
| P11 | S1 | wiki_camino_santiago.txt | 31 | Ambos se unen en el puerto de Ibañeta tras lo cual el camino desciende a Burguete y continúa por Espinal y Viscarret para llegar a Zubiri a orillas del río Arga. |
| P12 | S1 | wiki_atacama.txt | 17 | Está delimitado por el océano Pacífico al oeste y por la cordillera de los Andes al este. |
| P13 | S1 | wiki_andes.txt | 28 | Nace en el extremo sur del subcontinente, en Tierra del Fuego, y atraviesa de sur a norte los territorios de Argentina, Chile, Bolivia, Perú, Ecuador, Colombia y Venezuela. |
| P14 | S1 | wiki_delta_nilo.txt | 36 | Es uno de los deltas fluviales más grandes del mundo: desde Alejandría en el oeste hasta Puerto Saíd en el este, cubre 240 kilómetros (150 millas) de la costa mediterránea y es una rica región agrícola. |
| P15 | S1 | wiki_magallanes.txt | 39 | El estrecho de Magallanes es un paso marítimo localizado en el extremo sur de Chile, entre el territorio continental sudamericano, la isla Grande de Tierra del Fuego y varias islas ubicadas al oeste de esta hacia el océano Pacífico. |
| P16 | S2 | quijote.txt | 42 | Fuese llegando a la venta, que a él le parecía castillo, y a poco trecho della detuvo las riendas a Rocinante, esperando que algún enano se pusiese entre las almenas a dar señal con alguna trompeta de que llegaba caballero al castillo. |
| P17 | S2 | quijote.txt | 57 | Pero, como vio que se tardaban y que Rocinante se daba priesa por llegar a la caballeriza, se llegó a la puerta de la venta, y vio a las dos destraídas mozas que allí estaban, que a él le parecieron dos hermosas doncellas o dos graciosas damas que delante de la puerta del castillo se estaban solazando. |
| P18 | S2 | quijote.txt | 76 | En esto, llegó a un camino que en cuatro se dividía, y luego se le vino a la imaginación las encrucejadas donde los caballeros andantes se ponían a pensar cuál camino de aquéllos tomarían, y, por imitarlos, estuvo un rato quedo; y, al cabo de haberlo muy bien pensado, soltó la rienda a Rocinante, dejando a la voluntad del rocín la suya, el cual siguió su primer intento, que fue el irse camino de su caballeriza. |
| P19 | S2 | quijote.txt | 41 | En resolución, aquella noche la pasaron entre unos árboles, y del uno dellos desgajó don Quijote un ramo seco que casi le podía servir de lanza, y puso en él el hierro que quitó de la que se le había quebrado. |
| P20 | S2 | quijote.txt | 64 | No está muy lejos de aquí un sitio donde hay casi dos docenas de altas hayas, y no hay ninguna que en su lisa corteza no tenga grabado y escrito el nombre de Marcela; y encima de alguna, una corona grabada en el mesmo árbol, como si más claramente dijera su amante que Marcela la lleva y la merece de toda la hermosura humana. |
| P21 | S2 | quijote.txt | 21 | Sancho Panza se acomodó entre Rocinante y su jumento, y durmió, no como enamorado desfavorecido, sino como hombre molido a coces. |
| P22 | S2 | quijote.txt | 38 | En resolución, Sancho acomodó a don Quijote sobre el asno y puso de reata a Rocinante; y, llevando al asno de cabestro, se encaminó, poco más a menos, hacia donde le pareció que podía estar el camino real. |
| P23 | S2 | quijote.txt | 75 | Y, a poco trecho que caminaban por entre dos montañuelas, se hallaron en un espacioso y escondido valle, donde se apearon; y Sancho alivió el jumento, y, tendidos sobre la verde yerba, con la salsa de su hambre, almorzaron, comieron, merendaron y cenaron a un mesmo punto, satisfaciendo sus estómagos con más de una fiambrera que los señores clérigos del difunto — que pocas veces se dejan mal pasar— en la acémila de su repuesto traían. |
| P24 | S2 | quijote.txt | 58 | Seguíale Sancho a pie, llevando, como tenía de costumbre, del cabestro a su jumento, perpetuo compañero de sus prósperas y adversas fortunas; y, habiendo andado una buena pieza por entre aquellos castaños y árboles sombríos, dieron en un pradecillo que al pie de unas altas peñas se hacía, de las cuales se precipitaba un grandísimo golpe de agua. |
| P25 | S2 | quijote.txt | 36 | Al pie de las peñas, estaban unas casas mal hechas, que más parecían ruinas de edificios que casas, de entre las cuales advirtieron que salía el ruido y estruendo de aquel golpear, que aún no cesaba. |
| P26 | S2 | quijote.txt | 36 | Yendo, pues, con este pensamiento, vio que, por cima de una montañuela que delante de los ojos se le ofrecía, iba saltando un hombre, de risco en risco y de mata en mata, con estraña ligereza. |
| P27 | S2 | quijote.txt | 17 | Esta necesidad le forzó a que llegase junto a la venta, todavía dudoso si entraría o no. |
| P28 | S2 | quijote.txt | 48 | Estando, pues, los dos allí, sosegados y a la sombra, llegó a sus oídos una voz que, sin acompañarla son de algún otro instrumento, dulce y regaladamente sonaba, de que no poco se admiraron, por parecerles que aquél no era lugar donde pudiese haber quien tan bien cantase. |
| P29 | S2 | quijote.txt | 42 | De allí a un poco, salió de una recámara Luscinda, acompañada de su madre y de dos doncellas suyas, tan bien aderezada y compuesta como su calidad y hermosura merecían, y como quien era la perfeción de la gala y bizarría cortesana. |
| P30 | S2 | quijote.txt | 24 | Llegó el desposado a abrazar a su esposa, y ella, poniéndose la mano sobre el corazón, cayó desmayada en los brazos de su madre. |
| P31 | S3 | hogwarts_propio.txt | 42 | Saliendo por la salida sur de Hogwarts se encontraba el lago, al suroeste estaba el campo de quiditch, por la salida oeste se encontraba la cabaña de Hagrid, y un poco más al norte de esta última se encontraba el sauce boxeador. |
| P32 | S3 | hogwarts_propio.txt | 13 | Y al sur de todo lo anterior, se encontraba el pueblo de Hogsmade. |
| P33 | S3 | fnaf_mapa_propio.txt | 83 | Visto desde un mapa, la cámara 2A se encuentra encima de la 2B, a la izquierda de la primera, se encuentra la 3, arriba a la izquierda se encuentra la 1C, arriba de esta última está la 1B, a la izquierda de la 1B está la 5, arriba de la 1B está la 1A, y a varios metros a la derecha de la 1B está la 7, y justo antes de entrar a la habitación de la 7, abajo está la cámara 6. |
| P34 | S3 | re2_recorrido_propio.txt | 15 | El recorrido que hacen los protagonistas de Resident Evil 2, para salir de Racoon City. |
| P35 | S3 | re2_recorrido_propio.txt | 80 | La RPD (Racoon Police Department) tenía un estacionamiento, que su salida llevaba a la calle trasera, donde a la derecha había una tienda de armas, y una entrada a las alcantarillas, antes de llegar siquiera a la tienda de armas, hay una puerta que lleva a un patio de juegos y a un orfanato, el orfanato conecta con las alcantarillas también, y las alcantarillas tienen un camino oculto que te lleva al sotano secreto de la comisaría de la RPD. |
| P36 | S3 | re2_recorrido_propio.txt | 41 | Dentro de las alcantarillas te llevan a un tren que solo se puede acceder con permisos que te llevan a los laboratorios secretos de Umbrella, donde bajando por el ascensor te manda a un tren que te saca de Racoon City. |
| P37 | S3 | mitchell_propio.txt | 46 | Mitchell y su grupo viajaron por 5 kilometros hacia el pueblo desde la base, donde llegaron y recogieron suministros y volvieron a la base, unos días después, viajaron por el mismo camino, pero siguieron una ruta distinta, llegando a un bosque, en el cual se perdieron. |
| P38 | S3 | mitchell_propio.txt | 21 | Después de 2 días de viaje, encontraron un lago, y a un par de metros un templo de los dioses griegos. |
| P39 | S3 | sintetico_ficcion.txt | 19 | El reino de Elyria limitaba al norte con las montañas Grises y al sur con el desierto de Sal. |
| P40 | S3 | sintetico_ficcion.txt | 17 | Los contrabandistas cruzaban el río por un vado estrecho, a dos días de camino de la capital. |
| P41 | S4 | bernal_diaz.txt | 71 | En 8 dias del mes de Febrero del año de 1517 años salimos de la Habana, y nos hicimos á la vela en el puerto de Jaruco, que ansí se llama entre los indios, y es la banda del Norte, y en doce dias doblamos la de San Anton, que por otro nombre en la isla de Cuba se llama la tierra de los Guanataveis, que son unos indios como salvajes. |
| P42 | S4 | bernal_diaz.txt | 30 | Salimos en tierra poco más de medio dia, y habria una legua desde el pueblo hasta donde desembarcamos, y estaban unos pozos y maizales, y caserías de cal y canto. |
| P43 | S4 | bernal_diaz.txt | 32 | Y allí enfrente de aquella isla saltamos todos en tierra, y en unos arenales grandes que allí hay, adonde hicimos ranchos y chozas con ramas y con las velas de los navíos. |
| P44 | S4 | bernal_diaz.txt | 45 | Por manera que luego el capitan Juan de Grijalva mandó que los navíos alzasen las anclas y pusiesen velas, y fuésemos adelante á surgir enfrente de otra isleta que estaba obra de media legua de tierra, y esta isla es donde agora está el puerto. |
| P45 | S4 | bernal_diaz.txt | 33 | Otro dia, á hora de las diez, llegamos en el pueblo fuerte, que se decia Quiahuistlan, que está entre grandes peñascos y muy altas cuestas, y si hubiera resistencia era mala de tomar. |
| P46 | S4 | bernal_diaz.txt | 68 | É luego otro dia bien de mañana comenzamos á caminar é ya era cerca de medio dia cuando llegamos en lo alto de la sierra, donde hallamos los caminos ni más ni ménos que los de Guaxocingo dijeron; y allí reparamos un poco y aun nos dió qué pensar en lo de los escuadrones mejicanos, y en la sierra cortada donde estaban las albarradas de que nos avisaron. |
| P47 | S4 | bernal_diaz.txt | 55 | Y cuando llegábamos cerca de Méjico mandó Pedro de Albarado y Juan Velazquez de Leon y los demás capitanes que disparasen el artillería, de que se holgó mucho Montezuma, que, como le viamos tan franco y bueno, le teniamos en el acato que se tienen los Reyes destas partes, y él nos hacia lo mismo. |
| P48 | S4 | cabeza_de_vaca.txt | 56 | Como partimos de Baìa de Caballos._ Aquella Baìa de donde partimos, ha por nombre la Baìa de Caballos, i anduvimos siete dias por aquellos Ancones, entrados en el Agua hasta la cinta, sin señal de vèr ninguna cosa de Costa; i al cabo de ellos llegamos à una Isla, que estaba cerca de la Tierra. |
| P49 | S4 | cabeza_de_vaca.txt | 51 | Desde aqui, que se llama el Rio de Petutàn, hasta el Rio donde llegò Diego de Guzmàn, puede haver hasta èl, desde donde supimos de Christianos, ochenta Leguas: i desde alli al Pueblo donde nos tomaron las Aguas, doce Leguas; i desde alli, hasta la Mar del Sur, havia doce Leguas. |
| P50 | S4 | cabeza_de_vaca.txt | 46 | Desde alli àcia el Mediodia, de la Tierra que es despoblada, hasta la Mar del Norte, es mui desastrada, i pobre, donde pasamos grande, i increìble hambre; i los que por aquella Tierra habitan, i andan, es Gente crudelisima, i de mui mala inclinacion, i costumbres. |

## Criterios de selección

- Cobertura de fenómenos: dirección cardinal y relativa, topología,
  distancia, orientación, conectividad, rutas, deixis, negación y modalidad.
- Variedad de géneros: geográfico, literario, histórico y ficción inventada.
- Longitud controlada: entre 15 y 80 palabras, con excepciones justificadas
  por la riqueza espacial de la oración.
- Evitar oraciones duplicadas o casi duplicadas.
- No se seleccionan oraciones que solo contengan una mención aislada sin
  relación espacial anotable, salvo que cubran un fenómeno de interés.

## Distribución

| Estrato | Descripción | Oraciones |
|---|---|---|
| S1 | Geográfico (Wikipedia) | 15 |
| S2 | Literario (Quijote) | 15 |
| S3 | Ficción inventada (texto propio) | 10 |
| S4 | Histórico (crónicas de Indias) | 10 |
| **Total** | | **50** |
