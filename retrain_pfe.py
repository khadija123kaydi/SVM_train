import sys, json, time, joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, StandardScaler, FunctionTransformer
from sklearn.feature_selection import SelectKBest, chi2
from sklearn.metrics import confusion_matrix
from svm_ids import WeightedSVC

TRAIN, TEST, VARIANT = sys.argv[1], sys.argv[2], sys.argv[3]   # minmax ou std_abs
columns = ['duration','protocol_type','service','flag','src_bytes','dst_bytes','land',
 'wrong_fragment','urgent','hot','num_failed_logins','logged_in','num_compromised',
 'root_shell','su_attempted','num_root','num_file_creations','num_shells',
 'num_access_files','num_outbound_cmds','is_host_login','is_guest_login','count',
 'srv_count','serror_rate','srv_serror_rate','rerror_rate','srv_rerror_rate',
 'same_srv_rate','diff_srv_rate','srv_diff_host_rate','dst_host_count',
 'dst_host_srv_count','dst_host_same_srv_rate','dst_host_diff_srv_rate',
 'dst_host_same_src_port_rate','dst_host_srv_diff_host_rate','dst_host_serror_rate',
 'dst_host_srv_serror_rate','dst_host_rerror_rate','dst_host_srv_rerror_rate',
 'label','difficulty']

feature_cols = json.load(open("models/feature_columns.json"))

def load(path):
    d = pd.read_csv(path, header=None, names=columns)
    X = pd.get_dummies(d.drop(columns=['label','difficulty']),
                       columns=['protocol_type','service','flag'])
    X = X.reindex(columns=feature_cols, fill_value=0).values.astype(float)
    return X, (d.label != 'normal').astype(int).values

Xtr, ytr = load(TRAIN)
Xte, yte = load(TEST)

svm = WeightedSVC(C=80.893921, gamma=0.077437, attack_weight=3.6348,
                  cache_size=2000, random_state=42)
if VARIANT == "minmax":
    steps = [("scale", MinMaxScaler()), ("select", SelectKBest(chi2, k=110)), ("svm", svm)]
else:
    steps = [("scale", StandardScaler()), ("abs", FunctionTransformer(np.abs)),
             ("select", SelectKBest(chi2, k=110)), ("svm", svm)]
model = Pipeline(steps)

t = time.time()
model.fit(Xtr, ytr)
print(f"Entrainement termine en {(time.time()-t)/60:.1f} min", flush=True)

scores = model.decision_function(Xte)
def show(label, thr):
    p = (scores > thr).astype(int)
    tn, fp, fn, tp = confusion_matrix(yte, p, labels=[0, 1]).ravel()
    print(f"{label} thr={thr:7.3f}: recall={tp/(tp+fn):.3f} precision={tp/(tp+fp):.3f} "
          f"accuracy={(tp+tn)/len(yte):.3f} FN={fn} FP={fp}")

for thr in [0, -1, -2, -3, -3.17]:
    show("  ", thr)
show("recall 0.99 ->", np.quantile(scores[yte == 1], 0.01))

joblib.dump(model, f"models/ids_pfe_{VARIANT}.joblib")
print("Modele sauvegarde : models/ids_pfe_%s.joblib" % VARIANT)