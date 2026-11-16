import streamlit as st
from core.config import (APP_NAME, APP_SUBTITLE, AUTHOR, SUPERVISOR, YEAR,
                         LOGO_LEFT, LOGO_RIGHT, LOGO_SIDEBAR, MODEL_FILES)

CSS = """
<style>
.block-container {padding-top: 1.2rem; padding-bottom: 2rem; max-width: 1200px;}
.logo-slot {border: 1px dashed #9AA7B5; border-radius: 6px; color: #6B7785;
            font-size: .75rem; text-align: center; padding: 1.1rem .3rem;}
.card {background: #F3F6FA; border: 1px solid #D9E1EA; border-radius: 8px; padding: .9rem 1.1rem;}
footer {visibility: hidden;}
</style>
"""


def _logo(col, path, label):
    with col:
        if path.exists():
            st.image(str(path), use_container_width=True)
        else:
            st.markdown(f'<div class="logo-slot">{label}</div>', unsafe_allow_html=True)


def _sidebar():
    with st.sidebar:
        if LOGO_SIDEBAR.exists():
            st.image(str(LOGO_SIDEBAR), use_container_width=True)
        st.markdown(f"### {APP_NAME}")
        st.caption(APP_SUBTITLE)
        st.selectbox("Active model", list(MODEL_FILES), key="model_name")
        st.divider()
        st.caption(f"Author: {AUTHOR}")
        st.caption(f"Supervisor: {SUPERVISOR}")
        st.caption(f"Academic year: {YEAR}")


def setup_page(title: str, subtitle: str = ""):
    """À appeler en tout premier dans chaque page."""
    st.set_page_config(page_title=f"{APP_NAME} – {title}", page_icon="🛡️", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    _sidebar()
    c1, c2, c3 = st.columns([1, 5, 1], vertical_alignment="center")
    _logo(c1, LOGO_LEFT, "University logo")
    with c2:
        st.markdown(
            f"<div style='text-align:center'><h2 style='margin:0'>{title}</h2>"
            f"<p style='margin:0;color:#5A6675'>{subtitle}</p></div>",
            unsafe_allow_html=True)
    _logo(c3, LOGO_RIGHT, "Laboratory logo")
    st.divider()


def show_plot(fig):
    try:
        st.plotly_chart(fig, width="stretch")
    except Exception:
        st.plotly_chart(fig, use_container_width=True)


def show_df(df, **kwargs):
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kwargs)
    except Exception:
        st.dataframe(df, use_container_width=True, hide_index=True, **kwargs)
