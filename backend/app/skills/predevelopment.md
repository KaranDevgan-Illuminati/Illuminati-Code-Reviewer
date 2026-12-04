# PRE-DEVELOPMENT MASTER SKILL (`PREDEVELOPMENT-SKILL.md`)

> **Purpose:** This skill governs the foundational pre-development phase for all new software engineering and AI Agent projects. It ensures robust architectural planning, strict adherence to standardized folder structures (including specialized AI Agent architectures), optimal technology selection, stringent API and database design, security compliance, and comprehensive documentation *before* writing production feature code.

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
├── .gitignore                 # Specifies files/folders to ignore in Git
├── docker-compose.yml         # Optional: Defines services (DB, Redis, Vector DB, etc.)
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
└── package.json / pyproject.toml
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

## 4. Reusability & Modularity

* **Responsibility:** Identify reusable modules, agent tools, prompt templates, and UI components to eliminate duplication.

* **Execution Steps:**

  1. **Agent Tool & Prompt Modularity:** Isolate every agent tool inside `src/tools/`, external integrations inside `src/mcp/`, and system/agent prompts inside `src/prompts/` so they can be composed across multiple agents without hardcoding.

  2. **Component Atomicity:** Build UI components to be composable and stateless where possible.

  3. **Shared Utilities & Middleware:** Centralize logging, config parsing, rate/budget limiting, and error handlers in `src/utils/` or `src/middleware/`.

## 5. Technology Stack Specification

* **Responsibility:** Recommend and lock in the appropriate tech stack based on project requirements.

* **Standard Stack:**

  * **Backend & AI Core:** Python 3.11+, FastAPI (high performance, async support, auto OpenAPI docs), Pydantic v2, LangGraph / Claude Agent SDK / OpenAI SDK, MCP (Model Context Protocol).

  * **Frontend:** Next.js 14+ (App Router) or React (Vite for SPAs), TypeScript, Tailwind CSS, Shadcn UI / Radix UI, TanStack React Query.

  * **Database, Memory & Caching:** PostgreSQL (Relational data), Vector DB (pgvector / Qdrant / Pinecone for `data/` and `memory/`), Redis (Short-term agent state, caching, rate-limiting, background task broker).

  * **Testing & Quality:** Pytest (Backend & Agent tool tests), Jest / Playwright (Frontend), Ruff / Black (Python linting/formatting), ESLint / Prettier (TypeScript).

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

* **Deliverables:**

  * `README.md`: Project overview, setup, usage, folder structure reference, and examples.

  * `ARCHITECTURE.md`: High-level system design, agent execution loop diagrams, workflow flows, and design decisions (ADRs).

  * `API.md` (or reference to auto-generated `/docs` Swagger UI).