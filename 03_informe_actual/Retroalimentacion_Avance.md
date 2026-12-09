# **Puntos clave a mejorar**

1. **Metodología y plan de trabajo:** Es lo principal que falta para cerrar la etapa de avance: una sección que indique cómo se llevará a cabo el proyecto, con qué corpus o datasets se validará (el OE3 aún no tiene plan concreto), contra qué baselines se comparará y un cronograma de lo que resta.  
2. **Métricas y formalización en el marco teórico:** Los conceptos están bien explicados, pero conviene agregar las métricas con que se evaluará el sistema (precisión, recall y F1 para la extracción; Accuracy@161 km y error medio o mediano para geocodificación; alguna medida de correlación contra mapas de referencia para espacios ficticios), con sus fórmulas. También falta formalizar el solver de restricciones, que es el núcleo de la propuesta para lugares ficticios: variables, restricciones y función objetivo. Por otro lado, RAG se explica pero no se usa en la propuesta; se puede acortar o eliminar.  
3. **Diagrama de arquitectura:** El pipeline de cinco fases se entiende, pero una figura lo haría mucho más claro. Agregar además índice de tablas y figuras.  
4. **Consolidar secciones:** El capítulo 2 tiene siete subsecciones de un párrafo; las limitaciones de los LLMs se repiten en la introducción, en 2.6 y en 4.2. Fusionar apartados (el capítulo 2 en dos o tres; el estado del arte en tres ejes) hará la lectura más fluida sin perder contenido.  
5. **Completar referencias:** Varias entradas indican solo la institución en lugar del venue (Ezeani 2023, Gritta 2020, Kordjamshidi 2010, Luo 2025, Piatti et al. 2011\) y Khojasteh et al. queda como "arXiv:2026" sin identificador. Revisar también la coherencia texto/tabla sobre Fernando et al. (cientos de metros vs. 10 km) y confirmar que Yang et al. (2025) respalda tanto la evaluación de benchmarks como HybridMind, y que Louwerse y Benesh (2012) es la fuente adecuada para RCC/QSR.  
6. **Detalles de forma:** Código LaTeX sin renderizar en 5.4, numeración de páginas inconsistente entre portada y resumen, y algunas erratas menores ("irrecoverables", "defícticos", "Hybrid Mind" vs. "HybridMind").

# **Retroalimentación general**

Es un buen informe de avance. El problema está bien motivado, los objetivos están correctamente formulados y el estado del arte es completo, crítico y desemboca en una brecha clara que justifica el proyecto; la propuesta híbrida LLM-determinista es pertinente y responde directamente a esa brecha. La redacción es de buen nivel académico. Para la siguiente entrega, el esfuerzo debe concentrarse en dos cosas: definir la metodología y el plan de validación con cronograma, y completar el marco teórico con las métricas y la formalización del solver. El resto son ajustes de organización, figuras y referencias que mejorarán la presentación de un trabajo que ya tiene una base sólida.

# **Recomendación uso de LLM**

Estoy de acuerdo en no usar agentes autónomos y enfocar el modelo en lo que la IA hace bien: analizar texto.

Este modelo igual puede tener varios componentes IA, uno que extraiga texto, luego uno que revise y entregue retroalimentación para que nuevamente el primero mejore, etc. A esta arquitectura estructurada se le conoce en la literatura como un **Pipeline de Refinamiento Iterativo** o un **patrón Actor-Crítico**.

Para implementar esto, te recomiendo investigar y utilizar la librería LangGraph. A diferencia de los agentes libres o de frameworks puramente lineales, LangGraph está diseñado específicamente para programar estos ciclos de retroalimentación mediante grafos de estado. Esto te permite definir rutas exactas (Extractor \-\> Revisor \-\> ¿Error? \-\> Repetir) sin que el modelo improvise pasos, asegurando resultados precisos, reproducibles y optimizando tu gasto de tokens. (Evalúa primero qué tan buena idea es utilizar LangGraph).

# **Conversación externa**

Para la siguiente entrega acotar el enfoque del proyecto principalmente a una extracción de texto robusta, dejando por mientras la parte de crear el mapa en segundo plano (para esta parte, se conversó sobre la idea de visualizar lugares como puntos, áreas o líneas, dependiendo de qué tipo de lugar es).

Para la siguiente entrega se debe presentar un resultado preliminar del proyecto para evaluar si este es factible.
