"""Regenerar ambos PDF desde la raíz: python documentos/generar.py"""
from pathlib import Path
from xml.sax.saxutils import escape
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor,white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
R=Path(__file__).resolve().parents[1]; OUT=R.parent
for name,file in [('D','DejaVuSans'),('B','DejaVuSans-Bold'),('S','DejaVuSerif')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file+'.ttf'))
ink='#17362f'; green='#167453';muted='#425e57';pale='#e8f3ed';line='#c9d9cf'
names='Nicolás Fernández Vera y Víctor Gutiérrez';teacher='Eduardo Pérez Correa'
class Book:
 def __init__(self,name,size):
    self.w,self.h=size;self.c=Canvas(str(OUT/name),pagesize=size);self.c.setAuthor(names);self.c.setTitle(name[:-4]);self.i=0;self.pad=41;self.width=self.w-2*self.pad
 def txt(self,x,y,s,n=11,font='D',color=ink):
    self.c.setFillColor(HexColor(color));self.c.setFont(font,n);self.c.drawString(x,y,s)
 def box(self,x,y,w,h,col):
    self.c.setFillColor(HexColor(col));self.c.rect(x,y,w,h,fill=1,stroke=0)
 def page(self,k,t):
    if self.i:self.c.showPage()
    self.i+=1;self.box(0,self.h-9,self.w,9,green);self.txt(self.pad,self.h-40,k.upper(),9,'B',green)
    self.y=self.h-53;self.para(t,25,'S',ink,8)
    self.box(self.pad,34,self.width,1,line);self.txt(self.pad,20,'ITY1102  /  Mantenimiento predictivo forestal',8,'D',muted)
    self.txt(self.w-62,20,f'{self.i:02}',8,'B',green)
 def para(self,s,n=10.3,font='D',color=ink,sp=10):
    p=Paragraph(escape(s),ParagraphStyle('x',fontName=font,fontSize=n,leading=n*1.43,textColor=HexColor(color)))
    _,h=p.wrap(self.width,999);self.y-=h;p.drawOn(self.c,self.pad,self.y);self.y-=sp
    assert self.y>37,(self.i,self.y,s)
 def sub(self,s):self.para(s,13,'B',green,5)
 def table(self,rows,ratios):
    widths=[self.width*r for r in ratios]
    for j,row in enumerate(rows):
     ps=[];h=0
     for s,w in zip(row,widths):
      p=Paragraph(escape(s),ParagraphStyle('cell',fontName='B' if j==0 else 'D',fontSize=9.1,leading=13.2,textColor=white if j==0 else HexColor(ink)))
      _,ph=p.wrap(w-15,900);ps.append((p,ph));h=max(h,ph)
     h+=12;self.y-=h;self.box(self.pad,self.y,self.width,h,green if j==0 else '#f0f5f1' if j%2 else '#fafbf9')
     x=self.pad
     for (p,ph),w in zip(ps,widths):p.drawOn(self.c,x+7,self.y+h-6-ph);x+=w
    self.y-=12;assert self.y>39,(self.i,self.y)
 def img(self,path,w):
    from PIL import Image
    iw,ih=Image.open(path).size;h=w*ih/iw;self.y-=h;self.c.drawImage(str(path),self.pad+(self.width-w)/2,self.y,w,h);self.y-=9
 def seq(self):
    labels=['Cliente','API','Predictor','SQLite','RabbitMQ','Consumidor']
    x=[self.pad+25+i*(self.width-50)/5 for i in range(6)]
    top=self.y;bottom=top-166
    for i,k in enumerate(labels):
     self.txt(x[i]-20,top-11,k,8,'B',green)
     self.c.setStrokeColor(HexColor(line));self.c.line(x[i],top-17,x[i],bottom)
    for i,(a,b,l) in enumerate([(0,1,'POST'),(1,2,'Ventana'),(2,1,'Clase + versión'),(1,3,'Guardar evento'),(1,0,'200 + ID'),(3,4,'Publicador AMQP'),(4,5,'Entregar'),(5,3,'Registrar ID'),(5,4,'ACK')]):
     y=top-29-i*15;u,v=x[a],x[b];sign=1 if v>u else -1
     self.c.setStrokeColor(HexColor(green));self.c.line(u,y,v,y);self.c.line(v,y,v-sign*4,y+2);self.c.line(v,y,v-sign*4,y-2)
     self.txt(min(u,v)+4,y+2,l,7,'D')
    self.y=bottom-10
 def end(self):self.c.save()

b=Book('EP3_Equipo_Fernandez_Vera_Gutierrez.pdf',A4)
b.page('Evaluación parcial 3  /  Informe técnico','Mantenimiento predictivo en plantas forestales')
b.para('Detección de anomalías de vibración y temperatura en motores y correas',15,'D',muted,18)
b.table([['Asignatura','Arquitectura de Sistemas de Inteligencia Artificial'],['Sigla','ITY1102'],['Integrantes',names],['Docente',teacher],['Proyecto de origen','EP2 · Arquitectura IA escalable y segura']], [.28,.72])
b.sub('Decisión operacional')
b.para('Antes de programar una visita, mantenimiento necesita saber qué equipo mostró un comportamiento inusual y qué mediciones conviene contrastar en terreno. Una ventana de cuatro lecturas alimenta un detector que devuelve una decisión de revisión, los indicadores fuera de banda y un identificador de seguimiento.')
b.sub('Resultado de la implementación')
b.para('La API, el dashboard, el predictor y la mensajería se ejecutaron en laboratorio. El ensayo temporal obtuvo 80 detecciones entre 118 anomalías sintéticas. En la prueba HTTP con ocho usuarios, el p95 fue de 91 ms. La evidencia respalda la integración local y permite identificar qué falta validar en planta.')
b.sub('Estado del despliegue')
b.para('Se entregan contenedor, configuración de infraestructura y scripts de SageMaker. La verificación en AWS Academy, las URL públicas y el enlace GitHub quedan pendientes. El ZIP contiene los archivos para reproducir las pruebas y publicar el repositorio.')
b.page('01  /  Alcance y continuidad','Del diseño de EP2 al servicio evaluable')
b.para('La EP2 dimensionó tres plantas con 120 sensores por planta a 2 Hz. Esto equivale a 720 lecturas/s y, con cuatro muestras disjuntas por ventana, a 180 inferencias/s. A seis plantas la referencia sube a 360 inferencias/s. El laboratorio conserva el contrato de datos a una escala que ambos integrantes pueden explicar y repetir.')
b.table([['Componente en EP2','Decisión de EP3','Motivo'],['Gateway con SQLite','Edge con cálculo de variables, copia local del modelo y cola en disco','Permite detectar y registrar antes de recuperar Internet.'],['Servicio de inferencia en ECS','Endpoint SageMaker previsto para la nube','Aísla el predictor y permite escalar las instancias sin replicar la interfaz.'],['IoT Core, SQS y SNS','RabbitMQ entre publicador y consumidor del laboratorio','Hace observable la entrega diferida requerida en EP3.'],['RDS, Grafana y OIDC','SQLite, dashboard web y clave de aplicación para el taller','Reduce la infraestructura de demostración. Una planta real requiere roles, base multiusuario y alta disponibilidad.']], [.25,.33,.42])
b.sub('Condiciones de aceptación')
b.para('Una solicitud válida debe conservar ID, versión y decisión desde el cliente hasta el consumidor. La API debe rechazar entradas incoherentes y resolver reenvíos sin duplicar el historial. El objetivo heredado es p95 inferior a 500 ms desde la llamada REST. La adquisición de cuatro muestras a 2 Hz añade aproximadamente dos segundos antes de esa llamada.')
b.sub('Antecedentes disponibles')
b.para('La base documental es el informe y la presentación de EP2. Su página 10 menciona una EP1 sobre un chatbot y deja pendiente confirmar el cambio de dominio. Esta EP3 continúa el caso forestal. No se recibió la EP1 ni una retroalimentación docente adicional que permita acreditar esa aprobación.')
b.page('02  /  Datos y entrenamiento','Cómo se construyó el detector')
b.para('El generador crea 240 ventanas por cada uno de 12 sensores virtuales. Cada ventana contiene cuatro pares de vibración en mm/s y temperatura en °C. Tres regímenes introducen diferencias de nivel entre equipos. En validación y prueba, el simulador introduce elevaciones de temperatura o vibración de distinta magnitud y conserva su etiqueta.')
b.table([['Partición por sensor','Ventanas','Uso'],['Primeras 140','1.680','Operación normal para entrenar el bosque y estimar bandas.'],['Siguientes 40','480','Seleccionar contaminación con el mayor F1.'],['Últimas 60','720','Medición final con etiquetas reservadas.']], [.31,.18,.51])
b.sub('Variables e hiperparámetros')
b.para('vib_mean y vib_max capturan la media y el máximo de la vibración. temp_mean representa la temperatura media. IsolationForest de scikit-learn emplea 80 árboles, un máximo de 256 ejemplos por árbol, una hebra y semilla 42. El algoritmo aísla observaciones mediante particiones aleatorias; una observación aislada en pocos cortes suele resultar más atípica.')
b.table([['Contaminación ensayada','F1 de validación','Decisión'],['0,01','0,667','Menor F1 entre los candidatos evaluados.'],['0,03','0,726','Candidato intermedio.'],['0,05','0,738','Umbral elegido antes de abrir la partición final.']], [.31,.25,.44])
b.para('El margen negativo de decision_function activa la revisión. Su magnitud no es una probabilidad de falla. El artefacto modelo.joblib reúne el bosque, la versión y los percentiles 1 y 99 de cada variable normal. La simulación prueba la lógica, pero no reproduce desgaste progresivo, estacionalidad ni fallas confirmadas por mantenimiento.')
b.page('03  /  Aplicación empresarial','De la ventana a una inspección')
b.para('Un operador introduce planta, sensor y tres variables agregadas. El dashboard envía el mismo contrato REST que usaría un gateway. La respuesta aparece en el historial junto al ID. En esta captura se enviaron dos ventanas al servicio local en ejecución.')
b.img(R/'evidencia/dashboard-local.png',455)
b.sub('Lectura de la pantalla')
b.para('Para MOTOR-07, una vibración media de 8 mm/s, un máximo de 10 mm/s y 78 °C activaron «Revisar equipo». El operador debe verificar el régimen, el montaje del sensor y el historial antes de abrir una orden de inspección. Un episodio aislado no basta para detener una línea.')
b.para('Las variables fuera de la banda histórica orientan la revisión. Son referencias univariadas: una combinación inusual también puede activar el bosque con variables dentro de sus bandas. El sistema conserva el margen, la versión y la decisión para contrastarlos con lo observado por mantenimiento.')
b.page('04  /  Contratos e integración','Ruta de una predicción y su confirmación')
b.seq()
b.para('En la nube, el predictor corresponde a SageMaker. En el ensayo local la API carga el mismo artefacto. El publicador lee eventos pendientes de SQLite y espera confirmación del broker; el consumidor confirma la entrega después de guardar el ID. Una caída entre publicación y marcado puede repetir el mensaje. La clave única controla el efecto duplicado.')
b.table([['Interfaz','Contrato y resultado'],['POST /v1/predicciones','UUID, planta, sensor, vib_mean, vib_max y temp_mean. Devuelve clase, margen, bandas, acción y versión.'],['GET /v1/resultados','Últimas 30 predicciones en orden de ingreso.'],['GET /v1/recepciones','Últimos 30 identificadores registrados por el consumidor AMQP.'],['GET /salud · /docs','Estado del proceso y backend seleccionado; Swagger describe campos y autenticación.'],['GET /ping · POST /invocations','Contrato del contenedor del modelo en el puerto 8080. En AWS la invocación exterior usa IAM.']], [.38,.62])
b.sub('Seguridad y errores')
b.para('La API exige X-API-Key y aplica una cuota compartida de 600 peticiones autenticadas por minuto. Retorna 401 por clave incorrecta, 422 por datos inválidos, 409 por reutilizar ID con otro contenido, 429 por cuota y 503 si SageMaker falla. Caddy termina HTTPS en el servidor previsto. AMQP queda en la red privada de Docker del host. La autorización individual y TLS de extremo a extremo entre hosts quedan como requisitos industriales.')
b.page('05  /  Despliegue y capacidad','Infraestructura prevista en AWS Academy')
b.table([['Recurso','Configuración suministrada','Comprobación tras activar la cuenta'],['SageMaker AI','Imagen linux/amd64 en ECR por digest. Variante Principal con una ml.m5.large.','Esperar InService, invocar con IAM y guardar versión y respuesta.'],['Application Auto Scaling','1–3 instancias; objetivo inicial de 600 invocaciones/min por instancia; salida 60 s y entrada 300 s.','Mantener carga, registrar actividad de escalado y comparar latencia antes y después.'],['Servidor EC2','t3.medium en subred pública, EBS gp3 cifrado de 20 GiB, IMDSv2, acceso de gestión por SSM.','Comprobar el servidor y el certificado del dominio; publicar solo 80/443.'],['Persistencia de laboratorio','RabbitMQ durable, SQLite WAL, volúmenes de Compose y bandeja de recepción.','Reiniciar consumidores, buscar el mismo ID y comprobar efectos únicos.']], [.22,.40,.38])
b.sub('Contrato de publicación')
b.para('aws/endpoint.sh crea el modelo, su configuración y el endpoint. aws/servidor.yaml describe EC2; el perfil de instancia autoriza InvokeEndpoint. SM_ENDPOINT selecciona la nube de forma explícita. Si el endpoint falla, la API informa indisponibilidad y el gateway conserva su evento. Así se evita presentar una inferencia local como resultado de AWS.')
b.sub('Registro y métricas')
b.para('aws/evidencias.sh exporta el estado del endpoint, los logs del grupo /aws/sagemaker/Endpoints/, las actividades de escalado y percentiles de ModelLatency. Esa métrica se expresa en microsegundos y cubre el procesamiento del modelo. Locust mide por separado el trayecto HTTP del cliente, incluida la persistencia.')
b.para('Para cerrar la verificación se necesitan el dominio HTTPS real, el enlace al commit, un ID coincidente en los servicios y capturas de CloudWatch del intervalo de carga. La configuración de autoescalado por sí sola no acredita capacidad para 180 o 360 ventanas/s.')
b.page('06  /  Verificación funcional','Pruebas unitarias y de integración')
b.para('La ejecución de python -m unittest -v completó los 15 casos con resultado OK. Las pruebas usan una base temporal, el artefacto entrenado y clientes FastAPI. La falla del predictor remoto se induce con un doble de prueba.')
b.table([['Casos','Entrada o acción','Resultado observado'],['01–04','Máximo >4×media; máximo menor que media; temperatura >200 °C; planta P9.','Validación rechazada en los cuatro casos.'],['05–07','Consultar sin clave; enviar una ventana normal y otra con vibración elevada.','401; seguimiento; revisión.'],['08–09','Reenviar la ventana; cambiar temperatura con el mismo ID.','Un registro para el reenvío; 409 ante conflicto.'],['10–11','Consultar historial tras insertar; reducir cuota a cero.','Primer ID coincide; respuesta 429.'],['12–13','Ejecutar /ping e /invocations; inspeccionar la bandeja de salida tras el POST.','Modelo respondió; evento quedó pendiente de publicación.'],['14–15','Leer OpenAPI; inducir timeout del cliente de SageMaker.','Ruta documentada; respuesta 503.']], [.16,.42,.42])
b.sub('Interoperabilidad y desconexión')
b.para('Además de la batería anterior, se ejecutó RabbitMQ 4.0.5 con publicador y consumidor en procesos separados. Diez POST, correspondientes a cinco UUID enviados dos veces, dejaron cinco IDs distintos en recepciones. El registro se conserva en evidencia/mensajeria.json.')
b.para('Se creó una ventana en el gateway y se intentó sincronizar contra un puerto sin servicio. El evento sobrevivió en SQLite. Al reconectar con la API, se recibió el mismo ID y la cola local quedó en cero. evidencia/edge.txt conserva el resultado. La duración del corte fue breve; el objetivo de buffer de 72 horas requiere un ensayo prolongado.')
b.page('07  /  Calidad del modelo','Qué acierta y qué omite el detector')
b.table([['Prueba final · 720 ventanas','Decisión normal','Decisión anómala'],['Etiqueta normal','572 verdaderos negativos','30 falsos positivos'],['Etiqueta anómala','38 falsos negativos','80 verdaderos positivos']], [.34,.33,.33])
b.table([['Métrica','Resultado','Interpretación para mantenimiento'],['Accuracy','90,56 %','652 decisiones correctas en 720 ventanas.'],['Precisión','72,73 %','80 de 110 ventanas marcadas tenían anomalía simulada.'],['Recall','67,80 %','El detector recuperó 80 de 118 anomalías.'],['F1','70,18 %','Media armónica entre precisión y recall de la clase anómala.']], [.22,.22,.56])
b.sub('Costo práctico de los errores')
b.para('Las 30 falsas alarmas consumen tiempo de inspección. Los 38 episodios omitidos son relevantes si el equipo es crítico. Con estos resultados el detector puede ayudar a priorizar una revisión; la decisión de intervenir exige contexto operacional y verificación humana. La prueba usa una prevalencia sintética de 118/720 que puede diferir considerablemente de una planta.')
b.sub('Siguiente validación del modelo')
b.para('Vincular cada ventana industrial con sensor, equipo, régimen y parte de mantenimiento. Separar los episodios completos por tiempo y reservar equipos para una validación externa. Medir falsas alarmas por equipo/día, recall por régimen y tiempo de anticipación antes de evaluar cambios de umbral.')
b.para('Si el costo de una omisión aumenta, comparar candidatos que recuperen más anomalías bajo un límite de revisiones por turno. Evaluar en una partición nueva y conservar el artefacto anterior para revertir una regresión. Los resultados de esta versión están en evidencia/modelo.json.')
b.page('08  /  Rendimiento y costos','Cuánta carga sostuvo el laboratorio')
b.table([['Ensayo local','Solicitudes','p50 / p95 / p99 (ms)','Solicitudes/s','Errores'],['HTTP · 1 cliente','120','3,0 / 3,6 / 6,8','286,5','0'],['HTTP · 8 clientes','240','12,6 / 86,8 / 190,8','280,9','0'],['Locust · 8 usuarios','5.751','14 / 91 / 240','289,5','0']], [.23,.16,.28,.20,.13])
b.para('Locust inició cuatro usuarios/s hasta llegar a ocho, sin pausa entre solicitudes, durante 20 s. Cada POST utilizó un UUID nuevo. El resumen final del proceso registra 0 % de errores y una latencia máxima de 1.239 ms. Los CSV periódicos reflejan el último corte previo al cierre; el conteo final proviene de locust-final.log. La cuota se elevó para este ensayo.')
b.para('Se midió cliente HTTP → API → modelo local → commit en SQLite, sin broker ni tránsito a AWS en la ruta medida. El p95 local cumplió el objetivo de 500 ms en la muestra. Con ocho clientes creció la cola de latencias largas; para distinguir competencia por CPU y escrituras hay que medir cada tramo. Un ensayo de 20 segundos tampoco demuestra disponibilidad mensual.')
b.sub('Presupuesto incremental del endpoint')
b.table([['Uso de hosting · us-east-1','Cálculo a USD 0,115 por instancia/h','USD'],['Defensa y preparación, 5 h','1 × 5 × 0,115','0,575'],['Mes de 30 días, una instancia','1 × 720 × 0,115','82,80'],['Mes completo con máximo de 3','3 × 720 × 0,115','248,40']], [.39,.44,.17])
b.para('El catálogo consultado corresponde al 30-11-2026. Agregar EC2, EBS, IPv4, ECR, transferencia, logs e impuestos aplicables. El presupuesto industrial de EP2 (USD 721,15/mes) cubría otro diseño; sumar ambos totales duplicaría capacidad de inferencia. Tras la prueba, dividir el gasto atribuible entre las predicciones exitosas y registrar horas reales de cada réplica.')
b.page('09  /  Cierre y fuentes','Condiciones para la defensa')
b.para('En laboratorio quedó trazado el recorrido desde la ventana hasta la decisión y su recepción por mensajería. La sensibilidad observada limita el uso del detector a apoyo de inspección. Para presentar el sistema como desplegado, el equipo debe repetir el flujo con el endpoint activo y conservar la evidencia de la ejecución cloud.')
b.table([['Evidencia disponible','Verificación que falta en la cuenta del equipo'],['CSV sintético, modelo, semilla y métricas; dashboard local y registros HTTP.','URL HTTPS del dashboard y Swagger, ARN o nombre real del endpoint y respuesta de InvokeEndpoint.'],['15 pruebas, ejecución de Locust, prueba de RabbitMQ y recuperación de un evento Edge.','Capturas de InService y CloudWatch, carga sostenida a tres/seis plantas, actividad de escalado y costo real.'],['Código fuente, Dockerfile, OpenAPI, Compose, plantilla y scripts de AWS.','Enlace GitHub accesible al docente y entrega por AVA.']], [.49,.51])
b.sub('Declaración de uso de inteligencia artificial')
b.para('Se utilizó ChatGPT (Codex) para interpretar la pauta y la EP2, generar código y documentación, ejecutar pruebas en un entorno local y preparar material de defensa. Las métricas citadas proceden de los archivos de evidencia. La revisión del equipo y la comprobación de su entorno AWS se completan antes de la entrega.')
b.sub('Referencias')
for s in ['Fernández Vera, N., y Gutiérrez, V. (2026). Mantenimiento predictivo para la industria forestal [Informe de Evaluación Parcial 2, ITY1102].','Amazon Web Services. (s. f.). Custom inference code with hosting services. https://docs.aws.amazon.com/sagemaker/latest/dg/your-algorithms-inference-code.html','Amazon Web Services. (s. f.). Apply a scaling policy. https://docs.aws.amazon.com/sagemaker/latest/dg/endpoint-auto-scaling-add-code-apply.html','Amazon Web Services. (2026, 30 de noviembre). Amazon SageMaker, US East (N. Virginia) [Catálogo de precios]. https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonSageMaker/current/us-east-1/index.json','Scikit-learn developers. (s. f.). IsolationForest. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html']:
 b.para(s,8.4,'D',muted,5)
b.end()
s=Book('EP3_Presentacion_Equipo_Fernandez_Vera_Gutierrez.pdf',(840,473))
def slide(k,title):s.page(k,title)
def stat(x,y,num,label):
 s.txt(x,y,num,34,'S',green);s.txt(x,y-25,label,12,'B')
def cards(items):
 top=s.y;gap=12;w=(s.width-gap*(len(items)-1))/len(items)
 for i,(head,body) in enumerate(items):
  x=s.pad+i*(w+gap);s.box(x,top-104,w,104,pale)
  s.txt(x+13,top-26,head,14,'B',green)
  p=Paragraph(escape(body),ParagraphStyle('slide-card',fontName='D',fontSize=12,leading=17,textColor=HexColor(ink)))
  _,h=p.wrap(w-26,200);p.drawOn(s.c,x+13,top-38-h)
 s.y=top-124
slide('01  /  El problema','¿Qué motor conviene inspeccionar primero?')
s.para('Mantenimiento predictivo para motores y correas de tres plantas forestales',18,'D',muted,20)
cards([('Entrada','Cuatro lecturas consecutivas de vibración y temperatura por sensor.'),('Decisión','Una ventana anómala abre una revisión técnica. Mantenimiento decide si interviene.')])
s.para(names,15,'B',ink,4);s.para('Docente '+teacher+'  ·  Arquitectura de Sistemas de Inteligencia Artificial',12)
slide('02  /  Arquitectura y despliegue','La detección continúa durante un corte')
cards([('En planta','Edge calcula tres variables, evalúa el modelo y guarda cada ventana en SQLite.'),('Servicio central','FastAPI recibe el ID. SageMaker es el destino configurado para inferencia cloud.'),('Después del commit','RabbitMQ entrega el resultado al consumidor. Un ID único controla los reintentos.')])
s.para('El dashboard recupera la decisión confirmada. Un reenvío conserva el ID y obtiene la respuesta original.',16)
s.para('Laboratorio verificado con predictor local. Producción AWS pendiente de comprobación en la cuenta Academy.',12,'D',muted)
slide('03  /  Modelo y decisión','80 de 118 anomalías detectadas')
stat(45,282,'72,73 %','Precisión');stat(302,282,'67,80 %','Recall');stat(563,282,'70,18 %','F1')
s.y=223;s.para('Prueba temporal con 720 ventanas sintéticas: 30 falsas alarmas y 38 anomalías omitidas.',16)
s.para('El umbral se eligió en validación. Las bandas históricas ayudan al operador a decidir qué medición comprobar en el equipo.',15)
s.para('Isolation Forest · 80 árboles · 1.680 ventanas normales de entrenamiento',12,'D',muted)
slide('04  /  Demostración en vivo','Seguir un mismo ID desde la API al dashboard')
s.c.drawImage(str(R/'evidencia/dashboard-local.png'),40,76,425,282)
s.txt(41,56,'Captura de la ejecución local.',9,'D',muted)
for j,(h,d) in enumerate([('1. Enviar una ventana','POST desde Swagger o curl.'),('2. Interpretar la decisión','Comparar la ventana normal con 8/10 mm/s y 78 °C.'),('3. Verificar la recepción','Buscar el ID en historial y recepciones. Reenviar con el mismo ID.')]):
 y=336-94*j;s.txt(490,y,h,16,'B',green)
 p=Paragraph(d,ParagraphStyle('demo',fontName='D',fontSize=13,leading=19));_,ph=p.wrap(300,80);p.drawOn(s.c,490,y-12-ph)
slide('05  /  Rendimiento y costo','Qué medimos y cómo dimensionar AWS')
stat(45,282,'91 ms','p95 local');stat(294,282,'289,5/s','Throughput');stat(555,282,'0 / 5.751','Errores HTTP')
s.y=222;s.para('Locust, ocho usuarios y 20 segundos. El p99 alcanzó 240 ms. El siguiente ensayo debe incluir red, endpoint y carga sostenida a 180 y 360 ventanas/s.',15)
s.para('Una ml.m5.large a USD 0,115/h representa USD 82,80 por 30 días de hosting. El servidor web, discos, red y registros se presupuestan por separado.',14,'D',muted)
slide('06  /  Cierre','Qué respalda una decisión de mantenimiento')
cards([('Verificado','15 pruebas funcionales. Cinco IDs únicos recibidos por RabbitMQ tras diez envíos. Recuperación Edge tras un corte.'),('Para operar en planta','Validar con fallas etiquetadas, medir falsas alarmas por turno y revisar los 38 episodios omitidos.')])
s.para('Antes de acreditar el despliegue: mostrar el endpoint InService, invocar desde la aplicación y contrastar el mismo intervalo en CloudWatch.',16)
s.para('Decisión final: revisión por mantenimiento, con trazabilidad hasta la versión del modelo.',13,'B',green)
s.end()
