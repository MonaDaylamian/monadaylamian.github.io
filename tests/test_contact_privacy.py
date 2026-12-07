import pytest
from portfolio.build import build
from portfolio.verify import verify
@pytest.mark.parametrize('preset,base',[('engineering',''),('creative','/portfolio')])
def test_contact_privacy(tmp_path,preset,base):
 out=build(tmp_path/'dist',preset=preset,base=base)
 verify(out,base)
 assert not list(out.rglob('*.pdf'))
 for p in out.rglob('*.html'):
  s=p.read_text();assert 'mona-daylamian-cv.pdf' not in s
  if p.relative_to(out).as_posix() in ('index.html','contact/index.html'):
   assert s.count('https://www.linkedin.com/in/mona-daylamian/') == 1
  else: assert 'linkedin.com/in/' not in s
 assert 'Send me a message' in (out/'contact/index.html').read_text()
 assert 'https://github.com/MonaDaylamian' in (out/'contact/index.html').read_text()
