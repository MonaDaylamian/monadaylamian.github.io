# Local implementation and verification report — 2026-12-05

## Actual executed checks

Environment: Python 3.13.5, Chromium installed, Node 22.16.0 used only for JS syntax checking. Package registry network inaccessible. Existing pinned Python packages used; no clean network reinstall performed.

| Command / check | Actual result |
|---|---|
| `python -m pytest -q --ignore=tests/test_browser.py` | 14 passed. Includes mocked Atom/GitHub, malformed XML, unsafe URLs, rate limits, timeouts, deduplication, conditional response, empty/failure preservation, event expiry/cancellation/timezones/ICS, both presets, base path, missing content, Markdown escaping and artifact allowlist. |
| `python -m portfolio.build` | 11 normal HTML routes and custom 404 built offline. |
| `python -m portfolio.verify` | 12 HTML pages and local links verified; artifact allowlist checked. |
| `python -m compileall -q portfolio` | Passed. |
| `node --check assets/main.js` and `node --check assets/theme.js` | Passed. |
| Browser tests (`python -m pytest -q`) | 14 passed; 2 browser cases blocked by `net::ERR_BLOCKED_BY_ADMINISTRATOR` on navigation. A mocked navigation attempt was also blocked. Browser tests retained for ordinary local/CI execution. No claim of browser, contrast, keyboard, layout or visual regression verification. |
| CV render, text and metadata | Two-page sanitized PDF rendered and visually inspected. Text and metadata scanned for known contact/citizenship/private repo markers; none found. Author/title professional only. Owner review still required. |
| YAML syntax | Workflow and Dependabot YAML parsed; GitHub workflow execution not tested. |

## Limitations and decisions

- Astro/TypeScript and npm lockfile not delivered: npm registry DNS failed, so a Python/Jinja static alternative was implemented and tested. Exact installed Python versions pinned, but no fresh resolver/hash lock or cross-platform install tested. Ruff config supplied; Ruff executable unavailable, so syntax checks instead. No TypeScript in chosen stack.
- Browser tests included but browser policy blocked navigation. Axe-core, Lighthouse, coverage and performance measurement unavailable/not run; no audit scores claimed. No hosted Actions execution or deployment. CodeQL and dependency review are repository settings/manual follow-up, not implemented workflows. CI pins were verified against official release commit pages, not run.
- Initial news, event and GitHub REST collections empty. arXiv permission and rate policy verified, API access not verified. GitHub public repository web page verified; REST calls not tested live. News coverage begins with research metadata across the selected technical categories; broader editorial feeds deferred. Events use manual verified curation, no fabricated events or articles. No automated event provider. LinkedIn profile and public Streamlit demo could not be opened.
- CV source: latest matching file found in Library (dated 1 December 2026), not a newly attached CV. Content derived from that source plus the three supplied code archives; only high-level descriptions published. No private code, datasets, raw CV, history or credentials copied. All performance metrics are CV-reported. No direct testing of supplied client/Compass applications.
- Local HTML link validation does not establish external availability, WCAG compliance or production deployment. No client screenshots, video, rich graphical article diagrams, or unapproved assets included. Workflow diagrams use accessible HTML ordered flows, plus Mermaid documentation. The owner must review actual rendering and live link/source status before publishing.
- No license applied to personal content; code license proposal only. No GitHub writes, repository changes or deployment performed.
