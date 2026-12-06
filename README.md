# MCP Tool-Calling AI Agent

A beginner-friendly portfolio project: a LangGraph agent discovers tools exposed by a local Model Context Protocol (MCP) server, calls them when needed, and answers using a Groq-hosted LLM. The MCP server exposes a small SQLite database containing synthetic employee records plus a safe arithmetic tool.

## Architecture

`User -> Streamlit/CLI -> LangGraph agent -> MCP client -> MCP server -> SQLite/Python tools`

## Application output

The Streamlit interface uses the MCP tools to answer questions about the sample employee database:

![Streamlit agent output](assets/streamlit-agent-output.png)

## Requirements

- Python 3.11 recommended
- A Groq API key (https://console.groq.com/keys)
- Internet connection for installing packages and calling the model API

## Setup (Windows PowerShell)

```powershell
cd mcp_tool_calling_agent
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace `your_groq_api_key_here` with your actual key. Never upload `.env` to GitHub.

Initialize the sample database:

```powershell
python database.py
```

Run the terminal version:

```powershell
python agent.py
```

Run the Streamlit interface:

```powershell
streamlit run app.py
```

## Try these prompts

- Find employee 102.
- List all employees in Data Science.
- What is the average salary in Engineering?
- Compare the employee count across departments.
- Calculate (1250 + 750) * 3.
- Is employee 999 in the database?

## How tool calling works

1. `server.py` registers Python functions using `@mcp.tool()`.
2. The MCP server runs over stdio. The agent starts it as a subprocess.
3. `MultiServerMCPClient` discovers the available MCP tools.
4. LangGraph gives those tools to the LLM-backed agent.
5. The model selects a tool when the question needs external data or calculation.
6. The MCP client sends the tool call to the server; the result is returned to the agent.
7. The agent produces a human-readable answer.

## Security choices in this demo

- The server exposes a small allowlist of read-only database tools.
- SQL values are parameterized; user text is never interpolated into SQL.
- The arithmetic tool parses a restricted AST instead of using `eval`.
- The agent is instructed not to use arbitrary shell, file, or network access.
- The database contains synthetic sample data only.
- API credentials belong in `.env`, which is ignored by Git.

For a production deployment, add user authentication, per-user authorization, audit logs, rate limits, secret management, transport authentication for remote MCP servers, and explicit approval for write/destructive actions. Do not expose a local stdio server directly to the public internet.

## Troubleshooting

- **`GROQ_API_KEY is missing`**: check that `.env` exists beside `agent.py` and contains a valid key.
- **`python` launches the wrong interpreter on Windows**: set `PYTHON_EXECUTABLE` in `.env` to the full path of the virtual environment's Python executable.
- **MCP import/API mismatch**: keep `mcp` below version 2 for this FastMCP v1 example, then reinstall with `pip install -r requirements.txt`.
- **Model unavailable**: set `GROQ_MODEL` in `.env` to a model currently enabled for your Groq account.

## Suggested GitHub description

An MCP-powered AI agent built with Python, LangGraph, Groq, and SQLite. It discovers tools from a local MCP server, retrieves business data, performs safe calculations, and answers natural-language questions through a Streamlit interface.
