import json, joblib
import svm_ids  # noqa: F401
from core.config import MODELS_DIR, DATA_DIR
from core.preprocessing import read_flow_file, prepare, get_labels
from core.metrics import evaluate

feature_cols = json.load(open(MODELS_DIR / "feature_columns.json"))
df = read_flow_file(DATA_DIR / "KDDTest+.txt")
X, y = prepare(df, feature_cols), get_labels(df)
print("X :", X.shape)
for f in ("ids_manual_svm.joblib", "ids_csbo_svm.joblib"):
    m = joblib.load(MODELS_DIR / f)
    print(f, evaluate(y, m.predict(X)))