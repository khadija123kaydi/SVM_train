import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.config import COST_FN, COST_FP
from core.metrics import evaluate
from core.model_loader import load_model, load_feature_columns
from core.preprocessing import prepare, get_labels
from core.ui import show_plot, show_df

BLUE, RED = "#1F4E79", "#C0392B"
COLORS = {"Normal": BLUE, "Attack": RED}
STATE = "analysis"


def run_analysis(df, source, model_name):
    model = load_model(model_name)
    X = prepare(df, load_feature_columns())
    bar = st.progress(0.0, text="Analysing…")
    out, step = [], 2000
    for i in range(0, len(X), step):
        out.append(model.decision_function(X[i:i + step]))
        bar.progress(min((i + step) / len(X), 1.0), text="Analysing…")
    bar.empty()
    st.session_state[STATE] = {"df": df.reset_index(drop=True),
                               "scores": np.concatenate(out),
                               "model": model_name, "source": source}


def _confidence(margin):
    return pd.cut(np.asarray(margin), [-np.inf, 0.5, 1.0, np.inf],
                  labels=["Low", "Medium", "High"]).astype(str)


def _render_single(df, score):
    attack = score > 0
    c1, c2 = st.columns([1, 1.2])
    with c1:
        if attack:
            st.error("**ATTACK detected**")
        else:
            st.success("**Normal traffic**")
        st.metric("Decision score", f"{score:.3f}")
        st.metric("Confidence", _confidence([abs(score)])[0])
        st.caption("Score > 0 means attack. The further from 0, the more confident the model is.")
    with c2:
        fig = go.Figure(go.Indicator(
            mode="gauge+number", value=float(score),
            title={"text": "SVM decision score"},
            gauge={"axis": {"range": [-3, 3]},
                   "bar": {"color": RED if attack else BLUE},
                   "threshold": {"line": {"color": "#444", "width": 3}, "value": 0}}))
        fig.update_layout(height=280, margin=dict(t=60, b=10))
        show_plot(fig)
    with st.expander("Submitted record"):
        st.dataframe(df.iloc[0].astype(str).to_frame("value"))


def render_results(model_name):
    if STATE not in st.session_state:
        return
    res = st.session_state[STATE]
    st.divider()
    st.subheader("Results")
    st.caption(f"Source: **{res['source']}** · model: **{res['model']}**")
    if res["model"] != model_name:
        st.warning("The active model changed since this analysis. Run it again to use the new model.")

    df, scores = res["df"].copy(), res["scores"]
    if len(df) == 1:
        _render_single(df, float(scores[0]))
        return

    with st.expander("Decision threshold (advanced)"):
        thr = st.slider("Threshold on the SVM score", -2.0, 2.0, 0.0, 0.05,
                        help="0 = standard model behaviour. A lower threshold catches more attacks "
                             "(fewer FN) but raises more false alarms (FP).")
    df["score"] = np.round(scores, 3)
    df["prediction"] = np.where(scores > thr, "Attack", "Normal")
    df["confidence"] = _confidence(np.abs(scores - thr))
    y_true = get_labels(df)

    names = ["Summary", "Alerts"] + (["Evaluation"] if y_true is not None else [])
    tabs = st.tabs(names)

    with tabs[0]:
        n, a = len(df), int((df["prediction"] == "Attack").sum())
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Records analysed", f"{n:,}")
        k2.metric("Alerts (attacks)", f"{a:,}")
        k3.metric("Normal traffic", f"{n - a:,}")
        k4.metric("Alert rate", f"{100 * a / n:.1f} %")
        g1, g2 = st.columns(2)
        with g1:
            counts = df["prediction"].value_counts().reset_index()
            counts.columns = ["prediction", "n"]
            show_plot(px.pie(counts, names="prediction", values="n", hole=0.55,
                             color="prediction", color_discrete_map=COLORS,
                             title="Prediction split"))
        with g2:
            bp = df.groupby(["protocol_type", "prediction"]).size().reset_index(name="n")
            show_plot(px.bar(bp, x="protocol_type", y="n", color="prediction", barmode="group",
                             color_discrete_map=COLORS, title="Predictions by protocol",
                             labels={"protocol_type": "Protocol", "n": "Records"}))
        fig = px.histogram(df, x="score", color="prediction", nbins=60, barmode="overlay",
                           opacity=0.75, color_discrete_map=COLORS,
                           title="Distribution of SVM scores",
                           labels={"score": "Score (distance to the decision boundary)"})
        fig.add_vline(x=thr, line_dash="dash", line_color="#444",
                      annotation_text="threshold", annotation_position="top")
        show_plot(fig)

    with tabs[1]:
        alerts = df[df["prediction"] == "Attack"]
        if alerts.empty:
            st.success("No alerts at this threshold.")
        else:
            f1, f2 = st.columns(2)
            protos = sorted(alerts["protocol_type"].unique())
            sel_p = f1.multiselect("Protocol", protos, default=protos)
            sel_c = f2.multiselect("Confidence", ["High", "Medium", "Low"],
                                   default=["High", "Medium", "Low"])
            view = alerts[alerts["protocol_type"].isin(sel_p) & alerts["confidence"].isin(sel_c)]
            view = view.sort_values("score", ascending=False)
            view.insert(0, "#", view.index + 1)
            cols = ["#", "protocol_type", "service", "flag", "src_bytes", "dst_bytes",
                    "count", "serror_rate", "score", "confidence"]
            if "label" in view.columns:
                cols.append("label")
            st.caption(f"{len(view)} of {len(alerts)} alert(s) shown, sorted by score")
            show_df(view[cols])
            d1, d2 = st.columns(2)
            d1.download_button("Download alerts (CSV)", view[cols].to_csv(index=False).encode(),
                               file_name="alerts.csv", mime="text/csv")
            d2.download_button("Download all results (CSV)", df.to_csv(index=False).encode(),
                               file_name="results.csv", mime="text/csv")

    if y_true is not None:
        with tabs[2]:
            m = evaluate(y_true, (scores > thr).astype(int))
            e = st.columns(6)
            e[0].metric("Attack recall", f"{m['recall']:.3f}")
            e[1].metric("Precision", f"{m['precision']:.3f}")
            e[2].metric("Accuracy", f"{m['accuracy']:.3f}")
            e[3].metric("FN (missed)", m["fn"])
            e[4].metric("FP (false alarms)", m["fp"])
            e[5].metric(f"Cost ({COST_FN}·FN + {COST_FP}·FP)", f"{m['cost']:,}")
            z = [[m["tn"], m["fp"]], [m["fn"], m["tp"]]]
            fig = go.Figure(go.Heatmap(
                z=z, x=["Predicted Normal", "Predicted Attack"],
                y=["Actual Normal", "Actual Attack"], text=z, texttemplate="%{text}",
                colorscale="Blues", showscale=False))
            fig.update_layout(title="Confusion matrix", yaxis_autorange="reversed")
            show_plot(fig)
            lab = df["label"].astype(str).str.strip()
            att = df[lab != "normal"].copy()
            att["type"] = lab[lab != "normal"]
            if att["type"].nunique() > 1:
                st.markdown("**Detection by attack type**")
                t = att.groupby("type").agg(
                    records=("prediction", "size"),
                    detected=("prediction", lambda s: int((s == "Attack").sum())))
                t["detection_rate"] = (t["detected"] / t["records"]).round(3)
                show_df(t.sort_values("records", ascending=False).reset_index())