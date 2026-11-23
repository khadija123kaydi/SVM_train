import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from core.config import FEATURES, THRESHOLD
from core.model_loader import load_model, load_feature_columns
from core.preprocessing import prepare
from core.theme import PALETTE
from core.ui import show_plot, show_df, section
from core.config import FEATURES, THRESHOLD, MODEL_ACCURACY, MODEL_PRECISION, MODEL_RECALL

STATE = "analysis"
CHUNK = 2000


def run_analysis(df, source):
    with st.status("Analysis in progress", expanded=True) as status:
        try:
            st.write("Validating records…")
            missing = [c for c in FEATURES if c not in df.columns]
            if df.empty or missing:
                raise ValueError("The data is empty or incomplete.")
            st.write("Processing features…")
            X = prepare(df, load_feature_columns())
            st.write("Predicting…")
            model = load_model()
            bar = st.progress(0.0)
            parts = []
            for i in range(0, len(X), CHUNK):
                parts.append(model.decision_function(X[i:i + CHUNK]))
                bar.progress(min((i + CHUNK) / len(X), 1.0))
        except Exception as e:
            status.update(label="Analysis failed", state="error")
            st.error(str(e))
            return
        status.update(label="Analysis complete", state="complete", expanded=False)
    st.session_state[STATE] = {"df": df.reset_index(drop=True),
                               "scores": np.concatenate(parts), "source": source}


def _confidence(margin):
    return pd.cut(np.asarray(margin), [-np.inf, 0.5, 1.0, np.inf],
                  labels=["Low", "Medium", "High"]).astype(str)


def _kpi(col, label, value, accent=False): #-- affiche  carte qui contient resultat d'analyse 
    cls = "kpi kpi-accent" if accent else "kpi"
    col.markdown(f'<div class="{cls}"><div class="kpi-label">{label}</div>'
                 f'<div class="kpi-value">{value}</div></div>', unsafe_allow_html=True)


def render_results():
    section(3, "Results")
    res = st.session_state.get(STATE)
    if res is None:
        st.markdown('<div class="empty"><b>No analysis yet</b>Choose an input method, '
                    'provide data and click "Run analysis".</div>', unsafe_allow_html=True)
        return

    st.caption(f"Source: {res['source']}")
    df, scores = res["df"].copy(), res["scores"]
    df["score"] = np.round(scores, 3)
    df["prediction"] = np.where(scores > THRESHOLD, "Attack", "Normal")
    df["confidence"] = _confidence(np.abs(scores - THRESHOLD))

    n = len(df)
    a = int((df["prediction"] == "Attack").sum())
    fmt = lambda v: f"{v:,}".replace(",", " ")
    k = st.columns(4)
    _kpi(k[0], "Total analysed", fmt(n))
    _kpi(k[1], "Normal", fmt(n - a))
    _kpi(k[2], "Attacks", fmt(a), accent=True)
    _kpi(k[3], "Alert rate", f"{100 * a / n:.1f} %")
    st.write("")

    # --- Performances du modèle ---
    perf = {"Metric": ["Accuracy", "Precision (attacks)", "Recall (attacks)"],
            "performance": [f"{MODEL_ACCURACY} %", f"{MODEL_PRECISION} %",
                                       f"{MODEL_RECALL} %"]}
    if "label" in df.columns:
        y_true = df["label"].astype(str).str.strip().str.lower().ne("normal")
        y_pred = df["prediction"].eq("Attack")
        tp = int((y_true & y_pred).sum())
        tn = int((~y_true & ~y_pred).sum())
        fp = int((~y_true & y_pred).sum())
        fn = int((y_true & ~y_pred).sum())
        perf["This file"] = [
            f"{100 * (tp + tn) / n:.1f} %",
            f"{100 * tp / (tp + fp):.1f} %" if (tp + fp) else "n/a",
            f"{100 * tp / (tp + fn):.1f} %" if (tp + fn) else "n/a",
        ]
    st.markdown("**Model performance**")
    show_df(pd.DataFrame(perf))
    st.write("")

    left, right = st.columns([1, 2], gap="large")
    with left:
        fig = go.Figure(go.Pie(labels=["Normal", "Attack"], values=[n - a, a], hole=0.62,
                               sort=False, textinfo="percent",
                               marker=dict(colors=[PALETTE["grey"], PALETTE["accent"]])))
        fig.update_layout(title=dict(text="Distribution", font=dict(size=14)), height=330,
                          margin=dict(t=40, b=10, l=10, r=10), paper_bgcolor="rgba(0,0,0,0)",
                          font=dict(color=PALETTE["text"]),
                          legend=dict(orientation="h", y=-0.05, x=0.5, xanchor="center"))
        show_plot(fig)

    with right:
        st.markdown("**Alerts**")
        alerts = df[df["prediction"] == "Attack"].sort_values("score", ascending=False)
        if alerts.empty:
            st.success("No attack detected in this data.")
        else:
            f1, f2 = st.columns(2)
            protos = sorted(alerts["protocol_type"].unique())
            sel_p = f1.multiselect("Protocol", protos, default=protos, key="flt_proto")
            sel_c = f2.multiselect("Confidence", ["High", "Medium", "Low"],
                                   default=["High", "Medium", "Low"], key="flt_conf")
            view = alerts[alerts["protocol_type"].isin(sel_p) & alerts["confidence"].isin(sel_c)].copy()
            view.insert(0, "#", view.index + 1)
            names = {"#": "#", "protocol_type": "Protocol", "service": "Service", "flag": "Flag",
                     "src_bytes": "Bytes sent", "dst_bytes": "Bytes received",
                     "confidence": "Confidence"}
            if "label" in view.columns:
                names["label"] = "Label"
            out = view[list(names)].rename(columns=names)
            st.caption(f"{len(out)} of {len(alerts)} alert(s) · click a column header to sort")
            show_df(out)
            d1, d2 = st.columns(2)
            d1.download_button("Download alerts (CSV)", out.to_csv(index=False).encode(),
                               file_name="alerts.csv", mime="text/csv", key="dl_alerts")
            d2.download_button("Download all results (CSV)", df.to_csv(index=False).encode(),
                               file_name="results.csv", mime="text/csv", key="dl_all")