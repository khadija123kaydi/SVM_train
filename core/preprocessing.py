import pandas as pd
from core.config import COLUMNS, FEATURES, CATEGORICAL, NUMERIC


def read_flow_file(file) -> pd.DataFrame:
    """Lit un CSV au format NSL-KDD (41, 42 ou 43 colonnes, avec ou sans en-tête)."""
    df = pd.read_csv(file, header=None)
    if str(df.iloc[0, 0]).strip().lower() == "duration":     # ligne d'en-tête
        df.columns = [str(c).strip() for c in df.iloc[0]]
        df = df.iloc[1:].reset_index(drop=True)
    else:
        n = df.shape[1]
        if n not in (41, 42, 43):
            raise ValueError(f"Format non reconnu : {n} colonnes (attendu : 41, 42 ou 43).")
        df.columns = COLUMNS[:n]
    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        raise ValueError(f"Colonnes manquantes : {', '.join(missing[:5])}...")
    for c in NUMERIC:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    bad = int(df[NUMERIC].isna().any(axis=1).sum())
    if bad:
        raise ValueError(f"{bad} ligne(s) contiennent des valeurs manquantes ou non numériques.")
    return df


def prepare(df: pd.DataFrame, feature_cols: list) -> "np.ndarray":
    """Reproduit exactement le prétraitement de l'entraînement (one-hot + ordre des colonnes)."""
    X = pd.get_dummies(df[FEATURES], columns=CATEGORICAL)
    return X.reindex(columns=feature_cols, fill_value=0).values.astype(float)


def get_labels(df: pd.DataFrame):
    """0 = normal, 1 = attaque (None si le fichier n'a pas de label)."""
    if "label" not in df.columns:
        return None
    return (df["label"].astype(str).str.strip() != "normal").astype(int).values