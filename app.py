import pandas as pd
import streamlit as st

from core.ui import setup_page
setup_page()                                   # first Streamlit call

from core import inputs
from core.config import  UNIVERSITY, YEAR, REFERENCE
from core.results import run_analysis, render_results
from core.ui import header, footer, note, section, wide_button, icon, show_df

MODES = [
    ("upload", "Upload a file", "Analyze a CSV or TXT file", "upload", inputs.upload),
    # ("paste", "Paste records", "Paste connection records directly", "paste", inputs.paste),
    ("manual", "Manual entry", "Fill in a single connection", "manual", inputs.manual),
    # ("scenarios", "Attack scenarios", "Test predefined attack examples", "scenarios", inputs.scenarios),
]
st.session_state.setdefault("mode", MODES[0][0])


def _select(mode_id):
    st.session_state["mode"] = mode_id


def render_detection():
    section(1, "Choose an input method")
    for col, (mid, title, desc, ico, _) in zip(st.columns(len(MODES)), MODES):
        on = st.session_state["mode"] == mid
        check = f'<div class="tile-check">{icon("check", 13)}</div>' if on else ""
        with col:
            with st.container(key=f"card_{'on' if on else 'off'}_{mid}"):
                st.markdown(f'{check}<div class="tile-ico">{icon(ico)}</div>'
                            f'<div class="tile-title">{title}</div><div class="tile-desc">{desc}</div>',
                            unsafe_allow_html=True)
                st.button(title, key=f"pick_{mid}", on_click=_select, args=(mid,))

    section(2, "Provide the data")
    render_input = {m[0]: m[4] for m in MODES}[st.session_state["mode"]]
    with st.container():
        df, source = render_input()

    ready = df is not None and len(df) > 0
    st.write("")
    left, right = st.columns([3, 1.2], vertical_alignment="center")
    with left:
        msg = f"{len(df):,} record(s) ready to analyse" if ready else "Provide data to enable the analysis."
        st.markdown(f'<div class="hint">{msg}</div>', unsafe_allow_html=True)
    with right:
        clicked = wide_button("Run analysis", type="primary", disabled=not ready, key="run")
    if clicked:
        run_analysis(df, source)

    st.write("")
    render_results()


def render_about():
    st.markdown("### About")
    st.write("This application tells you whether a network connection is **normal** or an **attack**. ")

    st.markdown("#### How to read the result")
    st.markdown("""
- **Normal**: the connection looks like regular traffic.
- **Attack**: the connection shows suspicious behaviour.
""")

    st.markdown("#### Good to know")
    st.markdown("""
- The tool analyses connection records (NSL-KDD dataset), not live network traffic.
- Some rare or recent attacks may not be detected.
""")
page = header()
if page == "detection":
    render_detection()
else:
    render_about()
footer()