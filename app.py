"""Simple Streamlit interface for the MCP tool-calling agent."""
import asyncio
import streamlit as st
from agent import ask_agent
from database import initialize_database

st.set_page_config(page_title="MCP Tool-Calling Agent", page_icon="🤖", layout="centered")
initialize_database()
st.title("🤖 MCP Tool-Calling Agent")
st.caption("Ask questions about the sample company database. The agent discovers and calls MCP tools.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Example: Show the average salary in Data Science"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking and calling tools..."):
            try:
                answer = asyncio.run(ask_agent(prompt))
            except Exception as exc:
                answer = f"Something went wrong: {exc}"
            st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
