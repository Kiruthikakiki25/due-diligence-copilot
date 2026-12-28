import streamlit as st
from answer import answer_with_sources
from report import build_report

st.set_page_config(page_title="Due Diligence Copilot", page_icon="📊", layout="centered")
st.title("Due Diligence Copilot")
st.caption("Ask anything about the Infosys Annual Report 2025-26. Answers are cited and should be verified.")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Tools")
    if st.button("Generate full report"):
        with st.spinner("Building report..."):
            st.session_state.report = build_report()
    if "report" in st.session_state:
        st.download_button("Download report", st.session_state.report, "report.md")
    if st.button("Clear chat"):
        st.session_state.history = []

for role, content, sources in st.session_state.history:
    with st.chat_message(role):
        st.markdown(content)
        if sources:
            with st.expander("Sources"):
                for page, chunk in sources:
                    st.markdown(f"**Page {page}**")
                    st.text(chunk[:600])

if q := st.chat_input("Ask a question..."):
    st.session_state.history.append(("user", q, None))
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Searching the report..."):
            text, sources = answer_with_sources(q)
        text = text.replace("$", "\\$")
        st.markdown(text)
        with st.expander("Sources"):
            for page, chunk in sources:
                st.markdown(f"**Page {page}**")
                st.text(chunk[:600])
    st.session_state.history.append(("assistant", text, sources))

if "report" in st.session_state:
    with st.expander("Generated report", expanded=False):
        st.markdown(st.session_state.report.replace("$", "\\$"))