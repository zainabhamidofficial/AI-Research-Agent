import os

import streamlit as st

from agent import search_web, write_report

st.set_page_config(page_title="AI Research Agent", page_icon="🔎", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;800&display=swap');
h1, h2, h3 { font-family: 'Bricolage Grotesque', sans-serif !important; }
.hero { background:#22272B; border-radius:28px 28px 28px 6px; padding:2rem 1.6rem;
        margin-bottom:1.5rem; box-shadow:8px 8px 0 #10B981; }
.hero h1 { color:#FFFFFF; font-size:clamp(2rem,7vw,3.2rem); margin:0; padding:0; line-height:1.05; }
.hero p { color:#FFFFFF; margin:.7rem 0 0; font-size:1.05rem; }
.stButton button, .stDownloadButton button { font-weight:700; min-height:3rem; }
.stTextInput input { font-size:1.05rem; }
[class*="st-key-history_"] button { justify-content:flex-start; min-height:2.4rem;
  padding:0 .7rem; font-weight:400; border:0; background:transparent; }
[class*="st-key-history_"] button:hover { background:#30363B; }
[class*="st-key-history_"] button::before { content:""; flex:none; width:7px; height:7px;
  border:1.5px solid #9AA4AB; border-radius:50%; margin-right:.7rem; }
[class*="st-key-history_"] button div { min-width:0; justify-content:flex-start; }
[class*="st-key-history_"] button p { white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
</style>
<div class="hero">
  <h1>AI Research Agent</h1>
  <p>From question to cited report. Verify, then trust.</p>
</div>
""", unsafe_allow_html=True)


def get_api_key() -> str:
    try:
        return st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):
        return os.getenv("GEMINI_API_KEY", "")


def use_example():
    if st.session_state.example:
        st.session_state.topic = st.session_state.example


st.pills(
    "Try an example",
    ["AI in UI/UX design", "Solid-state batteries", "Effects of sleep on memory"],
    key="example",
    on_change=use_example,
)
st.session_state.setdefault("history", [])

topic = st.text_input("Research topic", key="topic", max_chars=200,
                      placeholder="e.g. How dark mode affects readability")
with st.sidebar:
    st.header("Report settings")
    depth = st.segmented_control("Efforts", ["Quick", "Standard", "Deep"], default="Standard")
limit, words = {"Quick": (6, 400), "Standard": (10, 800), "Deep": (16, 1400)}[depth or "Standard"]

if st.button("Write my report", type="primary", width="stretch"):
    api_key = get_api_key()
    if not topic.strip():
        st.warning("Enter a topic first.")
    elif not api_key:
        st.error("No API key found. Add GEMINI_API_KEY to your secrets (see the README).")
    else:
        st.session_state.pop("current", None)
        with st.status("Searching the web…", expanded=True) as status:
            try:
                sources = search_web(topic.strip(), limit)
                if not sources:
                    status.update(label="No results found", state="error")
                    st.write("Search may be rate limited. Wait a minute or reword the topic.")
                else:
                    st.write(f"Found {len(sources)} sources.")
                    report, model = write_report(topic.strip(), sources, words, api_key, st.write)
                    st.session_state.history.append((topic.strip(), report, model, sources))
                    st.session_state.current = len(st.session_state.history) - 1
                    status.update(label="Report ready", state="complete", expanded=False)
            except Exception as error:
                status.update(label="Something went wrong", state="error")
                st.code(str(error)[:800])

def open_report(index):
    st.session_state.current = index
    st.session_state.topic = st.session_state.history[index][0]


# Drawn after generation so a new report shows up immediately.
with st.sidebar:
    st.header("Chats History")
    if not st.session_state.history:
        st.caption("Your reports will appear here.")
    for index in reversed(range(len(st.session_state.history))):
        st.button(st.session_state.history[index][0], key=f"history_{index}",
                  on_click=open_report, args=(index,), width="stretch")

if "current" in st.session_state:
    st.markdown(f"<style>.st-key-history_{st.session_state.current} button "
                "{ background:#30363B !important; }</style>", unsafe_allow_html=True)
    saved_topic, report, model, sources = st.session_state.history[st.session_state.current]
    references = "\n".join(f"{i}. [{s['title']}]({s['url']})" for i, s in enumerate(sources, 1))
    st.caption(f"Written by {model}. AI makes mistakes, so check important claims.")
    report_tab, source_tab = st.tabs(["Report", f"Sources ({len(sources)})"])
    with report_tab:
        with st.container(border=True):
            st.markdown(report)
    with source_tab:
        st.markdown(references)
    st.download_button(
        "Download report", f"{report}\n\n## Sources\n\n{references}",
        file_name=f"{saved_topic[:40].replace(' ', '_').replace('/', '-')}.md",
        mime="text/markdown", width="stretch", on_click="ignore",
    )
