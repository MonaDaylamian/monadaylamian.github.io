from pathlib import Path
from html.parser import HTMLParser
from datetime import datetime,timezone
import json
import pytest
from portfolio.build import build, NAV, ROOT
from portfolio.verify import verify

class Navigation(HTMLParser):
    def __init__(self):
        super().__init__(); self.inside=False; self.hrefs=[]
    def handle_starttag(self,tag,attrs):
        if tag=='nav': self.inside=True
        if tag=='a' and self.inside: self.hrefs.append(dict(attrs).get('href'))
    def handle_endtag(self,tag):
        if tag=='nav': self.inside=False

@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_build(tmp_path,preset,base):
    # Empty isolated news snapshot keeps this test independent of a user's live refresh.
    snapshot=tmp_path/'snapshot.json'; snapshot.write_text('{"news":[],"repositories":[],"events":[],"sources":{},"report":null}')
    out=build(tmp_path/'dist',preset=preset,base=base,snapshot_path=snapshot)
    verify(out,base)
    assert f'data-preset="{preset}"' in (out/'index.html').read_text()
    assert '<h1>News</h1>' in (out/'news/index.html').read_text()
    assert '<h1>Events</h1>' in (out/'events/index.html').read_text()
    assert 'No refresh attempted yet' in (out/'news/index.html').read_text()
    assert not (out/'insights').exists()
    assert '/insights/' not in (out/'sitemap.xml').read_text()
    nav=Navigation(); home=(out/'index.html').read_text(); nav.feed(home)
    assert nav.hrefs==[base+'/'+p for p,_ in NAV]
    # The navigation update may already have removed the Lab route.
    expected=['Home','Projects','News','Events','Contact']
    if (out/'lab/index.html').is_file():
        expected.insert(2,'Engineering Lab')
    assert [label for _,label in NAV]==expected
    assert 'application/atom+xml' not in home
    (out/'private.csv').write_text('fixture')
    with pytest.raises(ValueError):verify(out,base)


def test_removed_route_rejected(tmp_path):
    out=build(tmp_path/'dist',base='')
    stale=out/'insights'; stale.mkdir(); (stale/'index.html').write_text('old route')
    with pytest.raises(ValueError,match='Unexpected artifact'): verify(out)


def test_failed_refresh_status_and_seed_event_render(tmp_path,monkeypatch):
    # This fixture never becomes production content. Patch only the event input read.
    import portfolio.build as builder
    now=datetime(2026,12,5,tzinfo=timezone.utc)
    event={"id":"fixture-event","title":"Fixture event","url":"https://example.org/event","category":"AI","source":"Fixture","organizer":"Fixture organizer","description":"Test record","start":"2026-12-17T19:00:00+01:00","end":"2026-12-17T20:00:00+01:00","timezone":"Europe/Amsterdam","location":"Online","mode":"online","cost":"unknown","verified":"2026-12-05T00:00:00Z","status":"scheduled"}
    original=builder.read
    monkeypatch.setattr(builder,'read',lambda path: [event] if Path(path)==ROOT/'content/events.json' else original(path))
    snapshot=tmp_path/'snapshot.json'; snapshot.write_text(json.dumps({"news":[],"repositories":[],"events":[],"sources":{"arxiv":{"status":"failed","checked":"2026-12-05T00:00:00Z"}},"report":None}))
    out=build(tmp_path/'dist',snapshot_path=snapshot,now=now,base='')
    assert 'No successful refresh recorded · failed' in (out/'news/index.html').read_text()
    assert 'Fixture event' in (out/'events/index.html').read_text()
    assert 'DTSTART:20261217T180000Z' in (out/'events/calendar/fixture-event.ics').read_text()
    verify(out)
