# Agent Scaffold Architecture Design

## 1. Positioning

This scaffold is designed as a reusable foundation for most single-agent
projects:

- Task-execution single agent as the default mainline.
- Pluggable LangGraph workflows.
- Switchable model providers through capability-based adapters.
- Configuration-driven tool governance.
- FastAPI service layer.
- SSE for short interactive streaming.
- Celery for non-interactive asynchronous jobs.
- PostgreSQL for durable metadata and task records.
- Redis for broker, result backend, short-lived cache, and lightweight task state.
- Optional minimal RAG profile.
- Lightweight debug UI.

The first version should build the main path deeply and keep optional features
thin. It should not become a general agent platform before the default scaffold
is useful.

## 2. Technology Stack

The first version uses a fixed Python service stack with LangChain and
LangGraph as the agent orchestration foundation. Features can be enabled or
disabled, but the technology choices are explicit.

Core stack:

- Python 3.12: primary development language.
- uv: dependency and virtual environment management.
- FastAPI: HTTP API, OpenAPI documentation, health checks, and SSE endpoints.
- LangChain: model/tool integration layer and common agent ecosystem utilities.
- LangGraph: workflow graph, node execution, and state transitions.
- Celery: non-interactive asynchronous jobs such as knowledge-base builds and batch tasks.
- Redis: Celery broker, result backend, short-lived cache, and lightweight task state.
- PostgreSQL: durable storage for task records, knowledge-base metadata, and
  optional session metadata.
- SQLAlchemy 2.x: ORM and database access layer.
- Alembic: database migrations.
- Docker Compose: local development and lightweight deployment topology.
- SSE: short interactive streaming protocol for token and workflow events.

Model stack:

- default chat model: `deepseek-v4-pro`.
- provider protocol: OpenAI-compatible adapter.
- provider config: `base_url` and `api_key` are configurable.
- embedding model: `BAAI/bge-m3`.
- embedding runtime: FastEmbed.
- model adapters must expose explicit capabilities such as chat, streaming,
  tool calling, structured output, and embedding.

RAG stack:

- vector store: Chroma.
- document parsing: unstructured.
- PDF parsing supplement: pypdf.
- Word parsing supplement: python-docx.
- spreadsheet parsing supplement: openpyxl.
- text splitting: LangChain text splitters.

Frontend debug stack:

- FastAPI Jinja2 Templates.
- HTMX.
- minimal custom CSS.

Observability and testing stack:

- structlog: structured JSON logs.
- OpenTelemetry: fixed trace-context integration point.
- Prometheus: metrics format and scraping target.
- Grafana: local dashboard target.
- pytest: test runner.
- pytest-asyncio: async test support.
- httpx: API test client.
- testcontainers: integration tests for Redis, PostgreSQL, and Chroma where needed.

Selection principles:

- keep the first version Python-native and easy to inspect.
- use FastAPI for service ergonomics and OpenAPI support.
- use LangGraph for explicit stateful workflow control instead of hiding the
  agent loop inside a black-box executor.
- use Celery only for non-interactive jobs, not for token-level streaming.
- use PostgreSQL for durable data instead of overloading Redis.
- use Chroma as the first-version local/default RAG vector store for simplicity,
  not as a high-scale production recommendation.
- use Jinja2 and HTMX for the debug UI so the scaffold does not need a separate
  frontend build pipeline in the first version.
- treat Docker Compose as a default development topology, not a full production
  architecture.

## 3. Core Architecture

The scaffold uses capability-oriented modules plus a lightweight registration
mechanism.

```text
Client / Debug UI
        |
     FastAPI
        |
 Application Use Cases
        |
 Agent Assembly
        |
 LangGraph Workflow
        |
 Model Provider / Tool Registry / Knowledge Retriever
        |
 Observability Events
```

Core module responsibilities:

- `api`: HTTP routes, SSE routes, Swagger/OpenAPI, request validation, error mapping.
- `application`: use-case entry points such as running an agent, streaming an agent, submitting a task, and building a knowledge base.
- `runtime`: execution context, state, events, execution mode, and request-level overrides.
- `agents`: default assembly layer. It combines workflow, model, tool policy, and prompt defaults.
- `workflows`: LangGraph graphs, nodes, and state transitions. This is the execution body.
- `providers`: model provider adapters and capability declarations.
- `tools`: tool contracts, implementations, registry, policies, and guardrails.
- `knowledge`: optional minimal RAG profile using Chroma.
- `tasks`: Celery task definitions.
- `infra`: config, PostgreSQL, Redis, logging, and observability.
- `frontend`: lightweight debug UI built with Jinja2 and HTMX.

Hard boundaries:

- `agents` must not implement workflow logic.
- `workflows` must not depend on FastAPI, SSE, or Celery objects.
- `application` must depend only on pure Python runtime objects.
- provider-specific behavior must be handled inside provider adapters.
- tool safety must be enforced by contract, policy, and guardrails, not only by enable flags.

## 4. Directory Structure

```text
agent-scaffold/
|-- app/
|   |-- main.py
|   |-- api/
|   |   |-- routes/
|   |   |   |-- agent.py
|   |   |   |-- stream.py
|   |   |   |-- tasks.py
|   |   |   |-- knowledge.py
|   |   |   `-- health.py
|   |   |-- schemas/
|   |   |   |-- agent.py
|   |   |   |-- stream.py
|   |   |   |-- task.py
|   |   |   `-- common.py
|   |   |-- deps.py
|   |   `-- errors.py
|   |-- application/
|   |   |-- run_agent.py
|   |   |-- stream_agent.py
|   |   |-- submit_batch_task.py
|   |   |-- build_knowledge_base.py
|   |   `-- get_task_status.py
|   |-- runtime/
|   |   |-- context.py
|   |   |-- state.py
|   |   |-- events.py
|   |   |-- request_overrides.py
|   |   `-- execution_mode.py
|   |-- agents/
|   |   |-- base.py
|   |   |-- task_agent.py
|   |   `-- rag_agent.py
|   |-- workflows/
|   |   |-- task_workflow.py
|   |   `-- rag_workflow.py
|   |-- providers/
|   |   |-- base.py
|   |   |-- capabilities.py
|   |   |-- registry.py
|   |   |-- model_factory.py
|   |   |-- chat/
|   |   `-- embeddings/
|   |-- tools/
|   |   |-- base.py
|   |   |-- contracts.py
|   |   |-- policy.py
|   |   |-- registry.py
|   |   |-- builtin/
|   |   `-- optional/
|   |-- prompts/
|   |   |-- task_agent/
|   |   `-- rag_agent/
|   |-- knowledge/
|   |   |-- loader.py
|   |   |-- splitter.py
|   |   |-- vectorstore.py
|   |   `-- retriever.py
|   |-- tasks/
|   |   |-- celery_app.py
|   |   |-- knowledge_tasks.py
|   |   `-- batch_tasks.py
|   |-- infra/
|   |   |-- config/
|   |   |   |-- loader.py
|   |   |   |-- models.py
|   |   |   `-- resolver.py
|   |   |-- redis/
|   |   |   |-- client.py
|   |   |   `-- namespaces.py
|   |   |-- db/
|   |   |   |-- session.py
|   |   |   |-- models.py
|   |   |   `-- repositories.py
|   |   |-- logging/
|   |   |   `-- logger.py
|   |   `-- observability/
|   |       |-- events.py
|   |       |-- metrics.py
|   |       `-- tracing.py
|   `-- frontend/
|       |-- app.py
|       |-- templates/
|       `-- static/
|-- config/
|   |-- settings.yaml
|   |-- settings.dev.yaml
|   |-- settings.prod.yaml
|   |-- tool_policies.yaml
|   `-- prompt_registry.yaml
|-- docker/
|-- migrations/
|-- docs/
|-- tests/
|   |-- unit/
|   |-- contract/
|   |-- integration/
|   `-- smoke/
|-- scripts/
|-- docker-compose.yml
|-- pyproject.toml
|-- .env.example
`-- README.md
```

## 5. Model Provider Design

The default chat model is `deepseek-v4-pro`.

Model access uses provider adapters and capability declarations rather than a
single generic `chat()` abstraction.

Core capabilities:

- `chat`
- `streaming`
- `tool_calling`
- `structured_output`
- `embedding`

Example config:

```yaml
model:
  default_chat_provider: deepseek
  default_chat_model: deepseek-v4-pro
  providers:
    deepseek:
      base_url: ${DEEPSEEK_BASE_URL}
      api_key: ${DEEPSEEK_API_KEY}
      capabilities:
        chat: true
        streaming: true
        tool_calling: true
        structured_output: true
        embedding: false
```

Rules:

- workflows depend on declared capabilities, not vendor names.
- provider-specific errors, retries, token accounting, and tool-call quirks are handled in adapters.
- adding a provider requires an adapter, config registration, capability declaration, and contract tests.

## 6. Configuration

Configuration precedence:

```text
request-level overrides -> env vars -> settings.{env}.yaml -> settings.yaml -> code defaults
```

`request-level overrides` are not a general-purpose config layer. They are
request-scoped changes that must pass allowlist and policy checks.

Allowed request-level override examples:

- `model_name`
- `temperature`
- `max_tokens`
- `workflow_variant`
- low-risk tool toggles

Forbidden override examples:

- `api_key`
- `base_url`
- `redis_url`
- tool root paths
- security policies

Secrets:

- `.env` is for local development convenience only.
- production should use environment variables or a secret manager.

## 7. Tool Governance

Tool safety is split into two parts:

- `enabled`: whether a tool is available.
- `guardrails`: what the tool is allowed to do after being enabled.

Example policy:

```yaml
tools:
  http_tool:
    enabled: true
    allowed_methods: ["GET"]
    allowed_domains: ["api.example.com"]
    timeout_seconds: 15

  file_tool:
    enabled: true
    read_roots: ["./workspace_data"]
    write_roots: ["./workspace_data/output"]

  shell_tool:
    enabled: false
```

Every tool must define:

- input schema
- output schema
- risk level
- timeout
- output truncation policy
- audit summary

High-risk tools live under `tools/optional/` and are disabled by default.

## 8. Runtime State

LangGraph state is split into three layers:

- `CoreState`: stable fields such as `request_id`, `session_id`, `messages`, `status`, and `final_output`.
- `CapabilityState`: optional feature fields such as `tool_calls`, `retrieval_results`, and `structured_response`.
- `DebugState`: observability fields such as `trace_id`, `node_timings`, `token_usage`, and `tool_audit`.

State governance rules:

- each field must document its lifecycle.
- each workflow node must declare which fields it reads and writes.
- `CapabilityState` must not become a generic scratchpad.
- `tests/contract` must validate important state transitions.

## 9. Execution Paths

The first version supports three execution paths.

### 9.1 Synchronous Non-Streaming

Endpoint: `POST /api/agent/run`

Use case:

- short task execution
- request/response interaction
- final result only

Execution:

- FastAPI validates the request.
- API layer creates `RuntimeContext`.
- `application/run_agent.py` runs the use case.
- `agents/task_agent.py` assembles defaults.
- `workflows/task_workflow.py` executes the LangGraph graph.
- response returns final output, usage, trace id, and tool summary.

### 9.2 Synchronous Streaming

Endpoint: `POST /api/agent/stream`

Use case:

- short interactive runs
- token streaming
- visible workflow and tool events

Execution:

- FastAPI opens an SSE response.
- `stream_runner` executes the shared workflow.
- workflow events flow into a unified event emitter.
- SSE layer only transports ordered events.

Streaming constraints:

- `max_stream_duration_seconds`
- `max_concurrent_streams`
- `max_events_per_run`
- `model_stream_timeout_seconds`
- `tool_call_timeout_seconds`

SSE is not for long-running jobs. Long-running non-interactive work goes through
Celery.

### 9.3 Asynchronous Jobs

Endpoints:

- `POST /api/tasks/submit`
- `POST /api/knowledge/build`

Use case:

- knowledge-base build
- batch tasks
- long-running non-interactive work

Execution:

- API validates request and idempotency key.
- API submits a Celery task through Redis broker.
- worker executes a pure Python application use case.
- worker writes durable task records to PostgreSQL and short-lived progress
  cache to Redis.
- client polls task status.

Task statuses:

- `PENDING`
- `RUNNING`
- `CANCEL_REQUESTED`
- `SUCCEEDED`
- `FAILED`
- `CANCELLED`

Cancellation is cooperative. Workers check cancel flags at stage boundaries.

## 10. SSE Event Contract

All SSE events use one envelope:

```json
{
  "event_id": "evt_01",
  "request_id": "req_01",
  "trace_id": "trace_01",
  "type": "tool.completed",
  "timestamp": "2026-06-10T10:30:00Z",
  "sequence": 12,
  "payload": {},
  "error": null
}
```

Initial event types:

- `run.started`
- `node.started`
- `token.delta`
- `tool.started`
- `tool.completed`
- `node.completed`
- `run.completed`
- `run.failed`

The event emitter owns ordering. The SSE transport does not assemble business
events.

## 11. Error Model

All API responses, SSE errors, and task failures should use stable error codes.

Initial error codes:

- `CONFIG_ERROR`
- `MODEL_ERROR`
- `TOOL_ERROR`
- `WORKFLOW_ERROR`
- `TASK_ERROR`
- `TIMEOUT`
- `CANCELLED`
- `POLICY_DENIED`
- `VALIDATION_ERROR`

Error responses should include:

- `error_code`
- `message`
- `request_id`
- `trace_id`
- optional `details`

## 12. RAG Profile

RAG is optional as a feature profile, but its technology stack is fixed.

Rules:

- RAG dependencies are installed through a dedicated extra or profile.
- main task-agent execution does not require Chroma or document-parsing dependencies.
- Chroma is the first-version local/default vector store, chosen for simplicity
  rather than high-scale production deployment.
- `BAAI/bge-m3` through FastEmbed is the embedding implementation.
- unstructured is the primary document parser.
- pypdf, python-docx, and openpyxl cover common file-type supplements.
- `knowledge/build` runs asynchronously.
- `knowledge/query` can run synchronously.

RAG query limits:

- `top_k`
- `max_context_tokens`
- `retriever_timeout_seconds`
- `max_document_chunks`

## 13. Prompt Management

Prompt body files live under `app/prompts/`.

`config/prompt_registry.yaml` stores metadata only:

- prompt path
- version
- variables
- default prompt selection

Prompt body text must not be duplicated in YAML or Python code.

The first version only needs prompt version identifiers and rollback-friendly
file organization. It does not need a full prompt release system.

## 14. Session Boundary

The first version supports short-lived session cache only.

Rules:

- `session_id` can be used for short context continuation.
- session TTL is configurable.
- no long-term memory is promised.
- long-term conversation history requires a future database integration.

## 15. Docker Compose Topology

Default `docker-compose` is for development and lightweight deployment.

```text
frontend -> api
api -> postgres
api -> redis broker/result backend/cache
api -> chroma
redis -> celery-worker
celery-worker -> redis
celery-worker -> postgres
celery-worker -> chroma
celery-beat optional -> redis
```

Services:

- `api`: FastAPI, REST, SSE, synchronous short tasks.
- `postgres`: durable task records, knowledge-base metadata, and optional
  session metadata.
- `redis`: broker, result backend, short-lived cache, lightweight task state.
- `chroma`: first-version local/default vector store for the RAG profile.
- `celery-worker`: non-interactive async tasks.
- `celery-beat`: optional profile, disabled by default.
- `frontend`: Jinja2 and HTMX debug UI served by the FastAPI stack or a thin
  companion FastAPI app.

Production notes:

- do not treat the default compose topology as a full production architecture.
- keep Redis limited to broker, result backend, and short-lived cache.
- store durable metadata in PostgreSQL.
- store vectors in Chroma for the first-version local/default RAG profile.
- split Redis broker, result backend, and cache if reliability matters.

## 16. Observability

The first version emits structured JSON logs, Prometheus-compatible metrics,
and fixed OpenTelemetry trace-context integration points. Grafana is included as
the local dashboard target.

Initial events:

- `request.started`
- `request.completed`
- `request.failed`
- `workflow.node.started`
- `workflow.node.completed`
- `workflow.node.failed`
- `model.call.completed`
- `tool.call.completed`
- `task.status.changed`

Common fields:

- `trace_id`
- `request_id`
- `duration_ms`
- `status`
- `error_code`
- `metadata`

Model fields:

- provider
- model
- input tokens
- output tokens
- total tokens
- latency

Tool fields:

- tool name
- risk level
- timeout
- output size
- success

Task fields:

- task id
- status
- stage
- progress percent
- updated at

Stack responsibilities:

- structlog writes structured JSON logs.
- OpenTelemetry provides trace-context propagation and integration points. The
  first version should instrument request and workflow boundaries before deeper
  node-level spans.
- Prometheus exposes metrics for API requests, model calls, tool calls, task
  status changes, and SSE stream limits.
- Grafana is the default local dashboard target in docker-compose.

## 17. Debug UI

The debug UI is an internal manual test surface, not a product frontend or
business admin console. Its stack is fixed: FastAPI Jinja2 Templates, HTMX, and
minimal custom CSS.

Initial pages:

- Chat Playground
- Stream Events
- Task Status
- RAG Test

Rules:

- it only consumes public API endpoints.
- it must not drive backend protocol complexity.
- it must not take on complex state management, trace replay, or formal
  operations-console responsibilities.
- it should be implemented after the core API and runtime paths are stable.

## 18. Testing Strategy

Test groups:

- `unit`: config, provider adapters, tools, policies.
- `contract`: workflow state transitions, tool contracts, provider capability contracts.
- `integration`: focused combinations such as FastAPI + PostgreSQL, Celery +
  Redis, and RAG + Chroma.
- `smoke`: `docker-compose` startup and minimal request flow.

High-value test targets:

- DeepSeek provider adapter.
- FastEmbed `BAAI/bge-m3` embedding integration.
- request-level override validation.
- tool policy enforcement.
- workflow state transitions.
- SSE event ordering.
- Celery idempotency.
- cooperative cancellation.
- Chroma-backed RAG profile.

## 19. Delivery Form

The first version should ship as a repository template.

Rationale:

- faster to deliver.
- lower maintenance cost.
- easier to inspect and modify.

After the structure proves stable, the project can be upgraded to Copier or
Cookiecutter.

## 20. Implementation Order

1. Base project skeleton, config loading, logging, health/readiness, docker-compose.
2. DeepSeek provider, model adapter, and capability declarations.
3. PostgreSQL models, SQLAlchemy session, Alembic migrations, and repositories.
4. `RuntimeContext`, `RuntimeState`, event model, error model, and request-level override validation.
5. Tool contracts, tool registry, tool policies, and guardrails.
6. Task-agent workflow with synchronous non-streaming execution.
7. SSE runner, event emitter, and streaming constraints.
8. Celery tasks, task status, idempotency key, and cooperative cancellation.
9. Chroma RAG profile with FastEmbed `BAAI/bge-m3` and document parsing.
10. Jinja2 + HTMX debug UI.
11. Tests, documentation, and extension guides.
