"""Registrar una ventana aun sin red y reproducir el lote tras reconectar."""
import argparse, os, json, sqlite3
from urllib.request import Request,urlopen
from urllib.error import URLError
from uuid import uuid4
from modelo import cargar, predecir, Ventana
p=argparse.ArgumentParser()
p.add_argument("operacion",choices=["registrar","sincronizar"])
p.add_argument("--lecturas",help='Cuatro pares [[mm/s,°C],...]')
p.add_argument("--planta",default="P1",choices=["P1","P2","P3"]);p.add_argument("--sensor",default="MOTOR-07")
a=p.parse_args()
db=sqlite3.connect(os.getenv("EDGE_DB","edge.db"))
db.execute("create table if not exists pendientes(id text primary key, cuerpo text)")
if a.operacion=="registrar":
    import numpy as np,re
    raw=np.asarray(json.loads(a.lecturas),dtype=float)
    if raw.shape!=(4,2) or not np.isfinite(raw).all() or not ((raw[:,0]>=0)&(raw[:,0]<=100)&(raw[:,1]>=-40)&(raw[:,1]<=200)).all():
        p.error("Se requieren cuatro pares dentro de los límites del laboratorio")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}",a.sensor):p.error("Sensor inválido")
    v=Ventana(vib_mean=raw[:,0].mean(),vib_max=raw[:,0].max(),temp_mean=raw[:,1].mean())
    ident=str(uuid4()); payload=dict(**v.model_dump(),event_id=ident,planta=a.planta,sensor=a.sensor)
    with db: db.execute("insert into pendientes values(?,?)",(ident,json.dumps(payload)))
    print(json.dumps(dict(event_id=ident,**predecir(cargar(),v)),ensure_ascii=False))
else:
    for ident,body in db.execute("select id,cuerpo from pendientes order by rowid").fetchall():
        req=Request(os.environ["API_URL"].rstrip("/")+"/v1/predicciones",data=body.encode(),
                    headers={"Content-Type":"application/json","X-API-Key":os.environ["API_TOKEN"]})
        try:
            with urlopen(req,timeout=15) as res: ack=json.load(res)
        except URLError as exc:
            print("Evento conservado",ident,type(exc).__name__);break
        if ack.get("event_id")!=ident:raise ValueError("ACK no corresponde al evento")
        with db:db.execute("delete from pendientes where id=?",(ident,))
