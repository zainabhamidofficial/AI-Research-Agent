import os

import streamlit as st

from agent import search_web, write_report

st.set_page_config(page_title="Research Buddy", page_icon="🔎", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;800&display=swap');
h1, h2, h3 { font-family: 'Bricolage Grotesque', sans-serif !important; }
.hero { background:#3B2FD9; border-radius:28px 28px 28px 6px; padding:2rem 1.6rem;
        margin-bottom:1.5rem; box-shadow:8px 8px 0 #FFC931; }
.hero h1 { color:#FFFFFF; font-size:clamp(2rem,7vw,3.2rem); margin:0; padding:0; line-height:1.05; }
.hero p { color:#FFFFFF; margin:.7rem 0 0; font-size:1.05rem; }
.stButton button, .stDownloadButton button { font-weight:700; min-height:3rem; }
.stTextInput input { font-size:1.05rem; }
</style>
<div class="hero">
  <h1>Research Buddy</h1>
  <p>Type a topic. Get a report with sources you can check.</p>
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
topic = st.text_input("Research topic", key="topic", max_chars=200,
                      placeholder="e.g. How dark mode affects readability")
with st.sidebar:
    st.header("Report settings")
    depth = st.segmented_control("Report length", ["Quick", "Standard", "Deep"], default="Standard")
    write_clicked = st.button("Write my report", type="primary", width="stretch")
limit, words = {"Quick": (6, 400), "Standard": (10, 800), "Deep": (16, 1400)}[depth or "Standard"]

if write_clicked:
    api_key = get_api_key()
    if not topic.strip():
        st.warning("Enter a topic first.")
    elif not api_key:
        st.error("No API key found. Add GEMINI_API_KEY to your secrets (see the README).")
    else:
        st.session_state.pop("result", None)
        with st.status("Searching the web…", expanded=True) as status:
            try:
                sources = search_web(topic.strip(), limit)
                if not sources:
                    status.update(label="No results found", state="error")
                    st.write("Search may be rate limited. Wait a minute or reword the topic.")
                else:
                    st.write(f"Found {len(sources)} sources.")
                    report, model = write_report(topic.strip(), sources, words, api_key, st.write)
                    st.session_state.result = (topic.strip(), report, model, sources)
                    status.update(label="Report ready", state="complete", expanded=False)
            except Exception as error:
                status.update(label="Something went wrong", state="error")
                st.code(str(error)[:800])

if "result" in st.session_state:
    saved_topic, report, model, sources = st.session_state.result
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
