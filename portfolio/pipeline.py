"""Explicit, bounded network refresh. Never called by the site build."""
import argparse
import hashlib
import json
import logging
import os
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from defusedxml import ElementTree as ET
from .models import Event, News, Repo, Report, Snapshot, SourceState

ROOT = Path(__file__).resolve().parents[1]
ALLOW = {'api.github.com', 'export.arxiv.org'}
LOG = logging.getLogger(__name__)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def atomic(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp): os.unlink(temp)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('Redirect refused')


def fetch(url, headers=None):
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or parsed.netloc not in ALLOW:
        raise ValueError('Source not allowlisted')
    request = Request(url, headers={'User-Agent':'ProfessionalPortfolio/0.1 (public metadata)', 'Accept':'application/json' if parsed.netloc == 'api.github.com' else 'application/atom+xml', **(headers or {})})
    for attempt in range(2):
        try:
            with build_opener(NoRedirect()).open(request, timeout=12) as res:
                data = res.read(2_000_001)
                if len(data) > 2_000_000: raise ValueError('Response too large')
                return res.status, data, dict(res.headers.items())
        except HTTPError as e:
            if e.code in (304,404): return e.code, b'', dict(e.headers.items())
            if e.code in (403,429) or e.code < 500 or attempt: raise
        except (URLError, TimeoutError):
            if attempt: raise
        time.sleep(3.2)
    raise RuntimeError('Retry exhausted')


def stable(text):
    return hashlib.sha256(text.encode()).hexdigest()[:20]


def arxiv(data):
    ns = {'a':'http://www.w3.org/2005/Atom', 'x':'http://arxiv.org/schemas/atom'}
    root = ET.fromstring(data)
    if root.tag != '{http://www.w3.org/2005/Atom}feed': raise ValueError('Not Atom')
    records, rejected, retrieved = [], 0, 0
    cats = {'cs.AI':'AI','cs.LG':'Machine learning','cs.DB':'Data engineering','cs.SE':'Software engineering','cs.DC':'Cloud & distributed systems','cs.CR':'Security'}
    import re
    for entry in root.findall('a:entry', ns):
        retrieved += 1
        try:
            raw = entry.findtext('a:id', '', ns)
            match = re.fullmatch(r'https?://arxiv\.org/abs/([\w./-]+?)(?:v\d+)?',raw)
            if not match: raise ValueError('Invalid arXiv identifier')
            url = 'https://arxiv.org/abs/'+match[1]
            terms = [c.get('term') for c in entry.findall('a:category',ns)]
            category = next((cats[t] for t in terms if t in cats), None)
            if not category: raise ValueError('Out of scope')
            records.append(News(id=stable(url),title=entry.findtext('a:title','',ns),url=url,category=category,source='arXiv',published=entry.findtext('a:published','',ns)))
        except (ValueError,TypeError): rejected += 1
    return records,retrieved,rejected


def github(name, transport):
    if name != 'MonaDaylamian/Platform-Compass': raise ValueError('Unapproved repository')
    url = f'https://api.github.com/repos/{name}'
    status, body, _ = transport(url)
    if status != 200: raise ValueError('Repository unavailable')
    data = json.loads(body)
    if data.get('private') is not False or data.get('full_name') != name: raise ValueError('Not approved public repo')
    status, body, _ = transport(url+'/languages')
    if status != 200: raise ValueError('Languages unavailable')
    langs = json.loads(body)
    status, body, _ = transport(url+'/releases/latest')
    if status not in (200,404): raise ValueError('Release unavailable')
    release = json.loads(body) if status == 200 else {}
    return Repo(name=name,url='https://github.com/'+name,description=data.get('description') or '',languages=list(langs),updated=data['updated_at'],release=release.get('tag_name'),release_url=release.get('html_url'))


def event_records(raw, now):
    result = {}
    for item in raw:
        event = Event.model_validate(item)
        if event.end <= now or event.status == 'cancelled': continue
        key = (event.title.casefold(),event.start.astimezone(timezone.utc),event.location.casefold())
        if key not in result or event.verified > result[key].verified: result[key] = event
    ids = [e.id for e in result.values()]
    if len(set(ids)) != len(ids): raise ValueError('Duplicate event IDs')
    return sorted(result.values(),key=lambda e:e.start)


def refresh(path=ROOT/'generated/snapshot.json', *, config=None, curated=None, transport=fetch, now=None):
    started=time.monotonic()
    now=now or datetime.now(timezone.utc)
    cfg=config if config is not None else read(ROOT/'config/sources.json')
    previous=Snapshot.model_validate(read(path)) if Path(path).exists() else Snapshot()
    snapshot=previous.model_copy(deep=True)
    counts=dict(retrieved=0,accepted=0,rejected=0,deduplicated=0,source_failures=0)
    def state(key,status,headers=None):
        old=snapshot.sources.get(key)
        h={k.lower():v for k,v in (headers or {}).items()}
        snapshot.sources[key]=SourceState(status=status,checked=now,last_success=now if status in ('ok','not_modified') else (old.last_success if old else None),etag=h.get('etag',old.etag if old else None),modified=h.get('last-modified',old.modified if old else None))
        if status in ('failed','empty'): counts['source_failures']+=1
        LOG.info('%s %s',key,status)
    for source in cfg['news']:
        if not source['enabled']: continue
        key=source['id']
        if key != 'arxiv': raise ValueError('Unknown adapter')
        try:
            old=snapshot.sources.get(key)
            headers={}
            if old and old.etag: headers['If-None-Match']=old.etag
            if old and old.modified: headers['If-Modified-Since']=old.modified
            status,body,h=transport(source['url'],headers)
            if status==304 and old and old.last_success: state(key,'not_modified',h); continue
            if status!=200: raise ValueError('Source unavailable')
            records,retrieved,rejected=arxiv(body)
            counts['retrieved']+=retrieved; counts['rejected']+=rejected
            unique={r.id:r for r in records}
            counts['deduplicated']+=len(records)-len(unique)
            counts['accepted']+=len(unique)
            if not unique: state(key,'empty'); continue
            combined={r.id:r for r in snapshot.news}; combined.update(unique)
            retained=[r for r in combined.values() if r.published >= now-timedelta(days=cfg['retention_days'])]
            if not retained: state(key,'empty'); continue
            snapshot.news=sorted(retained,key=lambda r:(r.published,r.id),reverse=True)[:cfg['max_news']]
            state(key,'ok',h)
        except Exception as e:
            LOG.warning('Source %s: %s',key,type(e).__name__); state(key,'failed')
    for name in cfg['repositories']:
        key='github:'+name
        try:
            repo=github(name,transport)
            counts['retrieved']+=1; counts['accepted']+=1
            snapshot.repositories=[r for r in snapshot.repositories if r.name!=name]+[repo]
            state(key,'ok')
        except Exception as e:
            LOG.warning('GitHub: %s',type(e).__name__); state(key,'failed')
    try:
        raw=curated if curated is not None else read(ROOT/'content/events.json')
        snapshot.events=event_records(raw,now)
        counts['retrieved']+=len(raw); counts['accepted']+=len(snapshot.events)
        counts['rejected']+=len(raw)-len(snapshot.events)
        state('curated-events','ok')
    except Exception as e:
        LOG.warning('Events: %s',type(e).__name__); state('curated-events','failed')
    snapshot.report=Report(checked=now,duration_ms=round((time.monotonic()-started)*1000),**counts)
    validated=Snapshot.model_validate(snapshot.model_dump())
    atomic(path,validated.model_dump(mode='json'))
    return validated


def main():
    p=argparse.ArgumentParser(); p.add_argument('--snapshot',type=Path,default=ROOT/'generated/snapshot.json')
    args=p.parse_args(); logging.basicConfig(level=logging.INFO,format='%(levelname)s %(message)s')
    refresh(args.snapshot)

if __name__=='__main__': main()
