"""LangGraph agent that discovers and calls tools from the local MCP server."""
import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SYSTEM_PROMPT = """You are a helpful company-data assistant.
Use the available MCP tools whenever a question requires employee or company data
or arithmetic. Never invent employee records or business figures. Explain results
clearly, include currency as INR (₹), and say when no matching record exists.
The database contains synthetic demo data, not real employee information.
Only use the tools provided; do not attempt arbitrary file, shell, or network access.
"""


def build_agent():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to your .env file.")

    model = ChatGroq(
        model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        temperature=0,
        api_key=api_key,
    )
    server_path = BASE_DIR / "server.py"
    client = MultiServerMCPClient(
        {
            "company_data": {
                "command": os.getenv("PYTHON_EXECUTABLE", "python"),
                "args": [str(server_path)],
                "transport": "stdio",
            }
        }
    )
    return client, model


async def ask_agent(question: str) -> str:
    client, model = build_agent()
    tools = await client.get_tools()
    agent = create_react_agent(model, tools, prompt=SYSTEM_PROMPT)
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
    return result["messages"][-1].content


async def main():
    print("MCP Tool-Calling Agent — type 'exit' to quit")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in {"exit", "quit"}:
            break
        if question:
            try:
                print("\nAgent:", await ask_agent(question))
            except Exception as exc:
                print(f"\nError: {exc}")


if __name__ == "__main__":
    asyncio.run(main())
