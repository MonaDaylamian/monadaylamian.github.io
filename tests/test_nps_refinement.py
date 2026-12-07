import pytest
from portfolio.build import build
from portfolio.verify import verify

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_nps_refinement(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    home=(out/'index.html').read_text()
    page=(out/'projects/nps-analytics/index.html').read_text()
    assert 'An enterprise customer feedback platform evolved to support' in home
    assert 'Evolved an enterprise customer feedback platform' in page
    for html in (home,page):
        assert '75% → 92%' in html
        assert '+20%' not in html
    section=page.split('class="nps-metrics"',1)[1].split('</div>',1)[0]
    assert section.count('<article class="card">')==3
    assert 'Annual failures reduced from 3 to 1' in section
    assert 'Accelerated' in section and 'Product data maintenance' in section
    assert '3 → Nearly 0' not in page
    assert 'Success rates are calculated from project-reported' not in page
    assert 'Evolving enterprise customer feedback analytics' in page
    assert page.count('class="motion"')==3
