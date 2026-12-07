# Architecture, reliability and release runbook

```mermaid
flowchart LR
  A[arXiv metadata] --> P[Python adapters]
  B[Approved GitHub REST] --> P
  C[Curated events] --> P
  P --> V[Validate and normalize]
  V --> S[Atomic snapshot]
  S <--> D[generated-data branch]
  S --> R[Jinja static build]
  H[Approved portfolio content] --> R
  R --> Q[Artifact verification]
  Q --> G[GitHub Pages artifact]
```

ADR-001: static rendering via Python/Jinja instead of Astro due to unavailable registry. Keep data model separate from templates; no frontend provider calls. ADR-002: one semantic CSS token system, owner-selected preset and independent appearance. ADR-003: one explicit trusted workflow to refresh, build and deploy; no reliance on a token-triggered workflow or transient Actions cache. ADR-004: public presentation only, no protected data on Pages.

## Durable snapshots

`generated-data` is a dedicated branch with exactly `generated/snapshot.json` in each tree; it does not contain application source or private history. First trusted run uses the seed snapshot if the branch does not exist. Subsequent runs fetch and validate the branch snapshot; a failed fetch/validation aborts instead of silently resetting data. Source-level failures preserve old data; empty news retrieval does not clear a good dataset. Curated events are authoritative and may intentionally be cleared. Snapshot writes are atomic locally; CI creates a Git tree containing only the validated snapshot and pushes with a parent (no force), then uploads the same build. A conflicting push fails; re-run after investigating. Job concurrency serializes scheduled/manual/main workflows. The branch accumulates only sanitized metadata history; periodically review size and retention, prune via an explicitly reviewed maintenance operation if necessary, never rewrite main. GitHub Actions token writes to generated-data do not need to trigger a second workflow. Deploy only validated artifacts, with Pages permissions isolated in deploy job. The refresh job has contents write because it writes the dedicated branch; restrict main using rulesets and review any modifications to trusted workflows.

## Recovery

For refresh errors check source status, rate limits, source terms, and GitHub Actions logs privately. Re-run manually when resolved; do not remove checks. To recover corrupted snapshot, inspect the branch and restore a prior validated snapshot by a normal branch commit, then dispatch the workflow. To roll back source, revert the offending main commit through a PR; the next trusted run deploys the reverted build with the validated snapshot. Do not manually edit production output. GitHub Pages static host cannot set arbitrary HTTP headers: meta CSP, escaped content, no inline event handlers, and no tracking are used; full header policy requires another host. Public files are never private. No cookies; local storage saves appearance preference only.

## Owner release checklist (not performed)

- Confirm current CV, client names, metrics, case-study wording, approved public links, PDF rendered content and metadata. No private source archives, exports, keys or raw CV in source. Review all new content manually.
- Confirm fresh dependency installation, browser tests, keyboard/contrast checks, source endpoint refresh, and demo link. Run security/dependency audits and check action compatibility.
- Create new public repository only after approval. Keep `main` as default, Pages source GitHub Actions, environment `github-pages` restricted to `main`. Enable workflows; allow built-in token write in trusted job. Generated-data branch must allow the automation's non-force push; no changes to Compass repositories.
- Enable dependency graph, Dependabot alerts/security updates, secret scanning and push protection where available; enable CodeQL default setup for Python/JavaScript and dependency review for public PRs (configuration in repository settings; not installed here). Require Validate/quality status check on main, block force pushes/deletion; solo owner PRs do not require a separate reviewer. Use PR template and issue template. Recheck availability in UI.
- Confirm canonical site URL/base, run checks, inspect CI before first publication. Confirm Pages deployment, all links and themes, source freshness and public artifact content. Enable HTTPS. If schedule auto-disabled after inactivity, use Actions → workflow → Enable workflow; manually dispatch for recovery.
- Optional GitHub Projects board: Backlog, Ready, In progress, Review, Done; issues for live verification, source expansion, accessibility and performance. No artificial activity. SBOM and artifact attestations deferred until justified.

## Future boundaries

Scheduled Python can run without visitor credentials or a persistent server. For visitor-triggered search or AI, host an independent FastAPI API on a suitable Azure/cloud service, retain static site as presentation, version the REST JSON contract, configure explicit CORS origin, enforce server-side authentication/authorization, rate limits, timeouts, redaction and secret vault. Never embed API keys in JavaScript. Evaluate provider costs before adding AI; RAG should ingest only approved public documents and use retrieval/answer evaluation, tracing and human oversight. LangChain/LangGraph only if orchestration complexity justifies them. Private/authenticated dashboards require separate protected hosting. No speculative backend included.
