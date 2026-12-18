import os
import html as h
import streamlit as st

import answer as rag
from summarizer import summarize_paper
from comparer import compare_papers, to_markdown, ASPECTS
from retriever import embedder
from indexer import index_pdf, get_collection
from themes import apply_theme, theme_picker
from splash import show_splash
from fixes import apply_fixes

PDF_FOLDER = "pdfs"
os.makedirs(PDF_FOLDER, exist_ok=True)

BASE = os.path.dirname(os.path.abspath(__file__))
ICON = os.path.join(BASE, "logo.png")
st.set_page_config(page_title="PaperLens AI",
                   page_icon=ICON if os.path.exists(ICON) else "🔎",
                   layout="wide")

# ---------- load the stylesheet, then the theme (order matters) ----------
with open(os.path.join(BASE, "style.css"), encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
apply_theme()
apply_fixes()   # makes theme button + dropdown clearly visible
show_splash()   # intro animation, once per session

# ---------- hero with animated lens (no blank lines inside the HTML) ----------
HERO = """<div class="hero"><div>
<h1>PaperLens AI</h1>
<p>Ask your research papers a question. Every answer comes with the page it was found on.</p>
</div>
<svg class="lens-art" viewBox="0 0 280 170" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
<rect class="back2" x="62" y="16" width="150" height="130" rx="10"/>
<rect class="back" x="56" y="18" width="150" height="130" rx="10"/>
<rect class="front" x="50" y="20" width="150" height="130" rx="10"/>
<rect class="mark" x="62" y="97" width="118" height="14" rx="4"/>
<rect class="ln" x="66" y="40" width="100" height="6" rx="3"/>
<rect class="ln" x="66" y="58" width="116" height="6" rx="3"/>
<rect class="ln" x="66" y="76" width="84" height="6" rx="3"/>
<rect class="ln" x="66" y="101" width="108" height="6" rx="3"/>
<rect class="ln" x="66" y="119" width="70" height="6" rx="3"/>
<g class="lens"><circle r="22" fill="rgba(59,91,255,.10)" stroke="#3B5BFF" stroke-width="5"/>
<line x1="16" y1="16" x2="34" y2="34" stroke="#3B5BFF" stroke-width="7" stroke-linecap="round"/></g>
<g class="badge"><rect x="196" y="88" width="62" height="28" rx="14" fill="#FFD43B"/>
<text x="227" y="107" text-anchor="middle" fill="#101936" font-size="13" font-weight="600" font-family="IBM Plex Sans, sans-serif">p. 2</text></g>
</svg></div>"""
st.markdown(HERO, unsafe_allow_html=True)

collection = get_collection()

if "history" not in st.session_state:
    st.session_state.history = []


def source_cards(sources):
    """Show each cited chunk as a card that opens to the full passage."""
    cards = ""
    for c in sources:
        cards += (
            f'<details class="cite"><summary>'
            f'<span class="doc">{h.escape(str(c["doc"]))}</span>'
            f'<span class="pg">page {c["page"]}</span></summary>'
            f'<div class="body">{h.escape(c["text"])}</div></details>'
        )
    if cards:
        st.markdown(cards, unsafe_allow_html=True)


def searched_chip(text):
    st.markdown(f'<div class="searched">Searched for: {h.escape(text)}</div>',
                unsafe_allow_html=True)


def chat_to_markdown(history):
    """Turn the chat into a Markdown file the user can download."""
    lines = ["# PaperLens chat export", ""]
    for item in history:
        if item["role"] == "user":
            lines += [f"**Q:** {item['text']}", ""]
        else:
            lines += [f"**A:** {item['text']}", ""]
            for c in item.get("sources", []):
                lines.append(f"- {c['doc']}, page {c['page']}")
            lines.append("")
    return "\n".join(lines)


# ---------------- Sidebar ----------------
with st.sidebar:
    theme_picker()
    st.header("Your library")

    uploaded = st.file_uploader("Drop PDFs here", type="pdf", accept_multiple_files=True)
    if uploaded and st.button("Add to library"):
        for f in uploaded:
            path = os.path.join(PDF_FOLDER, f.name)
            with open(path, "wb") as out:
                out.write(f.getbuffer())
            name = os.path.splitext(f.name)[0]
            with st.spinner(f"Indexing {name}..."):
                n = index_pdf(path, name, embedder, collection)
            st.success(f"{name}: {n} chunks")
        st.balloons()

    data = collection.get(include=["metadatas"])
    docs = sorted({m["doc"] for m in data["metadatas"]})

    st.markdown(f'<div class="count">{len(docs)}</div> paper(s) indexed',
                unsafe_allow_html=True)
    st.markdown("".join(f'<span class="paper-pill">{h.escape(d)}</span>' for d in docs),
                unsafe_allow_html=True)

    selected = []
    if docs:
        st.divider()
        selected = st.multiselect("Search only in these papers (empty = all)", docs)

    if st.session_state.history:
        st.divider()
        st.download_button("Export chat (.md)",
                           data=chat_to_markdown(st.session_state.history),
                           file_name="paperlens_chat.md",
                           mime="text/markdown")
        if st.button("Clear chat"):
            st.session_state.history = []
            st.rerun()

# ---------------- Mode switch ----------------
mode = st.radio("Mode", ["Chat", "Summarize", "Compare"],
                horizontal=True, label_visibility="collapsed")

# ====================== SUMMARIZE ======================
if mode == "Summarize":
    st.subheader("Summarize a paper")
    if not docs:
        st.info("Upload a paper in the sidebar to get started.")
    else:
        paper = st.selectbox("Choose a paper", docs)
        redo = st.checkbox("Regenerate (ignore saved summary)")
        if st.button("Generate summary"):
            bar = st.progress(0.0, text="Starting...")

            def show_progress(done, total):
                bar.progress(done / total, text=f"Step {done} of {total}")

            summary = summarize_paper(paper, progress=show_progress, use_cache=not redo)
            bar.empty()
            st.markdown(summary)

# ====================== COMPARE ========================
elif mode == "Compare":
    st.subheader("Compare papers")
    if len(docs) < 2:
        st.info("Upload at least 2 papers to compare them.")
    else:
        chosen = st.multiselect("Choose 2 or more papers", docs, default=docs[:2])
        aspects = st.multiselect("Aspects to compare", list(ASPECTS.keys()),
                                 default=["Objective", "Method"])
        if st.button("Compare"):
            if len(chosen) < 2:
                st.warning("Choose at least 2 papers.")
            elif not aspects:
                st.warning("Choose at least 1 aspect.")
            else:
                bar = st.progress(0.0, text="Starting...")

                def show_progress(done, total):
                    bar.progress(done / total, text=f"{done} of {total} cells done")

                table = compare_papers(chosen, aspects, progress=show_progress)
                bar.empty()
                st.markdown(to_markdown(table, chosen))

# ======================== CHAT =========================
else:
    typed = st.chat_input("Ask a question about your papers...")
    question = st.session_state.pop("pending", None) or typed

    # earlier messages
    for item in st.session_state.history:
        with st.chat_message(item["role"], avatar="🙂" if item["role"] == "user" else "🔎"):
            st.write(item["text"])
            if item.get("rewritten"):
                searched_chip(item["rewritten"])
            if item.get("warning"):
                st.warning(item["warning"])
            source_cards(item.get("sources", []))

    # starter questions on an empty chat
    if not st.session_state.history and not question:
        if not docs:
            st.info("Add a paper in the sidebar, then ask your first question.")
        else:
            st.markdown("#### Try asking")
            with st.container(key="chips"):
                starters = [
                    "What problem does this paper solve?",
                    "What method do the authors use?",
                    "What are the main results?",
                ]
                cols = st.columns(len(starters))
                for col, text in zip(cols, starters):
                    if col.button(text, key=f"chip_{text}"):
                        st.session_state.pending = text
                        st.rerun()

    if question:
        earlier = list(st.session_state.history)
        st.session_state.history.append({"role": "user", "text": question})
        with st.chat_message("user", avatar="🙂"):
            st.write(question)

        with st.chat_message("assistant", avatar="🔎"):
            loader = st.empty()
            loader.markdown(
                '<div class="thinking"><span></span><span></span><span></span>'
                '<b>Searching your papers</b></div>',
                unsafe_allow_html=True,
            )
            result = rag.answer(question, docs=selected or None, history=earlier)
            loader.empty()

            st.write(result["text"])

            rewritten = None
            if result["search_query"].strip().lower() != question.strip().lower():
                rewritten = result["search_query"]
                searched_chip(rewritten)

            if result["warning"]:
                st.warning(result["warning"])
            source_cards(result["sources"])

        st.session_state.history.append({
            "role": "assistant",
            "text": result["text"],
            "sources": result["sources"],
            "warning": result["warning"],
            "rewritten": rewritten,
        })
