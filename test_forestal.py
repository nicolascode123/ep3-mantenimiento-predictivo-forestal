import os,tempfile,unittest,uuid,json
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
tmp=tempfile.TemporaryDirectory()
os.environ.update(DB_PATH=str(Path(tmp.name)/"test.db"),API_TOKEN="clave-exclusiva-de-prueba-local",RATE_LIMIT="99999")
os.environ.pop("SM_ENDPOINT",None)
import api,servir
from modelo import Ventana
from pydantic import ValidationError
client=TestClient(api.app)
headers={"X-API-Key":api.TOKEN}
def payload():
    return dict(event_id=str(uuid.uuid4()),sensor="M-1",planta="P1",vib_mean=3.6,vib_max=4,temp_mean=57)
def post(p):return client.post("/v1/predicciones",json=p,headers=headers)
class Contratos(unittest.TestCase):
    def test_01_cuatro_muestras(self):
        with self.assertRaises(ValidationError):Ventana(vib_mean=1,vib_max=5,temp_mean=10)
    def test_02_maximo_menor_media(self):self.assertEqual(post(dict(payload(),vib_max=1)).status_code,422)
    def test_03_temperatura(self):self.assertEqual(post(dict(payload(),temp_mean=201)).status_code,422)
    def test_04_planta(self):self.assertEqual(post(dict(payload(),planta="P9")).status_code,422)
    def test_05_autenticacion(self):self.assertEqual(client.get("/v1/resultados").status_code,401)
    def test_06_normal(self):self.assertFalse(post(payload()).json()["anomalia"])
    def test_07_anomalia(self):self.assertTrue(post(dict(payload(),vib_mean=12,vib_max=14)).json()["anomalia"])
    def test_08_reintento(self):
        p=payload(); self.assertEqual(post(p).json(),post(p).json())
        with api.conexion() as c:self.assertEqual(c.execute("select count(*) from eventos where id=?",(p["event_id"],)).fetchone()[0],1)
    def test_09_conflicto(self):
        p=payload();post(p);self.assertEqual(post(dict(p,temp_mean=65)).status_code,409)
    def test_10_historial(self):
        p=payload();post(p);self.assertEqual(client.get("/v1/resultados",headers=headers).json()[0]["event_id"],p["event_id"])
    def test_11_cuota(self):
        with patch.dict(os.environ,{"RATE_LIMIT":"0"}):self.assertEqual(post(payload()).status_code,429)
    def test_12_contrato_sagemaker(self):
        c=TestClient(servir.app);self.assertEqual(c.get("/ping").status_code,200)
        self.assertEqual(c.post("/invocations",json=dict(vib_mean=3.6,vib_max=4,temp_mean=57)).json()["accion"],"Continuar seguimiento")
    def test_13_outbox(self):
        p=payload();post(p)
        with api.conexion() as c:self.assertEqual(c.execute("select enviado from eventos where id=?",(p["event_id"],)).fetchone()[0],0)
    def test_14_openapi(self):self.assertIn("/v1/predicciones",client.get("/openapi.json").json()["paths"])
    def test_15_fallo_predictor(self):
        from unittest.mock import Mock
        sm=Mock();sm.invoke_endpoint.side_effect=TimeoutError()
        with patch.object(api,"ENDPOINT","ensayo"),patch.object(api,"sm",sm,create=True):
            self.assertEqual(post(payload()).status_code,503)
