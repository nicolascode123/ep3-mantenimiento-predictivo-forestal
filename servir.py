from fastapi import FastAPI
from modelo import Ventana, cargar, predecir

app=FastAPI(title="Predictor forestal")
modelo=cargar()

@app.get("/ping")
def ping():
    return {"version":modelo["version"]}

@app.post("/invocations")
def invoke(v:Ventana):
    return predecir(modelo,v)
