import json, os, secrets, sqlite3, time
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader
from pydantic import Field
from modelo import ROOT, Ventana, cargar, predecir

class Evento(Ventana):
    event_id: UUID
    planta: Literal["P1","P2","P3"]
    sensor: str = Field(pattern=r"^[A-Za-z0-9_-]{1,32}$")

DB=os.getenv("DB_PATH","estado.db")
TOKEN=os.environ["API_TOKEN"]
if len(TOKEN)<24: raise RuntimeError("API_TOKEN requiere al menos 24 caracteres")
ENDPOINT=os.getenv("SM_ENDPOINT")
if ENDPOINT:
    import boto3
    sm=boto3.client("sagemaker-runtime")
else:
    modelo=cargar()

@contextmanager
def conexion():
    conn=sqlite3.connect(DB,timeout=15)
    try:
        with conn: yield conn
    finally: conn.close()

with conexion() as c:
    c.execute("pragma journal_mode=WAL")
    c.executescript("""
    create table if not exists eventos(id text primary key, entrada text, resultado text, enviado integer default 0);
    create table if not exists bandeja(id text primary key, evento text);
    create table if not exists cuota(minuto integer primary key, n integer);
    """)
app=FastAPI(title="Mantenimiento forestal",version="1.0")
header=APIKeyHeader(name="X-API-Key",auto_error=False)

def acceso(key:Annotated[str|None,Depends(header)]):
    if not secrets.compare_digest((key or "").encode(),TOKEN.encode()): raise HTTPException(401,"Clave inválida")
    minuto=int(time.time()//60)
    with conexion() as c:
        c.execute("delete from cuota where minuto < ?",(minuto,))
        c.execute("insert into cuota values(?,1) on conflict(minuto) do update set n=n+1",(minuto,))
        usados=c.execute("select n from cuota where minuto=?",(minuto,)).fetchone()[0]
    if usados>int(os.getenv("RATE_LIMIT","600")): raise HTTPException(429,"Cuota por minuto agotada")
auth=[Depends(acceso)]

@app.get("/",include_in_schema=False)
def dashboard(): return FileResponse(ROOT/"dashboard.html")

@app.get("/salud")
def salud(): return {"api":"activa","backend":"sagemaker" if ENDPOINT else "local"}

def existente(row,entrada):
    if row[0]!=entrada: raise HTTPException(409,"Identificador reutilizado con otro contenido")
    return json.loads(row[1])

@app.post("/v1/predicciones",dependencies=auth)
def inferir(e:Evento):
    entrada=json.dumps(e.model_dump(mode="json"),sort_keys=True)
    ident=str(e.event_id)
    with conexion() as c:
        row=c.execute("select entrada,resultado from eventos where id=?",(ident,)).fetchone()
    if row: return existente(row,entrada)
    v=Ventana(**e.model_dump(include=set(Ventana.model_fields)))
    if ENDPOINT:
        try:
            data=sm.invoke_endpoint(EndpointName=ENDPOINT,ContentType="application/json",Body=v.model_dump_json().encode())
            result=json.loads(data["Body"].read())
        except Exception as exc:
            raise HTTPException(503,"Predictor temporalmente indisponible") from exc
    else: result=predecir(modelo,v)
    result.update(event_id=ident,planta=e.planta,sensor=e.sensor)
    with conexion() as c:
        c.execute("insert or ignore into eventos(id,entrada,resultado) values(?,?,?)",(ident,entrada,json.dumps(result)))
        row=c.execute("select entrada,resultado from eventos where id=?",(ident,)).fetchone()
    return existente(row,entrada)

@app.get("/v1/resultados",dependencies=auth)
def listar():
    with conexion() as c:
        return [json.loads(r[0]) for r in c.execute("select resultado from eventos order by rowid desc limit 30")]

@app.get("/v1/recepciones",dependencies=auth)
def recibidos():
    with conexion() as c:
        return [r[0] for r in c.execute("select id from bandeja order by rowid desc limit 30")]
