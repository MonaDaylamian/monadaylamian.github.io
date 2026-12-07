import pytest
from portfolio.build import build
from portfolio.verify import verify

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_order_management_case(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    page=(out/'projects/order-management/index.html').read_text()
    assert 'Delivered to: Nedspice' in page
    assert 'class="ned-case"' in page
    assert page.count('class="ned-stage ')==3
    assert 'id="ned-title"' in page and page.count('class="motion"')==2
    assert 'Before the dashboard' in page and 'repeatedly contact Nedspice' in page
    challenge=page.split('<h2>Challenge</h2>',1)[1].split('</article>',1)[0]
    capabilities=page.split('<h2>Capabilities</h2>',1)[1].split('</article>',1)[0]
    impact=page.split('<h2>Impact</h2>',1)[1].split('</article>',1)[0]
    assert 'immediate access' not in challenge and 'immediate access' in capabilities
    assert 'certificate workflows' not in challenge and 'certificate workflows' in impact
    assert '>SAP Integration</li>' in page and '>REST APIs</li>' in page
    assert '>SAP REST APIs</li>' not in page
    tech=page.split('<dl class="ned-spec">',1)[1].split('</dl>',1)[0]
    for obsolete in ('8.3+','7.1','3.2+','11.2+','for application persistence','unit and role tests'):
        assert obsolete not in tech
    assert 'PHP 8 · Symfony 7' in tech and 'Doctrine ORM 3' in tech
    assert '15 minutes' in page and 'OAuth2 client credentials' in page
    assert 'simulated data' in page and 'not a verified scheduled batch pipeline' in page
    assert 'live shipment tracking' not in page.lower()
    assert 'Engineering design decisions' in page
    assert 'Production adoption and efficiency measurements were not supplied.' in page
    for other in (out/'projects').glob('*/index.html'):
        if other.parent.name!='order-management':assert 'class="ned-case"' not in other.read_text()
    assert (out/'index.html').read_text().count('class="product-workflow"')==4
