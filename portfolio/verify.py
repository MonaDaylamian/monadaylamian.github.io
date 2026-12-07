"""Validate the static artifact's paths, local references and publication boundary."""
from html.parser import HTMLParser
from pathlib import Path
import argparse
import re
from urllib.parse import urlsplit, unquote
from .build import ASSETS, BRAND_ASSETS

class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]; self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        for k in ('href','src'):
            if k in a: self.links.append(a[k])
        if tag in ('iframe','object','embed'): raise ValueError('Unsafe embedded content')
        if any(k.startswith('on') for k in a): raise ValueError('Inline event handler')


def verify(root,base=''):
    root=Path(root); html=[]
    if not (root/'index.html').is_file(): raise ValueError('Missing homepage')
    for p in root.rglob('*'):
        if p.is_symlink(): raise ValueError('Symlink in artifact')
        if not p.is_file(): continue
        name=p.relative_to(root).as_posix()
        allowed=name in {'.nojekyll','robots.txt','sitemap.xml','404.html','index.html',*('assets/'+a for a in (*ASSETS, *BRAND_ASSETS))} or re.fullmatch(r'(?:projects|events|news|contact)/(?:[a-z0-9-]+/)?index\.html',name) or re.fullmatch(r'events/calendar/[a-z0-9-]+\.ics',name)
        if not allowed: raise ValueError(f'Unexpected artifact: {name}')
        if p.suffix=='.html': html.append(p)
    for p in html:
        text=p.read_text(); parser=Links(); parser.feed(text)
        if re.search(r'mailto:|tel:|github\.com/MonaDaylamian/RWiT-Compass|(?:sk|ghp)_[a-zA-Z0-9]{20,}|\.env\.local',text,re.I): raise ValueError('Private marker in artifact')
        for link in parser.links:
            if re.search(r'mona-daylamian-cv\.pdf', link, re.I): raise ValueError('Retired CV link in artifact')
            if re.search(r'linkedin\.com/in/', link, re.I) and (link != 'https://www.linkedin.com/in/mona-daylamian/' or p.relative_to(root).as_posix() not in ('index.html','contact/index.html')): raise ValueError('Unapproved personal LinkedIn link')
            u=urlsplit(link)
            if u.scheme:
                if u.scheme!='https': raise ValueError(f'Unsafe link scheme: {link}')
                continue
            if u.netloc: raise ValueError('Protocol-relative URL')
            if not u.path:
                if u.fragment and u.fragment not in parser.ids: raise ValueError(f'Missing anchor {link}')
                continue
            if u.path.startswith('/'):
                if not u.path.startswith(base+'/'): raise ValueError(f'Bad base: {link}')
                target=root/unquote(u.path[len(base)+1:])
            else: target=p.parent/unquote(u.path)
            target=target.resolve()
            if not target.is_relative_to(root.resolve()): raise ValueError('Path escape')
            if target.is_dir(): target=target/'index.html'
            if not target.is_file(): raise ValueError(f'Broken local link: {link} in {p.name}')
    print(f'Artifact verified: {len(html)} HTML pages')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--root',default='dist'); p.add_argument('--base',default=''); a=p.parse_args(); verify(a.root,a.base)
