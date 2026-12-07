import pytest
from portfolio.build import build
from portfolio.verify import verify

@pytest.mark.parametrize('preset,base', [('engineering',''), ('creative','/portfolio')])
def test_compass_case_study(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    html=(out/'projects/community-compass/index.html').read_text()
    for heading in ['Challenge','Capabilities','Quality &amp; privacy','Impact','Product evolution','Product capabilities &amp; system architecture','Technical specification','Data Expo 2026','gpt-6-luna','LLM Orchestration','Hybrid Deterministic Workflow','Engineering design decisions','3,700+ combined platform memberships','Stakeholder validation','Deliver GenAI reports','Build intelligent dashboard','Delivery &amp; improvement']:
        assert heading in html
    assert '(not unique users)' not in html
    assert 'class="case-summary case-panel"' in html
    assert 'class="section case-panel case-evolution"' in html
    assert 'class="case-panel case-tech-panel"' in html
    flow=html.split('<div class="case-detail-flow">',1)[1].split('</div>',1)[0]
    assert flow.count('<article class="card')==8
    tech=html.split('<div class="case-panel case-tech-panel">',1)[1].split('</div>',1)[0]
    assert tech.count('<article class="card')==2
    assert tech.index('Technical specification') < tech.index('Engineering design decisions')
    assert '60 minutes' in html and 'OpenAI Responses API' in html
    assert 'Fictional message' not in html and 'Learning support request' not in html
    assert 'Business outcome improvements have not yet been quantified' not in html
    assert 'Privacy-aware Community Intelligence for Rotterdam Women in Tech community' in html
    assert 'no benchmark score is claimed' in html
    for removed in ['class="case-jump"','class="case-metrics"','Ownership &amp; impact','Demo availability not verified','The documented publishing design','class="case-lane"']:
        assert removed not in html
    assert 'github.com/MonaDaylamian/RWiT-Compass' not in html
    assert 'https://github.com/MonaDaylamian/Platform-Compass' in html
    for other in (out/'projects').glob('*/index.html'):
        if other.parent.name!='community-compass':
            assert 'class="compass-case"' not in other.read_text()
    assert (out/'index.html').read_text().count('class="product-workflow"')==4

def test_optional_brand_assets(tmp_path, monkeypatch):
    import base64
    import shutil
    import portfolio.build as builder
    root=tmp_path/'source'
    for directory in ('assets','config','content','templates','generated'):
        shutil.copytree(builder.ROOT/directory,root/directory)
    monkeypatch.setattr(builder,'ROOT',root)
    # Minimal PNG fixture; not a brand image and never distributed.
    png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
    for name in builder.BRAND_ASSETS:
        (root/'assets'/name).write_bytes(png)
    out=builder.build(tmp_path/'dist',base='/portfolio')
    verify(out,'/portfolio')
    html=(out/'projects/community-compass/index.html').read_text()
    for name in builder.BRAND_ASSETS:
        assert f'src="/portfolio/assets/{name}"' in html
        assert (out/'assets'/name).read_bytes()==png
    (out/'assets/brands/private.png').write_bytes(png)
    with pytest.raises(ValueError,match='Unexpected artifact'):
        verify(out,'/portfolio')
