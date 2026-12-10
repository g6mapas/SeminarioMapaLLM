# 6. Propuesta de solución

## 6.1. Visión general y alcance revisado

La propuesta consiste en un sistema de extracción de información espacial desde textos en español, con una fase secundaria de anclaje y reconstrucción cartográfica. El núcleo es la anotación: convertir el texto en una representación intermedia de entidades, relaciones, rutas y evidencia, validada por componentes deterministas y evaluada contra una referencia humana. El mapa es una consecuencia de esa anotación, no su sustituto.

El alcance revisado conserva cuatro elementos. Primero, el esquema de anotación versionado, que define el contrato de datos y permite comparar sistemas. Segundo, el corpus estratificado en español, que proporciona la referencia humana sin la cual no hay evaluación posible. Tercero, el pipeline de extracción con salida estructurada y validadores deterministas, que constituye el baseline B4. Cuarto, el extractor Actor–Crítico B5, que añade crítica acotada y reparación con límite de iteraciones. La geocodificación, el solver de restricciones y la generación de GeoJSON se conservan como fase secundaria y como demostración de extremo a extremo.

El alcance revisado deja fuera tres cosas. No se promete un mapa exacto de cualquier texto: la calidad del mapa está acotada por la calidad de la extracción y por la disponibilidad de un mapa de referencia. No se promete resolver la ambigüedad total del lenguaje: los casos dudosos se registran y se derivan a adjudicación humana. No se promete un sistema multilingüe: el esquema, la guía y el corpus son en español, y la transferencia a otras lenguas queda como trabajo futuro.

La Figura 6.1 resume la arquitectura. El texto entra por un preprocesamiento determinista; la extracción produce una anotación conforme al esquema; la validación de esquema y la validación de reglas comprueban la forma y la coherencia; el portero de admisión geográfica decide qué entidades son lugares, marcos, clases genéricas o no lugares; y solo entonces se ejecuta la fase secundaria de anclaje, solver y mapa. La línea punteada indica el bucle de crítica y reparación que añade B5.

![Arquitectura general del sistema](../figuras/figura_6_1_arquitectura.png)

**Figura 6.1.** Arquitectura general del sistema. La extracción y la validación constituyen el núcleo; el anclaje, el solver y el mapa son una fase secundaria. La línea punteada representa el bucle Actor–Crítico de B5.

## 6.2. Definición formal de la tarea

La tarea se define como una función *f* que, dado un texto *T* compuesto por oraciones *s₁, …, sₙ*, produce una anotación *A = (E, R, Rt, Ev)*. El conjunto *E* contiene entidades espaciales; *R*, relaciones; *Rt*, rutas; y *Ev*, evidencias textuales. Cada entidad tiene un identificador, uno o más spans, una cabeza, un tipo, una clase de lugar, una evidencia y un estado. Cada relación tiene dos o más argumentos, un predicado de un inventario controlado, una evidencia y una marca de explicititud. Cada ruta tiene un origen, un destino, una secuencia ordenada de pasos y una evidencia por paso.

La anotación es válida si satisface cuatro condiciones. Primera, **validez de esquema**: todos los campos obligatorios están presentes, los tipos son correctos y los valores pertenecen a los vocabularios admitidos. Segunda, **validez de referencia**: toda relación apunta a entidades existentes y todo paso de ruta apunta a una entidad y a una acción válidas. Tercera, **validez de evidencia**: cada span existe en el texto, respeta los límites de la oración y contiene la mención que dice contener. Cuarta, **coherencia espacial**: las relaciones no forman ciclos contradictorios, las distancias son compatibles con las posiciones derivadas y las relaciones topológicas no se contradicen.

La calidad de la anotación se mide contra una referencia humana *G* mediante precisión, exhaustividad y F1, desagregadas por etapa. El objetivo es maximizar el F1 micro sobre el conjunto de prueba, sujeto a las restricciones de validez y a un presupuesto de coste. La formulación reconoce un compromiso explícito: un sistema que extrae mucho y se equivoca mucho puede tener una exhaustividad alta y una precisión baja; un sistema que extrae poco y acierta puede tener una precisión alta y una exhaustividad baja. El F1 equilibra ambos, y el análisis de errores explica el equilibrio.

La tarea se descompone en cinco subtareas evaluables de forma independiente: detección de menciones, tipado de entidades, clasificación de lugar, extracción de relaciones y extracción de rutas. A ellas se añade la verificación de evidencia, que no es una subtarea separada sino una condición transversal. Esta descomposición permite atribuir cada error a una etapa y evita que una métrica global oculte un fallo sistemático.

## 6.3. Esquema de anotación y representación intermedia

El contrato de datos es el esquema v0.2, cuya forma ejecutable es un JSON Schema 2020-12. El esquema define entidades, relaciones n-arias, rutas y pasos, e incorpora evidencia obligatoria, polaridad, modalidad, deixis, genericidad y una posición nula durante la extracción. La evidencia de una entidad es la mención mínima con determinante y sin preposición; la de una relación es el predicado con su argumento contiguo. Esta convención reduce la variabilidad entre anotadores y facilita la verificación automática.

El esquema se acompaña de 27 reglas de validación (A000–A026). Veintiséis se aplican de forma automática y una —la negación no marcada— queda como revisión manual. Las reglas cubren la coherencia de offsets, la existencia de las entidades referidas, la ausencia de tripletas duplicadas, la coherencia entre pasos y extremos de ruta, la validez de los enums, la correspondencia entre evidencia y texto y la coherencia del campo `status`. Este último distingue un vacío legítimo (`no_spatial_content`) de un fallo de extracción (`error`), de modo que una oración sin contenido espacial no se confunde con una omisión del sistema.

La versión 0.3, en borrador, añade tres campos que responden al problema de las menciones que no son lugares: `geographic_scope`, `map_role` y `mappable`. La escala distingue local, regional, nacional, continental, global, celestial y cosmológico. El papel distingue marcador, área, ruta, marco, contenedor y ninguno. La mapeabilidad es relativa al marco declarado en `metadata.map_frame`. Un lugar ficticio sin anclaje puede ser un lugar válido y, al mismo tiempo, no ser mapeable en un marco terrestre. La versión 0.3 incorpora además `sense` para registrar la lectura adoptada en casos de ambigüedad léxica. El esquema v0.3 no se ha aplicado todavía a documentos reales ni está conectado al validador, al conversor o al paquete de anotación; su implementación forma parte del plan de trabajo.

La cadena de anotación se implementó con INCEpTION (Klie et al., 2018). Un conversor traduce la exportación WebAnno TSV 3.3 —con offsets en unidades UTF-16— al JSON del esquema —con offsets en code points Unicode— y realiza el camino inverso. El *round-trip* semántico es exacto en los ejemplos de referencia; las pruebas cubren caracteres fuera del plano básico y spans apilados. La guía de anotación documenta las convenciones, los casos límite y los ejemplos de calibración.

## 6.4. Arquitectura del extractor

### 6.4.1. Pipeline lineal (B4)

El pipeline lineal implementa el Hito A de la propuesta: `preprocess → extract → validate_schema → repair_schema → validate_rules → finalize`. No tiene bucle de crítica ni de reparación con LLM. Sus etapas son las siguientes.

1. **Preprocesamiento determinista.** Segmenta el texto en oraciones, normaliza espacios y comillas, detecta candidatos de gazetteer y resuelve coreferencias simples. No interpreta relaciones ni asigna coordenadas.
2. **Extracción con LLM.** El modelo recibe el texto, el esquema de salida y, en la condición *few-shot*, un conjunto de ejemplos. Devuelve una anotación JSON conforme al contrato.
3. **Validación de esquema.** Comprueba tipos, campos obligatorios y vocabularios. Los errores de formato se reparan de forma determinista cuando es posible; si no, se registran.
4. **Reparación determinista.** Normaliza confianza, completa campos derivables, elimina referencias colgantes y realinea spans. No cambia el contenido semántico.
5. **Validación de reglas.** Comprueba evidencia, referencias, ciclos, distancias, duplicados y coherencia entre pasos y extremos de ruta.
6. **Congelamiento y registro.** Guarda la anotación, las advertencias, las reparaciones y la versión del esquema y del modelo.

El pipeline lineal es el baseline principal de la propuesta porque aísla el efecto de la validación sin el coste del bucle. Si B4 no mejora a B1, el problema no está en la falta de iteraciones sino en la calidad de la extracción o en la definición del esquema.

### 6.4.2. Extractor Actor–Crítico (B5)

El extractor iterativo añade dos nodos al pipeline lineal: `critique` y `repair`. El Actor es el LLM que produce o corrige la anotación; el Crítico es un componente mixto de reglas y LLM acotado que emite una lista estructurada de problemas con código y evidencia. La Figura 6.2 muestra el flujo.

![Bucle Actor–Crítico del extractor](../figuras/figura_6_2_actor_critico.png)

**Figura 6.2.** Bucle Actor–Crítico de B5. La validación de esquema y la validación de reglas son deterministas; la crítica semántica se limita a afirmaciones concretas y la reparación solo modifica los elementos señalados.

El Crítico no recibe la instrucción abierta de «encontrar todos los errores». Verifica afirmaciones concretas: si el texto sustenta una relación candidata, con el span exacto; si una entidad dudosa pertenece a una clase de lugar, con justificación textual; y si una ruta respeta el orden de los pasos y las acciones. Este diseño sigue el principio de verificación en cadena: preguntas cerradas y verificables, no crítica libre. Reduce la confirmación del propio Actor y produce evidencia auditable.

La regla de oro es que una corrección del Crítico que no pueda señalar un span del texto se rechaza. La opinión sin evidencia no modifica la anotación. El bucle termina cuando la validación de reglas no reporta problemas, cuando se alcanza `max_iterations` —2 o 3 por defecto— o cuando la reparación no cambia la anotación. En los dos últimos casos se conserva el conflicto y se marca el documento como `valid_with_warnings` o `inconsistent`.

El coste se registra por documento: número de llamadas, tokens y latencia. Se mide la ganancia marginal de cada iteración. Si la tercera no mejora el F1 en desarrollo, se elimina. Un extractor mejor pero diez veces más caro debe justificarlo; un bucle que no aporta es un hallazgo, no un fracaso.

### 6.4.3. Validadores deterministas

El Crítico no puede depender solo de otro LLM. Los validadores deterministas se ejecutan sin modelo y cubren los errores que una regla puede decidir sin ambigüedad. La Tabla 6.1 resume los principales.

**Tabla 6.1.** Validadores deterministas del extractor.

| Código | Regla | Acción |
|---|---|---|
| E001 | La evidencia no aparece en el texto o el span está fuera de rango | Error; reparar |
| E002 | Una relación referencia una entidad inexistente | Error; reparar |
| E003 | Ciclo de dirección contradictorio | Error; reparar o marcar |
| E004 | Distancia incompatible con las posiciones derivadas | Advertencia o error |
| E005 | Tipo de entidad fuera del vocabulario | Error de esquema |
| E006 | Predicado de relación fuera del inventario | Error de esquema |
| E007 | Paso de ruta sin entidad o sin acción válida | Error; reparar |
| E008 | Entidad duplicada con nombre normalizado y geometría compatible | Advertencia; fusionar o marcar |
| E009 | Relación RCC8 incompatible con la geometría calculada | Error; marcar |
| E010 | Confianza fuera del intervalo [0, 1] | Error de esquema |
| E011 | Relación implícita sin `derived_from` | Error; reparar |
| E012 | Entidad literal sin clase de lugar o sin geometría | Error; reparar |

La precedencia es explícita: los errores de esquema se corrigen antes que los semánticos; las reparaciones deterministas se aplican antes de invocar al LLM; y el modelo solo interviene cuando la corrección exige reinterpretar el texto. Esta precedencia evita que una reparación cosmética oculte un problema semántico.

### 6.4.4. Reproducibilidad y trazabilidad

La reproducibilidad se sostiene en cinco decisiones. Primera, versión fija del modelo, del tokenizador y de las bibliotecas. Segunda, temperatura 0 y semilla cuando el proveedor lo permite. Tercera, caché de respuestas indexada por el hash del prompt y del texto. Cuarta, registro de la versión del esquema, del corpus y de las particiones. Quinta, *scripts* de evaluación que producen las mismas métricas a partir de las predicciones guardadas.

La trazabilidad se sostiene en la evidencia. Cada entidad, relación y paso de ruta conserva el span que lo respalda; cada reparación se registra con su código y su diff; cada conflicto se conserva con su motivo. Un documento puede ser reconstruido desde el texto hasta la decisión final sin depender de la memoria del anotador ni del historial de chat del modelo.

## 6.5. Corpus y protocolo de anotación

La búsqueda realizada no identificó un corpus estándar en español equivalente a SpRL o SpaceEval. Los recursos existentes son mayoritariamente en inglés —SpaceEval, SpRL, GeoWebNews— o en francés —ATLANTIS—, y los corpus literarios de geoparsing están anotados para otros objetivos. La evaluación exige, por tanto, un corpus propio. Esa carga es también una contribución: un recurso piloto anotado en español con esquema SpRL extendido, evidencia y rutas.

El corpus comprende 500 oraciones, aproximadamente 15 000–20 000 tokens, distribuidas en cuatro estratos. La Tabla 6.2 resume la composición.

**Tabla 6.2.** Composición del corpus por estrato y partición.

| Estrato | Género | Piloto | Desarrollo | Prueba | Total |
|---|---|---|---:|---:|---:|
| S1 | Geográfico y de viaje | 15 | 45 | 90 | 150 |
| S2 | Literario clásico | 15 | 45 | 90 | 150 |
| S3 | Ficción con geografía inventada | 10 | 30 | 60 | 100 |
| S4 | Crónica histórica y relato de viaje | 10 | 30 | 60 | 100 |
| **Total** | | **50** | **150** | **300** | **500** |

Las particiones se asignan por grupo de fuga —el texto completo— y no por oración, para evitar que fragmentos del mismo texto aparezcan en desarrollo y en prueba. El conjunto de prueba se congela antes de ajustar prompts y umbrales. La doble anotación cubre 100 oraciones (20 %), estratificadas. Los criterios de inclusión exigen texto en español, al menos una relación espacial explícita o una ruta, longitud de 15–80 palabras por oración y licencia compatible con el uso académico. Se excluyen fragmentos sin contenido espacial, texto duplicado y traducciones automáticas no revisadas.

Las fuentes son obras de dominio público —*Don Quijote*, crónicas de Indias, relatos de viaje del siglo XIX—, artículos de Wikipedia en español con licencia CC BY-SA y textos ficticios de dominio público o escritos para el proyecto. Cada documento se registra con identificador, título, autor, año, URL, licencia y fecha de descarga. No se usa texto cuya licencia impida la redistribución del corpus anotado.

El protocolo de anotación tiene cinco pasos: selección estratificada; preanotación automática; anotación manual; adjudicación de desacuerdos; y control de calidad con revisión aleatoria del 10 % por un tercero. La preanotación reduce el coste, pero la anotación humana es la referencia. Para medir el sesgo de aceptación, en la mitad del subconjunto de doble anotación la segunda pasada se realiza sin preanotación. El acuerdo se calcula con kappa de Cohen y alfa de Krippendorff; un kappa inferior a 0,60 obliga a revisar la guía y repetir la calibración.

## 6.6. Baselines y ablaciones

La comparación se organiza en seis baselines. La Tabla 6.3 los resume.

**Tabla 6.3.** Baselines del proyecto.

| ID | Sistema | Propósito | Estado |
|---|---|---|---|
| B0 | Reglas y expresiones regulares + gazetteer | Cota inferior; muestra cuánto aporta el LLM | Implementado |
| B1 | LLM zero-shot con JSON Schema | Línea base principal de la literatura | Implementado |
| B2 | LLM few-shot (5–10 ejemplos) | Efecto del prompting | Implementado |
| B3 | Modelo abierto con LoRA/QLoRA | Viabilidad del ajuste ligero | Pendiente |
| B4 | Pipeline lineal + validadores deterministas | Aporte de la validación sin bucle | Implementado |
| B5 | Extractor iterativo Actor–Crítico | Propuesta | Pendiente |

B0 es una cota inferior deliberadamente simple: reconoce solo los lugares de su gazetteer y las rutas que puede detectar con patrones. Su utilidad no es competir con el LLM, sino mostrar qué se gana y qué se pierde cuando se introduce el modelo. B1 y B2 aíslan el efecto del contexto. B3 explora si un modelo abierto ajustado con 500 oraciones puede competir con un modelo propietario; se usa validación cruzada de cinco pliegues y se reporta como exploración, no como requisito. B4 añade la validación determinista sin bucle. B5 añade la crítica y la reparación.

Las ablaciones aíslan el efecto de cada componente. La Tabla 6.4 las resume.

**Tabla 6.4.** Ablaciones del proyecto.

| Ablación | Qué se elimina | Qué se mide |
|---|---|---|
| A1 | Crítico LLM (solo reglas) | Aporte de la crítica semántica |
| A2 | Validadores deterministas (solo LLM) | Riesgo de autocorrección sin retroalimentación |
| A3 | Evidencia obligatoria | Efecto en trazabilidad y alucinación |
| A4 | Few-shot | Sensibilidad al contexto |
| A5 | 1, 2 y 3 iteraciones | Ganancia marginal y coste |
| A6 | Salida estructurada restringida | Errores de formato y su impacto |
| A7 | Preanotación en el corpus | Sesgo del anotador |

Los modelos candidatos son un LLM de referencia —GPT-4o, Claude o Gemini, con versión fijada— para medir el techo de calidad, y modelos abiertos —Qwen2.5-7B/14B, Llama-3.1-8B, Mistral-7B— para reproducibilidad y coste. La decodificación restringida se implementa con vLLM y Outlines/xGrammar, o con un JSON Schema estricto. Los embeddings, si se usan, son de un modelo multilingüe abierto. La advertencia es la misma que en el marco teórico: la salida estructurada garantiza validez sintáctica, no corrección semántica.

## 6.7. Protocolo experimental

El protocolo tiene seis pasos. Primero, ajustar prompts y umbrales solo en desarrollo. Segundo, congelar la configuración. Tercero, ejecutar una vez sobre prueba. Cuarto, reportar media e intervalo de confianza bootstrap —1000 remuestreos— para cada métrica. Quinto, comparar B5 contra B4 y B1 con bootstrap pareado y reportar el tamaño del efecto, no solo el valor *p*. Sexto, publicar las predicciones y los *scripts* para permitir la reproducción.

La evaluación se desagrega por etapa, por categoría de relación y por género textual. Se reportan micro-F1 y macro-F1, SVR, EGR, HR, CDR, RSR y RR, además de las métricas de la fase secundaria. El análisis de errores se realiza sobre una muestra de 100 errores del mejor sistema, estratificada por etapa y género, con la taxonomía definida en el capítulo 5. Los resultados negativos se reportan como hallazgos.

## 6.8. Fase secundaria: anclaje, solver y mapa

La fase secundaria convierte una anotación validada en una representación cartográfica. Se ejecuta solo sobre documentos cuya anotación haya pasado las validaciones, y se evalúa por separado para no confundir la calidad de la extracción con la calidad del mapa.

Para los lugares reales, la geocodificación se realiza mediante el encadenamiento secuencial de gazetteers —GeoNames, Nominatim de OpenStreetMap y ArcGIS—, conforme a la estrategia de consulta encadenada que alcanzó un Accuracy@161 km de 0,91 (Hu et al., 2024). Las menciones relativas a lugares reales, como «a diez kilómetros al noreste de la villa», se resuelven desplazando desde la coordenada del lugar ancla mediante una operación de rumbo y distancia. Esa operación es geométricamente exacta, pero hereda la incertidumbre de la coordenada del ancla y de la distancia declarada.

Para los lugares ficticios y mixtos, las relaciones extraídas se convierten en restricciones y se resuelve el sistema descrito en la sección 5.4. El solver determina posiciones consistentes que minimizan el error global, con un término de regularización que evita soluciones arbitrarias. Si el sistema es infactible, se introducen holguras y se reportan los conflictos; no se inventa una posición para ocultarlos. Las posiciones resultantes se expresan en el sistema de referencia local del mundo narrado, con marcas de incertidumbre que se propagan desde la vaguedad de cada descripción.

El resultado se serializa en GeoJSON: las entidades como puntos, las rutas como líneas y los atributos con la clase de lugar, el marco, la incertidumbre y la evidencia. La visualización puede realizarse con Leaflet, QGIS u otra herramienta estándar. La demostración de extremo a extremo se ejecuta sobre 10–20 documentos, no sobre el corpus completo, porque su objetivo es mostrar la viabilidad del flujo y no medir la calidad de la extracción.

## 6.9. Plan de trabajo y cronograma

El plan comprende 16 semanas a partir de la aprobación de la propuesta. Las fechas son relativas y se ajustan al calendario académico. La Tabla 6.5 resume las actividades y los entregables.

**Tabla 6.5.** Cronograma de trabajo.

| Semana | Actividad | Entregable |
|---|---|---|
| S1 | Cierre del esquema v1 y de la guía de anotación | D1, D2 (borrador) |
| S2 | Piloto de 50 oraciones; calibración de la guía; acuerdo interanotador | D2 (v1), informe de piloto |
| S3–S4 | Anotación de desarrollo (150) y prueba (300); doble anotación | D3 (corpus v1.0) |
| S5 | Congelamiento del corpus; arnés de evaluación | D4 |
| S6–S7 | Baselines B0–B2; primeras métricas | Resultados preliminares |
| S8–S9 | Validadores deterministas y pipeline lineal B4 | D5 |
| S10–S11 | Extractor iterativo B5; ablaciones A1–A6 | D6 |
| S12 | Ajuste ligero B3, si es viable; análisis de errores | Resultados B3, D7 |
| S13 | Evaluación final sobre prueba; intervalos y significancia | D8 |
| S14 | Demostración de extremo a extremo (10–20 documentos) | D9 |
| S15 | Redacción de resultados, figuras y tablas | Borrador del informe |
| S16 | Revisión, corrección de referencias y entrega | Informe final |

Los hitos son seis: M1, esquema y guía calibrados; M2, corpus congelado y versionado; M3, baseline zero-shot reproducible; M4, pipeline lineal con validadores funcionando; M5, extractor iterativo con ablaciones; y M6, resultados finales con intervalos de confianza. Las contingencias son explícitas: si la anotación se retrasa, se reduce el conjunto de prueba a 200 oraciones y se elimina B3; si la orquestación del bucle presenta problemas, se implementa con código propio y se reporta la decisión; si el acuerdo interanotador no alcanza el umbral, se prioriza la calidad del corpus sobre el tamaño.

## 6.10. Riesgos, limitaciones y no alcance

La Tabla 6.6 resume los riesgos principales y sus mitigaciones.

**Tabla 6.6.** Riesgos y mitigaciones.

| Riesgo | Impacto | Mitigación |
|---|---|---|
| El Crítico comparte los errores del Actor | Alto | Validadores deterministas, verificación de afirmaciones concretas, adjudicación humana |
| Deriva hacia «solo prompt engineering» | Alto | Corpus propio, baselines, ablaciones, análisis de errores, ajuste ligero si es viable |
| Coste y calidad de la anotación | Alto | Piloto, guía explícita, doble anotación, INCEpTION, adjudicación |
| Corpus pequeño y sobreajuste | Medio | Validación cruzada, prueba reservada, intervalos bootstrap |
| Fenómenos del español mal cubiertos | Medio | Taxonomía de construcciones, ejemplos en la guía, revisión por hablantes |
| Pérdida de la brecha original | Medio | Demostración mínima de extremo a extremo; esquema único real/ficticio |
| Complejidad de la orquestación | Medio | Pipeline lineal primero; el grafo es orquestación, no contribución |
| Fuga entre desarrollo y prueba | Alto | Separación por documento, prueba congelada, registro de versiones |
| Dependencia de APIs y coste | Medio | Modelos abiertos, caché, versiones fijadas |
| Licencias del corpus | Medio | Dominio público y CC BY-SA con atribución; registro de procedencia |
| Resultado negativo del bucle | Bajo | Se reporta como hallazgo; el pipeline lineal sigue siendo un aporte |

Las limitaciones esperadas son cuatro. Primera, la degradación en textos con muy poca densidad espacial. Segunda, la dependencia de la calidad del modelo en la fase de extracción. Tercera, la dificultad de evaluar la fidelidad de un mapa de un mundo ficticio sin un mapa de referencia objetivo; la evaluación se limita a un conjunto reducido y se reporta como secundaria. Cuarta, la imposibilidad de resolver todos los casos de ambigüedad léxica y deixis sin adjudicación humana.

El no alcance es igualmente explícito. El proyecto no construye un sistema multilingüe, no garantiza la exactitud geográfica de todos los lugares reales, no resuelve la totalidad de las contradicciones narrativas y no produce un mapa cartográficamente publicable de cualquier obra. Su contribución es una representación intermedia robusta, trazable y evaluable, y un protocolo que permite medir hasta dónde llega.
