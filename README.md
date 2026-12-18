# PaperLens

Ask your research papers anything. PaperLens is a Streamlit app that lets you upload PDFs, index them, and ask questions in plain language. Answers come with citations pointing back to the papers they were drawn from.

## Features

- **Chat with your papers**: upload one or more PDFs and ask questions about them.
- **Follow-up questions**: a question-condensing step rewrites follow-ups like "What about its limitations?" into standalone questions before searching, so the retrieval step knows what "its" refers to.
- **Citations**: every answer shows the source chunks it used.
- **Multiple themes**: switch the look of the app from the sidebar.
- **Animated intro**: a short splash screen on first load.

## How it works

1. PDFs are split into text chunks.
2. Chunks are embedded and stored in a vector index.
3. Your question is condensed using the chat history.
4. The most relevant chunks are retrieved.
5. A language model answers using only those chunks and shows the citations.

## Project structure

```
paperlens/
├── app.py            # main Streamlit app
├── splash.py         # animated intro screen
├── fixes.py          # sidebar styling fixes
├── themes.py         # theme definitions
├── style.css         # global styles
├── requirements.txt  # Python dependencies
└── README.md
```

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/<your-username>/paperlens.git
cd paperlens

python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. To use another port:

```bash
streamlit run app.py --server.port 8570
```

## Configuration

If the app uses an API key, do not commit it. Keep it in a local `.streamlit/secrets.toml` file:

```toml
API_KEY = "your-key-here"
```

Add `.streamlit/secrets.toml` and `venv/` to `.gitignore`.

## Deploy on Streamlit Community Cloud

1. Push the project to a GitHub repository.
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Click **New app**, choose the repository, branch, and `app.py` as the main file.
4. Under **Advanced settings → Secrets**, paste the contents of your `secrets.toml`.
5. Click **Deploy**.

## Troubleshooting

- **`ModuleNotFoundError: splash`**: `splash.py` and `app.py` must be in the same folder.
- **Port already in use**: close the old Streamlit window or run on a different port.
- **Old look after an update**: hard refresh the browser with Ctrl + Shift + R.

## License

Add a license of your choice (for example MIT) before making the repository public.
