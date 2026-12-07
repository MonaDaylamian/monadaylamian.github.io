import re
import pytest
from portfolio.build import build

@pytest.mark.parametrize('preset', ['engineering', 'creative'])
def test_company_context_and_card_outcomes(tmp_path, preset):
    out = build(tmp_path / 'dist', preset=preset)
    home = (out / 'index.html').read_text(encoding='utf-8')
    index = (out / 'projects/index.html').read_text(encoding='utf-8')
    for html in (home, index):
        cards = re.findall(r'<article\b[^>]*\bdata-item\b[^>]*>.*?</article>', html, re.S)
        assert cards
        for card in cards:
            assert 'class="project-company"' in card
            assert 'Career:' not in card
            assert 'CV-reported' not in card
            assert '↘' not in card
    assert 'href="#career-rwit" class="project-company"' in home
    assert 'href="#career-beyond-engineering" class="project-company"' in home
    assert home.count('class="product-workflow"') == 4
    assert '(not unique members)' in home
    detail = (out / 'projects/community-compass/index.html').read_text(encoding='utf-8')
    assert '3,700+ combined platform memberships' in detail and '(not unique users)' not in detail
    css = (out / 'assets/style.css').read_text(encoding='utf-8')
    assert '.project a.project-company:focus-visible' in css
