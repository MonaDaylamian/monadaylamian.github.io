import json
from portfolio.build import ROOT, build
from portfolio.verify import verify
import pytest

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_uveco_dates(tmp_path,preset,base):
    profile=json.loads((ROOT/'content/profile.json').read_text(encoding='utf-8'))
    uveco=next(e for e in profile['experience'] if e['id']=='uveco')
    project=json.loads((ROOT/'content/projects/disc-ppa-reporting.json').read_text(encoding='utf-8'))
    assert uveco['period']==project['period']=='2012–2018'
    out=build(tmp_path/'dist',preset=preset,base=base)
    verify(out,base)
    assert '2012–2018' in (out/'index.html').read_text(encoding='utf-8')
    for path in out.rglob('*.html'):
        assert '2012–2014' not in path.read_text(encoding='utf-8'),str(path)
