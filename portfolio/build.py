"""Offline static build. All external strings are escaped by the template layer."""
import argparse
import os
import re
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
from jinja2 import Environment, FileSystemLoader, select_autoescape, StrictUndefined
from pydantic import BaseModel, ConfigDict, field_validator
from .models import Snapshot, safe_url
from .pipeline import ROOT, read, event_records

NAV=[('','Home'),('projects/','Projects'),('news/','News'),('events/','Events'),('contact/','Contact')]
SLUG=re.compile(r'^[a-z0-9][a-z0-9-]{0,80}$')
ASSETS = ['style.css', 'workflow.css', 'theme.js', 'main.js', 'icon.svg', 'social.png', 'home-refinement.css']
# Optional official platform marks, explicitly allowlisted; never copy arbitrary assets.
BRAND_ASSETS = ('brands/whatsapp.png', 'brands/linkedin.png', 'brands/meetup.png')
class Project(BaseModel):
    model_config=ConfigDict(extra='forbid')
    slug:str
    title:str
    subtitle:str
    category:str
    capabilities:list[str]
    skills:list[str]
    client:str
    period:str
    summary:str
    card_summary:str|None=None
    outcomes:list[str]
    workflow:list[tuple[str,str]]
    sections:dict[str,str]
    source:str
    repo:str|None=None
    demo:str|None=None
    @property
    def has_case_study(self):
        return self.slug not in ('disc-ppa-reporting', 'efqm-business-excellence', 'school-information-lms')

    @field_validator('slug')
    @classmethod
    def slug_check(cls,v):
        if not SLUG.fullmatch(v): raise ValueError('Unsafe slug')
        return v
    @field_validator('repo','demo')
    @classmethod
    def link_check(cls,v):
        if v and v not in ('https://github.com/MonaDaylamian/Platform-Compass','https://platform-compass.streamlit.app/'): raise ValueError('Project link not approved')
        return v


def ics(event,now):
    def escape(s): return str(s).replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\n','\\n').replace('\r','')
    def stamp(t): return t.astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Professional Portfolio//Events//EN','CALSCALE:GREGORIAN','BEGIN:VEVENT','UID:'+escape(event.id)+'@monadaylamian.github.io','DTSTAMP:'+stamp(now),'DTSTART:'+stamp(event.start),'DTEND:'+stamp(event.end),'SUMMARY:'+escape(event.title),'LOCATION:'+escape(event.location),'DESCRIPTION:'+escape(event.description),'URL:'+event.url,'END:VEVENT','END:VCALENDAR']
    folded=[]
    for line in lines:
        chunk=''
        for ch in line:
            if len((chunk+ch).encode())>75: folded.append(chunk); chunk=' '
            chunk+=ch
        folded.append(chunk)
    return '\r\n'.join(folded)+'\r\n'


# Portfolio index chronology
# A period is the available evidence, not an exact delivery timestamp.
def project_period_key(project):
    years = [int(year) for year in re.findall(r'\b(?:19|20)\d{2}\b', project.period)]
    if not years:
        return (0, 0)
    end = 9999 if re.search(r'\b(?:present|current|ongoing)\b', project.period, re.I) else years[-1]
    return (end, years[0])


def build(out=ROOT/'dist', *, preset=None, base=None, snapshot_path=ROOT/'generated/snapshot.json', now=None):
    out=Path(out).resolve(); now=now or datetime.now(timezone.utc)
    site=read(ROOT/'config/site.json'); site['preset']=preset or site['preset']
    site['base_path']=site['base_path'] if base is None else base
    if site['preset'] not in ('engineering','creative') or not re.fullmatch(r'(?:/[A-Za-z0-9_-]+)*',site['base_path']): raise ValueError('Invalid site configuration')
    if site.get('linkedin')!='https://www.linkedin.com/in/mona-daylamian/' or site['github']!='https://github.com/MonaDaylamian': raise ValueError('Contact not approved')
    contact = read(ROOT/'config/contact.json')
    endpoint = contact.get('form_endpoint', '')
    if not isinstance(endpoint, str) or (endpoint and not re.fullmatch(r'https://formspree\.io/f/[A-Za-z0-9]+', endpoint)):
        raise ValueError('Invalid contact form endpoint')
    site['contact_endpoint'] = endpoint
    safe_url(site['site_url'])
    if site['repository']: safe_url(site['repository'])
    if out==ROOT or ROOT.is_relative_to(out): raise ValueError('Refusing to overwrite source')
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    (out/'assets').mkdir()
    for a in ASSETS: shutil.copyfile(ROOT/'assets'/a,out/'assets'/a)
    site['brand_assets'] = []
    for a in BRAND_ASSETS:
        source = ROOT/'assets'/a
        if source.is_symlink(): raise ValueError('Symlink brand asset')
        if source.is_file():
            if source.stat().st_size > 2_000_000 or source.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n':
                raise ValueError('Expected PNG brand asset under 2 MB')
            target = out/'assets'/a
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            site['brand_assets'].append(a)
    profile=read(ROOT/'content/profile.json')
    projects=[Project.model_validate(read(p)) for p in sorted((ROOT/'content/projects').glob('*.json'))]
    if len({p.slug for p in projects})!=len(projects): raise ValueError('Duplicate project slug')
    snapshot=Snapshot.model_validate(read(snapshot_path))
    # Authored events are authoritative on each offline build, including cancellations.
    try: events=event_records(read(ROOT/'content/events.json'),now)
    except (ValueError,TypeError,KeyError): events=[e for e in snapshot.events if e.end>now and e.status!='cancelled']
    if len(events)>300: raise ValueError('Too many events')
    env=Environment(loader=FileSystemLoader(ROOT/'templates'),autoescape=select_autoescape(['html']),undefined=StrictUndefined)
    def url(path): return site['base_path']+'/'+path.lstrip('/')
    def freshness(key):
        s=snapshot.sources.get(key)
        if not s: return 'No refresh attempted yet'
        if not s.last_success: return 'No successful refresh recorded · '+s.status.replace('_',' ')
        stale=now-s.last_success>timedelta(hours=read(ROOT/'config/sources.json')['stale_hours'])
        return f'Last success: {s.last_success:%Y-%m-%d %H:%M UTC} · '+('Stale / ' if stale else '')+s.status.replace('_',' ')
    quality_path=ROOT/'generated/quality.json'
    quality=read(quality_path) if quality_path.exists() else None
    if quality and (set(quality)!= {'tests','provenance'} or not all(isinstance(v,str) and len(v)<200 for v in quality.values())): raise ValueError('Unsafe quality report')
    common=dict(site=site,nav=NAV,url=url,profile=profile,projects=projects,snapshot=snapshot,freshness=freshness,build_time=now.strftime('%Y-%m-%d %H:%M UTC'),revision=os.getenv('GITHUB_SHA','Local build')[:12],quality=quality)
    urls=[]
    def page(path,template,title,description,active=None,**kwargs):
        target=out/(path+'index.html' if path.endswith('/') or not path else path)
        target.parent.mkdir(parents=True,exist_ok=True)
        canonical=site['site_url'].rstrip('/')+url(path)
        target.write_text(env.get_template(template).render(**common,title=title,description=description,canonical=canonical,active=path if active is None else active,**kwargs),encoding='utf-8')
        if path!='404.html': urls.append(canonical)
    page('','home.html','Home',profile['intro'])
    def values(items,field,multi=False): return sorted({v for item in items for v in (getattr(item,field) if multi else [getattr(item,field)])})
    page('projects/','projects.html','Projects','Engineering case studies',fields=[('category','Category',sorted(set(values(projects,'category')) | ({'Technical Ownership'} if any('Technical Ownership' in p.skills for p in projects) else set()))),('technology','Technology',[v for v in values(projects,'skills',True) if v != 'Technical Ownership']),('capability','Capability',values(projects,'capabilities',True))],index_projects=sorted(projects,key=project_period_key,reverse=True))
    for p in projects:
        if p.has_case_study: page('projects/'+p.slug+'/','project.html',p.title,p.summary,active='projects/',p=p)

    def collection(path,title,description,kicker,kind,items,fields,empty_title,empty_text): page(path,'collection.html',title,description,kicker=kicker,kind=kind,items=items,fields=fields,empty_title=empty_title,empty_text=empty_text)
    collection('news/','News','Research and technical developments across AI, data, cloud, security and software engineering.','DISCOVERY','news',snapshot.news,[('category','Category',values(snapshot.news,'category'))],'No verified headlines yet','News appears after a successful source refresh. If a source is temporarily unavailable, its last successful collection is retained.')
    collection('events/','Events','Upcoming technology, data and AI events in the Netherlands, Europe and online.','COMMUNITY','events',events,[('category','Category',values(events,'category')),('location','Location',values(events,'location')),('mode','Attendance',values(events,'mode')),('cost','Cost',['free','paid','unknown']),('date','Start date',sorted({str(e.start.date()) for e in events}))],'No upcoming verified events','This collection is curated. New entries appear after organizer details and dates are checked.')
    for e in events:
        if not SLUG.fullmatch(e.id): raise ValueError('Unsafe event ID')
        p=out/'events/calendar'/f'{e.id}.ics'; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(ics(e,now).encode())
    page('contact/','contact.html','Contact','Professional contact form and GitHub')
    page('404.html','404.html','Page not found','Return to the portfolio')
    sitemap=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for u in urls: ET.SubElement(ET.SubElement(sitemap,'url'),'loc').text=u
    ET.ElementTree(sitemap).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
    (out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+site['site_url']+url('sitemap.xml')+'\n')
    (out/'.nojekyll').touch()
    print(f'Built {len(urls)} pages + 404 in {out}')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,default=ROOT/'dist'); p.add_argument('--preset',choices=['engineering','creative']); p.add_argument('--base'); args=p.parse_args(); build(args.out,preset=args.preset,base=args.base)
