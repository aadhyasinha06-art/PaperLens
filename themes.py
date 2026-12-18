import random
import streamlit as st

# a/b = accent gradient, bg1-3 = page background, side = sidebar,
# text = main text, card = chat boxes / citation cards / chat input
THEMES = {
    "🟣 Indigo Glow": dict(a="#4F46E5", b="#7C3AED", bg1="#E0E7FF", bg2="#FDF2F8", bg3="#FEF9C3",
                          side="#1B2672", text="#1E1B4B", card="rgba(255,255,255,.92)"),
    "🔵 Ocean":       dict(a="#0284C7", b="#06B6D4", bg1="#E0F2FE", bg2="#ECFEFF", bg3="#F0FDFA",
                          side="#0C4A6E", text="#0C2D48", card="rgba(255,255,255,.92)"),
    "🟠 Sunset":      dict(a="#EA580C", b="#DB2777", bg1="#FFEDD5", bg2="#FCE7F3", bg3="#FEF9C3",
                          side="#7C2D12", text="#431407", card="rgba(255,255,255,.92)"),
    "🟢 Forest":      dict(a="#15803D", b="#65A30D", bg1="#DCFCE7", bg2="#ECFCCB", bg3="#F0FDF4",
                          side="#14532D", text="#052E16", card="rgba(255,255,255,.92)"),
    "⚡ Neon":        dict(a="#00F5FF", b="#FF2BD6", bg1="#05010F", bg2="#0B0230", bg3="#12002B",
                          side="#03000A", text="#FFFFFF", card="rgb(14,8,40)", btn="#05010F", neon=True, dark=True),
    "🖤 Black":       dict(a="#3F3F46", b="#71717A", bg1="#000000", bg2="#0A0A0A", bg3="#141414",
                          side="#000000", text="#FFFFFF", card="rgb(20,20,22)", dark=True),
    "🌙 Midnight":    dict(a="#8B5CF6", b="#EC4899", bg1="#0F172A", bg2="#1E1B4B", bg3="#172554",
                          side="#020617", text="#FFFFFF", card="rgb(30,41,59)", dark=True),
}

DEFAULT = "🟣 Indigo Glow"


def apply_theme():
    """Call right AFTER style.css is loaded so these rules win."""
    if st.session_state.get("theme") not in THEMES:
        st.session_state.theme = DEFAULT
    t = dict(btn="#fff", neon=False, dark=False)
    t.update(THEMES[st.session_state.theme])
    glow = ""
    dark = ""
    if t["dark"]:
        dark = f"""
[data-testid="stMain"] strong, [data-testid="stMain"] em, [data-testid="stMain"] td,
[data-testid="stMain"] th, [data-testid="stMain"] h1, [data-testid="stMain"] code,
[data-testid="stCaptionContainer"], [data-testid="stWidgetLabel"] p,
[data-testid="stRadio"] label p, [data-testid="stCheckbox"] label p {{ color: #FFFFFF !important; }}
[data-baseweb="select"] > div, [data-baseweb="input"] > div, [data-baseweb="base-input"],
[data-testid="stFileUploaderDropzone"] {{
    background: {t['card']} !important; color: #FFFFFF !important;
}}
[data-baseweb="select"] *, [data-baseweb="input"] input {{ color: #FFFFFF !important; }}
[data-baseweb="popover"] ul, [data-baseweb="menu"] {{ background: {t['card']} !important; }}
[data-baseweb="popover"] li, [data-baseweb="popover"] li * {{ color: #FFFFFF !important; }}
[data-testid="stTable"] th, [data-testid="stTable"] td, table th, table td {{ color: #FFFFFF !important; }}
[data-testid="stAlert"] p {{ color: #FFFFFF !important; }}
[data-testid="stMain"] [data-testid="stMarkdownContainer"],
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h1,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h2,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h3,
[data-testid="stMain"] [data-testid="stMarkdownContainer"] h4,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] small, [data-testid="stSidebar"] span,
[data-testid="stFileUploaderDropzoneInstructions"] *,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{ color: #FFFFFF !important; }}
[data-testid="stSidebar"] .count {{ color: #FFD43B !important; }}
[data-testid="stSidebar"] .paper-pill {{ color: #FFFFFF !important; }}
[data-testid="stRadio"] [role="radiogroup"] label:not(:has(input:checked)) {{
    background: {t['card']} !important; border: 1px solid {t['a']}88 !important;
}}
[data-testid="stRadio"] [role="radiogroup"] label:not(:has(input:checked)) * {{ color: #FFFFFF !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] > div {{ background: {t['card']} !important; }}
[data-testid="stSidebar"] [data-baseweb="select"] * {{ color: #FFFFFF !important; }}
"""
    if t["neon"]:
        glow = f"""
[data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] h4 {{
    text-shadow: 0 0 10px {t['a']}, 0 0 22px {t['b']}66;
}}
[data-testid="stChatMessage"], details.cite {{
    border: 1px solid {t['a']}88 !important;
    box-shadow: 0 0 14px {t['a']}44, inset 0 0 10px {t['b']}22;
}}
.hero {{ box-shadow: 0 0 30px {t['a']}66, 0 0 60px {t['b']}44; }}
.stButton > button {{ box-shadow: 0 0 14px {t['a']}88; }}
[data-testid="stSidebar"] {{ border-right: 1px solid {t['a']}88; box-shadow: 4px 0 24px {t['a']}33; }}
"""

    st.markdown(f"""
<style>
.stApp {{
    background: linear-gradient(135deg,{t['bg1']},{t['bg2']},{t['bg3']}) !important;
    background-size: 300% 300% !important;
    animation: themedrift 18s ease infinite;
}}
[data-testid="stHeader"] {{ background: transparent !important; }}

/* main-area text */
[data-testid="stMain"] p, [data-testid="stMain"] li, [data-testid="stMain"] label,
[data-testid="stMain"] h2, [data-testid="stMain"] h3, [data-testid="stMain"] h4,
[data-testid="stMain"] span {{ color: {t['text']}; }}

/* hero stays white on its gradient */
.hero {{ background: linear-gradient(120deg,{t['side']},{t['a']},{t['b']}) !important; }}
.hero h1, .hero p {{ color: #fff !important; }}
.lens-art .lens circle, .lens-art .lens line {{ stroke: {t['a']} !important; }}

/* sidebar */
[data-testid="stSidebar"] {{ background: {t['side']} !important; }}
[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label {{ color: #fff !important; }}

/* buttons */
.stButton > button, .stDownloadButton > button {{
    background: linear-gradient(90deg,{t['a']},{t['b']}) !important;
    color: {t['btn']} !important; border: none !important;
    transition: transform .2s, box-shadow .2s;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{
    transform: translateY(-2px); box-shadow: 0 8px 20px {t['a']}66;
}}
.stButton > button p, .stDownloadButton > button p {{ color: {t['btn']} !important; }}

/* chat boxes and citation cards */
[data-testid="stChatMessage"] {{ background: {t['card']} !important; }}
details.cite {{ background: {t['card']} !important; }}
details.cite .body, details.cite summary {{ color: {t['text']} !important; }}

/* ---------- chat input ---------- */
[data-testid="stBottom"], [data-testid="stBottom"] > div {{
    background: transparent !important;
}}
[data-testid="stChatInput"] {{
    border: 2px solid transparent !important;
    border-radius: 18px !important;
    background:
        linear-gradient({t['card']}, {t['card']}) padding-box,
        linear-gradient(90deg, {t['a']}, {t['b']}) border-box !important;
    box-shadow: 0 6px 24px {t['a']}33;
    transition: box-shadow .3s ease, transform .3s ease;
}}
[data-testid="stChatInput"]:hover {{
    transform: translateY(-2px);
    box-shadow: 0 10px 30px {t['a']}55;
}}
[data-testid="stChatInput"]:focus-within {{
    box-shadow: 0 0 0 4px {t['a']}33, 0 12px 34px {t['b']}55;
    animation: inputglow 2.4s ease-in-out infinite;
}}
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] textarea {{
    background: transparent !important;
    color: {t['text']} !important;
    font-size: 1.02rem !important;
}}
[data-testid="stChatInput"] textarea::placeholder {{
    color: {t['text']}99 !important;
}}
[data-testid="stChatInputSubmitButton"] {{
    background: linear-gradient(135deg, {t['a']}, {t['b']}) !important;
    border-radius: 12px !important;
    transition: transform .2s ease, box-shadow .2s ease;
}}
[data-testid="stChatInputSubmitButton"] svg {{ color: {t['btn']} !important; fill: {t['btn']} !important; }}
[data-testid="stChatInputSubmitButton"]:hover {{
    transform: scale(1.12) rotate(-8deg);
    box-shadow: 0 6px 16px {t['a']}88;
}}

@keyframes inputglow {{
    0%, 100% {{ box-shadow: 0 0 0 4px {t['a']}33, 0 12px 34px {t['b']}44; }}
    50%      {{ box-shadow: 0 0 0 7px {t['b']}33, 0 14px 40px {t['a']}66; }}
}}
@keyframes themedrift {{
    0%   {{ background-position: 0% 50%; }}
    50%  {{ background-position: 100% 50%; }}
    100% {{ background-position: 0% 50%; }}
}}
{glow}
{dark}
</style>
""", unsafe_allow_html=True)


def theme_picker():
    """Put inside `with st.sidebar:`"""
    with st.popover("🎨 Theme", use_container_width=True):
        st.markdown("**Pick a theme**")
        for name in THEMES:
            if st.button(name, key=f"th_{name}", use_container_width=True):
                st.session_state.theme = name
                st.rerun()
        if st.button("🎲 Surprise me", key="th_random", use_container_width=True):
            st.session_state.theme = random.choice(list(THEMES))
            st.rerun()
