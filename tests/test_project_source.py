"""Regression: repository link belongs to the Community Compass project card."""
import re
from html.parser import HTMLParser
import pytest
from portfolio.build import build
from portfolio.verify import verify

REPO = "https://github.com/MonaDaylamian/Platform-Compass"

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.hrefs=[]
    def handle_starttag(self, tag, attrs):
        if tag == 'a': self.hrefs.append(dict(attrs).get('href'))

def check_page(html, base):
    cards = re.findall(r'<article\b[^>]*\bdata-item\b[^>]*>.*?</article>', html, re.S)
    assert cards, 'No project cards found'
    compass=[]
    for card in cards:
        parser=Links(); parser.feed(card)
        if base+'/projects/community-compass/' in parser.hrefs:
            compass.append(card)
            assert parser.hrefs.count(REPO)==1
        else:
            assert REPO not in parser.hrefs
    assert len(compass)==1
    assert 'Source on GitHub' not in html
    parser=Links(); parser.feed(html)
    assert parser.hrefs.count(REPO)==1

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_source_link_in_compass_card(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    check_page((out/'projects/index.html').read_text(encoding='utf-8'),base)
