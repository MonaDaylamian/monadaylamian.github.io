# Portfolio workflow-diagram update

This update replaces the current static homepage chart with an animated SVG workflow diagram.

## Install

From your existing `professional-portfolio` root:

```bash
rsync -av ~/Downloads/portfolio-workflow-update/replacement-files/ ./
make build
make verify
make preview
```

## Files included

- `templates/home.html`
- `assets/workflow.css`
- `tests/test_home_workflow.py`
