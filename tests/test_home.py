"""Homepage template regression tests, independent of network and live data."""
import json
from pathlib import Path
from html.parser import HTMLParser
from types import SimpleNamespace

import pytest
from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).resolve().parents[1]
REPO = 'https://github.com/MonaDaylamian/Platform-Compass'


class HomeLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.links = []
        self.brand = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'a':
            self.links.append(attrs.get('href'))
        if tag == 'a' and attrs.get('class') == 'brand':
            self.stack.append('brand')

    def handle_endtag(self, tag):
        if tag == 'a' and self.stack:
            self.stack.pop()

    def handle_data(self, data):
        if self.stack:
            self.brand.append(data)


@pytest.mark.parametrize('preset', ['engineering', 'creative'])
def test_home_content_and_public_repository(preset):
    profile = json.loads((ROOT / 'content/profile.json').read_text(encoding='utf-8'))
    env = Environment(loader=FileSystemLoader(ROOT / 'templates'),
                      autoescape=select_autoescape(['html']), undefined=StrictUndefined)
    site = dict(name='Mona Daylamian', preset=preset, site_url='https://monadaylamian.github.io',
                github='https://github.com/MonaDaylamian', linkedin='https://www.linkedin.com/in/mona-daylamian/', version='0.1.0')
    compass = SimpleNamespace(slug='community-compass', repo=REPO, title='Community Compass',
                              category='Applied AI', period='2026', client='Rotterdam Women in Tech',
                              skills=['Python'], capabilities=['AI orchestration'],
                              summary='Fixture summary', outcomes=['Fixture outcome'])
    other = SimpleNamespace(**{**vars(compass), 'slug':'enterprise-learning', 'repo':None, 'title':'Enterprise E-Learning SaaS', 'client':'Client example', 'period':'2020–2025'})
    orders = SimpleNamespace(**{**vars(other), 'slug':'order-management', 'title':'Order Management Dashboard'})
    nps = SimpleNamespace(**{**vars(other), 'slug':'nps-analytics', 'title':'NPS Analytics'})
    html = env.get_template('home.html').render(site=site, profile=profile, projects=[compass,other,orders,nps],
                url=lambda p: '/'+p, nav=[('','Home'),('news/','News'),('events/','Events')],
                active='', description=profile['intro'], canonical=site['site_url'], title='Home')
    parser = HomeLinks(); parser.feed(html)
    assert ''.join(parser.brand).strip() == 'Mona Daylamian'
    assert '<h1>Solutions that turn complexity into value.</h1>' in html
    # Homepage content regression checks (approved update).
    assert 'A senior software engineer with 10+ years of' in html
    assert 'Applied AI &amp; Intelligent Systems' in html
    assert 'Software Engineering &amp; Architecture' in html
    assert 'Data Engineering &amp; Integration' in html
    assert 'Product Thinking &amp; Technical Ownership' in html
    assert 'Established skills and current focus' in html
    assert 'Established engineering expertise' in html
    assert 'Hands-on applied AI experience' in html
    assert 'Current technical development' not in html
    assert 'Current development focus' not in html
    assert html.index('Community and contribution') < html.index('Established skills and current focus')
    assert 'SOFTWARE ENGINEERING / APPLIED AI ENGINEERING / TECHNICAL OWNERSHIP' in html.upper()
    assert ' / Workflow Automation /' not in html
    assert '<p class="eyebrow">Selected work</p>' in html
    assert 'SELECTED WORK' not in html
    assert 'Applied AI / 2026' not in html
    assert 'id="career-rwit"' in html
    assert 'id="career-beyond-engineering"' in html
    assert '#career-rwit' in parser.links
    assert parser.links.count('#career-beyond-engineering') >= 2
    assert '/projects/nps-analytics/' in parser.links
    assert parser.links.count('/projects/community-compass/') == 3
    assert parser.links.count('/projects/enterprise-learning/') >= 2
    assert profile['intro'] in html and profile['intro_detail'] in html
    assert html.count('class="product-workflow"') == 4
    assert html.count('class="product-workflow-steps"') == 4
    for phase in ('Multi-source Data Ingestion', 'Hybrid Deterministic–LLM Orchestration', 'Evidence-based Insights', 'Multi-tenant Configuration', 'ETL &amp; Rule-based Assignment', 'Learning Lifecycle Orchestration', 'Performance Analytics &amp; Reporting', 'SAP Integration &amp; ETL', 'Data Processing &amp; Business Logic', 'Customer Self-Service', 'Data Integration &amp; ETL', 'Multidimensional Analytics', 'Hierarchical &amp; Interactive Reporting'):
        assert phase in html
    assert 'HOW I BUILD SOLUTIONS' in html and 'workflow-diagram' in html
    assert 'Results in numbers' in html and 'expertise-panel' in html
    assert '<ol class="timeline">' in html and 'career-projects' in html
    assert 'What differentiates my approach' not in html
    assert '35% → 60%' in html and '75% → 92%' in html and '+40%' in html
    assert parser.links.count(REPO) == 2
    assert '/projects/community-compass/' in parser.links
    assert 'https://github.com/MonaDaylamian' in parser.links
    assert 'application/atom+xml' not in html
    assert f'data-preset="{preset}"' in html


def test_shared_project_card_default_unchanged():
    env = Environment(loader=FileSystemLoader(ROOT / 'templates'), autoescape=True, undefined=StrictUndefined)
    p = SimpleNamespace(slug='community-compass', repo=REPO, title='Community Compass', category='AI', period='2026', client='Community', skills=[], capabilities=[], summary='Fixture', outcomes=['Fixture'])
    card = env.get_template('components.html').module.project_card
    assert REPO not in card(p, lambda p: '/'+p)
    assert 'product-workflow' not in card(p, lambda p: '/'+p)
    assert 'AI / 2026' in card(p, lambda p: '/'+p)
    assert 'AI / 2026' not in card(p, lambda p: '/'+p, show_metadata=False)
    assert REPO in card(p, lambda p: '/'+p, show_repo=True)


def test_career_mapping_unique():
    profile = json.loads((ROOT / 'content/profile.json').read_text(encoding='utf-8'))
    ids = [e['id'] for e in profile['experience']]
    slugs = [slug for e in profile['experience'] for slug in e['project_slugs']]
    assert len(set(ids)) == len(ids)
    assert len(set(slugs)) == len(slugs)
    assert {'community-compass', 'enterprise-learning', 'order-management', 'nps-analytics', 'disc-ppa-reporting', 'school-information-lms', 'efqm-business-excellence'} <= set(slugs)
    assert all((ROOT/'content/projects'/f'{slug}.json').is_file() for slug in slugs)
