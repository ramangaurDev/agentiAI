# 🏦 SmartBank AI Customer Support Agent

A **multi-agent system** built with **LangChain** and **LangGraph** that intelligently classifies and responds to banking customer queries, with tool integration and human escalation capabilities.

---

## Table of Contents

- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Usage](#usage)
- [Agent Details](#agent-details)
- [Tools](#tools)
- [Evaluation Strategy](#evaluation-strategy)
- [Monitoring Strategy](#monitoring-strategy)
- [Design Decisions](#design-decisions)

---

## Architecture

The system uses a **router-specialist** pattern orchestrated via LangGraph:

```
Customer Query
      │
      ▼
┌─────────────┐
│ Router Agent │  ← Classifies into: technical | billing | general | escalate | off_topic
└──────┬──────┘
       │
  ┌────┼────┬──────────┬──────────┐
  ▼    ▼    ▼          ▼          ▼
Tech  Bill  General  Escalation  Off-Topic
Agent Agent Agent    Handler     Handler
  │    │    │
  └────┼────┘
       ▼
   Tool Node  ← lookup_account, check_system_status
       │
       ▼
  Final Response
```

> **See the full interactive diagram**: [architecture_diagram.md](architecture_diagram.md)

---

## Project Structure

```
AgenticAI_Solution/
├── README.md                     # This file
├── requirements.txt              # Python dependencies
├── .env.example                  # Template for environment variables
├── .gitignore
├── architecture_diagram.md       # Mermaid architecture diagram
│
├── bank_support/                 # Main Python package
│   ├── __init__.py               # Package docstring
│   ├── config.py                 # Configuration & constants
│   ├── prompts.py                # All agent prompt templates
│   ├── tools.py                  # Tool definitions (lookup_account, check_system_status)
│   ├── agents.py                 # Agent factory functions
│   ├── state.py                  # LangGraph state definition
│   ├── graph.py                  # LangGraph workflow orchestrator
│   ├── main.py                   # CLI entry point & run_query()
│   └── diagram.py                # Diagram generator utility
│
└── notebooks/
    └── demo.ipynb                # Jupyter notebook with full demo & explanations
```

---

## Setup & Installation

### Prerequisites

- Python 3.10+
- An OpenAI API key (or compatible LLM provider)

### Steps

```bash
# 1. Clone / download the project
cd AgenticAI_Solution

# 2. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure your API key
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux

# Then edit .env and paste your OpenAI API key
```

---

## Usage

### Option 1: Jupyter Notebook (Recommended)

```bash
jupyter notebook notebooks/demo.ipynb
```

The notebook contains:
- Setup instructions
- Architecture diagram
- Seven example queries covering all categories
- Step-by-step graph execution trace
- Full evaluation & monitoring discussion

### Option 2: Interactive CLI

```bash
python -m bank_support.main
```

### Option 3: Programmatic

```python
from bank_support.main import run_query

response = run_query("What are your branch hours on Saturday?")
print(response)
```

---

## Agent Details

| Agent | Role | Has Tools? |
|-------|------|-----------|
| **Router Agent** | Classifies every incoming query into one of 5 categories using structured JSON output | No |
| **Technical Support Agent** | Troubleshoots mobile app issues, login problems, device compatibility | Yes |
| **Billing Support Agent** | Handles fees, charges, transactions, refunds, plan changes | Yes |
| **General Support Agent** | Answers branch hours, account types, bank policies, FAQs | Yes |
| **Escalation Handler** | Generates a ticket and simulates hand-off to a human agent | No (terminal) |
| **Off-Topic Handler** | Politely redirects non-banking queries | No (terminal) |

---

## Tools

The system includes **two tools** that specialist agents can invoke autonomously:

### `lookup_account(account_id: str)`
Retrieves customer account details from a simulated database:
- Customer name, balance, account status, plan, last transaction
- Example IDs: `ACC-1001`, `ACC-1002`, `ACC-1003`

### `check_system_status(service_name: str)`
Checks the operational status of bank services:
- Available services: `mobile_app`, `online_banking`, `atm_network`, `card_payments`
- Returns current operational status

Agents decide **autonomously** whether to invoke tools based on the query context.

---

## Evaluation Strategy

> **Note**: Evaluation is not implemented (no ground-truth data provided), but here is the strategy we would use.

### Why Evaluation Matters
- **Correctness** — Verify the router classifies accurately and agents give helpful responses.
- **Reliability** — LLM outputs are non-deterministic; evaluation catches regressions.
- **Safety** — Banking involves sensitive data; evaluation prevents information leakage and hallucination.

### Evaluation Approach

| Component | Method | Metric |
|-----------|--------|--------|
| Router accuracy | Labeled dataset (~200 queries) | Precision, Recall, F1 per category |
| Response quality | LLM-as-judge (GPT-4 rubric) | Helpfulness, accuracy, tone (1-5) |
| Tool usage | Annotated tool-call expectations | Tool-call precision/recall |
| Escalation | Flag false-positive/negative escalations | Escalation accuracy |
| End-to-end | Human evaluation (50-100 conversations) | CSAT, Likert scale |

### Recommended Frameworks
- **LangSmith** — Tracing, datasets, automated evaluators
- **Ragas** — RAG-specific metrics
- **DeepEval** — LLM testing framework

---

## Monitoring Strategy

### Why Monitoring Matters
Agent quality can **degrade silently** — model updates, API latency spikes, or new query patterns can cause issues without any code changes. Monitoring provides:
- Early detection of quality degradation
- Cost visibility and optimization
- Audit trails for compliance
- Data for continuous improvement

### What to Monitor

| Dimension | Metrics | Tools |
|-----------|---------|-------|
| **Latency** | E2E response time, per-node latency, tool call duration | LangSmith, Datadog, Prometheus |
| **Cost** | Token usage per query, cost per conversation | LangSmith, custom logging |
| **Errors** | LLM API failures, tool errors, JSON parse failures | Sentry, PagerDuty |
| **Classification drift** | Category distribution over time | Custom dashboards |
| **Escalation rate** | % queries escalated (rising trend = trouble) | Time-series monitoring |
| **User satisfaction** | CSAT ratings, thumbs up/down | In-app feedback |
| **Traces** | Full conversation history per request | LangSmith tracing |

### Recommended Stack
```
LangSmith ──── Tracing, evaluation, annotation
Prometheus + Grafana ──── Infrastructure metrics, alerts
Sentry ──── Error tracking, exception monitoring
```

---

## Design Decisions

### Why LangGraph?
- **Stateful graph-based orchestration** maps naturally to multi-agent routing
- Explicit control flow via nodes and conditional edges
- Built-in tool-calling loop support
- Easy debugging and visualization

### Why separate specialist agents?
- **Maintainability**: Each prompt is focused on one domain
- **Accuracy**: Narrower scope reduces hallucination
- **Testability**: Each agent can be evaluated in isolation
- **Scalability**: New categories (loans, insurance) = new nodes

### Why these tools?
- `lookup_account` demonstrates **data retrieval** based on user context
- `check_system_status` demonstrates **system integration** for real-time info
- Together they show the agent can **decide autonomously** when external data is needed

---

## License

This project was created as a coding challenge solution. All data is fictitious.
