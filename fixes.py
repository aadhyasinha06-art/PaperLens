import streamlit as st

# Plain string (not an f-string), so normal CSS braces are fine.
CSS = """
<style>
/* ===== 1) Theme button (popover) in sidebar ===== */
[data-testid="stSidebar"] [data-testid="stPopover"] button,
[data-testid="stSidebar"] [data-testid="stPopoverButton"] {
    background: linear-gradient(90deg, var(--accent, #4F46E5), var(--accent2, #7C3AED)) !important;
    border: 2px solid rgba(255,255,255,.55) !important;
    border-radius: 14px !important;
    min-height: 46px !important;
    box-shadow: 0 6px 18px rgba(0,0,0,.35), 0 0 14px var(--accent, #4F46E5) !important;
    transition: transform .2s ease, box-shadow .2s ease !important;
}
[data-testid="stSidebar"] [data-testid="stPopover"] button:hover,
[data-testid="stSidebar"] [data-testid="stPopoverButton"]:hover {
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 10px 24px rgba(0,0,0,.45), 0 0 22px var(--accent2, #7C3AED) !important;
}
[data-testid="stSidebar"] [data-testid="stPopover"] button *,
[data-testid="stSidebar"] [data-testid="stPopoverButton"] * {
    color: #ffffff !important;
    fill: #ffffff !important;
    font-weight: 700 !important;
    font-size: 1.02rem !important;
}

/* ===== 2) Multiselect / dropdown box in sidebar ===== */
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: rgba(255,255,255,.10) !important;
    border: 2px solid var(--accent, #4F46E5) !important;
    border-radius: 14px !important;
    min-height: 46px !important;
    box-shadow: 0 0 0 1px rgba(255,255,255,.18), 0 4px 14px rgba(0,0,0,.35) !important;
    transition: box-shadow .2s ease, border-color .2s ease !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div:hover,
[data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within {
    border-color: var(--accent2, #7C3AED) !important;
    box-shadow: 0 0 0 4px rgba(255,255,255,.12), 0 0 18px var(--accent2, #7C3AED) !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] input,
[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] div {
    color: #ffffff !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] input::placeholder {
    color: rgba(255,255,255,.85) !important;
    opacity: 1 !important;
    font-weight: 500 !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] svg {
    color: #ffffff !important;
    fill: #ffffff !important;
}
/* selected papers show as bright chips */
[data-testid="stSidebar"] [data-baseweb="tag"] {
    background: linear-gradient(90deg, var(--accent, #4F46E5), var(--accent2, #7C3AED)) !important;
    border-radius: 10px !important;
}
[data-testid="stSidebar"] [data-baseweb="tag"] * { color: #ffffff !important; }

/* open dropdown list */
[data-baseweb="popover"] ul[role="listbox"],
[data-baseweb="popover"] [data-baseweb="menu"] {
    background: #14163A !important;
    border: 1px solid var(--accent, #4F46E5) !important;
    border-radius: 12px !important;
}
[data-baseweb="popover"] li, [data-baseweb="popover"] li * { color: #ffffff !important; }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] {
    background: var(--accent, #4F46E5) !important;
}
</style>
"""

def apply_fixes():
    st.markdown(CSS, unsafe_allow_html=True)
