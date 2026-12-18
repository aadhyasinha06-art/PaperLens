"""One place to talk to the LLM.

- If GROQ_API_KEY is set (Streamlit secrets or environment variable), Groq is used. This works on the cloud.
- Otherwise local Ollama is used, so your laptop setup keeps working.

The Groq model is chosen automatically from the models your key can really use,
so a retired model name will not break the app.
"""
import os

# Tried in this order; the first one your key can use wins.
GROQ_PREFERRED = [
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b",
]
OLLAMA_MODEL = "llama3.2"

_groq_model = None


def _get_key():
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key
    try:
        import streamlit as st
        return st.secrets.get("GROQ_API_KEY")
    except Exception:
        return None


def _pick_groq_model(client):
    """Ask Groq which models are available and choose a text chat model."""
    global _groq_model
    if _groq_model:
        return _groq_model

    ids = [m.id for m in client.models.list().data]
    for name in GROQ_PREFERRED:
        if name in ids:
            _groq_model = name
            return name

    skip = ("whisper", "guard", "tts", "playai", "compound", "safeguard", "orpheus")
    for i in ids:
        if not any(s in i.lower() for s in skip):
            _groq_model = i
            return i

    raise RuntimeError("No usable Groq chat model found for this API key. Models seen: " + ", ".join(ids))


def chat(prompt, max_tokens=None):
    """Send one prompt, get the reply text back."""
    key = _get_key()

    if key:
        from groq import Groq
        client = Groq(api_key=key)
        kwargs = {}
        if max_tokens:
            kwargs["max_tokens"] = max_tokens
        resp = client.chat.completions.create(
            model=_pick_groq_model(client),
            messages=[{"role": "user", "content": prompt}],
            **kwargs,
        )
        return resp.choices[0].message.content.strip()

    import ollama  # only needed on your own computer
    options = {"num_predict": max_tokens} if max_tokens else None
    resp = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options=options,
    )
    return resp["message"]["content"].strip()
