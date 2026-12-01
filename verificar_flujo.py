"""Ejecutar contra la URL autorizada con broker y ambos workers activos."""
import json, os, time, uuid
from urllib.request import Request, urlopen
base=os.environ["API_URL"].rstrip("/")
headers={"X-API-Key":os.environ["API_TOKEN"],"Content-Type":"application/json"}
def llamar(path, data=None):
    with urlopen(Request(base+path,headers=headers,data=json.dumps(data).encode() if data else None),timeout=15) as r:
        return json.load(r)
e=dict(event_id=str(uuid.uuid4()),planta="P1",sensor="MOTOR-07",vib_mean=8,vib_max=10,temp_mean=78)
salud=llamar("/salud")
if os.getenv("EXIGIR_AWS")=="1" and salud["backend"]!="sagemaker":
    raise RuntimeError("La API apunta al modelo local")
r=llamar("/v1/predicciones",e)
assert r["event_id"]==e["event_id"] and r["anomalia"]
assert llamar("/v1/predicciones",e)==r
for _ in range(40):
    if e["event_id"] in llamar("/v1/recepciones"):
        print(json.dumps(dict(backend=salud["backend"],resultado=r,recepcion=True),indent=2));break
    time.sleep(.5)
else:raise RuntimeError("Sin confirmación AMQP dentro del plazo")
