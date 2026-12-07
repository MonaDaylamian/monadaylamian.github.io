# Sources, cost and verification — 2026-12-05

| Source | Decision |
|---|---|
| arXiv API | Terms permit descriptive metadata reuse under CC0; legacy API requires no more than one request every three seconds, one connection. One daily bounded request, retry delay ≥3.2s, no full text. API endpoint could not be reached in this environment; first live refresh remains a gate. |
| GitHub REST API | Only `MonaDaylamian/Platform-Compass`; public metadata, 60 unauthenticated requests/hour; 3 requests per refresh. Public website verified, API access untested. No optional API token required. |
| Events | Manual curation only. No assumed access to Meetup, LinkedIn, Eventbrite. |
| LinkedIn | Approved contact link, profile inaccessible during verification. |
| Platform Compass Streamlit demo | Approved link; availability not confirmed. Public repository is fallback. |

Official references checked on 2026-12-05:
- https://info.arxiv.org/help/api/tou.html
- https://info.arxiv.org/help/api/user-manual.html
- https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
- https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- https://docs.github.com/en/actions/concepts/billing-and-usage
- https://docs.github.com/en/actions/reference/limits
- https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows
- https://docs.astro.build/en/install-and-setup/

Target mandatory recurring cost: €0 with a free public repository and standard GitHub-hosted runners. Pages published site size limit 1 GB, source recommended ≤1 GB, soft bandwidth 100 GB/month. Scheduled jobs may be delayed; public workflows are disabled after 60 days without repo activity. GitHub Actions standard public runner usage is free subject to terms; artifacts and logs have retention limits (normally 90 days), Pages artifact only needs short retention. API limits and platform terms may change. Optional domain, commercial cloud processing, paid providers, protected hosting or model calls can incur cost. No paid services configured. The site does not copy paper content or use copyrighted client assets. Source code license proposal: MIT for original portfolio code only, subject to owner approval; personal content, CV, third-party project names and assets remain outside that proposal. No blanket license applied.

Action pins checked against official signed-release commit pages (not executed): checkout v7.0.1, setup-python v7.1.0, upload-pages-artifact v5.0.0, deploy-pages v5.0.1. See workflow SHAs and https://github.com/actions/checkout/releases, https://github.com/actions/setup-python/releases, https://github.com/actions/upload-pages-artifact/releases, https://github.com/actions/deploy-pages/releases. Re-review before publication.
