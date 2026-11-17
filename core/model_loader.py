import json
import joblib
import streamlit as st
import svm_ids  # noqa: F401  (required to unpickle WeightedSVC)
from core.config import MODELS_DIR, MODEL_FILE


@st.cache_resource
def load_model():
    return joblib.load(MODELS_DIR / MODEL_FILE)


@st.cache_data
def load_feature_columns():
    with open(MODELS_DIR / "feature_columns.json") as f:
        return json.load(f)