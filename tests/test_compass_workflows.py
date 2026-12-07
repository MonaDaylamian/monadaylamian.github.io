from portfolio.build import build

def test_compass_diagrams(tmp_path):
    site = tmp_path / "site"
    build(site)
    page = (site / "projects/community-compass/index.html").read_text()
    assert page.count('id="cc-technical-title"') == 1
    assert 'cc-general-title' not in page
    assert page.index('Product evolution') < page.index('Three sources, one decision-support experience') < page.index('id="cc-technical-title"') < page.index('Inside the hybrid deterministic–LLM workflow') < page.index('Technical specification')
    assert 'PRIVATE INPUTS' in page
    assert 'Optional LLM extraction' in page
    assert 'synthetic data only' in page
    assert 'marker-end="url(#cc-technical-arrow)"' in page
    for other in (site / 'projects').glob('*/index.html'):
        if other.parent.name != 'community-compass':
            assert 'cc-technical-title' not in other.read_text()
    assert 'cc-technical-title' not in (site / 'index.html').read_text()
    css = (site / 'assets/workflow.css').read_text()
    assert 'prefers-reduced-motion:reduce' in css
    assert 'animation:workflow-drift' in css
