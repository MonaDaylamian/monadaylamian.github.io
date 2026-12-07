# Content and data contracts

The owner-approved CV retrieved from Library (1 December 2026) is the source of career dates and outcomes. Three supplied project archives were inspected selectively for package manifests, service responsibilities, processing modules and test names. They were not executed or copied. PontMeyer is CV-only. The public Platform Compass repository was confirmed publicly accessible on 5 December 2026. Technical flows are explanatory high-level diagrams, not production network topology. Metrics are self-reported, not independently audited. LinkedIn profile and public Streamlit demo could not be opened; no additional claims were derived from them. Review employer naming and all text against the current CV before publishing.

## Project

Copy an existing `content/projects/*.json`; set a unique slug, title, subtitle, category, capabilities, skills, client, period, summary, outcome list, ordered workflow pairs, section map and evidence statement. Only the approved public Compass URL and demo are accepted initially. Extend approved project link validation only after owner review.

## News

`News` holds id, title, HTTPS URL, category, source, timezone-aware publication timestamp, optional short excerpt. The initial arXiv adapter publishes metadata titles and dates only. Stable IDs are derived from canonical abstract URL (version removed). No paper content or untrusted HTML. News is bounded to 120 items and 45 days on successful refresh; on failure the previous snapshot remains, with status. Empty initial collection is intentional. Use `make refresh` and inspect `generated/snapshot.json` for source status; `make preview` renders the resulting snapshot. An unsuccessful refresh must not be described as a successful data update.

## Events

The array in `content/events.json` is the authoritative manual list. Example schema below is fictional and **must not be published**; replace fields with organizer-verified information. Save real entries, rebuild, and inspect the Events page. Delete or mark cancelled when required, replace start/end with updated offsets for rescheduled events. Dates use ISO 8601 explicit offsets matching the named IANA zone. Calendar exports use UTC and standard iCalendar escaping/folding.

```json
{"id":"example-event","title":"Example (do not publish)","url":"https://example.org/event","category":"AI","source":"Organizer website","organizer":"Example organizer","description":"Fictional example only","start":"2027-01-20T19:00:00+01:00","end":"2027-01-20T20:30:00+01:00","timezone":"Europe/Amsterdam","location":"Rotterdam","mode":"physical","cost":"unknown","verified":"2026-12-05T00:00:00Z","status":"scheduled"}
```

Modes: physical/online/hybrid. Costs: free/paid/unknown. Use date, location, category, attendance mode and cost filters. Upcoming records exclude expired or cancelled entries at build time and expired entries at browser runtime. No automated event provider is enabled because authorization and free access were not established. Manual curation covers Rotterdam, The Hague, Amsterdam, Utrecht, Delft, Eindhoven, European and international online events.

## GitHub and snapshots

`Repo` contains approved identity, description, language names, API `updated_at`, optional latest release and URL. No private metadata or tokens. The repository link is manually verified even when API cache is empty. `Snapshot` contains news, events, repositories, per-source success/check timestamps/status/conditional HTTP validators, and aggregate counts. `accepted` counts normalized current records, not the retained dataset size; `rejected` includes excluded expired/cancelled events. Source failure counts are separate. Last-known-good snapshots can be older than retention during failures and are marked stale. `generated/quality.json` is a small sanitized CI report written only after actual tests succeed.
