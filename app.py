import streamlit as st
from core.ui import setup_page
from core.config import MODEL_FILES
from core.model_loader import load_model

setup_page("Network Intrusion Detection",
           "Classify network connection records as normal traffic or attack")

model_name = st.session_state.get("model_name", list(MODEL_FILES)[0])
try:
    load_model(model_name)
    st.success(f"Classifier ready · active model: **{model_name}**")
except Exception as e:
    st.error(f"The model could not be loaded: {e}")

st.markdown("### Get started")
steps = [("1 · Provide records", "Upload a file, paste records, fill in a form or pick a ready-made scenario."),
         ("2 · Run the analysis", "Each record receives a verdict and a confidence score."),
         ("3 · Review and export", "Browse alerts, adjust the threshold, download the results.")]
for col, (title, text) in zip(st.columns(3), steps):
    col.markdown(f'<div class="card"><b>{title}</b><br>{text}</div>', unsafe_allow_html=True)

st.write("")
st.page_link("pages/1_Test_the_model.py", label="Open the testing workspace", icon="🧪")

st.markdown("### Input format")
st.write("Each record describes one network connection with the 41 standard NSL-KDD fields "
         "(protocol, service, flag, byte counts, error rates…). A CSV template is available "
         "in the testing workspace.")
st.caption("This tool classifies pre-computed connection records. It does not read raw "
           "packet captures.")