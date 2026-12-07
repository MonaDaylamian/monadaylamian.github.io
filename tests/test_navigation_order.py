"""Verify the public navigation, chronological cards and heading cleanup."""
import json
import re
from pathlib import Path
from html.parser import HTMLParser
import pytest
from portfolio.build import ROOT, NAV, build, project_period_key
from portfolio.verify import verify

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links=[]; self.card_links=[]; self.card=False; self.headings=[]; self.capture=None
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article' and 'data-item' in a: self.card=True
        if tag=='a' and a.get('href'):
            self.links.append(a['href'])
            if self.card: self.card_links.append(a['href'])
        if tag in ('h1','h2','h3','h4','h5','h6') or 'eyebrow' in (a.get('class') or '').split():
            self.capture=(tag,[])
    def handle_data(self,data):
        if self.capture: self.capture[1].append(data)
    def handle_endtag(self,tag):
        if tag=='article': self.card=False
        if self.capture and self.capture[0]==tag:
            self.headings.append(''.join(self.capture[1]).strip()); self.capture=None

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_navigation_order_and_headings(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    assert [label for _,label in NAV]==['Home','Projects','News','Events','Contact']
    assert not (out/'lab').exists()
    assert '/lab/' not in (out/'sitemap.xml').read_text(encoding='utf-8')
    for p in out.rglob('*.html'):
        parser=Page(); parser.feed(p.read_text(encoding='utf-8'))
        assert base+'/lab/' not in parser.links, p
        assert not any(re.match(r'^\d{1,2}\s*/\s*[A-Za-z]', h) for h in parser.headings), (p,parser.headings)
    parser=Page(); parser.feed((out/'projects/index.html').read_text(encoding='utf-8'))
    records=[json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT/'content/projects').glob('*.json'))]
    records=[r for r in records if r['slug'] not in ('disc-ppa-reporting', 'efqm-business-excellence', 'school-information-lms')]
    expected={base+'/projects/'+r['slug']+'/':r for r in records}
    found=list(dict.fromkeys(h for h in parser.card_links if h in expected))
    assert len(found)==len(records)
    def independent_key(r):
        years=re.findall(r'\b(?:19|20)\d{2}\b',r['period'])
        return (9999 if re.search(r'\b(?:present|current|ongoing)\b',r['period'],re.I) else int(years[-1]),int(years[0])) if years else (0,0)
    assert [independent_key(expected[h]) for h in found]==sorted([independent_key(r) for r in records],reverse=True)
    stale=out/'lab'; stale.mkdir(); (stale/'index.html').write_text('stale page')
    with pytest.raises(ValueError,match='Unexpected artifact'): verify(out,base)


def test_period_order():
    from types import SimpleNamespace
    cases=['2004–2012','2026 – Present','2020–2025','2012–2014','Unknown']
    assert sorted(cases,key=lambda p:project_period_key(SimpleNamespace(period=p)),reverse=True)==['2026 – Present','2020–2025','2012–2014','2004–2012','Unknown']
