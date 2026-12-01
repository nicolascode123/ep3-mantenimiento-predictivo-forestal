# Defensa · 15 minutos como máximo

| Minutos | Lámina / integrante | Acción y argumento |
|---|---|---|
| 0–1:15 | 1 · Nicolás | Abrir con el motor y la decisión que necesita tomar mantenimiento. Explicar qué se mide y por qué una alerta exige inspección. |
| 1:15–3:00 | 2 · Víctor | Seguir una ventana desde Edge. Explicar cómo se reintenta el envío y cómo se obtiene el ACK. Ubicar el endpoint de SageMaker en la versión cloud. |
| 3:00–4:45 | 3 · Nicolás | Explicar la separación temporal. De las 118 anomalías, 38 quedaron sin detectar. Señalar el costo de esos errores para una máquina crítica. |
| 4:45–8:00 | 4 · Nicolás | Con el endpoint activo, abrir /salud, Swagger o curl y enviar dos ventanas. Usar un UUID nuevo para cada una, copiar el último ID y mostrar la decisión en el dashboard. |
| 8:00–10:30 | 4 · Víctor | Buscar el ID en /v1/recepciones. Reenviar la misma solicitud y explicar el caso de 409 si cambia el contenido. Mostrar InService y la hora de la invocación. |
| 10:30–12:40 | 5 · Víctor | Explicar el p95 y el máximo. Mostrar los resultados cloud medidos ese día y diferenciarlos del laboratorio. Justificar el costo de mantener el endpoint activo. |
| 12:40–13:30 | 6 · Ambos | Interpretar resultados y priorizar validación con órdenes reales de mantenimiento. |
| 13:30–15:00 | Ambos | Responder preguntas. |

### Preguntas probables
- **¿Por qué Isolation Forest?** Se ajusta con ventanas normales y permite priorizar observaciones atípicas cuando las fallas etiquetadas escasean. Para elegir umbral y medir recall sí se necesitan etiquetas.
- **¿Por qué 90,56 % de accuracy no basta?** Hay 602 ventanas normales de 720. Clasificar todo como normal ya acertaría 83,61 %, aunque se perderían las 118 anomalías.
- **¿Un margen de −0,15 equivale a 15 % de probabilidad de falla?** Es una distancia firmada al umbral de decisión del bosque. Solo informa en qué lado cae la ventana y con qué margen dentro de esa versión.
- **¿Por qué hay 38 omisiones?** El conjunto incluye alteraciones suaves que pueden solaparse con regímenes normales. Confirmar la causa exige revisar las ventanas individuales. Para decidir un nuevo umbral, comparar recall y falsas revisiones en otra partición.
- **¿Por qué SageMaker y RabbitMQ?** SageMaker aloja un contrato de inferencia con capacidad ajustable. RabbitMQ desacopla la recepción posterior. La API puede devolver una decisión persistida mientras el consumidor está detenido.
- **¿Qué pasa si el publicador cae después de enviar el evento?** Al reiniciar puede repetir la publicación. El consumidor impone unicidad por ID y confirma después de su commit.
- **¿Podemos garantizar 99,9 %?** La cifra de EP2 es un objetivo mensual. Para acreditarlo se necesitan sondas durante el periodo completo, prueba de fallos y un diseño sin el punto único de falla del servidor de taller.
- **¿Cumple 180 ventanas/s en producción?** La medición local corta alcanzó 289,5/s. En AWS hay que repetir la prueba sostenida y observar la latencia, la cola, el cambio de capacidad y las horas facturadas.
- **¿Qué cambia al integrar un CSV de la planta?** Verificar unidades, identidad, régimen y tiempos; agrupar muestras sin mezclar sensores; separar episodios completos temporalmente y enlazar fallas reales antes de medir desempeño.
- **¿Dónde están las URLs?** Una vez desplegado, abrir el dominio del equipo y /docs; el modelo se invoca mediante AWS firmado con IAM. Ante un fallo en vivo, identificar cuál servicio no responde y presentar las capturas de la ejecución acreditada como respaldo.

Antes de presentar: verificar juntos los endpoints y el commit, revisar todos los datos y reemplazar en el informe y las láminas el estado pendiente únicamente cuando haya evidencias reales. Para actualizar los PDF se incluye generar.py; requiere reportlab, Pillow y fuentes DejaVu de Linux.
