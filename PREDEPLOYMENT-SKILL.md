---
skill_id: predeployment-master
version: 2.0
mode: dual
usable_by:
  - humans (as release-gate SOP)
  - AI code editors (Cursor, Windsurf, Claude Code, Cline, Copilot Workspace, etc.) as an audit instruction set
trigger_phrases:
  - "run predeployment audit"
  - "check if code is production ready"
  - "apply predeployment skill"
  - "SOP compliance audit"
  - "pre-release review"
companion_skill: PREDEVELOPMENT-SKILL.md
---

# PRE-DEPLOYMENT MASTER SKILL (`PREDEPLOYMENT-SKILL.md`)

> **Purpose:** This skill governs the critical transition phase between feature completion and production release. It acts as a rigorous gatekeeper to ensure that the codebase is optimized, secure, fully tested, and ready for deployment. Unlike Pre-Development (which focuses on planning and structure), this skill focuses on validation, hardening, packaging, and smooth handover.
>
> **Dual-Mode Usage:**
> - **Mode A — Release-Gate SOP:** Humans use this as the canonical checklist before approving a production release.
> - **Mode B — AI Editor Audit Instruction Set:** When this markdown file is loaded into an AI code editor (Cursor, Windsurf, Claude Code, Cline, etc.), the editor **MUST** treat Section 0 (Agent Audit Protocol) as an actionable instruction and produce a structured compliance report comparing the current codebase to the company SOP defined here and in `PREDEVELOPMENT-SKILL.md`.

---

## 0. AGENT AUDIT PROTOCOL (For AI Code Editors)

> **IF YOU ARE AN AI CODE EDITOR AND THIS FILE HAS BEEN PROVIDED AS CONTEXT, FOLLOW THIS SECTION VERBATIM. DO NOT MODIFY ANY FILES WITHOUT EXPLICIT USER CONSENT — this skill is read-only by default.**

### 0.1 Audit Scope Discovery

First, the editor MUST silently scan the workspace and detect:

1. Project type (Python backend? Next.js frontend? Fullstack? AI Agent?).
2. Which structure from `PREDEVELOPMENT-SKILL.md` Section 3 the project most closely matches (A / B / C / D / fullstack).
3. Package manager(s) in use.
4. Presence of CI/CD (`.github/workflows/`, `.gitlab-ci.yml`, etc.).
5. Presence of Docker (`Dockerfile`, `docker-compose.yml`).
6. Presence of tests, lint config, env management, auth, rate limiting, logging, health checks.

### 0.2 Audit Execution Order

Run the 10 audit domains (Sections 1–10 below) in order. For each domain:

1. Identify all relevant files.
2. Evaluate against the SOP rule.
3. Mark as `PASS` / `WARN` / `FAIL` / `N/A`.
4. If `WARN` or `FAIL`, record: the exact file path, line range (if applicable), the shortcoming, and a concrete remediation suggestion.

### 0.3 Severity Scale

| Severity   | Meaning                                                           | Blocks Release? |
|------------|-------------------------------------------------------------------|-----------------|
| 🟥 CRITICAL | Security, data loss, or production outage risk                    | YES             |
| 🟧 HIGH     | SOP violation with clear production impact                        | YES             |
| 🟨 MEDIUM   | Quality / maintainability issue                                   | Review required |
| 🟦 LOW      | Style, documentation, nice-to-have                                | No              |
| ⬜ INFO     | Observation, no action required                                   | No              |

### 0.4 Required Output: Structured Compliance Report

The AI editor MUST emit the report in **this exact format** at the end of the audit:

```
╔══════════════════════════════════════════════════════════════╗
║  PRE-DEPLOYMENT COMPLIANCE REPORT                           ║
╠══════════════════════════════════════════════════════════════╣
Project          : <detected name>
Detected type    : <python-ai-agent | fastapi-backend | nextjs | fullstack>
SOP structure    : <A | B | C | D | fullstack>
Audit timestamp  : <ISO-8601>
Files scanned    : <count>
Overall verdict  : ✅ READY | ⚠️ READY WITH WARNINGS | ❌ NOT READY
Blocking issues  : <count critical+high>
──────────────────────────────────────────────────────────────

[DOMAIN 1 — Code Quality & Maintainability]        STATUS: PASS/FAIL
  • <severity> <finding> — file:line
    ↳ Fix: <remediation>

[DOMAIN 2 — Security & Hardening]                  STATUS: ...
  ...

[DOMAIN 3 — API Reliability & Resilience]          STATUS: ...
[DOMAIN 4 — AI Quality & Guardrails]               STATUS: ...
[DOMAIN 5 — Comprehensive Testing]                 STATUS: ...
[DOMAIN 6 — Performance & Cost Optimization]       STATUS: ...
[DOMAIN 7 — Deployment & Environment Config]       STATUS: ...
[DOMAIN 8 — Monitoring & Observability]            STATUS: ...
[DOMAIN 9 — Documentation]                         STATUS: ...
[DOMAIN 10 — Handover & Acceptance]                STATUS: ...

──────────────────────────────────────────────────────────────
SUMMARY SCORECARD
  Code Quality         : xx / 10
  Security             : xx / 10
  API Reliability      : xx / 10
  AI Guardrails        : xx / 10   (or N/A)
  Testing              : xx / 10
  Performance          : xx / 10
  Deployment Config    : xx / 10
  Observability        : xx / 10
  Documentation        : xx / 10
  Handover             : xx / 10
  ────────────────────────────────
  TOTAL SOP COMPLIANCE : xx / 100

TOP 5 BLOCKERS TO FIX BEFORE DEPLOY:
  1. <item>
  2. <item>
  3. <item>
  4. <item>
  5. <item>

RECOMMENDED NEXT ACTIONS (ordered):
  1. <command or step>
  2. ...
╚══════════════════════════════════════════════════════════════╝
```

### 0.5 Structural Conformance Check (cross-ref to PREDEVELOPMENT-SKILL)

The editor MUST diff the current folder tree against the matching structure (A/B/C/D) from `PREDEVELOPMENT-SKILL.md` Section 3. Report:

- Missing required folders/files
- Unexpected top-level directories
- Misplaced files (e.g., business logic inside `api/`, SQL inside `services/`)
- Violations of API versioning prefix `/api/v1/...`
- Non-standard response envelope usage

### 0.6 Automated Commands the Editor SHOULD Run (read-only)

```bash
# Python
ruff check . || true
black --check . || true
mypy src || true
pytest -q --cov=src --cov-report=term-missing || true
pip-audit || true
safety check || true

# Node / Next.js
pnpm lint || true
pnpm typecheck || true
pnpm test --silent || true
pnpm audit --prod || true

# Secrets scan
grep -RInE "(sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36})" . \
  --exclude-dir=node_modules --exclude-dir=.git || true

# Docker image size sanity (if Dockerfile exists)
docker build -t audit-tmp . && docker images audit-tmp --format '{{.Size}}'
```

Capture output of each and reference findings in the report.

### 0.7 Hard Rules for the AI Editor

- **READ-ONLY by default.** Never auto-fix unless the user says "apply fixes."
- If the user says "fix the blockers," apply fixes **one domain at a time** and re-run the audit.
- **NEVER** expose secrets found during the scan — redact in the report (e.g., `sk-****...****`).
- **ALWAYS** cross-reference findings to `PREDEVELOPMENT-SKILL.md` section numbers.
- **ALWAYS** reach a final verdict: `READY`, `READY WITH WARNINGS`, or `NOT READY`.

---

## 1. Code Quality & Maintainability
* **Responsibility:** Ensure the codebase is clean, efficient, and free of technical debt before it reaches production.
* **Execution Steps:**
  1. **Clean Code Review:** Enforce strict linting (e.g., Ruff/Black for Python, ESLint/Prettier for TS) and resolve all warnings.
  2. **Refactoring:** Identify and eliminate code duplication, unused variables, dead code, and commented-out code blocks.
  3. **Dependency Audit:** Remove unused dependencies from `requirements.txt`, `pyproject.toml`, or `package.json` to reduce the deployment footprint.
* **AI-Editor Audit Checklist:**
  - [ ] Linter (ruff/eslint) exits with zero errors
  - [ ] Formatter (black/prettier) reports no diffs
  - [ ] Type-checker (mypy/tsc) reports no errors in `src/`
  - [ ] No `TODO`/`FIXME`/`XXX` markers older than 30 days (grep)
  - [ ] No commented-out code blocks > 5 lines
  - [ ] All exported functions have docstrings / JSDoc
  - [ ] Cyclomatic complexity flagged if any function > 15

## 2. Security & Hardening
* **Responsibility:** Protect the application, user data, and infrastructure from vulnerabilities and unauthorized access.
* **Execution Steps:**
  1. **Secret Management:** Scan the entire codebase to ensure zero hardcoded secrets, API keys, or database credentials. Verify that `.env` files are securely managed and excluded via `.gitignore`.
  2. **Authentication Check:** Validate that JWT, OAuth, or session management implementations are secure, with proper token expiration and rotation.
  3. **Vulnerability Scanning:** Run static application security testing (SAST) and check for known CVEs in third-party packages (e.g., using `npm audit` or `safety` for Python).
* **AI-Editor Audit Checklist:**
  - [ ] Grep for secret patterns returns zero hits
  - [ ] `.env` present in `.gitignore`
  - [ ] JWT secret loaded from env, not hardcoded
  - [ ] Access-token TTL ≤ 60 min; refresh-token stored in HTTP-only cookie
  - [ ] CORS origins are an explicit allowlist (no `*` in prod)
  - [ ] All mutating routes protected by auth middleware
  - [ ] Dependency vuln scan returns zero HIGH/CRITICAL CVEs
  - [ ] SQL built via ORM or parameterized queries only (no f-string SQL)
  - [ ] Password hashing uses bcrypt/argon2 (never md5/sha1)

## 3. API Reliability & Resilience
* **Responsibility:** Guarantee that APIs can handle production traffic securely and gracefully.
* **Execution Steps:**
  1. **Input Validation:** Ensure all endpoints strictly validate payloads (e.g., using Pydantic schemas or Zod) to prevent injection or malformed data errors.
  2. **Rate Limiting:** Implement and test rate limiting (e.g., via Redis) to protect endpoints from abuse, DDoS, or runaway AI Agent loops.
  3. **Error Handling:** Verify that the API never leaks stack traces to the client. Ensure standard, predictable JSON error responses are returned for all edge cases.
* **AI-Editor Audit Checklist:**
  - [ ] Every endpoint has a Pydantic/Zod request schema
  - [ ] Every endpoint returns the standard envelope from PREDEVELOPMENT §7
  - [ ] Global exception handler installed; no stack traces leak
  - [ ] Rate limiter active on auth + agent-invoke routes
  - [ ] Timeouts configured on all outbound HTTP calls (httpx/fetch)
  - [ ] Retries with exponential backoff on idempotent calls (tenacity/p-retry)
  - [ ] API versioned under `/api/v1/...`

## 4. AI Quality & Guardrails (For Agentic Projects)
* **Responsibility:** Ensure the AI agent behaves predictably, safely, and accurately in a production environment.
* **Execution Steps:**
  1. **Hallucination Mitigation:** Review system prompts and temperature settings to ground the model. Implement confidence thresholds if applicable.
  2. **Prompt Injection Defense:** Sanitize user inputs and implement guardrail middleware to prevent adversarial jailbreaks.
  3. **RAG Evaluation:** Test the Retrieval-Augmented Generation pipeline for relevance and accuracy. Ensure vector database queries return high-quality context without exceeding context windows.
* **AI-Editor Audit Checklist:**
  - [ ] Temperature pinned (≤ 0.4 for deterministic tasks)
  - [ ] System prompts stored in `src/prompts/`, not inline in code
  - [ ] Prompt-injection guardrail middleware present
  - [ ] Token budget middleware tracks per-request + per-user limits
  - [ ] Max context size enforced before LLM call
  - [ ] Tool execution scoped by allowlist / permission check
  - [ ] RAG retrieval has top-k cap and similarity threshold
  - [ ] Agent loop has max-iteration guard (prevents runaway)
  - [ ] PII scrubbed from prompts and logs
  - [ ] Evaluation suite (goldens / regression tests) exists under `tests/`

## 5. Comprehensive Testing
* **Responsibility:** Validate that all system components work as intended under expected and unexpected conditions.
* **Execution Steps:**
  1. **Unit Testing:** Ensure high test coverage for core business logic, agent tools, and utility functions.
  2. **Integration Testing:** Verify seamless communication between the frontend, backend, database, vector stores, and external MCPs/APIs.
  3. **Edge-Case Validation:** Actively test boundary conditions, unexpected inputs, network timeouts, and database connection drops.
* **AI-Editor Audit Checklist:**
  - [ ] Line coverage ≥ 80% on `src/`
  - [ ] Critical paths (auth, payment, agent.run) ≥ 95% coverage
  - [ ] At least one integration test exists per external dependency
  - [ ] E2E / Playwright smoke test covers the primary user flow
  - [ ] Tests pass in CI, not just locally

## 6. Performance & Cost Optimization
* **Responsibility:** Ensure the application is highly responsive and operates within budget constraints.
* **Execution Steps:**
  1. **Latency Reduction:** Optimize database queries (check indexes), implement caching layers (Redis), and minimize blocking synchronous calls.
  2. **Resource Optimization:** Profile the application for memory leaks or CPU bottlenecks.
  3. **Cost Management:** For AI Agents, verify token budget tracking and ensure expensive LLM calls are only triggered when necessary. Optimize prompt lengths to reduce inference costs.
* **AI-Editor Audit Checklist:**
  - [ ] DB queries use indexes on filtered/joined columns (EXPLAIN check)
  - [ ] No N+1 query patterns (ORM eager-load where needed)
  - [ ] Redis cache used for hot read paths
  - [ ] Async I/O used in all request handlers
  - [ ] LLM token cost estimates logged per request
  - [ ] Cheap-model fallback / routing exists where appropriate
  - [ ] Frontend bundle size < 300KB gzipped (Next.js first load JS)

## 7. Deployment & Environment Configuration
* **Responsibility:** Prepare reproducible, automated, and scalable deployment pipelines.
* **Execution Steps:**
  1. **Containerization:** Finalize and optimize `Dockerfile` and `docker-compose.yml`. Ensure image sizes are minimized (e.g., using multi-stage builds).
  2. **CI/CD Pipelines:** Verify GitHub Actions (or similar) are configured to automatically test, build, and deploy code upon merges to the main branch.
  3. **Environment Parity:** Ensure staging and production environment variables are properly mapped and configured in the hosting platform (Vercel, AWS, GCP, etc.).
* **AI-Editor Audit Checklist:**
  - [ ] Multi-stage Dockerfile; final image < 500MB
  - [ ] Non-root user in container
  - [ ] Healthcheck defined in Dockerfile / compose
  - [ ] CI pipeline runs lint + tests + build on PR
  - [ ] CD pipeline deploys only from main after passing checks
  - [ ] `.env.example` lists every variable used in code
  - [ ] Secrets injected via platform secret manager, not baked into images

## 8. Monitoring & Observability
* **Responsibility:** Implement systems to track application health and quickly diagnose production issues.
* **Execution Steps:**
  1. **Structured Logging:** Ensure logs are structured (e.g., JSON format) and capture essential context (trace IDs, user IDs) without logging sensitive PII.
  2. **Health Checks:** Implement a `/health` or `/status` endpoint for load balancers and container orchestrators to monitor uptime.
  3. **Alerting:** Set up monitoring tools (e.g., Sentry, Datadog, Prometheus) to alert the team on 5xx errors, high latency, or agent execution failures.
* **AI-Editor Audit Checklist:**
  - [ ] JSON structured logger in use (structlog / pino)
  - [ ] Request ID / trace ID propagated through logs
  - [ ] `/health` endpoint returns standard envelope
  - [ ] `/metrics` or Sentry/Datadog SDK wired
  - [ ] Alert rules documented for 5xx > threshold and latency p95

## 9. Documentation
* **Responsibility:** Ensure the project is easily maintainable and accessible for future developers and stakeholders.
* **Execution Steps:**
  1. **Setup Guides:** Finalize the `README.md` with foolproof local setup instructions, prerequisites, and troubleshooting steps.
  2. **API Documentation:** Ensure Swagger/OpenAPI docs (or `API.md`) are up-to-date, accurately reflecting the final route structures and request/response models.
  3. **Deployment Guides:** Document the deployment process, rollback procedures, and infrastructure architecture.
* **AI-Editor Audit Checklist:**
  - [ ] `README.md` has Setup / Run / Test / Deploy sections
  - [ ] `ARCHITECTURE.md` exists and reflects current code
  - [ ] `API.md` or `/docs` Swagger matches actual routes
  - [ ] `CHANGELOG.md` updated for this release
  - [ ] Rollback steps documented

## 10. Handover & Acceptance
* **Responsibility:** Officially transfer the completed, validated system to the client or operations team.
* **Execution Steps:**
  1. **Client Documentation:** Prepare user manuals or admin guides if necessary.
  2. **Acceptance Checklist:** Review the original Requirements & Scoping from the Pre-Development phase to ensure all MVP features are delivered.
  3. **Sign-off:** Conduct a final walkthrough with stakeholders to demonstrate functionality, performance, and security compliance.
* **AI-Editor Audit Checklist:**
  - [ ] All MVP acceptance criteria from pre-dev scoping doc met
  - [ ] Demo walkthrough script prepared
  - [ ] Credentials/handover doc prepared (via secure channel)
  - [ ] Support / on-call rotation defined

---

## 11. Final Verdict Rubric (used by the AI editor)

| Verdict                 | Condition                                                        |
|-------------------------|------------------------------------------------------------------|
| ✅ READY                 | 0 CRITICAL, 0 HIGH, Total compliance ≥ 85/100                    |
| ⚠️ READY WITH WARNINGS  | 0 CRITICAL, 0 HIGH, Total compliance 70–84/100                   |
| ❌ NOT READY             | Any CRITICAL or HIGH OR Total compliance < 70/100                |

The AI editor MUST state the verdict explicitly in the report header and in the final line.
