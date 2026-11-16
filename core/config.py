from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT / "models"
ASSETS_DIR = ROOT / "assets"
DATA_DIR = ROOT / "data"

APP_NAME = "IDS-SVM"
APP_SUBTITLE = "Network intrusion detection"
AUTHOR = "Prénom NOM"            # à personnaliser
SUPERVISOR = "Pr. Prénom NOM"    # à personnaliser
YEAR = "2026-2027"

LOGO_LEFT = ASSETS_DIR / "UCA1.png"
LOGO_RIGHT = ASSETS_DIR / "logo_laboratoire.png"
LOGO_SIDEBAR = ASSETS_DIR / "logo_sidebar.png"

MODEL_FILES = {
    "SVM – manual hyperparameters": "ids_manual_svm.joblib",
    "SVM – CSBO optimisation": "ids_csbo_svm.joblib",
}
COST_FN, COST_FP = 10, 1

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