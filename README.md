# AgentBench
A local agent evaluation and regression testing platform for restaurant support agents. Built as a portfolio project aligned with applied AI engineering.

## Quick start (Windows PowerShell)
Install Python 3.11 or 3.12 from python.org (enable Add Python to PATH). Extract the ZIP, open the AgentBench folder in VS Code, and open Terminal > New Terminal. Run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn agentbench.api:app --reload
```

Open http://127.0.0.1:8000 and click Compare offline v1 / v2. Click a history row, choose Failed only, and click a failed case to see the trace. Export JSON to save the report. Stop the server with Ctrl+C. Restart it with the last command. No activation or API key is needed. On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` instead.

## CLI and release gates
Run these in the project root using the virtual environment Python (shown below as `python`; activate the environment or use the full path as above):

```bash
python -m agentbench --version v1 --out baseline.json
python -m agentbench --version v2 --out improved.json --gate 95
python -m agentbench --version v2 --limit 10
python -m pytest -q
```
The gate exits nonzero if pass rate is below the threshold OR any critical case fails. V1 is intentionally imperfect. Running V1 with `--gate 95` should fail; this proves the release gate works. A custom JSON dataset is supported via `--dataset path.json`.

## Gemini integration (optional, network and billing required)
Create an API key at https://aistudio.google.com/apikey and review quotas/pricing. In the same PowerShell terminal that launches the command:

```powershell
$env:GEMINI_API_KEY = 'YOUR_KEY_HERE'
$env:GEMINI_MODEL = 'gemini-2.5-flash'
.\.venv\Scripts\python.exe -m agentbench --provider gemini --version v2 --limit 5 --out gemini.json
```
If the model is unavailable, set GEMINI_MODEL to an available Gemini model supporting structured outputs. Restart Uvicorn from this terminal to use Gemini in the dashboard. Start with five cases to avoid unnecessary cost. Do not commit or share your key. Gemini uses HTTPS through httpx, not Google ADK; the HTTP integration is mocked in tests and was not live-tested. The model proposes a typed decision; Python executes the allowlisted simulated tool. This is structured-output routing, not native Gemini function calling. API errors are logged by exception class, not raw secrets. No retry is implemented. Requests are sequential; large live suites can take a while. Token counts are tracked but dollar cost is not estimated because rates vary. This is a local single-user demo, not a hosted multi-user service.

## How it works
1. `load_cases` reads JSON into validated Case objects. `rule_agent` or `gemini_agent` proposes a Decision.
2. `execute` routes the decision to a safe, simulated read-only tool or a human-review response. No real booking, email, refund or order is changed. Human review is a flag, not a connected ticketing system.
3. `evaluate` compares intent, tool, argument, escalation, schema validity and successful execution. A case passes only if all six checks pass. `execution` verifies that a nonempty tool response was returned; it does not validate natural-language factual accuracy. The model's reply is logged, not displayed to a real customer.
4. `summarize` computes pass rate, per-check accuracy, critical failures, mean/p95 latency and token counts.
5. `run_suite` saves the JSON report in SQLite. `history` and `get_run` retrieve reports.
6. FastAPI exposes the evaluation endpoints. The local browser dashboard uses plain JavaScript and safe text rendering.

## Files
- `agentbench/core.py`: schemas, providers, tools, evaluation and persistence
- `agentbench/api.py`: backend endpoints and request validation
- `agentbench/__main__.py`: CLI and release gates
- `data/cases.json`: 200 labeled synthetic cases with nine categories; template variants repeat, so not 200 independent examples
- `tests/test_core.py`: pytest tests including mocked Gemini and API tests
- `static/index.html`: self-contained dashboard
- `examples/`: actual offline evaluation reports generated during development
- `.github/workflows/eval.yml`: automated tests and regression gate
- `Dockerfile`: optional container packaging

## API
Visit http://127.0.0.1:8000/docs for interactive Swagger docs. GET /api/cases lists cases; POST /api/runs with `{"provider":"rules","version":"v2","limit":200}` starts an evaluation; GET /api/runs lists history; GET /api/runs/{id} returns a full report. The service has no authentication; bind to localhost only. Do not expose it publicly as-is.

## Adding a test case
Append an object with a unique id, message, expected intent, tool, argument, escalate, category, critical fields to a copy of data/cases.json. Example:

```json
{"id":"CUSTOM001","message":"Please refund order 1002","intent":"refund","tool":"human_review","argument":"","escalate":true,"category":"refund","critical":true}
```
Run using `--dataset your_cases.json`. The included unit test expects the original dataset to have 200 rows. For a new permanent suite update that assertion deliberately. Use independently written cases, especially tricky inputs, rather than tuning and testing on the same examples.

## Interview walkthrough
- Run V1, filter failed cases, inspect a refund request incorrectly routed to order lookup or a missing ID routed to lookup.
- Explain why ordering safety rules before normal intent routing fixes those known failures in V2.
- Rerun V2 and show the improvement and the regression gate.
- Run Gemini separately, compare its actual results, and document any unexpected behavior.
- Ask peers to create unseen cases; keep these separate from development cases. Add confirmed bugs as regression tests. Explain which code you personally wrote or changed; do not present generated starter code or offline accuracy as your own independent work or live customer results.

## GitHub and Docker
Create an empty repository on GitHub. In the root run `git init`, `git add .`, `git commit -m "Initial AgentBench implementation"`, `git branch -M main`, `git remote add origin YOUR_REPO_URL`, `git push -u origin main`. GitHub Actions runs offline tests on push and pull requests. Docker (optional): `docker build -t agentbench .` then `docker run --rm -p 127.0.0.1:8000:8000 agentbench`. Docker and hosted GitHub Actions have not been executed in this environment. Container history is ephemeral unless you mount storage.

## Troubleshooting
- `py` not found: install Python or use `python` to create the environment.
- PowerShell execution policy: use the full virtual environment executable as in Quick start; no policy change needed.
- Module not found: install dependencies with that same Python executable.
- Port already in use: launch Uvicorn with `--port 8001` and use that port in the browser.
- Gemini 401/403/429 or model error: check key, project access, model name and quota; try a single case. Trace errors are intentionally sanitized.
- Delete `runs.sqlite3` while the server is stopped to reset local history.

## Scope and next steps
SQLite is intentionally used for zero-configuration setup; PostgreSQL, SQLAlchemy, Alembic, DuckDB and Google ADK are not implemented. No live restaurant integration, authentication, cloud deployment or real customer data. Evaluation traces are decision/result records, not full distributed tracing. Future work: native ADK tools, independent held-out datasets, human review labels, cost calculator, PostgreSQL, production access controls and OpenTelemetry. Do not call this production-ready without that work.
