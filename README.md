# 🔺 Illuminati Code Reviewer

A web platform that runs structured **Pre-Development** and **Pre-Deployment** audits on any GitHub repository — either against a whole **branch** or a specific **Pull Request**.

The two audits are implemented as **completely independent features** (separate services, separate routers, separate histories in the UI), driven by the rubrics in [`PREDEVELOPMENT-SKILL.md`](./PREDEVELOPMENT-SKILL.md) and [`PREDEPLOYMENT-SKILL.md`](./PREDEPLOYMENT-SKILL.md).

- **Backend:** Python 3.11+ · FastAPI · SQLAlchemy · PyGithub · Anthropic / OpenAI SDKs (LLM optional)
- **Analysis engine:** Deterministic diagnostics first (no API key needed), LLM deep-review optional on top
- **Frontend:** React 18 · Vite · React Router · react-markdown
- **DB:** SQLite (zero-config; swap `DATABASE_URL` for Postgres anytime)

---

## 📁 Folder Structure

```
Illuminati-Code-Reviewer/
├── PREDEVELOPMENT-SKILL.md       # Rubric #1 (pre-development audits use this)
├── PREDEPLOYMENT-SKILL.md        # Rubric #2 (pre-deployment audits use this)
├── SKILLS.md                     # Master overview of both skills
├── README.md                     # (this file)
├── start.sh                      # One-shot bash launcher (backend + frontend)
│
├── backend/                      # FastAPI service
│   ├── requirements.txt
│   ├── .env.example
│   └── app/
│       ├── main.py               # FastAPI app factory + CORS + /health
│       ├── core/                 # config.py, database.py
│       ├── api/v1/
│       │   ├── router.py         # Mounts /api/v1/*
│       │   └── endpoints/
│       │       ├── projects.py           # Projects CRUD + GitHub branches/PRs listing
│       │       ├── predevelopment.py     # FEATURE #1 — isolated router
│       │       └── predeployment.py      # FEATURE #2 — isolated router
│       ├── models/               # SQLAlchemy ORM: Project, Analysis
│       ├── schemas/              # Pydantic request/response models
│       ├── services/
│       │   ├── github_service.py            # PyGithub wrapper (branches, PRs, diffs, tree, file fetch)
│       │   ├── llm_service.py               # anthropic/openai/mock abstraction (optional)
│       │   ├── predevelopment_service.py    # FEATURE #1 orchestrator (deterministic + optional LLM)
│       │   ├── predeployment_service.py     # FEATURE #2 orchestrator (deterministic + optional LLM)
│       │   └── diagnostics/                 # Pure-Python checks — NO LLM required
│       │       ├── structure_check.py           # % similarity vs Skill §3 templates
│       │       ├── tech_stack_check.py          # Manifest scan vs Skill §5
│       │       ├── security_scan.py             # Secret regex + env hygiene
│       │       └── code_sanity.py               # Deployment-readiness + code-smell counts
│       └── skills/               # Rubric markdown fed into LLM prompts (copied from root)
│
└── frontend/                     # Vite + React SPA
    ├── package.json
    ├── vite.config.js            # Dev-proxies /api → http://localhost:8000
    ├── index.html
    └── src/
        ├── main.jsx
        ├── App.jsx               # Router shell
        ├── styles.css
        ├── lib/api.js            # Axios client, feature-split APIs
        └── pages/
            ├── ProjectsPage.jsx         # Create / list / delete projects
            ├── ProjectDetailPage.jsx    # Pick branch or PR, run either audit
            └── AnalysisPage.jsx         # Full Markdown report viewer
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+ and npm
- (Optional) An Anthropic or OpenAI API key for real LLM reports
- (Optional) A GitHub Personal Access Token with `repo` scope (needed for private repos and to avoid low rate limits)

### Run everything with one command

```bash
./start.sh
```

That script will:
1. Create `backend/.venv` and install Python deps.
2. Copy `backend/.env.example` → `backend/.env` if missing.
3. Launch FastAPI on **http://localhost:8000** (`--reload`).
4. Install `frontend/node_modules` on first run.
5. Launch Vite on **http://localhost:5173**.
6. `Ctrl+C` stops both cleanly.

### Configure environment

Edit `backend/.env`:

```env
# Required for private repos / higher rate limit
GITHUB_TOKEN=ghp_xxx

# "anthropic" | "openai" | "mock"
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=sk-ant-xxx
# or
# LLM_PROVIDER=openai
# OPENAI_API_KEY=sk-xxx
```

> If `LLM_PROVIDER=mock`, the app still works end-to-end but returns stub reports. Great for smoke-testing the UI.

---

## 🧭 How to Use

### 1. Create a Project (Connect a Repo)
1. Open **http://localhost:5173**.
2. Fill the **Create Project** form:
   - **Project name** — any label (e.g. `my-service`).
   - **GitHub Repo URL** — `https://github.com/<owner>/<repo>`.
   - **Default branch** — e.g. `main`.
   - **GitHub Token** — required for **private** repos; optional for public.
3. Click **Create & Connect**. The backend validates access via the GitHub API before saving.

### 2. Run an Analysis
1. Click a project card → **Open**.
2. In **Run Analysis**:
   - Pick a **feature tab**: `Pre-Development` **or** `Pre-Deployment` (they are independent).
   - Pick a **target type**: `Branch` (then pick a branch) or `Pull Request` (then pick an open PR).
   - Click **Run <Feature>**.
3. You'll be redirected to the full Markdown report when ready. Each analysis is persisted and listed under its own feature history on the project page.

### 3. Compare Reports
- The Project Detail page shows **two separate history sections** — one per feature — so you can track Pre-Development and Pre-Deployment maturity independently over branches/PRs.

---

## 🧪 Feature 1 — Pre-Development (PREDEVELOPMENT-SKILL.md)

**Goal:** Audit architectural foundations *before* heavy feature work.

### Deterministic checks (always run, no API key needed)

1. **Folder-structure similarity** — compares the actual file tree against the four templates in Skill §3 (Python AI Agent, TS/MCP Agent, FastAPI Backend, React Frontend). Auto-detects which template best fits (by indicator paths), then computes a **% similarity** vs required paths. If below **70%** the report explicitly warns: _“your codebase is not aligned with the pre-decided folder structure.”_ All four template scores are also listed so you can see runner-ups.
2. **Tech-stack alignment** — scans `requirements.txt` / `pyproject.toml` / `package.json` for the stack in Skill §5 (FastAPI, Pydantic, SQLAlchemy, Alembic, React/Next, TypeScript, Tailwind, Redis, vector DB, LangGraph/Anthropic/OpenAI/MCP…) and outputs a **% alignment**.
3. **Env hygiene & secret scan** — verifies `.gitignore` excludes `.env`, flags committed `.env`, diffs env vars used in code vs documented in `.env.example`, and regex-scans for hardcoded secrets.

Output: parsable `**Score:** N/10`, compliance tables, missing-path checklist.

### Optional LLM deep review (toggle)

If **`use_llm: true`** in the request *and* `LLM_PROVIDER` is `anthropic`/`openai` with a valid key, an extra section `## 🤖 LLM Deep Review` is appended covering architectural nuance (DDD, separation of concerns, DB design, action items with file paths).

**Endpoints (all under `/api/v1/predevelopment`):**
- `POST /projects/{project_id}/analyze` — body `{target_type, target_ref}`
- `GET  /projects/{project_id}/analyses`
- `GET  /analyses/{analysis_id}`

---

## 🚦 Feature 2 — Pre-Deployment (PREDEPLOYMENT-SKILL.md)

**Goal:** Production-release gatekeeper.

### Deterministic checks (always run, no API key needed)

1. **Security grep scan** — regex library detects AWS/GitHub/OpenAI/Anthropic/Google keys, private-key headers, JWTs, hardcoded DB URLs, `password=`/`secret=` literals. Each hit reported as `kind | file | line | excerpt`. Obvious placeholders (`xxxx`, `your_`, `example`, `changeme`) are auto-skipped.
2. **Env hygiene** — same as pre-development: `.gitignore` check, `.env` committed check, undocumented vars diff.
3. **Code-sanity / deployment-readiness** — 15 pass/fail checks: README, LICENSE, tests dir, Dockerfile, docker-compose, CI/CD workflows, lint config, `.env.example`, dependency manifest, `/health` endpoint presence, logger setup, rate-limit middleware, CORS config, typed config loader (`pydantic-settings` / `zod`), `/api/vN` versioning.
4. **Code-smell counts** — `TODO/FIXME`, stray `print()`/`console.log`, bare `except:`, `eval()`, hardcoded `http://` URLs, hardcoded `localhost`.

**Verdict logic:** The report prints 🟢 **GO** or 🔴 **NO-GO** based on blockers (any secret hit, missing `.gitignore` entry, committed `.env`, missing Dockerfile/CI/health/`.env.example`). Score decays with each blocker + each failed sanity check.

### Optional LLM deep review (toggle)

Same contract as pre-development: `use_llm: true` appends `## 🤖 LLM Deep Review` with AI guardrails, perf/cost hotspots, test/observability gaps, and prioritized blockers — only if an LLM provider is configured.

**Endpoints (all under `/api/v1/predeployment`):**
- `POST /projects/{project_id}/analyze` — body `{target_type, target_ref}`
- `GET  /projects/{project_id}/analyses`
- `GET  /analyses/{analysis_id}`

> The two features share *zero* code paths beyond generic models. Each has its own service module and router. Safe to extend one without touching the other.

---

## 🔌 Full API Reference

Base URL: `http://localhost:8000`
Interactive docs: `http://localhost:8000/docs` (Swagger) · `/redoc`

### Meta
| Method | Path     | Purpose                       |
|--------|----------|-------------------------------|
| GET    | `/health` | Liveness + current LLM provider |

### Projects — `/api/v1/projects`
| Method | Path | Purpose |
|---|---|---|
| POST   | `/projects` | Create project; validates GitHub access. Body: `{name, description?, repo_url, default_branch?, github_token?}` |
| GET    | `/projects` | List all projects |
| GET    | `/projects/{id}` | Get one project |
| DELETE | `/projects/{id}` | Delete project |
| GET    | `/projects/{id}/branches` | List branches (via GitHub) |
| GET    | `/projects/{id}/pulls?state=open\|closed\|all` | List PRs |

### Pre-Development — `/api/v1/predevelopment`
| Method | Path | Purpose |
|---|---|---|
| POST   | `/predevelopment/projects/{id}/analyze` | Run Pre-Dev audit. Body: `{target_type: "branch"\|"pr", target_ref: "<branch-name or PR-number>", use_llm?: bool}` |
| GET    | `/predevelopment/projects/{id}/analyses` | List Pre-Dev history for the project |
| GET    | `/predevelopment/analyses/{analysis_id}` | Retrieve a single Pre-Dev report |
| DELETE | `/predevelopment/analyses/{analysis_id}` | Delete a Pre-Dev report |

### Pre-Deployment — `/api/v1/predeployment`
| Method | Path | Purpose |
|---|---|---|
| POST   | `/predeployment/projects/{id}/analyze` | Run Pre-Deploy audit. Body: `{target_type, target_ref, use_llm?: bool}` |
| GET    | `/predeployment/projects/{id}/analyses` | List Pre-Deploy history |
| GET    | `/predeployment/analyses/{analysis_id}` | Retrieve a single Pre-Deploy report |
| DELETE | `/predeployment/analyses/{analysis_id}` | Delete a Pre-Deploy report |

---

## 🖥 Frontend Routes & UX

| Path | Component | Purpose |
|---|---|---|
| `/` | `ProjectsPage` | Create project + list all projects |
| `/projects/:id` | `ProjectDetailPage` | Pick branch/PR, run either feature, view history |
| `/analyses/:feature/:id` | `AnalysisPage` | Full Markdown report viewer (`feature` = `predevelopment` or `predeployment`) |

### UX polish
- **Design system** — dark theme with CSS tokens, gradient brand accents, sticky navbar, hover-raised project cards.
- **Loading state everywhere** — `<LoadingBlock>` on page loads, inline `<Spinner>` inside every action button; buttons auto-disable + show spinner while busy so users can't double-submit.
- **Toasts** — success/error/warning notifications top-right (`useToast()` hook).
- **Markdown rendering** — `react-markdown` + `remark-gfm` (tables, task-lists, strikethrough) + `rehype-highlight` (syntax-colored code blocks). Scrollable report card with sticky toolbar.
- **Report actions** — on every report page:
  - **📋 Copy** — copies raw Markdown to clipboard.
  - **⬇ Download .md** — saves file named `<feature>_<branch|pr>_<timestamp>.md`.
  - **🗑 Delete** — permanent delete with confirmation.
- **Inline delete** — same 🗑 button on each row of the Pre-Dev / Pre-Deploy history on the project page (no need to open the report).
- **Confirmations** — `confirm()` prompts on all destructive actions (delete project, delete report).

Frontend calls the backend via the Vite proxy (`/api` → `http://localhost:8000`), so **no CORS headaches in dev**.

---

## 🧩 How a Repo Gets Connected (Under the Hood)

1. `POST /api/v1/projects` receives the `repo_url` + optional token.
2. `github_service.parse_repo_url` extracts `owner/repo`.
3. `github_service.get_repo` calls GitHub with the provided token (or falls back to `GITHUB_TOKEN` env).
4. On success, the project row is stored (`projects` table) with the token saved **per-project** so each repo can use its own PAT.
5. Subsequent `GET /branches` and `GET /pulls` use the same token.

## 🧠 How an Analysis Runs

1. User picks `branch` or `pr` + reference + optional `use_llm`.
2. The selected feature service (Pre-Dev **or** Pre-Deploy) is invoked.
3. **Deterministic phase (always):**
   - For branches: `github_service.list_tree` gets *all* file paths; `fetch_many` grabs manifest/config files + bounded code files.
   - For PRs: `fetch_pr_diff` pulls patches; diffs are scanned as pseudo-files.
   - The `diagnostics/*` modules run: structure similarity, stack alignment, secret regex, code sanity. All findings are rendered to Markdown.
4. **Optional LLM phase:** if `use_llm` and provider configured, `llm_service.complete` is called with a focused prompt (“augment — do NOT repeat deterministic findings”) and the output is appended under `## 🤖 LLM Deep Review`.
5. Report persisted in `analyses` table; score auto-extracted from the `**Score:** N/10` line; GO/NO-GO verdict shown in UI.

---

## 🛠 Development Notes

- **Database:** SQLite file `backend/illuminati.db` is created on first boot. For Postgres: set `DATABASE_URL=postgresql+psycopg://user:pass@host/db`.
- **Reload:** Backend runs `uvicorn --reload`; frontend uses Vite HMR.
- **Swap LLMs:** Only `backend/app/services/llm_service.py` knows about providers — add a new one in one place.
- **Extending rubrics:** Edit `PREDEVELOPMENT-SKILL.md` / `PREDEPLOYMENT-SKILL.md` and copy them into `backend/app/skills/` (or symlink). The services read these files at analysis time.
- **Per-feature isolation:** Each feature has its own service + endpoint file. You can build new features (e.g. `postdeployment`) by cloning either module.

---

## 🧯 Troubleshooting

| Symptom | Fix |
|---|---|
| `Cannot access repo` on create | Private repo without token, or wrong URL. Provide a `GITHUB_TOKEN` (classic PAT w/ `repo` scope). |
| `GitHub error: 403 rate limit` | Add a `GITHUB_TOKEN` in `backend/.env`. |
| Reports say "mock" or LLM section missing | You enabled `use_llm` but no provider is configured. Either untick "Enable LLM deep review" (deterministic report still runs fully) or set `LLM_PROVIDER` + API key in `backend/.env`. |
| Port already in use | Change `APP_PORT` in `backend/.env` and the proxy in `frontend/vite.config.js`. |
| Reports truncated | Raise `max_files` / `max_bytes_per_file` in `github_service.fetch_branch_tree`, or `max_code_files` in the pre-deployment service. |
| Structure similarity feels off | The engine auto-picks the best-fitting template. You can see all four scores in the report; if the wrong one was picked, open an issue — we can expose a `force_template` param. |

---

## 📜 License

Internal / proprietary (adjust to suit your project).
