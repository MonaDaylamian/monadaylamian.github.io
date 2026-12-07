import pytest
from portfolio.build import build
from portfolio.verify import verify

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_final_portfolio_polish(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    home=(out/'index.html').read_text()
    assert '<h1>Solutions that turn complexity into value.</h1>' in home
    assert 'Current technical development' not in home
    assert 'Established engineering expertise' in home
    assert 'Hands-on applied AI experience' in home
    for slug in ('community-compass','enterprise-learning','order-management','nps-analytics'):
        page=(out/'projects'/slug/'index.html').read_text()
        assert page.count('class="project-intro-panel"')==1
        panel=page.split('class="project-intro-panel">',1)[1].split('<div class="actions">',1)[0]
        for marker in ('<h1>','class="lead"','class="organization"','class="tags"'):
            assert marker in panel
        if slug=='nps-analytics':
            assert 'Success rates are calculated from project-reported' not in page
            assert '75% → 92%' in page
    assert 'class="project-intro-panel"' not in home
