from html.parser import HTMLParser
import json
import pytest
from portfolio.build import build, ROOT
from portfolio.verify import verify

OWNED={'community-compass','enterprise-learning','nps-analytics','efqm-business-excellence','school-information-lms'}
INTEGRATED={'order-management','nps-analytics','school-information-lms'}
class Collection(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.filters={}; self.active=None; self.cards=[]; self.card=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='select': self.active=a.get('data-filter'); self.filters.setdefault(self.active,[])
        if tag=='option' and self.active and a.get('value'): self.filters[self.active].append(a['value'])
        if tag=='article' and 'data-item' in a: self.card=[a,[]]; self.cards.append(self.card)
    def handle_endtag(self,tag):
        if tag=='select': self.active=None
        if tag=='article': self.card=None
    def handle_data(self,data):
        if self.card: self.card[1].append(data)

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_project_filters(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base); verify(out,base)
    records={p.stem:json.loads(p.read_text()) for p in (ROOT/'content/projects').glob('*.json')}
    index=Collection(); index.feed((out/'projects/index.html').read_text())
    home=Collection(); home.feed((out/'index.html').read_text())
    assert {'SaaS Platform','Enterprise Integration','Technical Ownership'} <= set(index.filters['category'])
    assert not {'Enterprise SaaS','Enterprise applications','Enterprise Application'} & set(index.filters['category'])
    assert 'Thomas International' not in index.filters['technology']
    assert 'Technical Ownership' not in index.filters['technology']
    assert [v for v in index.filters['technology'] if v.casefold()=='workflow automation']==['Workflow Automation']
    assert not any(v.casefold() in ('workflow modelling','workflow modeling') for v in index.filters['technology'])
    assert {'Data engineering','Integration'} <= set(index.filters['capability'])
    assert not {'Data integration','API integration'} & set(index.filters['capability'])
    for key in ('category','technology','capability'):
        opts=index.filters[key]; assert len(opts)==len(set(opts))
    def identify(card):
        text=' '.join(card[1]); return next(slug for slug,p in records.items() if p['title'] in text)
    assert {identify(c) for c in index.cards if 'Technical Ownership' in c[0]['data-category'].split('|')}==OWNED
    assert {identify(c) for c in index.cards if 'Enterprise Integration' in c[0]['data-category'].split('|')}==INTEGRATED
    for c in index.cards+home.cards:
        slug=identify(c); text=' '.join(c[1]); assert ('Technical Ownership' in text)==(slug in OWNED)
        if records[slug].get('card_summary'): assert records[slug]['card_summary'] in text
    assert len(home.cards)==4
    for slug in OWNED:
        path=out/'projects'/slug/'index.html'
        if path.exists(): assert '>Technical Ownership</li>' in path.read_text()
