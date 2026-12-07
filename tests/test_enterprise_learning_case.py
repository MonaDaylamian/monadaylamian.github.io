import re
import pytest
from portfolio.build import build
from portfolio.verify import verify

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_learning_case(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    page=(out/'projects/enterprise-learning/index.html').read_text()
    for value in ('Enterprise Onboarding E-Learning SaaS','15,000+','3,000+','35% → 60%','+10%','+40%','Symfony 5.4','Wizaplace ETL 1.3.1','Engineering design decisions','not runtime AI'):
        assert value in page
    for id in ('lms-admin-title','lms-user-title','lms-admin-arrow','lms-user-arrow'):
        assert page.count(f'id="{id}"')==1
    assert 'I had end-to-end product and technical ownership of a multi-tenant' in page
    assert 'Delivered to: Hema · Menken Orlando · Leduc Fine Food' in page
    assert '+2 additional clients through existing-client business referrals' in page
    assert 'complex Excel files' in page and 'in-person workshops' in page
    assert 'ETL Pipeline' in page and 'Automated Tests' in page
    assert '>Wizaplace ETL</li>' not in page and '>RBAC</li>' not in page
    assert page.count('class="lms-compact-flow"') == 2
    assert 'scroll horizontally' not in page
    assert 'class="learning-case"' in page
    assert 'class="compass-case"' not in page
    assert 'not independently audited' in page
    home=(out/'index.html').read_text()
    assert 'Enterprise Onboarding E-Learning SaaS' in home
    assert home.count('class="product-workflow"')==4
    for other in (out/'projects').glob('*/index.html'):
        if other.parent.name!='enterprise-learning':assert 'class="learning-case"' not in other.read_text()
