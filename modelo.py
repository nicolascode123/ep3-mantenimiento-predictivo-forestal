"""Contrato de una ventana de cuatro lecturas del mismo sensor."""
from pathlib import Path
from typing import Annotated
import numpy as np
import joblib
from pydantic import BaseModel, Field, ConfigDict, model_validator

ROOT = Path(__file__).resolve().parent
FEATURES = ["vib_mean", "vib_max", "temp_mean"]
Positive = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]

class Ventana(BaseModel):
    model_config = ConfigDict(extra="forbid")
    vib_mean: Positive
    vib_max: Positive
    temp_mean: float = Field(ge=-40, le=200, allow_inf_nan=False)

    @model_validator(mode="after")
    def validar_maximo(self):
        if not self.vib_mean <= self.vib_max <= 4 * self.vib_mean:
            raise ValueError("Media y máximo incompatibles con cuatro lecturas no negativas")
        return self

def cargar():
    return joblib.load(ROOT / "modelo.joblib")

def predecir(modelo, ventana):
    fila = np.array([[getattr(ventana, f) for f in FEATURES]])
    score = float(modelo["bosque"].decision_function(fila)[0])
    fuera = [f for i,f in enumerate(FEATURES)
             if not modelo["p01"][i] <= fila[0,i] <= modelo["p99"][i]]
    return dict(anomalia=score < 0, margen=round(score, 6), fuera_de_banda=fuera,
                version=modelo["version"], accion="Revisar equipo" if score < 0 else "Continuar seguimiento")
