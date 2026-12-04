# PRE-DEPLOYMENT MASTER SKILL (`PRE-DEPLOYMENT.md`)

> **Purpose:** This skill governs the critical transition phase between feature completion and production release. It acts as a rigorous gatekeeper to ensure that the codebase is optimized, secure, fully tested, and ready for deployment. Unlike Pre-Development (which focuses on planning and structure), this skill focuses on validation, hardening, packaging, and smooth handover.

## 1. Code Quality & Maintainability
* **Responsibility:** Ensure the codebase is clean, efficient, and free of technical debt before it reaches production.
* **Execution Steps:**
  1. **Clean Code Review:** Enforce strict linting (e.g., Ruff/Black for Python, ESLint/Prettier for TS) and resolve all warnings.
  2. **Refactoring:** Identify and eliminate code duplication, unused variables, dead code, and commented-out code blocks.
  3. **Dependency Audit:** Remove unused dependencies from `requirements.txt`, `pyproject.toml`, or `package.json` to reduce the deployment footprint.

## 2. Security & Hardening
* **Responsibility:** Protect the application, user data, and infrastructure from vulnerabilities and unauthorized access.
* **Execution Steps:**
  1. **Secret Management:** Scan the entire codebase to ensure zero hardcoded secrets, API keys, or database credentials. Verify that `.env` files are securely managed and excluded via `.gitignore`.
  2. **Authentication Check:** Validate that JWT, OAuth, or session management implementations are secure, with proper token expiration and rotation.
  3. **Vulnerability Scanning:** Run static application security testing (SAST) and check for known CVEs in third-party packages (e.g., using `npm audit` or `safety` for Python).

## 3. API Reliability & Resilience
* **Responsibility:** Guarantee that APIs can handle production traffic securely and gracefully.
* **Execution Steps:**
  1. **Input Validation:** Ensure all endpoints strictly validate payloads (e.g., using Pydantic schemas or Zod) to prevent injection or malformed data errors.
  2. **Rate Limiting:** Implement and test rate limiting (e.g., via Redis) to protect endpoints from abuse, DDoS, or runaway AI Agent loops.
  3. **Error Handling:** Verify that the API never leaks stack traces to the client. Ensure standard, predictable JSON error responses are returned for all edge cases.

## 4. AI Quality & Guardrails (For Agentic Projects)
* **Responsibility:** Ensure the AI agent behaves predictably, safely, and accurately in a production environment.
* **Execution Steps:**
  1. **Hallucination Mitigation:** Review system prompts and temperature settings to ground the model. Implement confidence thresholds if applicable.
  2. **Prompt Injection Defense:** Sanitize user inputs and implement guardrail middleware to prevent adversarial jailbreaks.
  3. **RAG Evaluation:** Test the Retrieval-Augmented Generation pipeline for relevance and accuracy. Ensure vector database queries return high-quality context without exceeding context windows.

## 5. Comprehensive Testing
* **Responsibility:** Validate that all system components work as intended under expected and unexpected conditions.
* **Execution Steps:**
  1. **Unit Testing:** Ensure high test coverage for core business logic, agent tools, and utility functions.
  2. **Integration Testing:** Verify seamless communication between the frontend, backend, database, vector stores, and external MCPs/APIs.
  3. **Edge-Case Validation:** Actively test boundary conditions, unexpected inputs, network timeouts, and database connection drops.

## 6. Performance & Cost Optimization
* **Responsibility:** Ensure the application is highly responsive and operates within budget constraints.
* **Execution Steps:**
  1. **Latency Reduction:** Optimize database queries (check indexes), implement caching layers (Redis), and minimize blocking synchronous calls.
  2. **Resource Optimization:** Profile the application for memory leaks or CPU bottlenecks.
  3. **Cost Management:** For AI Agents, verify token budget tracking and ensure expensive LLM calls are only triggered when necessary. Optimize prompt lengths to reduce inference costs.

## 7. Deployment & Environment Configuration
* **Responsibility:** Prepare reproducible, automated, and scalable deployment pipelines.
* **Execution Steps:**
  1. **Containerization:** Finalize and optimize `Dockerfile` and `docker-compose.yml`. Ensure image sizes are minimized (e.g., using multi-stage builds).
  2. **CI/CD Pipelines:** Verify GitHub Actions (or similar) are configured to automatically test, build, and deploy code upon merges to the main branch.
  3. **Environment Parity:** Ensure staging and production environment variables are properly mapped and configured in the hosting platform (Vercel, AWS, GCP, etc.).

## 8. Monitoring & Observability
* **Responsibility:** Implement systems to track application health and quickly diagnose production issues.
* **Execution Steps:**
  1. **Structured Logging:** Ensure logs are structured (e.g., JSON format) and capture essential context (trace IDs, user IDs) without logging sensitive PII.
  2. **Health Checks:** Implement a `/health` or `/status` endpoint for load balancers and container orchestrators to monitor uptime.
  3. **Alerting:** Set up monitoring tools (e.g., Sentry, Datadog, Prometheus) to alert the team on 5xx errors, high latency, or agent execution failures.

## 9. Documentation
* **Responsibility:** Ensure the project is easily maintainable and accessible for future developers and stakeholders.
* **Execution Steps:**
  1. **Setup Guides:** Finalize the `README.md` with foolproof local setup instructions, prerequisites, and troubleshooting steps.
  2. **API Documentation:** Ensure Swagger/OpenAPI docs (or `API.md`) are up-to-date, accurately reflecting the final route structures and request/response models.
  3. **Deployment Guides:** Document the deployment process, rollback procedures, and infrastructure architecture.

## 10. Handover & Acceptance
* **Responsibility:** Officially transfer the completed, validated system to the client or operations team.
* **Execution Steps:**
  1. **Client Documentation:** Prepare user manuals or admin guides if necessary.
  2. **Acceptance Checklist:** Review the original Requirements & Scoping from the Pre-Development phase to ensure all MVP features are delivered.
  3. **Sign-off:** Conduct a final walkthrough with stakeholders to demonstrate functionality, performance, and security compliance.