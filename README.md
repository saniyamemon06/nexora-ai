# NEXORA AI — Python Data Science Internship Project

A dark, emerald-themed multi-workspace AI assistant built with Python and Streamlit.

## Features included
- AI Chat with four assistant modes
- Offline demo responses (no API key required)
- Optional Gemini-powered responses using the current Google Gen AI Python SDK
- Writing Studio for emails, captions, summaries, study notes and blog outlines
- Code Assistant for text-based Python review
- Document Intelligence for TXT, Markdown, PDF and DOCX text extraction/search
- SQLite chat records and user memory
- Responsive Streamlit layout

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install dependencies:
   `pip install -r requirements.txt`
4. Start the app:
   `streamlit run app.py`

## Enable live AI (optional)
Set an environment variable named `GEMINI_API_KEY` before starting Streamlit, or enter a key in the app's Settings page for the current session.

For Streamlit Community Cloud, add the key through **App settings → Secrets**, using:

```toml
GEMINI_API_KEY = "your-key-here"
```

Never commit API keys to GitHub. Provider availability, pricing and free-tier limits can change; verify current terms before use. The app works in Offline Demo Mode without a key.

## Deploy using GitHub + Streamlit Community Cloud
1. Create a GitHub repository named `nexora-ai`.
2. Upload `app.py`, `requirements.txt`, `README.md`, and the `.streamlit` folder.
3. Open Streamlit Community Cloud and sign in with GitHub.
4. Choose **New app**, select the repository and `app.py`.
5. Deploy. The first build may take a few minutes.

## Project limitations (be transparent in submission)
- Offline Demo Mode uses built-in response patterns, not a trained ML model or a live LLM.
- Gemini mode requires a valid Gemini API key, internet access, and a model available to that key/project.
- Document Q&A uses keyword-based passage matching, not semantic embeddings or RAG.
- Code Assistant reviews code as text; it does not execute code.
- Voice interaction, multi-user authentication, cloud database, and persistent hosted storage are not implemented in this version.

## Suggested project description
NEXORA AI is a Python-based interactive assistant platform that combines conversational interaction, writing support, code guidance and document text search in one interface. It demonstrates application development, text processing, file handling, SQLite storage and optional integration with a generative AI service.
