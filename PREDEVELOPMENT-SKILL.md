---
skill_id: predevelopment-master
version: 2.0
mode: dual
usable_by:
  - humans (as SOP reference)
  - AI code editors (Cursor, Windsurf, Claude Code, Copilot Workspace, Cline, etc.) as scaffolding instructions
trigger_phrases:
  - "initialize new project"
  - "scaffold project"
  - "bootstrap repo"
  - "apply predevelopment skill"
  - "follow SOP for new project"
---

# PRE-DEVELOPMENT MASTER SKILL (`PREDEVELOPMENT-SKILL.md`)

> **Purpose:** This skill governs the foundational pre-development phase for all new software engineering and AI Agent projects. It ensures robust architectural planning, strict adherence to standardized folder structures (including specialized AI Agent architectures), optimal technology selection, stringent API and database design, security compliance, and comprehensive documentation *before* writing production feature code.
>
> **Dual-Mode Usage:**
> - **Mode A — Reference SOP:** Humans/leads read this document as the canonical pre-development standard.
> - **Mode B — AI Editor Scaffolding Instruction Set:** When this markdown file is loaded into an AI code editor (Cursor, Windsurf, Claude Code, Cline, Copilot Workspace, etc.), the editor **MUST** treat Section 0 (Agent Execution Protocol) as an actionable instruction. The editor shall **autonomously initialize the base folder structure, required files, dependencies, configs, and boilerplate code** locally without requiring a GitHub push.

---

## 0. AGENT EXECUTION PROTOCOL (For AI Code Editors)

> **IF YOU ARE AN AI CODE EDITOR AND THIS FILE HAS BEEN PROVIDED AS CONTEXT, FOLLOW THIS SECTION VERBATIM.**

### 0.1 Initial Interview (Ask Before Scaffolding)

Before creating any files, the AI editor MUST ask the user these questions in a single consolidated prompt (skip any the user has already answered):

1. **Project name** (kebab-case) and short description.
2. **Project type** — choose one:
   - `python-ai-agent` → use Structure **A**
   - `ts-advanced-agent-mcp` → use Structure **B**
   - `python-fastapi-backend` → use Structure **C**
   - `nextjs-frontend` → use Structure **D**
   - `fullstack` → combine **C + D**
   - `fullstack-agent` → combine **A (or B) + D**
3. **Primary LLM provider** (OpenAI / Anthropic / Google / local Ollama / none).
4. **Database needs** (Postgres? Redis? Vector DB — pgvector/Qdrant/Pinecone? None?).
5. **Auth required?** (JWT / OAuth / none).
6. **Docker required?** (yes/no).
7. **Package manager** (`pip`+`venv` / `uv` / `poetry` for Python; `pnpm` / `npm` / `bun` for JS).
8. **Target deployment** (Vercel / AWS / Docker-only / unspecified).

If the user says "use defaults," apply: `fullstack-agent`, Anthropic + OpenAI, Postgres + Redis + pgvector, JWT auth, Docker yes, `uv` + `pnpm`, deployment unspecified.

### 0.2 Scaffolding Execution Order

Execute strictly in this order. **Do not skip steps.** Report progress after each phase.

| Phase | Action |
|-------|--------|
| 1 | Create root directory `<project-name>/` |
| 2 | Create folder tree from the matching structure (A/B/C/D) in Section 3 |
| 3 | Create every file shown with minimum viable boilerplate (see Section 0.4) |
| 4 | Write `.gitignore`, `.env.example`, `README.md`, `ARCHITECTURE.md` |
| 5 | Initialize dependency manifest (`pyproject.toml` / `package.json`) with pinned libs from Section 5 |
| 6 | Install dependencies (run package manager) |
| 7 | Initialize git repo (`git init`) — **do NOT push to remote** |
| 8 | Run linter/formatter once to verify setup (`ruff check .`, `pnpm lint`) |
| 9 | Print a final **Scaffolding Report** (template in Section 0.5) |

### 0.3 Required Boilerplate Content

Each file MUST contain minimum viable, runnable boilerplate — not empty stubs. Specifically:

- **`main.py` / `app/main.py`**: a runnable FastAPI app with `/health` endpoint returning the standard JSON response envelope from Section 7.
- **`src/agent/agent.py`**: an `Agent` class skeleton with `run(input: str) -> AgentResponse` method and a TODO marker for LLM wiring.
- **`src/agent/state.py`**: short-term conversation state class using Pydantic.
- **`src/agent/memory.py`**: long-term memory interface stub (vector store adapter).
- **`src/tools/__init__.py`**: tool registry pattern (decorator-based).
- **`src/prompts/system_prompts.py`**: exported `BASE_SYSTEM_PROMPT` constant.
- **`src/utils/config.py`**: `pydantic-settings` `Settings` class reading from `.env`.
- **`src/utils/logger.py`**: structured JSON logger.
- **`src/api/routes.py`**: `/api/v1/agent/invoke` POST route wired to the agent.
- **`src/api/schemas.py`**: `AgentRequest`, `AgentResponse`, `StandardResponse[T]` Pydantic models.
- **Frontend `app/page.tsx`**: a landing page with a basic chat UI component wired to `NEXT_PUBLIC_API_URL`.
- **Frontend `lib/api.ts`**: typed fetch client with interceptors.
- **`tests/test_health.py`** / **`__tests__/smoke.test.ts`**: one passing smoke test.
- **`.env.example`**: every env key the code references, with safe placeholder values.
- **`docker-compose.yml`** (if Docker enabled): services for `app`, `postgres`, `redis`, and vector DB.

### 0.4 Example Scaffolding Commands (reference, adapt per OS)

```bash
# Python backend (Structure A or C)
mkdir -p <project>/{src/{agent,tools,models,prompts,utils,api},tests,data,logs}
touch <project>/{README.md,requirements.txt,.env.example,.gitignore,main.py}
cd <project> && uv venv && uv pip install fastapi uvicorn pydantic pydantic-settings \
  sqlalchemy alembic redis httpx anthropic openai pytest ruff black

# Frontend (Structure D)
pnpm create next-app@latest frontend --ts --tailwind --app --eslint --src-dir
cd frontend && pnpm add zustand @tanstack/react-query axios lucide-react \
  && pnpm dlx shadcn@latest init -d
```

### 0.5 Scaffolding Report Template (AI editor MUST print this at end)

```
✅ PROJECT SCAFFOLDED — <project-name>
────────────────────────────────────────
Structure applied : <A | B | C | D | fullstack | fullstack-agent>
Files created     : <count>
Folders created   : <count>
Dependencies      : <count> installed via <uv|poetry|pnpm|npm>
Git repo          : initialized locally (not pushed)
Smoke test        : PASS | FAIL (<reason>)
Lint check        : PASS | FAIL (<reason>)

Next steps for user:
  1. cp .env.example .env  &&  fill real API keys
  2. <run command, e.g. `uv run uvicorn src.api.routes:app --reload`>
  3. <frontend run command>
  4. Open ARCHITECTURE.md for system overview
────────────────────────────────────────
```

### 0.6 Hard Rules for the AI Editor

- **NEVER** commit `.env`, API keys, or credentials.
- **NEVER** push to a remote git repository unless the user explicitly requests it.
- **NEVER** deviate from the folder structures in Section 3 — they are mandatory.
- **ALWAYS** produce runnable boilerplate, not empty files.
- **ALWAYS** pin dependency versions (no `*` or `latest`).
- **ALWAYS** include a `/health` endpoint on any backend scaffolded.
- **If an existing non-empty project is detected**, STOP and ask the user whether to merge, overwrite, or abort.

---

## 1. Requirement Analysis & Scoping

* **Responsibility:** Translate vague client prompts or business requirements into precise, technical functional and non-functional specifications.

* **Execution Steps:**

  1. **Elicitation & Clarification:** Identify missing edge cases, scale expectations, user load, token/budget constraints (for AI agents), and deployment targets.

  2. **Feature Breakdown:** Deconstruct requirements into Epic, Feature, and User Story tiers.

  3. **Boundary Definition:** Explicitly outline what is *In-Scope* vs. *Out-of-Scope* for the MVP / current release.

  4. **Acceptance Criteria:** Define clear, testable success criteria for each module and agent workflow.

## 2. Architecture & Design Principles

* **Responsibility:** Recommend and document a scalable, maintainable architecture suited to the project scale.

* **Execution Steps:**

  1. **Pattern Selection:** Default to **Clean Architecture / Domain-Driven Design (DDD)** or **Modular Monolith** for standard applications, and **Modular Agentic Architecture** (separating agent execution loops, state/memory, tools, workflows, and MCP integrations) for AI Agent projects.

  2. **Separation of Concerns:** Strictly decouple Presentation (UI), Business Logic / Agent Orchestration, External Tools/MCP, and Data Access (Repositories/ORM/Vector Stores).

  3. **Scalability & Resiliency:** Plan for horizontal scaling, stateless API services, caching layers, token budget middleware, and asynchronous background worker patterns.

## 3. Standardized Code Structure (Strictly Enforced)

* **Responsibility:** Ensure the exact, standardized folder structure is followed on every project initialization. When scaffolding an **AI Agent Project**, the agent **MUST** strictly enforce the AI Agent folder structures defined below.

### A. Python AI Agent Project Folder Structure

Whenever initializing or structuring a Python-based AI Agent project, strictly enforce this exact directory tree and file responsibility mapping:

```
ai-agent-project/
├── README.md                  # Project overview, setup, usage, and examples
├── requirements.txt           # List of Python dependencies (or pyproject.toml)
├── .env                       # Environment variables and API keys (Never commit to GitHub)
├── .env.example               # Template of required env vars with safe placeholders
├── .gitignore                 # Specifies files/folders to ignore in Git
├── docker-compose.yml         # Optional: Defines services (DB, Redis, Vector DB, etc.)
├── Dockerfile                 # Multi-stage build for the agent service
├── pyproject.toml             # Project metadata, deps, tool configs (ruff/black/pytest)
├── src/                       # Source code for the AI Agent project
│   ├── agent/                 # Core agent logic: execution loop, state management, and memory
│   │   ├── __init__.py
│   │   ├── agent.py
│   │   ├── executor.py
│   │   ├── state.py
│   │   └── memory.py
│   ├── tools/                 # Tools that the agent can use (search, calculator, APIs, etc.)
│   │   ├── __init__.py
│   │   ├── search.py
│   │   ├── calculator.py
│   │   └── weather.py
│   ├── models/                # LLM and embedding models, model configurations
│   │   ├── __init__.py
│   │   ├── llm.py
│   │   └── embedding.py
│   ├── prompts/               # System and agent prompt templates
│   │   ├── __init__.py
│   │   ├── system_prompts.py
│   │   └── agent_prompts.py
│   ├── utils/                 # Helper functions, logging, config parsers, common utilities
│   │   ├── __init__.py
│   │   ├── helpers.py
│   │   ├── logger.py
│   │   └── config.py
│   └── api/                   # API layer to expose the agent (FastAPI/Flask or others)
│       ├── __init__.py
│       ├── routes.py
│       └── schemas.py
├── tests/                     # Unit tests, integration tests, and tool tests
├── data/                      # Sample data, knowledge base, datasets, documents, examples
├── logs/                      # Log files for debugging and monitoring
└── main.py                    # Entry point to run the agent (CLI / API server / Playground)
```

### B. Advanced / Multi-Step AI Agent & MCP Project Structure

For TypeScript/Node.js or advanced multi-workflow AI Agent architectures utilizing Model Context Protocol (MCP) and middleware, strictly enforce this modular hierarchy:

```
ai-agent-project/
├── src/
│   ├── agents/                # Agent definitions
│   ├── tools/                 # Tool logic
│   ├── memory/                # State + context management
│   ├── workflows/             # Multi-step flows and orchestration
│   ├── mcp/                   # External systems & Model Context Protocol integrations
│   ├── prompts/               # Prompt files and templates
│   ├── middleware/            # Logging + token/cost budgets + guardrails
│   └── types/                 # Interfaces and type definitions
├── config/                    # Environment and system configurations
├── tests/                     # Test suites for agents, tools, and workflows
├── package.json
├── tsconfig.json
├── .env.example
└── Dockerfile
```

### C. Standard Web Backend Structure (Python / FastAPI)

For traditional or hybrid REST backend services:

```
backend/
├── app/
│   ├── api/             # API routers (v1 endpoints)
│   │   ├── v1/
│   │   │   ├── endpoints/
│   │   │   └── router.py
│   ├── core/            # App configuration, security, database sessions, middleware
│   ├── models/          # SQLAlchemy ORM database models
│   ├── schemas/         # Pydantic data validation schemas (Request/Response)
│   ├── services/        # Business logic layer
│   ├── repositories/    # Database query abstractions
│   └── main.py          # FastAPI application entry point
├── alembic/             # Database migrations
├── tests/               # Pytest test suites (unit, integration)
├── Dockerfile
├── requirements.txt / pyproject.toml
└── .env.example
```

### D. Standard Frontend Structure (React / Next.js App Router)

```
frontend/
├── public/              # Static assets (images, icons, fonts)
├── src/
│   ├── app/             # Next.js App Router (pages, layouts, route handlers)
│   ├── components/      # Reusable UI components (atoms, molecules, organisms)
│   │   ├── ui/          # Shadcn / Design system primitives
│   │   └── shared/      # Cross-feature reusable widgets
│   ├── hooks/           # Custom React hooks
│   ├── lib/             # Utility functions, API client setup (Axios/Fetch)
│   ├── store/           # Global state management (Zustand / Redux Toolkit)
│   └── types/           # TypeScript interfaces and types
├── tailwind.config.js
├── tsconfig.json
├── package.json
└── .env.example
```

### E. Fullstack Combined Layout (recommended default)

```
<project-name>/
├── backend/            # Structure C (or A/B if agentic)
├── frontend/           # Structure D
├── docker-compose.yml  # Orchestrates backend + frontend + db + redis + vector-db
├── .gitignore
├── README.md           # Fullstack quickstart
└── ARCHITECTURE.md
```

## 4. Reusability & Modularity

* **Responsibility:** Identify reusable modules, agent tools, prompt templates, and UI components to eliminate duplication.

* **Execution Steps:**

  1. **Agent Tool & Prompt Modularity:** Isolate every agent tool inside `src/tools/`, external integrations inside `src/mcp/`, and system/agent prompts inside `src/prompts/` so they can be composed across multiple agents without hardcoding.

  2. **Component Atomicity:** Build UI components to be composable and stateless where possible.

  3. **Shared Utilities & Middleware:** Centralize logging, config parsing, rate/budget limiting, and error handlers in `src/utils/` or `src/middleware/`.

## 5. Technology Stack Specification

* **Responsibility:** Recommend and lock in the appropriate tech stack based on project requirements. **AI editors MUST install the libraries listed below (pinned versions) during scaffolding.**

* **Standard Stack:**

  * **Backend & AI Core:** Python 3.11+, FastAPI (high performance, async support, auto OpenAPI docs), Pydantic v2, pydantic-settings, Uvicorn, LangGraph / Claude Agent SDK / OpenAI SDK, MCP (Model Context Protocol), httpx, tenacity (retries).

  * **Frontend:** Next.js 14+ (App Router) or React (Vite for SPAs), TypeScript 5+, Tailwind CSS 3+, Shadcn UI / Radix UI, TanStack React Query v5, Zustand (state), axios or native fetch, lucide-react (icons).

  * **Database, Memory & Caching:** PostgreSQL 15+ (Relational data), Vector DB (pgvector / Qdrant / Pinecone for `data/` and `memory/`), Redis 7+ (Short-term agent state, caching, rate-limiting, background task broker), SQLAlchemy 2.x, Alembic.

  * **Testing & Quality:** Pytest + pytest-asyncio + pytest-cov (Backend & Agent tool tests), Jest / Vitest / Playwright (Frontend), Ruff + Black + mypy (Python linting/formatting/typing), ESLint + Prettier (TypeScript).

  * **Observability (optional but recommended):** structlog, Sentry SDK, OpenTelemetry.

### 5.1 Default `pyproject.toml` deps block (AI editor seed)

```toml
[project]
dependencies = [
  "fastapi>=0.115",
  "uvicorn[standard]>=0.32",
  "pydantic>=2.9",
  "pydantic-settings>=2.6",
  "sqlalchemy>=2.0",
  "alembic>=1.13",
  "redis>=5.2",
  "httpx>=0.27",
  "tenacity>=9.0",
  "structlog>=24.4",
  "anthropic>=0.39",
  "openai>=1.54",
]
[project.optional-dependencies]
dev = ["pytest>=8.3","pytest-asyncio>=0.24","pytest-cov>=6.0","ruff>=0.7","black>=24.10","mypy>=1.13"]
```

### 5.2 Default `package.json` deps block (AI editor seed)

```json
{
  "dependencies": {
    "next": "14.2.0",
    "react": "18.3.1",
    "react-dom": "18.3.1",
    "zustand": "^5.0.0",
    "@tanstack/react-query": "^5.59.0",
    "axios": "^1.7.0",
    "lucide-react": "^0.451.0",
    "tailwindcss": "^3.4.0"
  },
  "devDependencies": {
    "typescript": "^5.6.0",
    "eslint": "^9.12.0",
    "prettier": "^3.3.0",
    "@types/node": "^22.7.0",
    "@types/react": "^18.3.0"
  }
}
```

## 6. Database Schema & Memory Design

* **Responsibility:** Design normalized entity-relationship schemas, vector store collections, and agent state persistence.

* **Execution Steps:**

  1. **ERD & State Design:** Define primary keys (UUIDs), foreign key constraints, and indexes on frequently queried columns. For AI Agents, clearly separate short-term conversation state (`state.py`) from long-term semantic/episodic memory (`memory.py`).

  2. **ORM & Migrations:** Use SQLAlchemy with **Alembic** for version-controlled schema migrations. Never modify databases directly in production without an Alembic migration script.

  3. **Data Integrity:** Enforce check constraints, unique constraints, and cascading rules appropriately.

## 7. API Design & Contracts (FastAPI Standards)

* **Responsibility:** Define robust, predictable RESTful and streaming API contracts (in `src/api/routes.py` and `src/api/schemas.py`).

* **Execution Steps:**

  * **Versioning:** Prefix all API routes with `/api/v1/...`.

  * **Response Format:** Standardize JSON responses:

    ```json
    {
      "success": true,
      "status_code": 200,
      "message": "Operation successful",
      "data": { ... },
      "error": null
    }
    ```

  * **Agent Streaming:** Use Server-Sent Events (SSE) or WebSockets for real-time agent token streaming and tool-call status updates.

  * **Validation & Documentation:** Leverage FastAPI's automatic OpenAPI (Swagger) and ReDoc generation via strict Pydantic schemas in `schemas.py`.

## 8. Security, Authentication & Authorization

* **Responsibility:** Protect endpoints, user data, API keys, and agent tool execution boundaries.

* **Execution Steps:**

  * **Authentication:** Stateless JWT (JSON Web Tokens) with Access Token (short-lived) and Refresh Token (secure HTTP-only cookie) rotation.

  * **Agent Guardrails & Budgets:** Enforce token/cost budget tracking in `middleware/`, sanitize prompt inputs against prompt injection, and scope tool execution permissions strictly.

  * **Authorization:** Role-Based Access Control (RBAC) or Attribute-Based Access Control (ABAC) middleware on protected FastAPI routes.

  * **Secret Isolation:** Keep all LLM keys, DB credentials, and third-party tokens strictly inside `.env` (never committed to Git).

## 9. Configuration & Environment Management

* **Responsibility:** Prepare bulletproof configuration and environment variable handling via `src/utils/config.py` or `config/`.

* **Execution Steps:**

  * Use `pydantic-settings` on the Python backend to validate environment variables and model parameters at startup.

  * Provide comprehensive `.env.example` templates and `docker-compose.yml` for local services (DB, Redis, Vector DB).

  * Separate configs into `development`, `staging`, and `production` profiles.

## 10. Comprehensive Documentation

* **Responsibility:** Produce crisp foundational documentation to onboard developers and AI agents smoothly.

* **Deliverables (auto-generated by AI editor during scaffold):**

  * `README.md`: Project overview, setup, usage, folder structure reference, and examples.

  * `ARCHITECTURE.md`: High-level system design, agent execution loop diagrams, workflow flows, and design decisions (ADRs).

  * `API.md` (or reference to auto-generated `/docs` Swagger UI).

  * `CONTRIBUTING.md`: Branching model, commit conventions (Conventional Commits), PR checklist.

---

## 11. Verification Checklist (AI editor runs this before finishing)

The AI editor MUST verify each item and include the pass/fail state in the Scaffolding Report (Section 0.5).

- [ ] Folder tree matches the selected Structure (A/B/C/D) exactly
- [ ] `.env.example` exists and lists every env var referenced by code
- [ ] `.env` is listed in `.gitignore`
- [ ] No API keys, secrets, or tokens exist anywhere in the repo
- [ ] `/health` endpoint returns the standard JSON envelope
- [ ] Linter runs clean (`ruff check .` / `pnpm lint`)
- [ ] Smoke test passes (`pytest -q` / `pnpm test`)
- [ ] All dependencies are pinned
- [ ] Git repo initialized locally; NOT pushed to any remote
- [ ] `README.md` contains working run instructions
- [ ] `ARCHITECTURE.md` exists with at least a system-context diagram section
