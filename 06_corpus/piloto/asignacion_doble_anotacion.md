# Asignación de doble anotación del piloto

> **Generado por:** `06_corpus/herramientas/asignar_doble_anotacion.py`.
> No editar a mano: volver a ejecutar el script si cambia la selección.

**Total:** 50 documentos. **Doble anotación:** 10 documentos (20%).

**Regla de selección:** dentro de cada estrato se eligen documentos equiespaciados por `doc_id`, sin aleatoriedad. La selección es reproducible y queda registrada en el CSV.

## Documentos que anota también B

| Estrato | Documentos | Cantidad |
|---|---|---|
| S1 | P03, P08, P13 | 3 |
| S2 | P18, P23, P28 | 3 |
| S3 | P33, P38 | 2 |
| S4 | P43, P48 | 2 |

## Reglas para la segunda pasada

1. B anota solo los documentos marcados con `doble_anotacion = si`.
2. B no ve la anotación de A ni una preanotación automática.
3. B usa la misma guía y la misma versión del esquema.
4. Al terminar, B exporta su TSV a `06_corpus/piloto/anotaciones/tsv/B/`.
5. El acuerdo se calcula con `06_corpus/herramientas/acuerdo.py`.

## Tabla completa

| doc_id | Estrato | Doble | Texto |
|---|---|---|---|
| P01 | S1 | no | El río Biobío nace en la ribera este de la laguna Galletué, en la reserva nacional homónima. |
| P02 | S1 | no | Al oriente de la cordillera de la Costa, cerca de las ciudades de San Rosendo y La Laja, desemboca el río L… |
| P03 | S1 | si | Tras el desastre de Curalaba en 1598 y el desarrollo de la Guerra de Arauco entre las tropas españolas y lo… |
| P04 | S1 | no | La parte sudamericana del país comprende una larga y estrecha franja de tierra en la costa occidental del C… |
| P05 | S1 | no | Entre la cordillera de la Costa y el Pacífico se encuentra una serie de planicies litorales, de extensión v… |
| P06 | S1 | no | El Norte Grande es la zona comprendida entre el límite septentrional del país y el paralelo 26° S, abarcand… |
| P07 | S1 | no | Hacia el sur, el río Biobío fluye a lo largo de 380 km, recorriendo un centenar de poblados junto a sus múl… |
| P08 | S1 | si | Históricamente se ha conocido como «Camino de Santiago» (hoy denominado «Camino de Santiago francés») al it… |
| P09 | S1 | no | Este lugar fue creado ex novo en el siglo I junto a un cruce de caminos donde se unían calzadas que conecta… |
| P10 | S1 | no | Desde esta ciudad continuaba hacia el oeste por los valles de los ríos Araquil y Zadorra, después llegaba a… |
| P11 | S1 | no | Ambos se unen en el puerto de Ibañeta tras lo cual el camino desciende a Burguete y continúa por Espinal y … |
| P12 | S1 | no | Está delimitado por el océano Pacífico al oeste y por la cordillera de los Andes al este. |
| P13 | S1 | si | Nace en el extremo sur del subcontinente, en Tierra del Fuego, y atraviesa de sur a norte los territorios d… |
| P14 | S1 | no | Es uno de los deltas fluviales más grandes del mundo: desde Alejandría en el oeste hasta Puerto Saíd en el … |
| P15 | S1 | no | El estrecho de Magallanes es un paso marítimo localizado en el extremo sur de Chile, entre el territorio co… |
| P16 | S2 | no | Fuese llegando a la venta, que a él le parecía castillo, y a poco trecho della detuvo las riendas a Rocinan… |
| P17 | S2 | no | Pero, como vio que se tardaban y que Rocinante se daba priesa por llegar a la caballeriza, se llegó a la pu… |
| P18 | S2 | si | En esto, llegó a un camino que en cuatro se dividía, y luego se le vino a la imaginación las encrucejadas d… |
| P19 | S2 | no | En resolución, aquella noche la pasaron entre unos árboles, y del uno dellos desgajó don Quijote un ramo se… |
| P20 | S2 | no | No está muy lejos de aquí un sitio donde hay casi dos docenas de altas hayas, y no hay ninguna que en su li… |
| P21 | S2 | no | Sancho Panza se acomodó entre Rocinante y su jumento, y durmió, no como enamorado desfavorecido, sino como … |
| P22 | S2 | no | En resolución, Sancho acomodó a don Quijote sobre el asno y puso de reata a Rocinante; y, llevando al asno … |
| P23 | S2 | si | Y, a poco trecho que caminaban por entre dos montañuelas, se hallaron en un espacioso y escondido valle, do… |
| P24 | S2 | no | Seguíale Sancho a pie, llevando, como tenía de costumbre, del cabestro a su jumento, perpetuo compañero de … |
| P25 | S2 | no | Al pie de las peñas, estaban unas casas mal hechas, que más parecían ruinas de edificios que casas, de entr… |
| P26 | S2 | no | Yendo, pues, con este pensamiento, vio que, por cima de una montañuela que delante de los ojos se le ofrecí… |
| P27 | S2 | no | Esta necesidad le forzó a que llegase junto a la venta, todavía dudoso si entraría o no. |
| P28 | S2 | si | Estando, pues, los dos allí, sosegados y a la sombra, llegó a sus oídos una voz que, sin acompañarla son de… |
| P29 | S2 | no | De allí a un poco, salió de una recámara Luscinda, acompañada de su madre y de dos doncellas suyas, tan bie… |
| P30 | S2 | no | Llegó el desposado a abrazar a su esposa, y ella, poniéndose la mano sobre el corazón, cayó desmayada en lo… |
| P31 | S3 | no | Saliendo por la salida sur de Hogwarts se encontraba el lago, al suroeste estaba el campo de quiditch, por … |
| P32 | S3 | no | Y al sur de todo lo anterior, se encontraba el pueblo de Hogsmade. |
| P33 | S3 | si | Visto desde un mapa, la cámara 2A se encuentra encima de la 2B, a la izquierda de la primera, se encuentra … |
| P34 | S3 | no | El recorrido que hacen los protagonistas de Resident Evil 2, para salir de Racoon City. |
| P35 | S3 | no | La RPD (Racoon Police Department) tenía un estacionamiento, que su salida llevaba a la calle trasera, donde… |
| P36 | S3 | no | Dentro de las alcantarillas te llevan a un tren que solo se puede acceder con permisos que te llevan a los … |
| P37 | S3 | no | Mitchell y su grupo viajaron por 5 kilometros hacia el pueblo desde la base, donde llegaron y recogieron su… |
| P38 | S3 | si | Después de 2 días de viaje, encontraron un lago, y a un par de metros un templo de los dioses griegos. |
| P39 | S3 | no | El reino de Elyria limitaba al norte con las montañas Grises y al sur con el desierto de Sal. |
| P40 | S3 | no | Los contrabandistas cruzaban el río por un vado estrecho, a dos días de camino de la capital. |
| P41 | S4 | no | En 8 dias del mes de Febrero del año de 1517 años salimos de la Habana, y nos hicimos á la vela en el puert… |
| P42 | S4 | no | Salimos en tierra poco más de medio dia, y habria una legua desde el pueblo hasta donde desembarcamos, y es… |
| P43 | S4 | si | Y allí enfrente de aquella isla saltamos todos en tierra, y en unos arenales grandes que allí hay, adonde h… |
| P44 | S4 | no | Por manera que luego el capitan Juan de Grijalva mandó que los navíos alzasen las anclas y pusiesen velas, … |
| P45 | S4 | no | Otro dia, á hora de las diez, llegamos en el pueblo fuerte, que se decia Quiahuistlan, que está entre grand… |
| P46 | S4 | no | É luego otro dia bien de mañana comenzamos á caminar é ya era cerca de medio dia cuando llegamos en lo alto… |
| P47 | S4 | no | Y cuando llegábamos cerca de Méjico mandó Pedro de Albarado y Juan Velazquez de Leon y los demás capitanes … |
| P48 | S4 | si | Como partimos de Baìa de Caballos._ Aquella Baìa de donde partimos, ha por nombre la Baìa de Caballos, i an… |
| P49 | S4 | no | Desde aqui, que se llama el Rio de Petutàn, hasta el Rio donde llegò Diego de Guzmàn, puede haver hasta èl,… |
| P50 | S4 | no | Desde alli àcia el Mediodia, de la Tierra que es despoblada, hasta la Mar del Norte, es mui desastrada, i p… |
