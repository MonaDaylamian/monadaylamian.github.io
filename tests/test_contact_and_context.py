import re
from pathlib import Path
import pytest
from portfolio import build as builder
from portfolio.verify import verify

@pytest.mark.parametrize('preset', ['engineering', 'creative'])
@pytest.mark.parametrize('endpoint', ['', 'https://formspree.io/f/test123'])
def test_contact_context(tmp_path, monkeypatch, preset, endpoint):
    original = builder.read
    monkeypatch.setattr(builder, 'read', lambda p: {'form_endpoint': endpoint} if Path(p) == builder.ROOT/'config/contact.json' else original(p))
    out = builder.build(tmp_path/'dist', preset=preset)
    verify(out)
    home = (out/'index.html').read_text()
    assert home.count('Delivered to: </span>') == 4
    assert home.count('class="product-workflow"') == 4
    assert 'selected-project-sign' in home
    contact = (out/'contact/index.html').read_text()
    links = contact.split('<div class="grid contact-links">', 1)[1].split('</div>', 1)[0]
    assert links.count('<article class="card">') == 2
    assert '<h2>GitHub</h2>' in links and '<h2>LinkedIn</h2>' in links and '<h2>Professional CV</h2>' not in links
    assert 'Download CV (PDF)' not in links
    assert contact.index('<h2>GitHub</h2>') < contact.index('id="message-heading"')
    assert contact.count('<h2>Professional CV</h2>') == 0
    for field in ('name', 'email', 'phone', 'message'):
        assert f'name="{field}"' in contact
    assert 'type="tel"' in contact
    assert ('<fieldset disabled>' in contact) == (not endpoint)
    assert ('form-action https://formspree.io' in contact) == bool(endpoint)
    assert ('action="'+endpoint+'"' in contact) == bool(endpoint) if endpoint else ' action=' not in contact
    assert "form-action 'none'" in home
    assert 'mailto:' not in contact

def test_invalid_endpoint(tmp_path, monkeypatch):
    original = builder.read
    monkeypatch.setattr(builder, 'read', lambda p: {'form_endpoint': 'https://other.example/f/id'} if Path(p) == builder.ROOT/'config/contact.json' else original(p))
    with pytest.raises(ValueError, match='Invalid contact form endpoint'):
        builder.build(tmp_path/'dist')
