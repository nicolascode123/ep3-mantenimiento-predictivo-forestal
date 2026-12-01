import os, uuid
from locust import HttpUser,task,constant
class Operador(HttpUser):
    wait_time=constant(0)
    @task
    def evaluar(self):
        self.client.post("/v1/predicciones",headers={"X-API-Key":os.environ["API_TOKEN"]},
                         json=dict(event_id=str(uuid.uuid4()),planta="P1",sensor="MOTOR-07",
                                   vib_mean=3.6,vib_max=4,temp_mean=57))
