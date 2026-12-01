"""Simulación reproducible de ventanas disjuntas, ordenadas por sensor."""
import csv, json
import numpy as np
import joblib
from sklearn.ensemble import IsolationForest
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
from modelo import ROOT, FEATURES

def main():
    rng = np.random.default_rng(42)
    rows = []
    for tick in range(240):
        for sensor in range(12):
            split = "entrenamiento" if tick < 140 else "validacion" if tick < 180 else "prueba"
            fault = int(split != "entrenamiento" and rng.random() < .14)
            regime = sensor % 3
            vibration = rng.normal(3 + regime * .55 + rng.normal(0,.35), .3, 4)
            temp = rng.normal(54 + regime * 3, 2.8, 4)
            if fault:
                if rng.random() < .5:
                    vibration += rng.uniform(.8,3.8)
                else:
                    temp += rng.uniform(4,17)
            rows.append([tick,sensor,split,fault,*np.round([vibration.mean(),vibration.max(),temp.mean()],3)])
    with (ROOT/"ventanas.csv").open("w",newline="") as f:
        w=csv.writer(f); w.writerow(["ventana","sensor","particion","anomalia",*FEATURES]); w.writerows(rows)
    def data(split):
        s=[r for r in rows if r[2]==split]
        return np.array([r[4:] for r in s]), np.array([r[3] for r in s])
    train,_=data("entrenamiento"); val,yv=data("validacion"); test,yt=data("prueba")
    candidates=[]
    for c in (.01,.03,.05):
        m=IsolationForest(n_estimators=80,max_samples=256,contamination=c,random_state=42,n_jobs=1).fit(train)
        candidates.append((float(f1_score(yv,m.predict(val)==-1)),c,m))
    best,c,m=max(candidates,key=lambda t:t[0])
    joblib.dump(dict(bosque=m,p01=np.quantile(train,.01,axis=0),p99=np.quantile(train,.99,axis=0),
                     version="forestal-sim-v1"),ROOT/"modelo.joblib")
    pred=m.predict(test)==-1
    result=dict(contaminacion=c,validacion_F1={str(c):s for s,c,_ in candidates},n_train=len(train),n_val=len(val),n_test=len(test),
                accuracy=accuracy_score(yt,pred),precision=precision_score(yt,pred),recall=recall_score(yt,pred),
                f1=f1_score(yt,pred),matriz=confusion_matrix(yt,pred).tolist())
    (ROOT/"evidencia/modelo.json").write_text(json.dumps(result,indent=2))
if __name__=="__main__": main()
