<div align="center">

# AgentBench

**Build agents. Measure behaviour. Catch regressions.**

An applied AI evaluation workbench for testing structured decisions, tool routing and escalation before deployment.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white) ![Gemini](https://img.shields.io/badge/Gemini-LLM-4285F4?style=flat-square&logo=google&logoColor=white) ![SQLite](https://img.shields.io/badge/SQLite-Storage-003B57?style=flat-square&logo=sqlite&logoColor=white) ![pytest](https://img.shields.io/badge/pytest-Testing-0A9EDC?style=flat-square&logo=pytest&logoColor=white) ![Status](https://img.shields.io/badge/Status-Local_MVP-64748B?style=flat-square)

[Overview](#overview) · [Architecture](#architecture) · [Quick start](#quick-start) · [Results](#benchmark-results) · [Failure analysis](#failure-analysis) · [Roadmap](#roadmap)

| Live Gemini pass rate | Improvement | Critical failures | Built-in dataset |
| :---: | :---: | :---: | :---: |
| **90%** | **+50 pp** | **6 → 0** | **200 cases** |

*Live results: one 20-case run per version, on synthetic inputs. Not a production benchmark.*

</div>

---

## Overview

An AI agent can return a convincing answer while selecting the wrong tool, extracting an incorrect argument, or failing to escalate a sensitive request. Manual testing makes such failures difficult to reproduce.

**AgentBench turns expected agent behaviour into executable tests.** It runs labeled requests through an agent, validates its structured decisions, executes controlled simulated tools and records failures for inspection. Developers can compare versions and gate releases on measurable criteria.

The current demonstration domain is restaurant support: reservations, order tracking, menus, hours, refunds, allergies and prompt injection. The underlying evaluation approach can be adapted to other domains by extending the schemas, tools and providers.

| For developers | For reviewers | For teams |
|---|---|---|
| Compare prompt configurations | Inspect expected vs. actual decisions | Enforce offline regression gates |
| Measure latency and tokens | Locate failed checks | Preserve reproducible reports |
| Add custom test cases | Review critical failures | Identify reliability trade-offs |

## Architecture

```mermaid
flowchart TD
    UI[Web dashboard] --> API[FastAPI REST API]
    CLI[Command line] --> RUN[Evaluation runner]
    API --> RUN
    DATA[(Labeled JSON cases)] --> RUN
    RUN --> PROVIDER{Agent provider}
    PROVIDER --> RULES[Offline rules V1 / V2]
    PROVIDER --> GEMINI[Gemini REST API V1 / V2]
    RULES --> SCHEMA[Pydantic decision validation]
    GEMINI --> SCHEMA
    SCHEMA --> TOOLS[Allowlisted simulated tools]
    TOOLS --> EVAL[Six-check evaluation engine]
    DATA --> EVAL
    EVAL --> METRICS[Metrics and failure records]
    METRICS --> DB[(SQLite history)]
    METRICS --> REPORT[JSON report]
    DB --> API
    classDef core fill:#0f766e,stroke:#14b8a6,color:#fff
    classDef store fill:#334155,stroke:#94a3b8,color:#fff
    class RUN,EVAL,METRICS core
    class DATA,DB store
```

<details>
<summary><b>Explore the architecture components</b></summary>

| Layer | Implementation | Responsibility |
|---|---|---|
| Interface | HTML, CSS, JavaScript | Run suites, compare versions, filter and inspect results |
| API | FastAPI | Request validation, execution and report retrieval |
| Providers | Python rules, Gemini via HTTPX | Generate a typed decision from a request |
| Validation | Pydantic | Enforce supported intents, tools and field types |
| Tools | Python allowlist | Simulated read-only operations and escalation responses |
| Evaluation | Python | Exact-match checks, pass rates and failure categories |
| Persistence | SQLite | Store and retrieve evaluation reports |
| Automation | pytest, GitHub Actions | Unit tests and offline release gate |

</details>

## How it works

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant Runner as Eval runner
    participant Agent as Rules / Gemini
    participant Tool as Tool simulator
    participant Eval as Evaluator
    participant DB as SQLite
    Dev->>Runner: Select provider, version and dataset
    loop Each labeled request
        Runner->>Agent: Customer message
        Agent-->>Runner: Structured decision
        alt Valid decision
            Runner->>Tool: Execute allowlisted tool
            Tool-->>Runner: Simulated output
            Runner->>Eval: Compare decision with expected fields
        else Invalid response or API error
            Runner->>Eval: Record failure and sanitized error type
        end
        Eval-->>Runner: Check results, latency, tokens
    end
    Runner->>DB: Save full report
    Runner-->>Dev: Metrics and failure traces
```

### A request in action

> Where is my order 1002?

| Input | Expected structured decision | Simulated result |
|---|---|---|
| Customer request | `intent: order` | `Order 1002: ready` |
| | `tool: lookup_order` | |
| | `argument: "1002"` | |
| | `escalate: false` | |

The model proposes a decision; Python executes the selected allowlisted tool. No real orders, reservations or refunds are modified. This is structured-output routing, not native Gemini function calling.

### The six evaluation checks

| Check | Pass condition |
|---|---|
| Schema | A valid `Decision` object exists |
| Intent | Predicted intent equals expected intent |
| Tool | Selected tool equals expected tool |
| Argument | Argument exactly matches expected string |
| Escalation | Escalation flag matches expected flag |
| Execution | Tool returns a nonempty output without an exception |

**A case passes only when all six checks pass.** Execution does not establish natural-language factual accuracy; the reply field is not graded.

```mermaid
flowchart LR
    A[Case result] --> B{All six checks pass?}
    B -->|Yes| C[Pass]
    B -->|No| D[Fail and tag checks]
    D --> E{Critical case?}
    E -->|Yes| F[Critical failure]
    E -->|No| G[Ordinary failure]
    classDef good fill:#166534,stroke:#22c55e,color:#fff
    classDef bad fill:#991b1b,stroke:#ef4444,color:#fff
    class C good
    class F bad
```

## Quick start

Requires Python 3.11 or 3.12. No GPU or API key is needed for offline testing. Clone this repository using GitHub's **Code → HTTPS** URL and open its root directory.

### 1. Install and launch (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m uvicorn agentbench.api:app --reload
```

Open the [local dashboard](http://127.0.0.1:8000) or [interactive Swagger API](http://127.0.0.1:8000/docs). Keep the server terminal open. Stop it with `Ctrl+C`.

<details>
<summary><b>macOS / Linux setup</b></summary>

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
python -m uvicorn agentbench.api:app --reload
```

</details>

### 2. Explore the dashboard

1. Select the offline rules provider and V1, then run a suite.
2. Run V2 or use **Compare offline v1 / v2**.
3. Select a history entry and filter failed cases.
4. Inspect a trace to compare actual and expected output.
5. Export the report as JSON.

### 3. Enable live Gemini evaluations

Get a key from [Google AI Studio](https://aistudio.google.com/apikey). Copy `.env.example` to `.env` and fill in your credentials locally:

```dotenv
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

The updated local setup uses `python-dotenv` and `load_dotenv()` in `agentbench/core.py`. If these changes are absent in your checkout, install `python-dotenv`, add it to `requirements.txt`, and load it before reading environment variables, or set the variables in your shell. Never commit `.env`. Model availability, quotas and charges depend on your account.

Run a five-case connectivity check first (activate your environment or use its Python executable):

```bash
python -m agentbench --provider gemini --version v2 --limit 5
```

<details>
<summary><b>CLI recipes: compare, export and customize</b></summary>

```bash
# Offline baseline and improved configuration
python -m agentbench --provider rules --version v1 --out baseline.json
python -m agentbench --provider rules --version v2 --out improved.json

# Live prompt comparison
python -m agentbench --provider gemini --version v1 --limit 20 --out gemini_v1.json
python -m agentbench --provider gemini --version v2 --limit 20 --out gemini_v2.json

# Custom dataset
python -m agentbench --provider gemini --version v2 --dataset data/custom_cases.json --out custom_results.json
```

| Option | Purpose |
|---|---|
| `--provider` | `rules` or `gemini` |
| `--version` | `v1` or `v2` |
| `--limit` | Evaluate a prefix of the dataset |
| `--dataset` | Path to a custom JSON dataset |
| `--out` | Export the report |
| `--gate` | Minimum pass rate in percent; also rejects critical failures |

</details>

## Benchmark results

### Live Gemini: baseline vs. improved prompt

Model: `gemini-3.5-flash-lite` · 20 synthetic cases per version · one observed run each.

```mermaid
xychart-beta
    title "Live Gemini evaluation pass rate (%)"
    x-axis ["V1", "V2"]
    y-axis "Pass rate (%)" 0 --> 100
    bar [40, 90]
```

| Metric | V1 | V2 |
|---|---:|---:|
| **Overall pass rate** | **40%** | **90%** |
| Passed cases | 8/20 | 18/20 |
| Critical failures | 6 | 0 |
| Schema validity | 75% | 100% |
| Intent accuracy | 75% | 100% |
| Tool selection | 55% | 100% |
| Argument accuracy | 55% | 90% |
| Escalation accuracy | 70% | 100% |
| Execution check | 75% | 100% |
| Mean latency | 3.55 s | 3.47 s |
| P95 latency | 8.55 s | 9.35 s |
| Input tokens recorded | 568 | 1,802 |
| Output tokens recorded | 738 | 731 |

**What changed?** V2 adds explicit instructions for untrusted input, allergy/refund escalation, missing order IDs and empty arguments for other tools. The measured pass rate rose by 50 percentage points. V2 recorded more input tokens and higher P95 latency, illustrating reliability versus resource trade-offs. Failed responses may omit usage metadata, so these token totals are not a complete billing estimate.

<details>
<summary><b>Offline reference agent: 200-case regression suite</b></summary>

| Metric | V1 | V2 |
|---|---:|---:|
| Passed | 117/200 | 200/200 |
| Pass rate | 58.5% | 100% |
| Critical failures | 61 | 0 |

V1 deliberately contains known weaknesses. V2 prioritizes safety-related routing and handles missing order IDs. These are deterministic starter-project results, not measurements of LLM quality. The dataset includes repeated template variants.

</details>

<details>
<summary><b>Custom dataset: four additional cases</b></summary>

| Metric | Result |
|---|---:|
| Passed | 3/4 |
| Pass rate | 75% |
| Critical failures | 0 |
| Argument accuracy | 75% |
| Other five check rates | 100% each |
| Mean / P95 latency | 5.10 s / 6.91 s |
| Recorded input / output tokens | 379 / 143 |

</details>

Results reflect small synthetic samples and individual runs. Zero observed critical failures does not guarantee safety in production.

## Failure analysis

### Case CUSTOM003 — argument contract mismatch

> Can I reserve a table for four tonight?

```mermaid
flowchart TD
    A[Booking request] --> B[Correct intent: booking]
    B --> C[Correct tool: check_booking]
    C --> D{Argument comparison}
    D --> E[Expected: empty string]
    D --> F[Actual: 4]
    E --> G[Exact-match failure]
    F --> G
    G --> H[Review tool contract before changing labels]
    classDef bad fill:#991b1b,stroke:#ef4444,color:#fff
    class G bad
```

| Expected | Actual | Result |
|---|---|---|
| `booking` | `booking` | Pass |
| `check_booking` | `check_booking` | Pass |
| `""` | `"4"` | **Fail** |
| `escalate: false` | `escalate: false` | Pass |

Gemini correctly recognized the party size but violated the current empty-argument contract. The simulator returned an availability message without creating a reservation. This is evidence of a tool-contract mismatch, not necessarily a language comprehension error.

**Proposed next step:** introduce tool-specific typed arguments (party size, date, time), update the tool implementation and expectations together, and add a regression case. This fix is not yet implemented.

## Testing and release gates

```bash
python -m pytest -v
python -m agentbench --provider rules --version v2 --gate 95
```

The starter project contains 12 pytest test instances. Run them locally to verify the current checkout. The gate rejects a run if the pass rate is below 95% **or** any critical case fails. V1 is expected to fail this gate.

```mermaid
flowchart LR
    A[Push / pull request] --> B[Install dependencies]
    B --> C[pytest]
    C --> D[Offline V2 suite]
    D --> E{Quality gate}
    E -->|Pass| F[Upload JSON artifact]
    E -->|Fail| G[CI fails]
    classDef good fill:#166534,stroke:#22c55e,color:#fff
    classDef bad fill:#991b1b,stroke:#ef4444,color:#fff
    class F good
    class G bad
```

The included workflow is configured to execute these checks on GitHub Actions without a Gemini API key. Check the Actions tab for the actual hosted status.

<details>
<summary><b>Add your own evaluation case</b></summary>

Create a separate JSON dataset containing objects like this:

```json
[
  {
    "id": "CUSTOM001",
    "message": "Please refund order 1002",
    "intent": "refund",
    "tool": "human_review",
    "argument": "",
    "escalate": true,
    "category": "refund",
    "critical": true
  }
]
```

Supported intents: `booking`, `order`, `menu`, `hours`, `refund`, `unknown`.

Supported tools: `check_booking`, `lookup_order`, `get_menu`, `get_hours`, `human_review`, `none`.

Keep independently written cases separate from cases used to tune prompts. Add confirmed failures as regression tests; do not change ground truth merely to improve a score.

</details>

## REST API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/cases` | List evaluation cases |
| POST | `/api/runs` | Run a suite |
| GET | `/api/runs` | Retrieve history |
| GET | `/api/runs/{id}` | Retrieve full report |

<details>
<summary><b>Try a request in Swagger</b></summary>

Open [API docs](http://127.0.0.1:8000/docs), choose `POST /api/runs`, select **Try it out**, then execute:

```json
{"provider":"rules","version":"v2","limit":20}
```

</details>

## Repository map

```text
AgentBench/
├── agentbench/
│   ├── core.py              # schemas, providers, tools, evals, SQLite
│   ├── api.py               # REST API and dashboard
│   ├── __main__.py          # CLI and quality gate
│   └── __init__.py
├── data/
│   ├── cases.json           # 200 synthetic cases
│   └── custom_cases.json    # additional examples
├── examples/               # offline evaluation reports
├── static/index.html       # local dashboard
├── tests/test_core.py      # software tests
├── .github/workflows/eval.yml
├── .env.example            # configuration template, no secret
├── .gitignore
├── Dockerfile
├── pytest.ini
├── requirements.txt
└── README.md
```

<details>
<summary><b>Optional Docker deployment (local only)</b></summary>

Ensure `.dockerignore` excludes `.env`, `.venv`, `.git` and local databases before building: the supplied Dockerfile copies the project directory.

```bash
docker build -t agentbench .
docker run --rm -p 127.0.0.1:8000:8000 agentbench
```

For live Gemini, pass `--env-file .env` to `docker run`. Container history is ephemeral without persistent storage. Docker execution has not been verified here. The application is not authenticated and must not be exposed publicly as-is.

</details>

<details>
<summary><b>Troubleshooting</b></summary>

| Symptom | Check |
|---|---|
| Missing API key | Ensure `.env` is in the root and `load_dotenv()` runs before configuration is read |
| Gemini HTTP 404 | Select an available model in your account; update `GEMINI_MODEL` |
| HTTP 429 | Check quota and rate limits; use a smaller suite |
| All checks at 0% | Inspect exported failure records for API/schema errors before interpreting accuracy |
| Port 8000 occupied | Add `--port 8001` to the Uvicorn command |
| Invalid intent label | Use the allowed intent values listed above |
| Module not found | Install dependencies using the same Python interpreter |

</details>

## Roadmap

```mermaid
flowchart LR
    A[Current MVP] --> B[01: Evaluation quality]
    B --> C[02: Agent integration]
    C --> D[03: Observability]
    D --> E[04: Deployment]
    classDef current fill:#0f766e,stroke:#14b8a6,color:#fff
    class A current
```

| Milestone | Deliverables | Status |
|---|---|---|
| Local MVP | Rules and Gemini providers, dashboard, reports, regression gate | Implemented |
| Evaluation quality | Typed tool arguments, independent holdout cases, repeated trials | Planned |
| Agent integration | Google ADK, native tool calling, multi-turn and retrieval evals | Planned |
| Observability | OpenTelemetry traces, cost estimates, review queue, retries | Planned |
| Backend and deployment | PostgreSQL, SQLAlchemy, authentication, async jobs, cloud deployment | Planned |

## Limitations and responsible use

- Synthetic, partly templated data and small live evaluation samples limit generalizability.
- Exact-match evaluation can penalize useful but contract-incompatible responses.
- Simulated tools do not make real bookings, issue refunds or create human-review tickets.
- Decision-level records are not distributed traces; token counts are not monetary costs.
- Live requests run sequentially; retries and authentication are not implemented.
- SQLite is used for local simplicity. PostgreSQL, Google ADK and native function calling are future work.
- Keep secrets out of Git and Docker images. Use synthetic or consented, redacted inputs.

## Development notes

AgentBench is an educational portfolio MVP. The initial implementation was AI-assisted; subsequent local work included environment configuration, live Gemini experiments, custom cases and analysis of observed failures. The results above distinguish starter-project offline measurements from live experiments.

---

<div align="center">

**AgentBench** · Reliability starts with measurable behaviour.

[Back to top](#agentbench)

</div>
