# MASTER SKILLS OVERVIEW

This document outlines the core operational skills utilized to govern the lifecycle of software engineering and AI Agent projects. By strictly separating the **Pre-Development** and **Pre-Deployment** phases, we ensure a structured, high-quality pipeline from initial concept to production release.

---

## 1. PRE-DEVELOPMENT SKILL (`PREDEVELOPMENT-SKILL.md`)

**Phase:** Conception & Planning
**When to Use:** At the very beginning of a project, before any production code is written.

### Purpose
The Pre-Development skill is the architectural foundation of the project. It focuses on translating ideas into strict technical blueprints. It prevents "spaghetti code," scope creep, and architectural dead-ends by forcing the team to make critical decisions upfront.

### Key Solved Problems:
* **Ambiguity:** Transforms vague requirements into concrete acceptance criteria and clear scope boundaries.
* **Structural Chaos:** Enforces standard, battle-tested folder structures for both traditional web apps and complex AI Agents (ensuring separation of memory, tools, and execution loops).
* **Tech Debt:** Locks in the optimal tech stack, database schemas, and API contracts early, preventing costly rewrites later.

---

## 2. PRE-DEPLOYMENT SKILL (`PRE-DEPLOYMENT.md`)

**Phase:** Validation, Hardening & Release
**When to Use:** When feature development is complete and the project is preparing to move to staging or production.

### Purpose
The Pre-Deployment skill is the project's rigorous gatekeeper. It ensures that the code written during the development phase actually meets production standards. It shifts the focus from *building* to *refining, securing, and packaging*.

### Key Solved Problems:
* **Security & Vulnerabilities:** Prevents leaked secrets, weak authentication, and prompt injection attacks from reaching the public.
* **Performance & Costs:** Ensures the application is optimized for speed and that AI token usage is budgeted to prevent runaway costs.
* **Operational Blindness:** Mandates the setup of health checks, logging, and monitoring so that if something breaks in production, it can be instantly diagnosed.
* **Smooth Handovers:** Guarantees that documentation, CI/CD pipelines, and client acceptance checklists are complete, ending the project professionally.

---

## Synergy: How They Work Together

1. **Pre-Development** creates the map and sets the rules.
2. *(Development Phase occurs here, adhering to the map).*
3. **Pre-Deployment** audits the final product against the rules, polishes it, and safely delivers it to the destination. 

By utilizing both skills sequentially, projects achieve a predictable, professional, and enterprise-grade lifecycle.