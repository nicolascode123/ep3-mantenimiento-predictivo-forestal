"""Carga HTTP con IDs nuevos; cada cliente reutiliza su conexión."""
import concurrent.futures,os,time,uuid,json,sys
import numpy as np,httpx
n=int(sys.argv[1]);clientes=int(sys.argv[2]);url=os.environ["API_URL"].rstrip("/")
def correr(count):
    obs=[]
    with httpx.Client(base_url=url,trust_env=False,headers={"X-API-Key":os.environ["API_TOKEN"]},timeout=20) as c:
        for _ in range(count):
            inicio=time.perf_counter()
            try:
                r=c.post("/v1/predicciones",json=dict(event_id=str(uuid.uuid4()),sensor="MOTOR-07",
                         planta="P1",vib_mean=3.6,vib_max=4,temp_mean=57))
                ok=r.status_code==200 and "version" in r.json()
            except httpx.RequestError:ok=False
            obs.append(((time.perf_counter()-inicio)*1000,ok))
    return obs
inicio=time.perf_counter()
with concurrent.futures.ThreadPoolExecutor(clientes) as pool:
    obs=sum(pool.map(correr,[n//clientes+(i<n%clientes) for i in range(clientes)]),[])
dt=time.perf_counter()-inicio
p=np.percentile([x for x,ok in obs],[50,95,99])
print(json.dumps(dict(solicitudes=n,clientes=clientes,duracion_s=dt,p50_ms=p[0],p95_ms=p[1],
                      p99_ms=p[2],throughput=n/dt,errores=sum(not ok for _,ok in obs)),indent=2))
