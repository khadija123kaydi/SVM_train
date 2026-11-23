from string import Template

# Deux couleurs, deux rôles :
#   terracotta (logo UCA) = identité et actions ; teal = information et états sûrs.
PALETTE = {
    "accent": "#A25018",
    "accent_hover": "#7F3E12",
    "accent_soft": "#FBF3EC",   # tuile sélectionnée, survol navigation
    "terra_soft": "#F6E6DA",    # pastille nav active, badge confiance élevée
    "teal": "#1F6F6B",
    "teal_soft": "#E3F0EE",
    "bg": "#FFFFFF",
    "surface": "#FFFFFF",
    "tint": "#F7F4EF",          # cartes KPI, zone d'upload, notes
    "border": "#E7E2DA",
    "text": "#3A3A3A",
    "muted": "#6B665F",
    "grey": "#1F6F6B",          # tranche « Normal » → teal (Attack reste terracotta)
}

_CSS = Template("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {--px:max(1.25rem, calc((100vw - 1280px) / 2));}
html, body, .stApp, p, label, li, input, textarea, button, h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"] {font-family:'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;}

#MainMenu, footer, [data-testid="stHeader"], [data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"] {display:none !important;}
html, body, .stApp {overflow-x:clip;}
.stApp {background:$bg; color:$text;}
.block-container {max-width:100% !important; padding:0 var(--px) 3rem !important;}
h1, h2, h3, h4, h5 {color:$text; letter-spacing:-.01em;}

/* ---------- Bandeau terracotta (haut de page) ---------- */
.stApp::before {content:""; position:fixed; top:0; left:0; right:0; height:4px;
                background:$accent; z-index:1000;}

/* ---------- Header ---------- */
.st-key-app_header {position:sticky; top:0; z-index:999; background:transparent;
                    margin:0 0 1.5rem; padding:calc(.9rem + 4px) 0 .9rem;}
.st-key-app_header::before {content:""; position:absolute; z-index:-1; top:0; bottom:0;
    left:calc(-1 * var(--px)); width:100vw; background:#FFFFFF;
    border-bottom:1px solid $border; box-shadow:0 6px 14px rgba(162,80,24,.07);}
.hdr-title {border-left:1px solid $border; padding-left:1.2rem;}
.app-title {font-size:1.2rem; font-weight:700; color:$text; line-height:1.25; margin:0;}
.app-sub {color:$muted; font-size:.85rem; margin-top:.15rem;}
.logo-fallback {border:1px dashed $border; border-radius:10px; padding:.8rem .5rem; text-align:center;
                color:$muted; font-size:.75rem;}

/* navigation : pastilles */
.st-key-navwrap [data-testid="stHorizontalBlock"] {justify-content:flex-end; gap:.35rem !important;}
.st-key-navwrap [data-testid="stColumn"], .st-key-navwrap [data-testid="column"]
    {flex:0 0 auto !important; width:auto !important; min-width:0 !important;}
[class*="st-key-nav_"] button {background:transparent !important; border:none !important;
    border-radius:999px !important; box-shadow:none !important;
    height:2.4rem; padding:0 1rem; font-weight:600;}
[class*="st-key-nav_"] button * {color:$muted !important;}
[class*="st-key-nav_"] button:hover {background:$accent_soft !important;}
[class*="st-key-nav_"] button:hover * {color:$accent !important;}
[class*="st-key-nav_on_"] button {background:$terra_soft !important;}
[class*="st-key-nav_on_"] button * {color:$accent !important;}
.st-key-app_header [data-testid="stImageContainer"] button {display:none;}
/* ---------- Titres de section : numéro terracotta, soulignement teal ---------- */
.sec {display:flex; align-items:center; gap:.65rem; font-weight:600; font-size:1.05rem;
      color:$text; margin:1.9rem 0 .9rem;}
.sec-n {width:1.6rem; height:1.6rem; border-radius:50%; background:$accent; color:#FFFFFF;
        font-size:.8rem; font-weight:700; display:inline-flex; align-items:center; justify-content:center;}

/* ---------- Tuiles de mode (terracotta) ---------- */
[class*="st-key-card_"] {position:relative; background:$surface; border:1px solid $border;
    border-radius:12px; padding:1.1rem 1.2rem; min-height:122px; gap:.3rem !important;
    transition:border-color .15s, box-shadow .15s;}
[class*="st-key-card_"]:hover {border-color:$accent; box-shadow:0 2px 12px rgba(162,80,24,.10);}
[class*="st-key-card_on_"] {border:1.5px solid $accent; background:$accent_soft;}
[class*="st-key-card_"]:has(button:focus-visible) {outline:2px solid $accent; outline-offset:2px;}
[class*="st-key-pick_"] {position:absolute !important; inset:0; z-index:3; width:100% !important; height:100% !important;}
[class*="st-key-pick_"] [data-testid="stButton"], [class*="st-key-pick_"] button
    {width:100% !important; height:100% !important; opacity:0; cursor:pointer;}
.tile-ico {color:$accent; line-height:0; margin-bottom:.45rem;}
.tile-title {font-weight:600; font-size:1rem; color:$text;}
.tile-desc {color:$muted; font-size:.85rem;}
.tile-check {position:absolute; top:.85rem; right:.85rem; width:1.35rem; height:1.35rem; border-radius:50%;
             background:$accent; color:#FFFFFF; display:flex; align-items:center; justify-content:center;}

/* ---------- Champs (teal = information) ---------- */
[data-testid="stFileUploaderDropzone"] {background:$tint; border:1.5px dashed $border; border-radius:12px; padding:1.6rem;}
[data-testid="stFileUploaderDropzone"]:hover {border-color:$teal;}
[data-testid="stFileUploaderDropzone"] svg {color:$teal;}
[data-testid="stFileUploaderDropzoneInstructions"] small {display:none;}
/* fichier uploadé : pastille claire, icône terracotta */
[data-testid="stFileUploaderFile"] {background:$tint; border:1px solid $border; border-radius:10px;
                                    padding:.35rem .6rem;}
[data-testid="stFileUploaderFileData"] > div:first-child,
[data-testid="stFileUploaderFile"] > div:first-child {background:$terra_soft !important;
                                                      border-radius:8px;}
[data-testid="stFileUploaderFile"] svg {color:$accent !important; fill:$accent !important;}
[data-testid="stFileUploaderFileName"] {color:$text !important;}
[data-testid="stFileUploaderDeleteBtn"] button {background:transparent !important;}
[data-testid="stFileUploaderDeleteBtn"] svg {color:$muted !important; fill:$muted !important;}
[data-testid="stFileUploaderDeleteBtn"] button:hover svg {color:$accent !important;
                                                          fill:$accent !important;}
[data-baseweb="select"] > div, [data-baseweb="input"] > div, textarea {border-radius:10px !important;}
[data-testid="stDownloadButton"] button {border-radius:10px; border:1px solid $border;}

/* ---------- Ligne d'action ---------- */
.st-key-run button {height:2.9rem; border-radius:10px; font-weight:600; background:$accent; border:1px solid $accent;}
.st-key-run button p {color:#FFFFFF;}
.st-key-run button:hover:not(:disabled) {background:$accent_hover; border-color:$accent_hover;}
.st-key-run button:disabled {background:$accent !important; border-color:$accent !important; opacity:.35; cursor:not-allowed;}
.hint {color:$muted; font-size:.9rem;}
.note {display:flex; align-items:center; gap:.45rem; color:$muted; font-size:.8rem; margin-top:.9rem;}
.note svg {flex:none; color:$teal;}

/* ---------- Résultats ---------- */
.kpi {background:$tint; border-radius:12px; padding:1rem 1.2rem; border-left:4px solid $teal_soft;}
.kpi-label {color:$muted; font-size:.75rem; font-weight:600; letter-spacing:.05em; text-transform:uppercase;}
.kpi-value {color:$text; font-size:1.9rem; font-weight:700; line-height:1.3;}
.kpi-accent {border-left-color:$accent;}
.kpi-accent .kpi-value {color:$accent;}
.kpi-ok {border-left-color:$teal;}
.kpi-ok .kpi-value {color:$teal;}
.hero {border-left:4px solid $teal;}
.hero-stats b {color:$teal;}
.empty {border:1px dashed $border; border-radius:12px; padding:2.4rem 1rem; text-align:center; color:$muted;}
.empty b {display:block; color:$text; margin-bottom:.3rem;}

/* alertes / états */
[data-testid="stAlert"], [data-testid="stStatus"] {border-left:4px solid $teal; border-radius:10px;}
[data-testid="stAlert"] {background:$teal_soft;}

/* badges de confiance : terracotta = élevée, neutre = moyenne, teal = faible */
.badge {display:inline-block; padding:.15rem .6rem; border-radius:999px; font-size:.75rem; font-weight:600;}
.badge-high {background:$terra_soft; color:$accent;}
.badge-medium {background:$tint; color:$muted;}
.badge-low {background:$teal_soft; color:$teal;}

/* ---------- À propos / footer ---------- */
.info-card {background:$tint; border-radius:12px; padding:.9rem 1.2rem;}
.info-card span {display:block; color:$muted; font-size:.75rem; text-transform:uppercase; letter-spacing:.05em;}
.info-card b {color:$text;}
.footer {text-align:center; color:$muted; font-size:.78rem; margin-top:3rem; padding-top:1rem;
         border-top:3px solid $accent;}
</style>
""")


def css() -> str:
    return _CSS.substitute(PALETTE)