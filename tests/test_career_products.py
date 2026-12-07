"""Regression checks for the three product case studies and grouped outcomes."""
import json
from html.parser import HTMLParser
from pathlib import Path
import pytest
from portfolio.build import build, ROOT
from portfolio.verify import verify

NEW_SLUGS = {'disc-ppa-reporting', 'school-information-lms', 'efqm-business-excellence'}

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_early_career_products_and_outcomes(tmp_path,preset,base):
    out = build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    profile=json.loads((ROOT/'content/profile.json').read_text(encoding='utf-8'))
    careers={e['id']:e for e in profile['experience']}
    assert careers['uveco']['period']=='2012–2018'
    assert careers['radman']['period']=='2004–2012'
    assert set(careers['uveco']['project_slugs']) >= {'disc-ppa-reporting'}
    assert set(careers['radman']['project_slugs']) >= {'school-information-lms','efqm-business-excellence'}
    home=(out/'index.html').read_text(encoding='utf-8')
    index=(out/'projects/index.html').read_text(encoding='utf-8')
    for slug in NEW_SLUGS:
        href=base+'/projects/'+slug+'/'
        assert href not in home and href not in index
        assert not (out/'projects'/slug/'index.html').exists()
        assert href not in (out/'sitemap.xml').read_text()
        record=json.loads((ROOT/'content/projects'/f'{slug}.json').read_text())
        assert record['title'] in home and record['title'] in index
    assert 'workflow-diagram' in home
    assert 'CV-reported project outcomes; not independently audited.' not in home
    assert 'outcomes-grid--three' in home
    learning=next(g for g in profile['outcome_groups'] if g['slug']=='enterprise-learning')
    assert [m['value'] for m in learning['metrics']]==['35% → 60%','+10%','+40%']
    assert 'two months to under one week' in learning['description']
    order=json.loads((ROOT/'content/projects/order-management.json').read_text(encoding='utf-8'))
    assert 'PHP' in order['skills'] and 'Symfony' in order['skills']
    assert not any(s.startswith(('PHP ','Symfony ')) for s in order['skills'])
    assert not NEW_SLUGS.intersection(profile['featured_project_slugs'])
    css=(out/'assets/home-refinement.css').read_text(encoding='utf-8')
    assert 'outcomes-grid.outcomes-grid--three' in css and 'repeat(3, minmax(0, 1fr))' in css
