# Mantenimiento predictivo forestal · EP3
Nicolás Fernández Vera y Víctor Gutiérrez · Docente Eduardo Pérez Correa · ITY1102.

La API evalúa ventanas de cuatro lecturas de un mismo sensor. Los datos del CSV son sintéticos. El binario de scikit-learn se incluye para arrancar sin entrenamiento. Cargar únicamente el artefacto generado por este proyecto. El modelo local y la imagen del endpoint deben pertenecer a la misma versión.

## Arranque del laboratorio
Desde esta carpeta, en un sistema con Docker y Compose v2:

~~~sh
umask 077
export API_TOKEN=$(openssl rand -hex 32) BROKER_PASSWORD=$(openssl rand -hex 32)
printf 'API_TOKEN=%s\nBROKER_PASSWORD=%s\n' "$API_TOKEN" "$BROKER_PASSWORD" > .env
docker compose up -d --build
export API_URL=http://127.0.0.1:8000
~~~

Dashboard en http://127.0.0.1:8000/ y Swagger en http://127.0.0.1:8000/docs. Ingresar el valor local de API_TOKEN en el campo clave o en Authorize. Los comandos presuponen una terminal Bash. En una sesión nueva recuperar las variables con `set -a; . ./.env; set +a`. El historial guarda las 30 respuestas más recientes para consulta, mientras SQLite conserva el archivo completo. Para cerrar, usar `docker compose down` (conserva volúmenes).

~~~sh
ID=$(python3 -c 'import uuid;print(uuid.uuid4())')
curl -fsS -X POST "$API_URL/v1/predicciones" -H "X-API-Key: $API_TOKEN" -H 'Content-Type: application/json' -d "{\"event_id\":\"$ID\",\"planta\":\"P1\",\"sensor\":\"MOTOR-07\",\"vib_mean\":8,\"vib_max\":10,\"temp_mean\":78}"
curl -fsS "$API_URL/v1/recepciones" -H "X-API-Key: $API_TOKEN"
docker compose logs --tail=20 consumir
~~~

Buscar el mismo ID en la respuesta, en el dashboard y en recepciones, esperando el consumo asíncrono. Reenviar el POST idéntico devuelve la decisión original. Cambiar temperatura conservando ID da 409. Para probar recuperación, detener consumir, enviar un ID nuevo, reiniciar consumir y localizarlo en recepciones. Evitar generar más de 30 eventos mientras se verifica el ID.

## Reproducir entrenamiento y pruebas
Usar Python 3.12 y un entorno virtual. Desde la raíz:

~~~sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt locust==2.47.0
python entrenar.py
python -m unittest -v
python edge.py registrar --lecturas '[[8,77],[9,78],[10,79],[9,78]]'
python edge.py sincronizar
~~~

El edge admite registro sin red. La sincronización usa API_URL y API_TOKEN. El generador fija semilla 42 y divide por tiempo dentro de sensor. Para repetir la carga, ajustar RATE_LIMIT=30000 en .env y recrear el servicio API para que los 429 por cuota no dominen el ensayo. Restituir 600 después. Levantar solo API permite aislar la medición del camino síncrono. Con broker activo medir también el retraso de recepción.

~~~sh
locust -f locustfile.py --headless -u 8 -r 4 -t 20s -H "$API_URL" --csv evidencia/repeticion
python medir.py 120 1
python medir.py 240 8
~~~

## Despliegue AWS Academy
1. Iniciar el laboratorio, seleccionar us-east-1 y obtener los nombres reales del perfil EC2 y rol de ejecución de SageMaker. Confirmar cuota de hosting ml.m5.large y autorización para ECR, gestión de endpoints, CloudFormation, EC2, SSM, Application Auto Scaling y PassRole. La sesión AWS CLI se configura en el entorno del operador. No copiar llaves al repo ni a .env. La cuenta de este trabajo no está vinculada a una sesión de Academy.
2. Desde la raíz en una máquina con AWS CLI v2 y Docker buildx en ejecución, exportar AWS_DEFAULT_REGION=us-east-1 y ROLE_ARN con el ARN real. Ejecutar `bash aws/endpoint.sh` y después `bash aws/escala.sh`. Usar un nuevo DEPLOY_NAME para una nueva versión. Si un paso falla, consultar describe-endpoint y FailureReason antes de recrear. La imagen por digest incorpora el modelo entrenado. El rol del endpoint debe poder leer ECR y escribir logs. La identidad del operador requiere PassRole.
3. Con VPC, subred pública con ruta al Internet Gateway y perfil EC2 existentes, desplegar el servidor (la pila crea recursos con cargo):

~~~sh
aws cloudformation deploy --stack-name forestal-ep3-web --template-file aws/servidor.yaml --parameter-overrides Vpc="$VPC_ID" Subnet="$PUBLIC_SUBNET_ID" Profile="$INSTANCE_PROFILE"
aws cloudformation describe-stacks --stack-name forestal-ep3-web --query 'Stacks[0].Outputs'
~~~

4. Crear registro DNS A del dominio del equipo hacia la dirección devuelta. En Systems Manager → Session Manager abrir el servidor, esperar `cloud-init status --wait` y comprobar `sudo docker compose version`. El perfil de la instancia requiere SSM y sagemaker:InvokeEndpoint limitado al ARN del endpoint. Para el taller, copiar el ZIP mediante un objeto privado S3 y un permiso GetObject limitado a esa clave, o clonar el repo GitHub autorizado. Extraer y situarse en la carpeta con compose.yaml.
5. Crear .env como en «Arranque» y agregar DOMAIN con el nombre DNS, SM_ENDPOINT con el nombre InService y AWS_DEFAULT_REGION. Ejecutar `sudo docker compose --profile cloud up -d --build` desde la misma carpeta. Caddy solicita el certificado para DOMAIN. Registra el dominio antes de iniciar. La API escucha en loopback del host y el broker solo en red Docker. Usar TLS también entre servicios si el broker pasa a otro host. Limitar quién administra el host y sus volúmenes. Una clave compartida es una simplificación de laboratorio. La arquitectura industrial de EP2 prescribe OIDC y permisos por rol.
6. Revisar /salud (backend sagemaker), enviar el POST de ejemplo sobre HTTPS y contrastar su versión e ID en dashboard y recepción. En AWS el modelo se consume por InvokeEndpoint firmado con IAM. URL de servicio: https://runtime.sagemaker.us-east-1.amazonaws.com/endpoints/NOMBRE_REAL/invocations. Para comprobarlo:

~~~sh
aws sagemaker-runtime invoke-endpoint --endpoint-name "$SM_ENDPOINT" --content-type application/json --body fileb://ejemplo-modelo.json /tmp/prediccion.json
cat /tmp/prediccion.json
bash aws/evidencias.sh
~~~

7. Capturar endpoint InService, dashboard HTTPS, resultado de curl y panel de CloudWatch con región, intervalo y variante. Redactar claves y cuenta. Repetir Locust contra la URL cloud con permiso del administrador, revisar errores, coste y DesiredInstanceCount. Escalar desde 1 hasta 3 es configuración. La evidencia es el cambio de capacidad observado. Para verificar EP2, programar 30 min a 180 y 360 ventanas/s, contar RPS reales, cubrir 429/5xx y contrastar con coste y backlog; ocho clientes de Locust no garantizan esas tasas. Enviar solicitudes al menos varios minutos por encima del objetivo de 600 invocaciones/min/instancia para observar el escalamiento. Ajustar cuota y generadores antes del ensayo.
8. Para retirar recursos después de la evaluación, identificar los creados por este equipo. Quitar el target de escalamiento y su política, borrar endpoint y esperar su eliminación, borrar configuración y modelo, retirar la pila web y revisar ECR, CloudWatch, S3 y DNS. Conservar las evidencias antes del retiro. Revisar el panel de costos de la cuenta.

## Publicación
Crear un repositorio con acceso para el docente. Desde esta carpeta, inicializar Git, agregar los archivos, hacer commit, configurar el remoto autorizado y hacer push. Comprobar que .env, llaves y bases de datos quedan fuera. Añadir URL del commit y URLs verificadas al informe una vez desplegado. El ZIP distribuido contiene el código fuente y evidencias locales, sin URL GitHub asignada.

## Alcance
La muestra del taller cubre edge, predictor, dashboard, mensajería y persistencia en un host. La recepción AMQP deja constancia de entrega al consumidor. No envía una orden de parada ni una notificación real. El cambio a seis plantas exige particionar el almacenamiento y volver a medir. IoT Core, SQS, RDS, Grafana, MLflow y gRPC corresponden al diseño industrial anterior. El CSV y la semilla se conservan para que ambos integrantes puedan explicar errores y repetir resultados.
Para verificar un despliegue completo en una ventana sin carga, ejecutar EXIGIR_AWS=1 python verificar_flujo.py con API_URL y API_TOKEN del laboratorio configurados. Guarda la salida junto a las capturas.
