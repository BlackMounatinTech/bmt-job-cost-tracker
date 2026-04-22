"""
AI Assistant — ask plain-English questions. Claude uses tools to query live data.
"""

from bootstrap import bootstrap
bootstrap()

import streamlit as st

from data.store import get_projects
from tools.ai_assistant import chat

st.title("AI Assistant")
st.markdown("Ask questions about your jobs in plain English.")

if get_projects().empty:
    st.info("Load some job data first. The AI answers from what's in your data.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if not st.session_state.messages:
    st.markdown("")
    st.markdown("**Try asking:**")
    suggestions = [
        "Which projects are over budget?",
        "What are the biggest cost overruns right now?",
        "Summarize my pending change orders",
        "How is Northgate Industrial Park doing?",
    ]
    cols = st.columns(2)
    for i, q in enumerate(suggestions):
        if cols[i % 2].button(q, key=f"s_{i}", use_container_width=True):
            st.session_state.pending_question = q
            st.rerun()


def _ask(prompt: str):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    history = [m for m in st.session_state.messages[:-1] if isinstance(m.get("content"), str)]

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = chat(prompt, conversation_history=history)
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})


if "pending_question" in st.session_state:
    q = st.session_state.pop("pending_question")
    _ask(q)

if prompt := st.chat_input("Ask about your projects..."):
    _ask(prompt)

if st.session_state.messages:
    st.markdown("---")
    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()
