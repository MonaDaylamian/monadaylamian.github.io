import pytest
from portfolio.build import build
from portfolio.verify import verify

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_nps_monitoring_case(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    page=(out/'projects/nps-analytics/index.html').read_text()
    for value in ('NPS Monitoring Dashboard','Delivered to: PontMeyer','Accelerated','75% → 92%','+2','Raygun','Monthly SAP synchronization','Engineering design decisions'):
        assert value in page
    assert page.count('class="nps-stage"')==3
    assert page.count('class="motion"')==3
    assert page.count('id="nps-arrow"')==1
    assert 'class="nps-monitor"' in page
    assert 'not a fourth user stage' in page
    assert 'NPS Monitoring Dashboard' in (out/'index.html').read_text()
    assert (out/'index.html').read_text().count('class="product-workflow"')==4
    for other in (out/'projects').glob('*/index.html'):
        if other.parent.name!='nps-analytics': assert 'class="nps-case"' not in other.read_text()
