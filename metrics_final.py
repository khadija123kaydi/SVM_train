import sys, json, joblib
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from core.config import COLUMNS

TEST = r"C:\Users\khadi\Documents\SVM_train\data\KDDTest+.txt"
model_path, cols_path = sys.argv[1], sys.argv[2]

model = joblib.load(model_path)
cols = json.load(open(cols_path)) if cols_path.endswith(".json") else list(joblib.load(cols_path))

te = pd.read_csv(TEST, header=None, names=COLUMNS)
y = (te["label"] != "normal").astype(int).values
X = pd.get_dummies(te.drop(columns=["label", "difficulty"]),
                   columns=["protocol_type", "service", "flag"])
X = X.reindex(columns=cols, fill_value=0).values.astype(float)
s = model.decision_function(X)

print(f"score min={s.min():.2f} max={s.max():.2f} | AUC={roc_auc_score(y, s):.4f}")
for thr in [0, -2, -3.17, -5, -8, -12, -20]:
    pred = s >= thr
    fn = int(((~pred) & (y == 1)).sum()); fp = int((pred & (y == 0)).sum())
    print(f"thr={thr:>6}: FN={fn:5d} FP={fp:5d}")

# seuil qui donne exactement FN = 119, et le FP correspondant
thr119 = np.sort(s[y == 1])[119]
fp119 = int(((s >= thr119) & (y == 0)).sum())
print(f"\nPour FN=119 : seuil={thr119:.3f} -> FP={fp119}  (rapport : FP=4815)")