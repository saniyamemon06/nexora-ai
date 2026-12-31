import os, re, sqlite3, json, datetime
from collections import Counter
import streamlit as st

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None
try:
    from docx import Document
except Exception:
    Document = None

APP_NAME = "NEXORA AI"
DB_PATH = "nexora.db"

st.set_page_config(page_title=APP_NAME, page_icon="✦", layout="wide", initial_sidebar_state="expanded")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
:root { --bg:#080d0b; --panel:#101915; --panel2:#14221b; --green:#27d98a; --muted:#94a69c; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background: radial-gradient(circle at 80% 0%, #123324 0%, #080d0b 38%, #080d0b 100%); color:#edf7f0; }
[data-testid="stSidebar"] { background:#0b120e; border-right:1px solid #1b3025; }
h1,h2,h3 { font-family:'Space Grotesk',sans-serif !important; letter-spacing:-.5px; }
h1 { color:#f4fff8; }
p, label, .stMarkdown { color:#d8e6dd; }
.hero { padding:26px 28px; border:1px solid #234634; border-radius:22px; background:linear-gradient(135deg,rgba(26,66,45,.78),rgba(12,23,17,.92)); box-shadow:0 12px 40px #0005; margin-bottom:18px; }
.eyebrow { color:#62e8a7; text-transform:uppercase; font-size:11px; letter-spacing:2px; font-weight:700; }
.hero-title { font-family:'Space Grotesk'; font-size:38px; font-weight:700; line-height:1.08; margin:8px 0; }
.hero-sub { color:#a9bdb0; font-size:14px; }
.metric { padding:17px; background:#101a14; border:1px solid #203a2a; border-radius:16px; min-height:95px; }
.metric-label { color:#91a99a; font-size:12px; }
.metric-value { color:#45e69b; font:700 26px 'Space Grotesk'; margin-top:6px; }
.section-card { padding:18px; border:1px solid #203a2a; border-radius:16px; background:rgba(16,27,21,.88); margin:8px 0; }
.small-muted { color:#8fa497; font-size:12px; }
div.stButton > button { border-radius:12px; border:1px solid #28764c; background:linear-gradient(135deg,#1b9d60,#146c43); color:white; font-weight:700; min-height:42px; }
div.stButton > button:hover { border-color:#62e8a7; background:#18834f; color:white; }
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] { background:#0e1712 !important; color:#eefbf2 !important; border-color:#294333 !important; border-radius:11px !important; }
[data-testid="stChatMessage"] { background:#101a14; border:1px solid #203a2a; border-radius:16px; }
.stTabs [data-baseweb="tab"] { color:#a8b9ae; }
.stTabs [aria-selected="true"] { color:#4ce69e !important; }
hr { border-color:#20392a; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

def db():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.execute("""CREATE TABLE IF NOT EXISTS messages
        (id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, role TEXT, content TEXT, mode TEXT)""")
    con.execute("""CREATE TABLE IF NOT EXISTS profile
        (key TEXT PRIMARY KEY, value TEXT)""")
    con.commit()
    return con

conn = db()

def save_message(role, content, mode="Chat"):
    conn.execute("INSERT INTO messages(created,role,content,mode) VALUES(?,?,?,?)",
                 (datetime.datetime.now().isoformat(timespec="seconds"), role, content, mode))
    conn.commit()

def get_profile(key, default=""):
    row = conn.execute("SELECT value FROM profile WHERE key=?", (key,)).fetchone()
    return row[0] if row else default

def set_profile(key, value):
    conn.execute("INSERT OR REPLACE INTO profile(key,value) VALUES(?,?)", (key, value))
    conn.commit()

def words(text):
    return re.findall(r"[a-zA-Z0-9']+", text.lower())

def offline_answer(prompt, mode="General Assistant", memory=""):
    q = prompt.strip()
    low = q.lower()
    if not q:
        return "Type a message and I'll help you."
    if any(x in low for x in ["hello", "hi", "hey", "salam", "good morning", "good evening"]):
        return "Hey! I'm NEXORA AI. What would you like to work on today?"
    if "your name" in low or "who are you" in low:
        return "I'm NEXORA AI, an interactive assistant for learning, writing, brainstorming and everyday problem-solving."
    if any(x in low for x in ["what can you do", "help me", "features"]):
        return ("I can help with explanations, study planning, brainstorming, writing drafts, Python concepts, "
                "and questions about text documents you upload. Choose a specialised workspace from the sidebar.")
    if "python" in low and ("list" in low or "tuple" in low):
        return "In Python, a **list** is ordered and mutable (`[1, 2]`), while a **tuple** is ordered and immutable (`(1, 2)`). Use a list when values may change and a tuple for fixed collections."
    if "data science" in low:
        return "Data science combines statistics, programming and domain knowledge to extract useful insights from data. A typical workflow is: define a question → collect data → clean it → explore it → model it → communicate findings."
    if "machine learning" in low:
        return "Machine learning is a part of AI where systems learn patterns from examples. Common types include supervised learning (labelled data), unsupervised learning (finding structure) and reinforcement learning (learning through feedback)."
    if any(x in low for x in ["thank", "thanks"]):
        return "You're welcome! What shall we work on next?"
    if mode == "Study Coach":
        return ("Let's break this into manageable steps:\n\n1. Identify the main concept in your question.\n"
                "2. Learn the definition in simple language.\n3. Review one example.\n4. Try explaining it in your own words.\n\n"
                "Share your subject or chapter for a more focused explanation.")
    if mode == "Code Assistant":
        return ("I can help reason through code, explain errors and suggest a structure. This offline mode doesn't execute code. "
                "Paste the code and the exact error message, and I'll help you inspect it.")
    if mode == "Creative Partner":
        return "Let's explore a few directions. Start with the audience, the goal and the tone you want. I can then turn your idea into a structured concept."
    if memory:
        return f"I can use this saved context: {memory}\n\nFor a detailed answer, connect an AI provider in Settings. In offline mode, I can still help with built-in guidance and document search."
    return ("I'm running in **Offline Demo Mode**, so I can answer common built-in topics and help search uploaded documents, "
            "but I don't have a live language model connected. Open **Settings** to add an optional Gemini API key for richer AI responses.")

def get_gemini_key():
    """Read the Gemini key from Streamlit Secrets, environment, or this session."""
    key = ""
    try:
        key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        pass
    return key or os.getenv("GEMINI_API_KEY", "").strip() or st.session_state.get("api_key", "").strip()


def gemini_answer(prompt, history, mode, memory):
    key = get_gemini_key()
    if not key:
        return None
    try:
        from google import genai
        client = genai.Client(api_key=key)

        previous_turns = []
        for item in (history or [])[-12:]:
            role = item.get("role", "user")
            parts = item.get("parts", [])
            text_parts = []
            for part in parts:
                if isinstance(part, str):
                    text_parts.append(part)
                elif isinstance(part, dict) and part.get("text"):
                    text_parts.append(str(part["text"]))
            if text_parts:
                label = "User" if role == "user" else "NEXORA AI"
                previous_turns.append(f"{label}: {' '.join(text_parts)}")

        system_prompt = (
            "You are NEXORA AI, a helpful, accurate and practical AI assistant. "
            f"Current workspace: {mode}. Saved user context: {memory or 'None'}. "
            "Answer the user's actual question directly, explain clearly, use examples when useful, "
            "admit uncertainty instead of inventing facts, and match the user's language when possible."
        )
        conversation = "\\n".join(previous_turns)
        full_prompt = (
            f"{system_prompt}\\n\\nRecent conversation:\\n"
            f"{conversation or 'No previous conversation.'}\\n\\n"
            f"User's latest message:\\n{prompt}"
        )
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=full_prompt
        )
        answer = getattr(response, "text", None)
        if answer and answer.strip():
            return answer.strip()
        return "Gemini responded, but no text was returned. Please try asking in a different way."
    except Exception as e:
        message = str(e).lower()
        if any(term in message for term in ["api key not valid", "invalid api key", "unauthorized", "401"]):
            return ("Gemini rejected the API key. Check that the key was copied completely from Google AI Studio "
                    "and that it belongs to a Gemini API project. Do not share the key here.")
        if any(term in message for term in ["permission", "forbidden", "403"]):
            return ("Gemini access was denied for this key or project. Check the API key's project access "
                    "and whether the Gemini API is enabled.")
        if any(term in message for term in ["not found", "404", "model"]):
            return ("The selected Gemini model is not available for this API key or endpoint. "
                    "Check model availability in Google AI Studio.")
        if any(term in message for term in ["quota", "resource_exhausted", "429", "rate"]):
            return ("Gemini's request limit has been reached for now. Check your Google AI Studio usage and limits, "
                    "then try again later.")
        if any(term in message for term in ["timeout", "connection", "network"]):
            return "NEXORA AI could not reach Gemini because of a connection problem. Please try again."
        return f"Gemini connection error: {str(e)[:300]}"

def assistant_reply(prompt, mode="General Assistant"):
    memory = get_profile("memory", "")
    result = gemini_answer(prompt, st.session_state.get("gemini_history", []), mode, memory)
    if result is None:
        result = offline_answer(prompt, mode, memory)
    return result

def extract_text(upload):
    name = upload.name.lower()
    data = upload.getvalue()
    if name.endswith(".txt") or name.endswith(".md"):
        return data.decode("utf-8", errors="ignore")
    if name.endswith(".pdf") and PdfReader:
        import io
        reader = PdfReader(io.BytesIO(data))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if name.endswith(".docx") and Document:
        import io
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    return ""

def document_answer(text, question):
    paras = [p.strip() for p in re.split(r"\n+|(?<=[.!?])\s+", text) if len(p.strip()) > 25]
    q = set(words(question))
    scored = []
    for p in paras:
        tokens = set(words(p))
        score = len(q & tokens) / max(1, len(q))
        if score:
            scored.append((score, p))
    scored.sort(reverse=True)
    if not scored:
        return "I couldn't find a clearly matching passage in this document. Try using key terms that appear in the file."
    return "Here are the most relevant passages I found in your document:\n\n" + "\n\n".join("• " + p[:850] for _, p in scored[:4])

def writing_output(kind, topic, tone, audience, length):
    starters = {
        "Email": f"Subject: {topic}\n\nHello [Name],\n\nI hope you are doing well. I am writing regarding {topic.lower()}.\n\n[Add the key details and any relevant context here.]\n\nThank you for your time and consideration.\n\nBest regards,\n[Your Name]",
        "Social media caption": f"{topic}\n\nA little progress, a lot of learning, and a reason to keep creating. ✦\n\n#Learning #Growth #NEXORAAI",
        "Summary": f"Topic: {topic}\n\nKey idea: {topic}.\n\nMain points:\n• Introduce the topic and its purpose.\n• Explain the most important details.\n• Include an example or supporting point.\n• End with the main takeaway.",
        "Study notes": f"# {topic}\n\n## Simple explanation\n{topic} can be understood by breaking it into its main ideas.\n\n## Key points\n1. Definition and purpose\n2. Important features\n3. How it works\n4. Example\n5. Advantages and limitations\n\n## Quick revision\nExplain the concept in your own words and practise one example.",
        "Blog outline": f"# {topic}\n\n- Introduction: why this topic matters\n- Background and context\n- Main ideas and examples\n- Practical takeaways\n- Conclusion"
    }
    return starters.get(kind, starters["Summary"]) + f"\n\nTone: {tone} | Audience: {audience} | Length target: {length}"

if "messages" not in st.session_state:
    st.session_state.messages = []
if "gemini_history" not in st.session_state:
    st.session_state.gemini_history = []
if "doc_text" not in st.session_state:
    st.session_state.doc_text = ""
if "doc_name" not in st.session_state:
    st.session_state.doc_name = ""

with st.sidebar:
    st.markdown("## ✦ NEXORA **AI**")
    st.caption("INTELLIGENCE, IN ONE PLACE")
    st.markdown("---")
    page = st.radio("WORKSPACES", ["✦ Overview", "◉ AI Chat", "✎ Writing Studio", "⌘ Code Assistant", "▤ Document Intelligence", "◌ Settings"], label_visibility="visible")
    st.markdown("---")
    st.markdown("**AI STATUS**")
    connected = bool(get_gemini_key())
    st.markdown("🟢 Gemini key configured" if connected else "🟡 Offline Demo Mode")
    st.caption("Your data is stored in this app's local SQLite database.")
    if st.button("Clear current chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.gemini_history = []
        st.rerun()

if page == "✦ Overview":
    st.markdown("""<div class="hero"><div class="eyebrow">WELCOME TO YOUR AI WORKSPACE</div>
    <div class="hero-title">Think bigger.<br><span style="color:#45e69b">Create smarter.</span></div>
    <div class="hero-sub">One workspace for conversations, ideas, code and knowledge.</div></div>""", unsafe_allow_html=True)
    count = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    c1,c2,c3 = st.columns(3)
    for col, label, val in [(c1,"MESSAGES SAVED",str(count)),(c2,"WORKSPACES","5"),(c3,"AI ENGINE","Key Configured" if connected else "Offline")]:
        with col: st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{val}</div></div>', unsafe_allow_html=True)
    st.markdown("### Explore your workspace")
    a,b = st.columns(2)
    with a:
        st.markdown('<div class="section-card"><h3>◉ AI Chat</h3><p>Ask questions, explore ideas and get help with everyday tasks.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-card"><h3>✎ Writing Studio</h3><p>Build emails, study notes, summaries and social captions.</p></div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="section-card"><h3>⌘ Code Assistant</h3><p>Understand Python, debug code and plan programming projects.</p></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-card"><h3>▤ Document Intelligence</h3><p>Upload a document and search for relevant information.</p></div>', unsafe_allow_html=True)
    st.info("Tip: Add an optional Gemini API key in Settings to enable live AI-generated responses. No key is required to explore the offline features.")

elif page == "◉ AI Chat":
    st.markdown("## ◉ AI Chat")
    mode = st.selectbox("Choose assistant personality", ["General Assistant","Study Coach","Code Assistant","Creative Partner"])
    st.caption("NEXORA AI adapts its response style to the selected mode.")
    for item in st.session_state.messages:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
    prompt = st.chat_input("Message NEXORA AI...")
    if prompt:
        st.session_state.messages.append({"role":"user","content":prompt})
        save_message("user", prompt, mode)
        with st.chat_message("user"): st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("NEXORA is thinking..."):
                answer = assistant_reply(prompt, mode)
                st.markdown(answer)
        st.session_state.messages.append({"role":"assistant","content":answer})
        save_message("assistant", answer, mode)
        if connected:
            st.session_state.gemini_history.extend([
                {"role":"user","parts":[prompt]},
                {"role":"model","parts":[answer]}
            ])
        st.rerun()

elif page == "✎ Writing Studio":
    st.markdown("## ✎ Writing Studio")
    st.write("Turn a rough idea into a structured first draft.")
    with st.form("writer"):
        kind = st.selectbox("What would you like to create?", ["Email","Social media caption","Summary","Study notes","Blog outline"])
        topic = st.text_area("Topic or key information", placeholder="Describe what you want to write about...")
        c1,c2 = st.columns(2)
        with c1: tone = st.selectbox("Tone", ["Professional","Friendly","Confident","Simple","Creative"])
        with c2: audience = st.selectbox("Audience", ["General","Students","Colleagues","Customers","Social media"])
        length = st.selectbox("Length", ["Short","Medium","Detailed"])
        submitted = st.form_submit_button("Generate draft", use_container_width=True)
    if submitted:
        if not topic.strip(): st.warning("Please enter a topic first.")
        else:
            output = writing_output(kind, topic, tone, audience, length)
            st.markdown("### Your draft")
            st.text_area("Editable draft", value=output, height=300)
            st.download_button("Download draft (.txt)", output, file_name="nexora_draft.txt")

elif page == "⌘ Code Assistant":
    st.markdown("## ⌘ Code Assistant")
    st.write("Explain code, inspect errors and plan a solution.")
    code = st.text_area("Paste your Python code", height=220, placeholder="print('Hello, NEXORA!')")
    question = st.text_input("What do you want help with?", placeholder="Explain this code / find a bug / improve readability")
    if st.button("Review code", use_container_width=True):
        if not code.strip(): st.warning("Paste some code first.")
        else:
            prompt = f"Please help with this Python code. Request: {question or 'Explain what it does'}\n\n{code}"
            reply = assistant_reply(prompt, "Code Assistant")
            st.markdown("### Review")
            st.markdown(reply)
            st.caption("Note: This workspace reviews code as text; it does not execute untrusted code.")

elif page == "▤ Document Intelligence":
    st.markdown("## ▤ Document Intelligence")
    st.write("Upload a text, PDF or Word document and ask questions about its contents.")
    upload = st.file_uploader("Choose a file", type=["txt","md","pdf","docx"])
    if upload:
        extracted = extract_text(upload)
        if extracted:
            st.session_state.doc_text = extracted
            st.session_state.doc_name = upload.name
            st.success(f"Loaded {upload.name} · {len(extracted):,} characters")
        else:
            st.error("Could not extract text. Check that the file is readable and not a scanned image.")
    if st.session_state.doc_text:
        st.markdown(f"**Current document:** {st.session_state.doc_name}")
        q = st.text_input("Ask a question about this document", placeholder="What are the main points?")
        if st.button("Find answers", use_container_width=True):
            if q.strip():
                answer = document_answer(st.session_state.doc_text, q)
                st.markdown("### Results")
                st.markdown(answer)
        with st.expander("Preview extracted text"):
            st.text(st.session_state.doc_text[:5000])
    else:
        st.info("Supported formats: TXT, Markdown, PDF and DOCX. Scanned-image PDFs may need OCR, which is not included in this version.")

elif page == "◌ Settings":
    st.markdown("## ◌ Settings")
    st.markdown("### Optional live AI connection")
    st.write("You can use the offline features without an API key. To enable richer live responses, add a Gemini API key.")
    key = st.text_input("Gemini API key (session only)", type="password", value=st.session_state.get("api_key",""), help="For deployment, use Streamlit Secrets. Never share this key.")
    if st.button("Save key for this session"):
        st.session_state.api_key = key.strip()
        st.success("Key saved for this session." if key.strip() else "API key cleared.")
    st.caption("Never share your API key or commit it to GitHub. Check the provider's current free-tier limits before use.")
    if st.button("Test Gemini connection", use_container_width=True):
        if not get_gemini_key():
            st.warning("No Gemini key found. Add GEMINI_API_KEY in Streamlit Secrets first.")
        else:
            with st.spinner("Testing Gemini connection..."):
                test_result = gemini_answer(
                    "Reply with exactly: NEXORA connection successful.",
                    [], "General Assistant", ""
                )
            error_markers = (
                "Gemini rejected the API key", "Gemini access was denied",
                "selected Gemini model is not available",
                "Gemini's request limit has been reached",
                "could not reach Gemini", "Gemini connection error"
            )
            if test_result and any(marker in test_result for marker in error_markers):
                st.error(test_result)
            elif test_result:
                st.success("Gemini connection test passed. NEXORA AI can now generate live responses.")
            else:
                st.error("No Gemini key was found. Check Streamlit Secrets.")

    st.markdown("---")
    st.markdown("### Personal memory")
    memory = st.text_area("A few details NEXORA can use as context", value=get_profile("memory",""), placeholder="Example: I am learning Python and prefer simple explanations.")
    if st.button("Save memory"):
        set_profile("memory", memory.strip())
        st.success("Memory saved in the app database.")
    st.markdown("---")
    st.markdown("### Privacy and data")
    st.write("Chat records and saved memory are stored in a local SQLite database file (`nexora.db`). On hosted free services, local files may reset or be ephemeral. Do not upload confidential or sensitive documents.")
    if st.button("Delete saved chat records", type="secondary"):
        conn.execute("DELETE FROM messages")
        conn.commit()
        st.session_state.messages = []
        st.success("Saved chat records deleted.")
