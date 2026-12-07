import contextlib
import functools
import os
import shutil
import threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import pytest
from playwright.sync_api import sync_playwright
from portfolio.build import build

@pytest.mark.parametrize('preset',['engineering','creative'])
def test_browser(tmp_path,preset):
    out=build(tmp_path/'dist',preset=preset)
    server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(out)))
    t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
    try:
        with sync_playwright() as pw:
            executable=os.getenv('CHROMIUM_PATH') or shutil.which('chromium')
            browser=pw.chromium.launch(executable_path=executable,headless=True,args=['--no-sandbox'] if executable else [])
            page=browser.new_page(viewport={'width':1440,'height':900}); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
            base=f'http://127.0.0.1:{server.server_port}'
            for path in ('/', '/projects/', '/projects/community-compass/', '/projects/enterprise-learning/', '/projects/order-management/', '/projects/nps-analytics/', '/news/', '/events/', '/contact/'):
                assert page.goto(base+path).status==200
                assert page.locator('h1').count()==1
                assert page.locator('main').count()==1
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.goto(base+'/projects/'); page.get_by_label('Technology').select_option('Python'); assert page.locator('[data-item]:visible').count()==1
            page.get_by_role('button',name='Reset').click(); assert page.locator('[data-item]:visible').count()==page.locator('[data-item]').count()
            page.get_by_label('Search').fill('zzzz'); assert page.locator('[data-no-results]').is_visible()
            page.get_by_label('Appearance').select_option('dark'); assert page.locator('html').get_attribute('data-mode')=='dark'
            page.reload(); assert page.locator('html').get_attribute('data-mode')=='dark'
            page.get_by_label('Appearance').select_option('light'); assert page.locator('html').get_attribute('data-mode')=='light'
            page.get_by_label('Appearance').select_option('system');page.emulate_media(color_scheme='dark'); assert page.evaluate("getComputedStyle(document.documentElement).colorScheme")=='dark'
            page.set_viewport_size({'width':375,'height':812});page.goto(base+'/'); assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.get_by_role('button',name='Menu').click(); assert page.get_by_role('navigation').is_visible(); page.keyboard.press('Escape');assert not page.get_by_role('navigation').is_visible()
            page.get_by_role('button',name='Menu').click();page.get_by_role('link',name='News',exact=True).click(); assert page.get_by_role('heading',name='News',exact=True).is_visible()
            assert not errors
            browser.close()
    finally:server.shutdown();server.server_close();t.join()
