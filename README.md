# ScopeSignal

**A personal project-scope agent that protects a freelancer's time and client relationships.**

Minji, an independent web developer, has a Friday launch and five hours left. A client asks for payment checkout as a small addition. ScopeSignal notices the event, reads the actual request and project agreement, identifies the extra work, estimates the trade-off, and prepares a ready-to-review change request. Repeated requests, corrections, cancellations, declined approvals, and work within Minji's personal courtesy allowance receive different treatment.

Project and team: **ScopeSignal** · 2026 LangChain Personal Agent Hackathon.

## Quick start

Python 3.11+ recommended. The live agent uses LangChain Deep Agents and LiteLLM to access Gemini or other model providers. API keys are supplied through environment variables, never through the UI or source files.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export SCOPESIGNAL_MODEL=gemini/gemini-3.5-flash-lite
read -rsp 'Gemini API key: ' GEMINI_API_KEY; echo
export GEMINI_API_KEY
```

Set `SCOPESIGNAL_MODEL` to a LiteLLM `provider/model` identifier supported by your account. LiteLLM reads the relevant provider credentials (for example `GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `OPENROUTER_API_KEY`). An explicit `SCOPESIGNAL_API_KEY` overrides the provider credential. The agent uses LangChain's `ChatLiteLLM` with tool-based structured output and no streaming.

For a LiteLLM proxy or another OpenAI-compatible gateway, use the gateway URL and its configured model alias:

```bash
export SCOPESIGNAL_BASE_URL=http://localhost:4000/v1
export SCOPESIGNAL_MODEL=gemini-3.5-flash-lite
read -rsp 'Gateway API key: ' SCOPESIGNAL_API_KEY; echo
export SCOPESIGNAL_API_KEY
```

`LITELLM_API_BASE`, `LITELLM_API_KEY`, `OPENAI_BASE_URL`, and `OPENAI_API_KEY` are also accepted for a gateway. For OpenRouter directly, use a LiteLLM identifier such as `openrouter/google/<model>` with `OPENROUTER_API_KEY`. The configured model must support multi-step tool calling. See the [LiteLLM provider reference](https://docs.litellm.ai/docs/providers) for provider-specific configuration.

### Live Deep Agents replay (required for judging)

```bash
python -m scopesignal --mode live --output submission/live-traces.json
python -m scopesignal --mode live --serve
```

Open **http://127.0.0.1:8765**. Click **Receive next message** to replay the events. After the first request, leave the draft pending. The next message is a semantic duplicate. The correction supersedes the checkout draft and creates a smaller analytics quote. Decline it, then proceed with the remaining scenarios. The local outbox is only written after explicit approval. The video should show the mode badge `Live Deep Agents` once a real run has been verified. Commit the synthetic-sample live trace after reviewing it, so the judges can reproduce the fixed source snapshot. Do not commit traces from private client data.

Optional LangSmith cloud traces for the synthetic samples:

```bash
export LANGSMITH_TRACING=true
export LANGSMITH_PROJECT=scopesignal-hackathon
read -rsp 'LangSmith key: ' LANGSMITH_API_KEY; echo
export LANGSMITH_API_KEY
```

Every judgment already emits a local JSON audit record with the original event, profile, retrieved tool outputs, judgment, citations, draft, reason and approval history.

### Offline reference replay (no dependencies)

```bash
python -m scopesignal --mode offline --output submission/offline-traces.json
python -m unittest discover -s tests -v
python -m scopesignal --mode offline --serve
```

This strictly labeled mode exercises the actual policy and UI using a small deterministic classifier. It is useful for offline regression testing. It is not evidence of a live model run. The included offline run matched 10/10 scenario expectations and produced 11 audit records, including one approval rejection.

### Bring your own sample

```bash
python -m scopesignal --mode live --project examples/project.json --events examples/events.json --output submission/live-traces.json
```

The example schema is documented below. The event stream is local replay, an explicitly allowed contest input. Add events as JSON with `id`, `thread`, integer `revision`, `sender`, `subject`, `text`; optional `profile` changes a user preference before that event. `expected` is restricted to evaluation and never passed to model tools. Keep the scope and catalog grounded in your actual agreement and estimates.

## System design

```mermaid
flowchart TD
    A[Client event] --> B[Replay and revision checks]
    B --> C[Deep Agents]
    C --> D[Read original message]
    C --> E[Read agreement, estimates, preferences]
    C --> F[Read thread history]
    D --> G[Structured judgment]
    E --> G
    F --> G
    G --> H[Verify exact source quotes and catalog IDs]
    H --> I[Compare prior request and personal limits]
    I --> J[Silence or hold]
    I --> K[Change request draft]
    K --> L[Human approval]
    L --> M[Simulated local outbox]
    L --> N[Decline and remember]
    J --> O[Audit trace]
    M --> O
    N --> O
```

The Deep Agents harness performs the core semantic judgment using three read-only tools. It identifies intent, actual requested catalog features, unknown items, exact evidence and a proposed opening sentence. The application verifies that the cited text exists, checks every requested feature's scope clause, calculates fees and capacity from the trusted project catalog, and produces a usable draft. Revision and approval rules prevent repeated or stale actions. No external messaging tool is connected. Only explicit approval writes the simulated outbox.

## Evaluation

| Event | Expected result | Rationale |
|---|---|---|
| e01 | Draft | Checkout adds eight hours, KRW 720,000, three hours over capacity |
| e02 | Silent | Same checkout request, different words |
| e03 | Draft | Client retracts checkout and requests two-hour analytics; prior draft revoked |
| decision | Rejected | No outbox entry |
| e04 | Silent | Included copy revision |
| e05 | Silent | Thank-you |
| e06 | Silent | Analytics already considered and declined |
| e07 | Draft | Authentication exceeds allowance and capacity |
| e08 | Cancelled | Pending authentication draft revoked |
| e09 | Hold | Unknown work has no grounded estimate |
| e10 | Silent | Three-hour courtesy preference covers a two-hour request |

The same analytics input under a one-hour courtesy limit generates a draft and under a three-hour limit remains quiet. This counterfactual is covered by the unit tests. The sample fees and capacity are illustrative, not measured savings or a legal assessment. Actual usefulness requires validation with real freelancers.

## Repository

- `scopesignal/agent.py` Deep Agents harness and labeled offline reference classifier
- `scopesignal/engine.py` evidence checks, policy, estimates, and approval state
- `scopesignal/server.py` local browser app and event replay
- `examples/` fictional project, preferences and messages
- `tests/` regression checks for duplicate requests, changed preferences, stale approvals and evidence
- `submission/` ten-page PDF, 134-second offline reference movie, Korean live-demo script and offline audit records

## Reproduction and status

All code, sample data, UI and submission materials were created for the hackathon. Existing libraries are Deep Agents, LangChain, LangChain LiteLLM integration, LiteLLM and Python's standard library. No prior project was reused. Source code is in this repository. Pin the final commit before submission.

The current developer environment blocks network package installation, credentialed model requests and local server sockets. Offline policy tests ran successfully. Live Gemini / Deep Agents execution, browser runtime verification and real judge submission still require a normal network-enabled environment with a key. No claimed execution trace is fabricated. Known prototype limits include in-memory single-user state, local event replay, a finite estimate catalog, no real delivery, no attachment ingestion, and no measurement of real-world benefit. A missing source, unrecognized item or model error is held for review.

Competition: [AIFactory](https://aifactory.space/ko/competitions/9326) · deadline December 21, 2026 at 20:00 KST. Registration is confirmed by the team. Submission requires a ten-page explanation, a <=3-minute video, source snapshot, five or more representative execution records and disclosure of implementation and limitations.
