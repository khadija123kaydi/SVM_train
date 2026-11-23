from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "models"
ASSETS_DIR = ROOT / "assets"
DATA_DIR = ROOT / "data"

# --- Identity (edit freely) ---
APP_TITLE = "Network Intrusion Prevention"
UNIVERSITY = "Cadi Ayyad University"
AUTHOR = "Network Intrusion Prevention"
YEAR = "2026-2027"
LOGO_CANDIDATES = [ASSETS_DIR / n for n in ("UCA.png", "logo_universite.png", "logo.png")]
APP_SUBTITLE = "Academic cybersecurity project"
LOGO_WIDTH =170

# Performances de référence du modèle sur NSL-KDD (KDDTest+), en %
MODEL_ACCURACY = 83
MODEL_PRECISION = 77
MODEL_RECALL = 99

# --- Model: a single model, loaded automatically ---
MODEL_FILE = "ids_manual_svm.joblib"
THRESHOLD = 0.0                      # fixed internal decision threshold
COST_FN, COST_FP = 10, 1

# --- Shown on the "About the project" tab only (keep in sync with MODEL_FILE) ---
REFERENCE = {
    "hyperparameters": "C = 80.89 · gamma = 0.0774 · 110 selected features · attack weight = 3.63",
    "metrics": [("Attack recall", "0.719"), ("Precision", "0.966"), ("Accuracy", "0.826"),
                ("Missed attacks (FN)", "3,605"), ("False alarms (FP)", "325")],
}

COLUMNS = [
    'duration', 'protocol_type', 'service', 'flag',
    'src_bytes', 'dst_bytes', 'land', 'wrong_fragment', 'urgent',
    'hot', 'num_failed_logins', 'logged_in', 'num_compromised',
    'root_shell', 'su_attempted', 'num_root', 'num_file_creations',
    'num_shells', 'num_access_files', 'num_outbound_cmds',
    'is_host_login', 'is_guest_login', 'count', 'srv_count',
    'serror_rate', 'srv_serror_rate', 'rerror_rate', 'srv_rerror_rate',
    'same_srv_rate', 'diff_srv_rate', 'srv_diff_host_rate',
    'dst_host_count', 'dst_host_srv_count', 'dst_host_same_srv_rate',
    'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
    'dst_host_srv_diff_host_rate', 'dst_host_serror_rate',
    'dst_host_srv_serror_rate', 'dst_host_rerror_rate',
    'dst_host_srv_rerror_rate', 'label', 'difficulty'
]
FEATURES = COLUMNS[:41]
CATEGORICAL = ['protocol_type', 'service', 'flag']
NUMERIC = [c for c in FEATURES if c not in CATEGORICAL]