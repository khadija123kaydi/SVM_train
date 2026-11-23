import streamlit as st

from core.config import (APP_TITLE, APP_SUBTITLE, UNIVERSITY,YEAR,
                         LOGO_CANDIDATES, LOGO_WIDTH)
from core.theme import css

# Feather-style line icons (inline SVG, no external dependency)
_PATHS = {
    "upload": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>',
    "paste": '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><rect x="8" y="2" width="8" height="4" rx="1" ry="1"/>',
    "manual": '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/>',
    "scenarios": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "info": '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>',
}

NAV = [("detection", "Detection", ":material/shield:"),
       ("about", "About the project", ":material/info:")]


def icon(name, size=22):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{_PATHS[name]}</svg>')


def _logo_path():
    return next((p for p in LOGO_CANDIDATES if p.exists()), None)


def setup_page():
    """Must be the first Streamlit call of the app."""
    logo = _logo_path()
    st.set_page_config(page_title=f"{APP_TITLE} – {UNIVERSITY}",
                       page_icon=str(logo) if logo else None,
                       layout="wide", initial_sidebar_state="collapsed")
    st.markdown(css(), unsafe_allow_html=True)


def _go(page):
    st.session_state["page"] = page


def _nav_button(label, icon_code, **kw):
    try:
        return st.button(label, icon=icon_code, **kw)
    except TypeError:                      # older Streamlit without icon=
        return st.button(label, **kw)


def header():
    """Two-tier header: institutional strip + main bar. Returns active page id."""
    st.session_state.setdefault("page", "detection")
    logo = _logo_path()

    with st.container(key="app_header"):
        c1, c2, c3 = st.columns([1, 3.6, 4.4], vertical_alignment="center")
        with c1:
            if logo:
                st.image(str(logo), width=LOGO_WIDTH)
            else:
                st.markdown('<div class="logo-fallback">UCA logo<br>assets/UCA.png</div>',
                            unsafe_allow_html=True)
        with c2:
            st.markdown(f'<div class="hdr-title"><div class="app-title">{APP_TITLE}</div>'
                        f'<div class="app-sub">{APP_SUBTITLE}</div></div>',
                        unsafe_allow_html=True)
        with c3:
            with st.container(key="navwrap"):
                for col, (pid, label, ico) in zip(st.columns(len(NAV)), NAV):
                    on = st.session_state["page"] == pid
                    with col:
                        _nav_button(label, ico, key=f"nav_{'on' if on else 'off'}_{pid}",
                                    on_click=_go, args=(pid,))

    return st.session_state["page"]

def footer():
    st.markdown(f'<div class="footer">{UNIVERSITY} · {APP_TITLE} · {YEAR}</div>',
                unsafe_allow_html=True)


def note(text):
    st.markdown(f'<div class="note">{icon("info", 15)}<span>{text}</span></div>', unsafe_allow_html=True)


def section(n, text):
    st.markdown(f'<div class="sec"><span class="sec-n">{n}</span>{text}</div>', unsafe_allow_html=True)


def wide_button(label, **kw):
    try:
        return st.button(label, width="stretch", **kw)
    except TypeError:                      # older Streamlit
        return st.button(label, use_container_width=True, **kw)


def show_plot(fig):
    cfg = {"displayModeBar": False}
    try:
        st.plotly_chart(fig, width="stretch", config=cfg)
    except Exception:
        st.plotly_chart(fig, use_container_width=True, config=cfg)


def show_df(df, **kwargs):
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kwargs)
    except Exception:
        st.dataframe(df, use_container_width=True, hide_index=True, **kwargs)