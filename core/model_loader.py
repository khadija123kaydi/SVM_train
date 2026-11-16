import json
import joblib
import streamlit as st
import svm_ids  # noqa: F401  (nécessaire pour recharger WeightedSVC)
from core.config import MODELS_DIR, MODEL_FILES


@st.cache_resource
def load_model(display_name: str):
    return joblib.load(MODELS_DIR / MODEL_FILES[display_name])


@st.cache_data
def load_feature_columns():
    with open(MODELS_DIR / "feature_columns.json") as f:
        return json.load(f)