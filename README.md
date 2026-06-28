# Sales Force Agent

## Repository link

Public GitHub repository: `https://github.com/prajapati-chirag-216/sales-force.git`

> Replace the URL above with your actual public repository link before submission.

## Project structure

- `backend/`
  - `app.py` — FastAPI backend that manages the agent pipeline and streams intermediate progress.
  - `graph.py` — Defines the agent graph and execution flow.
  - `prompts.py` — Prompt templates for the research and sales agents.
  - `config/` — Node constants and agent state definitions.
  - `nodes/` — Research and sales nodes plus tool definitions.
  - `tools/` — Web search and webpage reader helper tools.
    - `web_search.py` — browser search via Tavily Search.
    - `webpage_reader.py` — page extraction using Playwright for JS-rendered sites.
  - `requirements.txt` — Python dependencies for the backend.
  - `schema.py` — Pydantic data models and schema definitions.
- `frontend/`
  - `app.py` — Streamlit UI for entering company details and showing results.

## Dependencies

The backend dependencies are listed in `backend/requirements.txt`. The main packages used are:

- `fastapi` — backend web API framework
- `uvicorn` — ASGI server for running FastAPI
- `streamlit` — lightweight web UI for the frontend
- `langgraph` — agent graph orchestration framework
- `langchain_core` — core LLM message abstractions
- `dotenv` — environment variable loading
- `markdownify` — optional markdown rendering helpers

## Setup and install

1. Clone the repository locally:

   ```bash
   git clone https://github.com/prajapati-chirag-216/sales-force.git
   cd "sales-force"
   ```

2. Create a Python virtual environment and activate it:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install backend dependencies:

   ```bash
   pip install -r backend/requirements.txt
   ```

4. Create a `.env` file in `backend/` if the agent needs API keys and other secrets.
   Take reference from `.env.example` file

## Running the project

### Start the backend

From the repository root:

```bash
python backend/app.py
```

This starts the FastAPI server on `http://0.0.0.0:8080` and exposes the endpoint:

- `POST /agent/run`

### Start the frontend

In a second terminal, from the repository root:

```bash
streamlit run frontend/app.py
```

The Streamlit UI opens in your browser and communicates with the backend.

If the backend is running on a different host or port, update the `Backend API URL` field in the Streamlit sidebar.

## Using the web interface

1. Open the Streamlit app in your browser.
2. Paste or type the company details into the `Company details` field. (it can be company name or it's url or any company related information)
3. Describe your product in the `Product description` field.
4. Click `Run analysis`.
5. Watch the live progress updates in the `Live steps` section.
6. Review the generated summary and fit evaluation.

## Design notes

This prototype is built as a small two-part system with a backend agent pipeline and a frontend Web UI. The backend uses `FastAPI` for a lightweight streaming API, and the pipeline is modeled with `langgraph` so agent states can move between a research node, optional tool execution, and a final sales evaluation node. The frontend is implemented with `Streamlit` to keep the demo easy to run and use without complex web development.

I chose these tools because they are fast to prototype in Python and support a clear separation between research and evaluation responsibilities. `FastAPI` is a natural fit for streaming status updates, while `Streamlit` gives an interactive interface with minimal code. `langgraph` helps enforce a step-by-step workflow where the research agent gathers facts first and a separate sales agent evaluates fit afterward.

To handle edge cases, the system validates required inputs before running and makes the agent prompts explicit about evidence requirements and unknown information. The research prompt tells the agent to report only facts, mark missing details as `Unknown`, and cite URLs when possible. The sales prompt is restricted to use only the research output, so the final evaluation is grounded in verified findings instead of extra speculation.

The research pipeline uses two tool types:

- `web_search.py` uses Tavily Search to perform a browser-like search query and return summarized results. This helps the agent quickly discover relevant company pages and external sources.
- `webpage_reader.py` uses Playwright to open a target URL, execute page JavaScript, and extract the rendered main content while excluding navigation, footer, sidebars, cookie popups etc.. This improves reliability for modern websites that require browser rendering before content appears.

The evaluation process is kept strict by splitting the work into two roles and adding explicit quality checks in the prompts. The sales agent is instructed to support every major claim with evidence, to avoid high scores when research is weak, and to lower confidence when the company profile is incomplete. If I had more time, I would add automated tests for prompt outputs, improve tool selection logic, and add caching with better multi-page scraping support to make research results more reliable.

## Current Scope

This prototype currently accepts one company per analysis request. The focus of this assignment is to demonstrate the complete end-to-end agent workflow—including research, evidence gathering, and sales fit evaluation—rather than batch processing.

Supporting multiple companies is a straightforward extension, as the pipeline is already stateless and processes each company independently. Batch execution can be implemented by iterating over a list of companies (or running requests in parallel) and aggregating the results, without requiring changes to the underlying agent logic.

The single-company interface was intentionally chosen to keep the demonstration simple, improve readability of intermediate reasoning steps, and make it easier to evaluate the agent's research and decision-making process.

## What I would improve with more time

This implementation focuses on delivering a complete end-to-end working prototype within the given time. With additional development time, I would improve the system in several areas:

- **Dedicated Website Discovery Pipeline:** My original design included a separate preprocessing pipeline that first resolves the company's official website, discovers important pages (About, Products, Solutions, Industries, Careers, etc.), generates lightweight page previews, indexes them into a vector database (ChromaDB), and retrieves only the most relevant pages for the research agent. This would significantly reduce unnecessary web searches, repetative llm calles, improve factual consistency, and lower latency at search time.

- **Semantic Retrieval instead of Repeated Search:** Rather than repeatedly calling search tools, the research agent would retrieve information from the indexed company pages using semantic search. This provides better coverage of company websites while reducing external API usage and improving determinism.

- **Circuit Breakers and Tool Limits:** Add circuit breakers to prevent excessive or repetitive tool calls, limit maximum search depth, detect duplicate searches, and gracefully terminate research once sufficient evidence has been collected.

- **Conversation and Context Summarization:** Introduce automatic message summarization to compress long conversations before passing them to downstream agents. This would reduce token consumption, improve context quality, and lower inference costs.

- **Guardrails and Security:** Add input validation and guardrails against prompt injection, jailbreak attempts, malicious webpage instructions, and untrusted external content before it reaches the LLM.

- **Caching Layer:** Cache search results, webpage content, and generated research reports to avoid repeated network requests and improve response time for frequently analyzed companies.
