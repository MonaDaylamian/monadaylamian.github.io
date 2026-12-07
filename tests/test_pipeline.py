from datetime import datetime, timezone
from pathlib import Path
import json
import pytest
from portfolio.models import Event, safe_url
from portfolio.pipeline import arxiv, refresh, event_records
from portfolio.build import ics

NOW=datetime(2026,12,5,tzinfo=timezone.utc)
CFG={'news':[{'id':'arxiv','url':'https://export.arxiv.org/api/query','enabled':True}],'repositories':['MonaDaylamian/Platform-Compass'],'retention_days':45,'max_news':120}
ATOM=b'''<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/2612.00001v1</id><title>Fixture AI paper</title><published>2026-12-01T10:00:00Z</published><category term="cs.AI"/></entry><entry><id>https://arxiv.org/abs/2612.00001v2</id><title>Fixture AI paper</title><published>2026-12-01T10:00:00Z</published><category term="cs.AI"/></entry><entry><id>javascript:bad</id></entry></feed>'''

def good(url,headers=None):
    if 'arxiv' in url:return 200,ATOM,{'ETag':'fixture'}
    if url.endswith('/languages'):return 200,b'{"Python":100}',{}
    if url.endswith('/releases/latest'):return 404,b'',{}
    return 200,json.dumps({'private':False,'full_name':'MonaDaylamian/Platform-Compass','description':'Fixture repository','updated_at':'2026-12-01T00:00:00Z'}).encode(),{}

def event(**kwargs):
    d=dict(id='fixture-event',title='Fixture event',url='https://example.org/event',category='AI',source='Fixture',organizer='Fixture organizer',description='Fixture event description',start='2026-12-17T19:00:00+01:00',end='2026-12-17T20:00:00+01:00',timezone='Europe/Amsterdam',location='Rotterdam',mode='physical',cost='unknown',verified='2026-12-01T00:00:00Z')
    d.update(kwargs); return d

def test_normalization():
    rows,n,bad=arxiv(ATOM); assert n==3 and bad==1 and rows[0].id==rows[1].id

def test_snapshot_and_partial_failure(tmp_path):
    p=tmp_path/'snapshot.json'; s=refresh(p,config=CFG,curated=[event()],transport=good,now=NOW)
    assert len(s.news)==len(s.repositories)==len(s.events)==1
    assert s.report.deduplicated==1 and s.report.rejected==1
    def partial(url,headers=None):
        if 'arxiv' in url: raise TimeoutError()
        return good(url,headers)
    s2=refresh(p,config=CFG,curated=[event()],transport=partial,now=NOW)
    assert s2.news==s.news and s2.sources['arxiv'].status=='failed' and s2.report.source_failures==1
    assert s2.repositories==s.repositories

def test_empty_and_conditional(tmp_path):
    p=tmp_path/'snapshot.json'; first=refresh(p,config=CFG,curated=[],transport=good,now=NOW)
    def empty(url,headers=None):
        if 'arxiv' in url: return 200,b'<feed xmlns="http://www.w3.org/2005/Atom"/>',{}
        return good(url,headers)
    second=refresh(p,config=CFG,curated=[],transport=empty,now=NOW); assert second.news==first.news
    def conditional(url,headers=None):
        if 'arxiv' in url:
            assert headers['If-None-Match']=='fixture'; return 304,b'',{}
        return good(url,headers)
    third=refresh(p,config=CFG,curated=[],transport=conditional,now=NOW); assert third.sources['arxiv'].status=='not_modified'

@pytest.mark.parametrize('bad',['javascript:alert(1)','http://example.org','https://user:pass@example.org','https://127.0.0.1/x','https://example.org/<x>'])
def test_url(bad):
    with pytest.raises(ValueError): safe_url(bad)

def test_event_dates_ics():
    rows=event_records([event(),event(id='duplicate'),event(id='old',start='2026-12-01T19:00:00+01:00',end='2026-12-01T20:00:00+01:00'),event(id='cancelled',title='Cancelled',status='cancelled')],NOW)
    assert len(rows)==1 and 'DTSTART:20261217T180000Z' in ics(rows[0],NOW)
    with pytest.raises(ValueError):Event.model_validate(event(start='2026-12-17T19:00:00+02:00'))
    with pytest.raises(ValueError):Event.model_validate(event(description='<script>bad</script>'))

def test_malformed_xml():
    with pytest.raises(Exception): arxiv(b'<!DOCTYPE foo [<!ENTITY x "bad">]><foo>&x;</foo>')

def test_rate_limit_and_private_repo(tmp_path):
    def denied(url,headers=None):
        if 'arxiv' in url:return 429,b'',{}
        return 200,b'{"private":true}',{}
    s=refresh(tmp_path/'s.json',config=CFG,curated=[],transport=denied,now=NOW)
    assert not s.news and not s.repositories and s.report.source_failures==2
