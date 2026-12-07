from html.parser import HTMLParser
from urllib.parse import urlsplit
import pytest
from portfolio.build import build
from portfolio.verify import verify
class Anchors(HTMLParser):
    def __init__(self):super().__init__();self.anchors=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':self.anchors.append(dict(attrs))
@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_profile_links_open_separately(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    for page in [out/'index.html',out/'contact/index.html']:
        parser=Anchors();parser.feed(page.read_text())
        assert any('github.com' in a.get('href','') for a in parser.anchors)
    for page in out.rglob('*.html'):
        parser=Anchors();parser.feed(page.read_text())
        for a in parser.anchors:
            h=urlsplit(a.get('href',''))
            if h.hostname in {'github.com','www.github.com','linkedin.com','www.linkedin.com'}:
                assert a.get('target')=='_blank', (page,a)
                assert {'noopener','noreferrer'}<=set(a.get('rel','').split())
            if not h.scheme and not h.netloc: assert a.get('target')!='_blank', (page,a)
