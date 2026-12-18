# ScopeSignal

**A personal AI agent that helps independent developers protect their time, project scope, and client relationships.**

ScopeSignal reviews incoming client messages against an agreed project scope. When it detects additional work, it estimates the effort, checks the developer's available time, and prepares a change-request reply for approval. It remembers previous requests and decisions so that follow-ups, corrections, and cancellations are handled consistently.

Built with LangChain Deep Agents, LiteLLM, and Python.

## What it does

- **Detect scope changes** by comparing incoming messages with the project agreement.
- **Estimate the impact** using the project's effort catalog, hourly rate, and remaining capacity.
- **Prepare a client reply** with a clear estimate and proposed next steps.
- **Respect personal preferences**, including how much additional work the developer is willing to provide as a courtesy.
- **Handle follow-ups and corrections** using conversation history and message revisions.
- **Ask for approval** before placing a reply in the simulated local outbox.
- **Record decisions and evidence** so the developer can understand why the agent acted or stayed quiet.

## Example

Minji is an independent web developer preparing to launch a website on Friday. She has five hours available, charges ₩90,000 per hour, and provides up to one hour of additional work as a courtesy.

A client sends a message:

> Could we also add payment checkout before Friday? The launch date is still fixed.

ScopeSignal reads the project agreement and determines that checkout is outside the agreed scope.

| Impact | Estimate |
| --- | ---: |
| Additional effort | 8 hours |
| Estimated fee | ₩720,000 |
| Available capacity | 5 hours |
| Capacity exceeded | 3 hours |

It prepares a reply proposing a separate change request and discussing how to preserve the launch date. Minji can approve, decline, or copy the draft. If the client withdraws checkout and requests analytics instead, ScopeSignal supersedes the previous draft and prepares a new estimate.

## Quick start

### 1. Install dependencies

Python 3.11 or newer is recommended. Run the following from the repository root:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the virtual environment using `.venv\Scripts\activate`.

### 2. Configure your model

Copy the configuration template if you do not already have a local `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your Gemini API key and preferred model:

```dotenv
SCOPESIGNAL_MODEL=gemini/gemini-3.5-flash-lite
GEMINI_API_KEY=your-gemini-api-key
```

ScopeSignal loads `.env` automatically when live mode starts. `.env` is ignored by Git.

#### LiteLLM proxy or OpenAI-compatible gateway

If you use a LiteLLM proxy, configure its endpoint, model alias, and API key in `.env`:

```dotenv
SCOPESIGNAL_BASE_URL=http://localhost:4000/v1
SCOPESIGNAL_MODEL=gemini-3.5-flash-lite
SCOPESIGNAL_API_KEY=your-gateway-api-key
```

LiteLLM also supports direct model providers through identifiers such as `openai/<model>`, `anthropic/<model>`, and `openrouter/google/<model>`. Set the corresponding provider API key in `.env`.

Choose a model that supports multi-step tool calling. See the [LiteLLM provider reference](https://docs.litellm.ai/docs/providers) for supported model identifiers and provider settings.

### 3. Run the app

```bash
python -m scopesignal --serve
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765).

Click **Receive next message** to process each message from the example project. Review the impact estimate, source evidence, and proposed reply. Use the approval controls to record your decision.

You can change the courtesy allowance in the browser to explore how personal preferences affect the agent's behavior.

### 4. Run the command-line replay

```bash
python -m scopesignal --mode live --output submission/live-traces.json
```

This processes the example event stream using the configured model and saves the resulting audit records as JSON. The command exits with a nonzero status when an expected outcome differs from the actual outcome.

## Architecture

```mermaid
flowchart TD
    A[Incoming client message] --> B[Event and revision checks]
    B --> C[LangChain Deep Agents]
    C <--> D[Read original message]
    C <--> E[Read project scope and preferences]
    C <--> F[Read conversation history]
    C <--> G[LiteLLM model]
    C --> H[Structured judgment]
    H --> I[Evidence validation and policy engine]
    I -->|Additional work| J[Impact estimate and reply draft]
    I -->|Duplicate or included work| K[Stay silent]
    I -->|Unclear request| L[Hold for review]
    J --> M[Human approval]
    M -->|Approve| N[Simulated local outbox]
    M -->|Decline| O[Record rejection]
    K --> P[Audit log]
    L --> P
    N --> P
    O --> P
```

### Agent reasoning

The core agent uses `create_deep_agent()` from LangChain Deep Agents and `ChatLiteLLM` to access the configured model. Three read-only tools provide the context needed for its judgment:

| Tool | Responsibility |
| --- | --- |
| `read_message` | Retrieve the original client message and revision. |
| `read_project` | Retrieve the scope agreement, effort catalog, and developer preferences. |
| `read_history` | Retrieve the previous decision and approval state for the conversation. |

The agent returns a structured judgment containing the request intent, referenced catalog items, uncertainty, exact source quotations, rationale, and a proposed reply opening.

### Policy and execution

The policy engine verifies the source quotations and catalog references, then computes the estimated hours, fee, and capacity impact from project data. It applies the developer's courtesy allowance, suppresses duplicate requests, supersedes outdated drafts, and rejects stale approval attempts.

The available decisions are:

| Decision | Meaning |
| --- | --- |
| `draft` | Additional work requires the developer's attention or approval. |
| `silent` | The message is a duplicate, included work, within the courtesy allowance, or requires no action. |
| `hold` | The available information is insufficient to prepare a grounded estimate. |
| `cancelled` | The client withdrew a previously considered request. |
| `approved` | The developer approved a pending draft for the local outbox. |
| `rejected` | The developer declined the pending draft. |

The outbox is simulated. ScopeSignal does not send external email or messages.

## Configuration reference

| Variable | Purpose |
| --- | --- |
| `SCOPESIGNAL_MODEL` | LiteLLM provider/model identifier or gateway model alias. |
| `SCOPESIGNAL_API_KEY` | Explicit model or gateway API key. |
| `SCOPESIGNAL_BASE_URL` | Optional OpenAI-compatible gateway URL. |
| `GEMINI_API_KEY` | Google AI Studio API key for direct Gemini access. |
| `OPENAI_API_KEY` | OpenAI API key or gateway credential. |
| `LITELLM_API_BASE`, `LITELLM_API_KEY` | Alternative gateway configuration variables. |
| `OPENAI_BASE_URL` | Alternative gateway endpoint variable. |
| `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY` | Provider credentials when using the corresponding LiteLLM route. |
| `LANGSMITH_TRACING` | Enable optional LangSmith tracing. |
| `LANGSMITH_API_KEY` | LangSmith API key. |
| `LANGSMITH_PROJECT` | Name of the LangSmith project. |

Existing environment variables take precedence over values in `.env`. See [.env.example](.env.example) for the configuration template.

## Using your own project data

The example project and client events are stored in [examples/project.json](examples/project.json) and [examples/events.json](examples/events.json).

The project file contains the developer's preferences, agreed scope clauses, and catalog of estimated work. Each catalog entry links to a scope clause and specifies whether the work is included.

Each event has an `id`, conversation `thread`, integer `revision`, `sender`, `subject`, and `text`. Optional `profile` values update the developer's preferences before processing the message. Optional `expected` values are used for evaluation and are excluded from the agent's input.

To run a custom project and event stream:

```bash
python -m scopesignal --project path/to/project.json --events path/to/events.json --serve
```

Use `--port 8766` to run on an alternative local port.

## Testing and development

The offline reference mode provides a deterministic classifier for testing the policy engine and replay workflow without model credentials or third-party dependencies.

```bash
python -m unittest discover -s tests -v
python -m scopesignal --mode offline --output submission/offline-traces.json
python -m scopesignal --mode offline --serve
```

The included offline scenario suite checks ten incoming messages, including a semantic duplicate, a corrected request, included work, a rejected quote, a cancellation, unclear scope, and a changed courtesy allowance. All ten expected outcomes matched, and the six regression tests passed.

The live mode uses the actual Deep Agents model integration. Live model execution and browser testing still require verification in an environment with network access and installed dependencies.

For optional LangSmith tracing, add the following to `.env`:

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your-langsmith-api-key
LANGSMITH_PROJECT=scopesignal
```

The command-line replay always records the event, profile, tool results, structured judgment, supporting evidence, estimated impact, and final decision in its JSON output. Human approvals and rejections are recorded separately.

## Repository layout

```text
ScopeSignal/
├── .env.example                 # Environment configuration template
├── README.md
├── requirements.txt             # Python dependencies
├── examples/
│   ├── project.json              # Agreement, estimates, and preferences
│   └── events.json               # Sample client messages
├── scopesignal/
│   ├── __main__.py               # CLI and application entry point
│   ├── agent.py                  # Deep Agents and LiteLLM integration
│   ├── engine.py                 # Evidence validation and policy engine
│   ├── server.py                 # Local HTTP server and replay API
│   └── static/index.html         # Browser interface
├── tests/test_engine.py          # Policy regression tests
├── scripts/                      # Documentation and demo generators
└── submission/                   # Example walkthrough and audit records
```

## Current limitations

ScopeSignal is a single-user prototype with in-memory state and local event replay. Its estimates rely on a predefined catalog. It needs an updated estimate when a requested feature is missing from that catalog. External inbox integration, persistent storage, attachment parsing, and real message delivery are future work.

The example project and estimates are fictional. The reported test results measure behavior against the synthetic scenarios. The project has not yet measured time or money saved in actual client projects.
