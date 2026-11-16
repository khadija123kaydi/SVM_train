import io
import pandas as pd
import streamlit as st

from core.ui import setup_page, show_df
from core.config import DATA_DIR, MODEL_FILES, FEATURES, NUMERIC
from core.model_loader import load_feature_columns
from core.preprocessing import read_flow_file
from core.presets import DEFAULT_RECORD, SCENARIOS, scenario_record
from core.results import run_analysis, render_results

setup_page("Test the model", "Choose how to submit connection records to the classifier")
model_name = st.session_state.get("model_name", list(MODEL_FILES)[0])
MAX_ROWS = 50_000

tab_file, tab_paste, tab_form, tab_scen, tab_samples = st.tabs(
    ["Upload file", "Paste records", "Manual entry", "Attack scenarios", "Sample files"])


def _limit(df):
    if len(df) > MAX_ROWS:
        st.warning(f"Limited to the first {MAX_ROWS} rows.")
        df = df.head(MAX_ROWS)
    return df.reset_index(drop=True)


# ---------------------------------------------------------------- Upload
with tab_file:
    st.write("CSV or TXT with 41 to 43 columns in NSL-KDD order, with or without a header row.")
    template = pd.DataFrame([DEFAULT_RECORD])[FEATURES]
    st.download_button("Download CSV template", template.to_csv(index=False).encode(),
                       file_name="template.csv", mime="text/csv")
    up = st.file_uploader("Select a file", type=["csv", "txt"], key="up")
    df_up = None
    if up is not None:
        try:
            df_up = _limit(read_flow_file(up))
            st.caption(f"{len(df_up)} records · "
                       f"{'labels found' if 'label' in df_up.columns else 'no labels'}")
        except Exception as e:
            st.error(f"Invalid file: {e}")
    if st.button("Run analysis", type="primary", disabled=df_up is None, key="run_up"):
        run_analysis(df_up, up.name, model_name)

# ---------------------------------------------------------------- Paste
with tab_paste:
    st.write("One record per line, comma-separated, in NSL-KDD order.")
    text = st.text_area("Records", height=160, key="paste",
                        placeholder="0,tcp,private,S0,0,0,0,...")
    if st.button("Run analysis", type="primary", disabled=not text.strip(), key="run_paste"):
        try:
            run_analysis(_limit(read_flow_file(io.StringIO(text.strip()))),
                         "Pasted records", model_name)
        except Exception as e:
            st.error(f"Could not read the records: {e}")

# ---------------------------------------------------------------- Manual form
KEY_FIELDS = [
    ("duration", "Duration (s)", 0.0, None, 1.0, "Length of the connection in seconds."),
    ("src_bytes", "Bytes sent", 0.0, None, 1.0, "Bytes from source to destination."),
    ("dst_bytes", "Bytes received", 0.0, None, 1.0, "Bytes from destination to source."),
    ("count", "Connections (2 s window)", 0.0, None, 1.0,
     "Connections to the same destination host in the last 2 seconds."),
    ("srv_count", "Same-service connections", 0.0, None, 1.0,
     "Connections to the same service in the last 2 seconds."),
    ("serror_rate", "SYN error rate", 0.0, 1.0, 0.05, "Share of those connections with SYN errors."),
    ("rerror_rate", "REJ error rate", 0.0, 1.0, 0.05, "Share of those connections with REJ errors."),
    ("same_srv_rate", "Same-service rate", 0.0, 1.0, 0.05, "Share going to the same service."),
    ("num_failed_logins", "Failed logins", 0.0, None, 1.0, "Number of failed login attempts."),
    ("logged_in", "Logged in (0/1)", 0.0, 1.0, 1.0, "1 if the login succeeded."),
    ("dst_host_count", "Destination host count", 0.0, 255.0, 1.0,
     "Connections to the same destination host (last 100)."),
    ("dst_host_srv_count", "Destination service count", 0.0, 255.0, 1.0,
     "Connections to the same service on that host (last 100)."),
]
KEY_NAMES = [k[0] for k in KEY_FIELDS]

with tab_form:
    cols_all = load_feature_columns()
    def options(prefix):
        return sorted(c[len(prefix):] for c in cols_all if c.startswith(prefix))
    protos, services, flags = options("protocol_type_"), options("service_"), options("flag_")

    with st.form("single_form"):
        rec = dict(DEFAULT_RECORD)
        c1, c2, c3 = st.columns(3)
        rec["protocol_type"] = c1.selectbox("Protocol", protos, index=protos.index("tcp"))
        rec["service"] = c2.selectbox("Service", services, index=services.index("http"))
        rec["flag"] = c3.selectbox("Connection flag", flags, index=flags.index("SF"))
        grid = st.columns(3)
        for i, (name, label, lo, hi, step, hlp) in enumerate(KEY_FIELDS):
            rec[name] = grid[i % 3].number_input(
                label, min_value=lo, max_value=hi, value=float(DEFAULT_RECORD[name]),
                step=step, format="%g", help=hlp, key=f"k_{name}")
        with st.expander("All other fields (advanced)"):
            others = [c for c in NUMERIC if c not in KEY_NAMES]
            grid2 = st.columns(4)
            for i, name in enumerate(others):
                rec[name] = grid2[i % 4].number_input(
                    name, value=float(DEFAULT_RECORD[name]), format="%g", key=f"o_{name}")
        go_form = st.form_submit_button("Classify this connection", type="primary")
    if go_form:
        run_analysis(pd.DataFrame([rec]), "Manual entry", model_name)

# ---------------------------------------------------------------- Scenarios
with tab_scen:
    choice = st.selectbox("Scenario", list(SCENARIOS), key="scen")
    sc = SCENARIOS[choice]
    st.write(sc["description"])
    st.caption(f"Expected verdict: **{sc['expected']}** · illustrative profile, "
               "the model may disagree.")
    shown = {k: v for k, v in scenario_record(choice).items()
             if k in ("protocol_type", "service", "flag") or k in sc["fields"]}
    st.dataframe(pd.Series(shown).astype(str).to_frame("value"))
    b1, b2 = st.columns(2)
    if b1.button("Run this scenario", type="primary", key="run_sc"):
        run_analysis(pd.DataFrame([scenario_record(choice)]), f"Scenario: {choice}", model_name)
    if b2.button("Run all scenarios (mini benchmark)", key="run_all"):
        rows = []
        for name, s in SCENARIOS.items():
            r = scenario_record(name)
            r["label"] = s["label"]
            rows.append(r)
        run_analysis(pd.DataFrame(rows), "All scenarios", model_name)

# ---------------------------------------------------------------- Samples
with tab_samples:
    folder = DATA_DIR / "samples"
    files = sorted(p for p in folder.glob("*") if p.suffix in (".txt", ".csv")) if folder.exists() else []
    if not files:
        st.info("No sample files found. Put .txt or .csv files in data/samples/.")
    else:
        pick = st.selectbox("Sample file", [p.name for p in files], key="sample")
        st.caption("Demo data. Files taken from KDDTest+ are not new data for the model.")
        if st.button("Run analysis", type="primary", key="run_sample"):
            try:
                run_analysis(_limit(read_flow_file(folder / pick)), f"Sample: {pick}", model_name)
            except Exception as e:
                st.error(f"Invalid file: {e}")

render_results(model_name)