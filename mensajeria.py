"""Cola AMQP durable. El publicador confirma y el consumidor hace ACK tras commit."""
import json, os, sqlite3, time, sys, logging
import pika

logging.basicConfig(level=logging.INFO)
DB=os.getenv("DB_PATH","estado.db")
def consume(ch,method,props,body):
    e=json.loads(body)
    with sqlite3.connect(DB,timeout=10) as db:
        db.execute("insert or ignore into bandeja(id,evento) values(?,?)",(e["event_id"],body))
    ch.basic_ack(method.delivery_tag)
    logging.info("recibido %s",e["event_id"])

def run():
    conn=pika.BlockingConnection(pika.URLParameters(os.environ["AMQP_URL"]))
    try:
        ch=conn.channel()
        ch.queue_declare(queue="predicciones",durable=True)
        if sys.argv[1]=="consumir":
            ch.basic_qos(prefetch_count=10)
            ch.basic_consume("predicciones",consume)
            ch.start_consuming()
        else:
            ch.confirm_delivery()
            while True:
                with sqlite3.connect(DB,timeout=10) as db:
                    rows=db.execute("select id,resultado from eventos where enviado=0 order by rowid limit 50").fetchall()
                for ident,body in rows:
                    ch.basic_publish("","predicciones",body,mandatory=True,properties=pika.BasicProperties(delivery_mode=2,message_id=ident))
                    with sqlite3.connect(DB,timeout=10) as db:
                        db.execute("update eventos set enviado=1 where id=?",(ident,))
                conn.process_data_events(time_limit=.2)
    finally:
        if conn.is_open: conn.close()
while True:
    try: run()
    except (pika.exceptions.AMQPError,sqlite3.OperationalError,OSError) as exc:
        logging.warning("Reintento en 3 s (%s)",type(exc).__name__);time.sleep(3)
