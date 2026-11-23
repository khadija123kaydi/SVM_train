import io
import pandas as pd
import streamlit as st

from core.config import FEATURES, NUMERIC
from core.model_loader import load_feature_columns
from core.preprocessing import read_flow_file
from core.presets import DEFAULT_RECORD
# , SCENARIOS, scenario_record
from core.ui import show_df

MAX_ROWS = 50_000


@st.cache_data(show_spinner=False)
def _parse(raw: bytes):
    return read_flow_file(io.BytesIO(raw))


def _finalise(df):
    if len(df) > MAX_ROWS:
        st.warning(f"Only the first {MAX_ROWS:,} rows will be analysed.")
        df = df.head(MAX_ROWS)
    return df.reset_index(drop=True)


def _preview(df):
    c1, c2, _ = st.columns([1, 1, 3])
    c1.metric("Rows", f"{len(df):,}")
    c2.metric("Columns", df.shape[1])
    show_df(df.head(5))


def upload():
    up = st.file_uploader("Accepted format: CSV or TXT, with or without a header row.",
                          type=["csv", "txt"], key="upload_file")
    template = pd.DataFrame([DEFAULT_RECORD])[FEATURES]
    st.download_button("Download a template", template.to_csv(index=False).encode(),
                       file_name="template.csv", mime="text/csv", key="tpl")
    if up is None:
        return None, None
    try:
        df = _finalise(_parse(up.getvalue()))
    except Exception as e:
        st.error(str(e))
        return None, None
    _preview(df)
    return df, up.name


# def paste():
#     st.caption("One connection per line, values separated by commas, with or without a header line.")
#     text = st.text_area("Records", height=180, key="paste_text", label_visibility="collapsed",
#                         placeholder="0,tcp,http,SF,232,8153,0,0,0,...")
#     if not text.strip():
#         return None, None
#     try:
#         df = _finalise(read_flow_file(io.StringIO(text.strip())))
#     except Exception as e:
#         st.error(str(e))
#         return None, None
#     _preview(df)
#     return df, "Pasted records"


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
_KEY_NAMES = [k[0] for k in KEY_FIELDS]


def manual():
    cols_all = load_feature_columns()

    def options(prefix):
        return sorted(c[len(prefix):] for c in cols_all if c.startswith(prefix))

    protos, services, flags = options("protocol_type_"), options("service_"), options("flag_")
    st.caption("Fill in the main fields. The remaining fields use typical values.")
    rec = dict(DEFAULT_RECORD)
    c1, c2, c3 = st.columns(3)
    rec["protocol_type"] = c1.selectbox("Protocol", protos, index=protos.index("tcp"), key="m_proto")
    rec["service"] = c2.selectbox("Service", services, index=services.index("http"), key="m_serv")
    rec["flag"] = c3.selectbox("Connection flag", flags, index=flags.index("SF"), key="m_flag")
    grid = st.columns(3)
    for i, (name, label, lo, hi, step, hlp) in enumerate(KEY_FIELDS):
        rec[name] = grid[i % 3].number_input(label, min_value=lo, max_value=hi,
                                             value=float(DEFAULT_RECORD[name]), step=step,
                                             format="%g", help=hlp, key=f"k_{name}")
    with st.expander("All other fields (advanced)"):
        grid2 = st.columns(4)
        for i, name in enumerate(n for n in NUMERIC if n not in _KEY_NAMES):
            rec[name] = grid2[i % 4].number_input(name, value=float(DEFAULT_RECORD[name]),
                                                  format="%g", key=f"o_{name}")
    return pd.DataFrame([rec]), "Manual entry"


# def scenarios():
#     names = st.multiselect("Select the examples to test", list(SCENARIOS),
#                            default=list(SCENARIOS), key="scen_sel")
#     if not names:
#         return None, None
#     show_df(pd.DataFrame({"Scenario": names,
#                           "Description": [SCENARIOS[n]["description"] for n in names]}))
#     rows = []
#     for n in names:
#         r = scenario_record(n)
#         r["label"] = SCENARIOS[n]["label"]
#         rows.append(r)
#     return pd.DataFrame(rows), "Attack scenarios"