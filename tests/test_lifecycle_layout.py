"""Regression tests for the lifecycle diagram and public project labels."""
import re
import xml.etree.ElementTree as ET
import pytest
from portfolio.build import build
from portfolio.verify import verify

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_lifecycle_and_project_labels(tmp_path,preset,base):
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    home=(out/'index.html').read_text(encoding='utf-8')
    svg=ET.fromstring(re.search(r'<svg\b[^>]*class="workflow-diagram lifecycle-diagram"[^>]*>.*?</svg>',home,re.S).group())
    assert svg.attrib['viewBox']=='0 0 880 800'
    ns={'s':'http://www.w3.org/2000/svg'} if svg.tag.startswith('{') else {'s':''}
    groups=[g for g in svg.findall('s:g',ns) if 'node' in g.get('class','').split()]
    assert len(groups)==6
    for g in groups:
        rect=g.find('s:rect',ns); x,y,w,h=[float(rect.get(k)) for k in ('x','y','width','height')]
        assert 0<=x<x+w<=880 and 0<=y<y+h<=800
        for t in g.findall('s:text',ns):
            assert x<float(t.get('x'))<x+w and y+10<float(t.get('y'))<y+h-8
    loop=next(p for p in svg.findall('s:path',ns) if 'loop' in p.get('class','').split())
    assert loop.get('d')=='M200 711 H38 V68 H264'
    assert 'Product maintenance & enhancement' in ''.join(svg.itertext())
    css=(out/'assets/home-refinement.css').read_text(encoding='utf-8')
    assert 'portfolio-lifecycle-v3:start' in css and 'align-items: stretch' in css
    index=(out/'projects/index.html').read_text(encoding='utf-8')
    assert re.search(r'<a\b[^>]*href="https://github.com/MonaDaylamian/Platform-Compass"[^>]*>Public repo on GitHub ↗</a>',index)
    assert '<h3>LMS Platform</h3>' in index
    assert base+'/projects/school-information-lms/' not in index
    assert 'School Information Management Platform' not in index
    assert not (out/'projects/school-information-lms/index.html').exists()
