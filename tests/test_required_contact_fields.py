from html.parser import HTMLParser
from portfolio.build import build
import pytest

class Fields(HTMLParser):
    def __init__(self):
        super().__init__(); self.current=None; self.labels={}; self.controls={}
    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag=='label':
            self.current=attrs.get('for')
            if self.current: self.labels[self.current]=''
        if tag in ('input','textarea'): self.controls[attrs.get('id')]=attrs
    def handle_data(self,data):
        if self.current: self.labels[self.current]+=data
    def handle_endtag(self,tag):
        if tag=='label': self.current=None

@pytest.mark.parametrize('preset',['engineering','creative'])
def test_required_markers(tmp_path,preset):
    out=build(tmp_path/'dist',preset=preset)
    parser=Fields(); parser.feed((out/'contact/index.html').read_text())
    for key,label in [('name','Name'),('email','Email address'),('message','Message')]:
        assert parser.labels['contact-'+key].strip()==label+' *'
        assert 'required' in parser.controls['contact-'+key]
    assert '*' not in parser.labels['contact-phone']
    assert 'required' not in parser.controls['contact-phone']
