# -*- coding: utf-8 -*-
import http.server
import hashlib
import json
import os
from pathlib import Path
import re
import threading
import time
import unittest
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
LIB=Path(os.environ.get('FUEL_LEAFLET_DIR','tests/leaflet'))
MAP_FILES={n:LIB/n for n in ('leaflet.js','leaflet.css','leaflet.markercluster.js','MarkerCluster.css','MarkerCluster.Default.css')}

class Handler(http.server.SimpleHTTPRequestHandler):
    old=False
    previous15=False
    broken_charge=False
    broken_fuel=False
    delay_fuel=False
    delay_charge=False
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
    def log_message(self,*a):pass
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()
    def respond(self,content,mime='text/html'):
        self.send_response(200);self.send_header('Content-Type',mime);self.end_headers();self.wfile.write(content)
    def do_GET(self):
        if not self.path.startswith('/akaryakit-sarj/'):
            self.send_error(404);return
        self.path=self.path[len('/akaryakit-sarj'):]
        path=urlparse(self.path).path
        if Handler.previous15 and path in ('/','/index.html','/sw.js'):
            if path=='/sw.js':
                old=(ROOT/'sw.js').read_text(encoding='utf-8').replace("CACHE_PREFIX+'v18'","CACHE_PREFIX+'v15'")
                assert hashlib.sha256(old.encode()).hexdigest()=='de343668fd2d1f4ac5ae44ab013b284d02a7611d2a9c96614d3561e5d23cbb61'
                self.respond(old.encode(),'application/javascript');return
            old=(ROOT/'index.html').read_text(encoding='utf-8')
            # Restore the original v15 behavior before applying historical transforms.
            old=old.replace('x.kw||0,globalThis.istasyonSatiriIncele?.(x)!==false];','x.kw||0];')
            old=old.replace('x[11]===true||globalThis.istasyonKonumuIncele','globalThis.istasyonKonumuIncele')

            old=re.sub(r'// One-time default migration requested explicitly:.*?// End default migration v2\n','',old,flags=re.S)
            old=re.sub(r"if\(S.mod==='kesfet'&&!\$\('kIl'\).value\)\{if\(!\[\.\.\.\$\('kIl'\).options\].*?kesfetYeriKaydet\(\)\}",'',old)
            a=old.index('<div id="navDrawer"');b=old.index('\n<script',a);old=old[:a]+(ROOT/'tests/fixtures/v15-drawer.txt').read_text(encoding='utf-8')+old[b:]
            old=old.replace('<div class="durum" id="durum"','<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px"><a class="pill" href="https://cisey.github.io/" style="text-decoration:none">← Ana sayfa</a><a class="pill" href="./istasyonlar.html" style="text-decoration:none">İstasyon Kartları</a><a class="pill" href="./rehberler/" style="text-decoration:none">📚 İl / İlçe Sayfaları</a></div>\n'+'<div class="durum" id="durum"',1)
            assert hashlib.sha256(old.encode()).hexdigest()=='c1ed0f0b0bed273f87157bc603fd83c8380e7829be1275385be7f644d20f9d68'
            self.respond(old.encode());return
        if Handler.old and path in ('/','/index.html'):
            self.respond(b'<!doctype html><script>navigator.serviceWorker.register("sw.js")</script>');return
        if Handler.old and path=='/sw.js':
            self.respond((ROOT/'tests/fixtures/sw-v11.js').read_bytes(),'application/javascript');return
        if Handler.delay_fuel and path=='/istasyonlar_yakit.json':time.sleep(1)
        if Handler.broken_fuel and path=='/istasyonlar_yakit.json':
            self.respond(b'[]','application/json');return
        if Handler.delay_charge and path=='/istasyonlar_sarj.json':time.sleep(1)
        if Handler.broken_charge and path=='/istasyonlar_sarj.json':
            self.respond(b'[]','application/json');return
        super().do_GET()

class FuelBrowser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
        threading.Thread(target=cls.srv.serve_forever,daemon=True).start()
        cls.url=f'http://127.0.0.1:{cls.srv.server_port}/akaryakit-sarj/'
        cls.pw=sync_playwright().start()
        args={'headless':True,'args':['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1']}
        if os.environ.get('FUEL_CHROME'):args['executable_path']=os.environ['FUEL_CHROME']
        cls.browser=cls.pw.chromium.launch(**args)
    @classmethod
    def tearDownClass(cls):
        cls.browser.close();cls.pw.stop();cls.srv.shutdown();cls.srv.server_close()
    def setUp(self):
        Handler.old=False;Handler.previous15=False;Handler.broken_charge=False;Handler.delay_charge=False;Handler.broken_fuel=False;Handler.delay_fuel=False;self.contexts=[];self.errors=[];self.requests=[]
    def tearDown(self):
        for c in self.contexts:c.close()
        self.assertFalse(self.errors,self.errors)
    def context(self,w=390,h=844,sw=False,leaflet=False,cluster=True,gps=(41,29.2)):
        c=self.browser.new_context(viewport={'width':w,'height':h},has_touch=True,service_workers='allow' if sw else 'block')
        self.contexts.append(c)
        c.add_init_script("""(() => {
          globalThis.gpsCalls={get:0,watch:0};
          const pos={coords:{latitude:G_LAT,longitude:G_LON,heading:null,speed:0}};
          Object.defineProperty(navigator,'geolocation',{configurable:true,value:{
            getCurrentPosition(cb){gpsCalls.get++;cb(pos)},
            watchPosition(cb){gpsCalls.watch++;cb(pos);return 1},
            clearWatch(){}
          }});
        })()""".replace('G_LAT',str(gps[0])).replace('G_LON',str(gps[1])))
        def route(r):
            url=r.request.url
            if url.startswith(self.url):
                r.continue_();return
            if url.startswith('https://nominatim.openstreetmap.org/search'):
                self.requests.append(url)
                q=parse_qs(urlparse(url).query).get('q',[''])[0]
                start=q=='Başlangıç'
                r.fulfill(status=200,content_type='application/json',body=json.dumps([{'lat':'41','lon':'29' if start else '29.4','name':q}]))
                return
            if url.startswith('https://router.project-osrm.org/route/'):
                self.requests.append(url)
                r.fulfill(status=200,content_type='application/json',body=json.dumps({'code':'Ok','routes':[{'geometry':{'coordinates':[[29,41],[29.4,41]]},'duration':1800}]}))
                return
            name=url.rsplit('/',1)[-1]
            if leaflet and url.startswith('https://unpkg.com/') and name in MAP_FILES and (cluster or 'markercluster' not in name):
                member=MAP_FILES[name]
                if not member.is_file():raise RuntimeError('Missing local Leaflet fixture '+str(member))
                r.fulfill(status=200,content_type='text/javascript' if name.endswith('.js') else 'text/css',path=str(member));return
            r.abort()
        c.route(re.compile('.*'),route)
        return c
    def page(self,c,tail=''):
        p=c.new_page();p.on('pageerror',lambda e:self.errors.append(str(e)));p.goto(self.url+tail,wait_until='domcontentloaded');return p
    def ready(self,p,t='yakit'):
        p.wait_for_function("(t)=>typeof HAZIR!=='undefined'&&HAZIR[t]&&veriHazir()",arg=t,timeout=20000)
    def explore(self,p):
        p.locator('#modSeg [data-m=kesfet]').click();p.wait_for_selector('#liste .row')
    def filters(self,p):
        if not p.locator('#filtreKutu').is_visible():p.locator('#filtreBtn').click()
    def sw_ready(self,p):
        p.evaluate('() => navigator.serviceWorker.ready')
        p.wait_for_function('() => !!navigator.serviceWorker.controller',timeout=30000)
    def manual_route(self,p):
        p.locator('#modSeg [data-m=rota]').click()
        p.locator('#rNe').fill('Başlangıç');p.locator('#rNr').fill('Varış');p.locator('#rotaBtn').click()
        p.wait_for_function('()=>!!R.pts',timeout=15000)

    def test_00_other_atlases_drawer(self):
        urls=['https://cisey.github.io/turkiye-atlasi/',
              'https://cisey.github.io/gezi/',
              'https://cisey.github.io/yemek/',
              'https://cisey.github.io/konaklama/']
        colors=['rgb(3, 105, 161)','rgb(22, 163, 74)',
                'rgb(234, 88, 12)','rgb(180, 83, 9)']
        for width in (390,1366):
            for theme in ('light','dark'):
                with self.subTest(width=width,theme=theme):
                    c=self.context(w=width)
                    c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                    p=self.page(c);self.ready(p)
                    p.locator('#openNavBtn').click()
                    self.assertEqual(p.locator('#navDrawer').get_attribute('aria-hidden'),'false')
                    cards=p.locator('.drawer-atlases a')
                    self.assertEqual(cards.count(),4)
                    p.locator('.drawer-atlases h3').wait_for(state='visible')
                    self.assertEqual(cards.evaluate_all('(ls)=>ls.map(a=>a.href)'),urls)
                    self.assertEqual(cards.evaluate_all('(ls)=>ls.map(a=>getComputedStyle(a).borderInlineStartColor)'),colors)
                    for card in cards.all():
                        self.assertTrue(card.is_visible())
                        self.assertGreaterEqual(card.bounding_box()['height'],48)
                    self.assertTrue(p.locator('.nav-primary-link').first.is_visible());self.assertEqual(p.locator('.nav-primary-link').count(),2)
                    self.assertEqual(p.locator('[data-nav-mod]').count(),0)
                    p.keyboard.press('Escape')
                    self.assertEqual(p.locator('#openNavBtn').get_attribute('aria-expanded'),'false')
                    p.close()

    def test_00_guide_atlases_drawer(self):
        want=['https://cisey.github.io/turkiye-atlasi/',
              'https://cisey.github.io/gezi/',
              'https://cisey.github.io/yemek/',
              'https://cisey.github.io/konaklama/']
        for tail in ('rehberler/index.html','rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
            for width in (390,1366):
                for theme in ('light','dark'):
                    with self.subTest(tail=tail,width=width,theme=theme):
                        c=self.context(w=width)
                        c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,tail)
                        p.locator('#openNavBtn').click()
                        p.locator('.drawer-atlases h3').wait_for(state='visible')
                        self.assertEqual(p.locator('.drawer-atlases a').evaluate_all('(ls)=>ls.map(a=>a.href)'),want)
                        self.assertIn('Yakıt ve Şarj Atlası',p.locator('.nav-brand').inner_text())
                        self.assertTrue(p.locator('.nav-primary-link').first.is_visible());self.assertEqual(p.locator('.nav-primary-link').count(),2)
                        self.assertEqual(p.locator('.nav-quick-btn').count(),1)
                        self.assertTrue(all(a.bounding_box()['height']>=48 for a in p.locator('.drawer-atlases a').all()))
                        p.keyboard.press('Escape')
                        self.assertEqual(p.locator('#openNavBtn').get_attribute('aria-expanded'),'false')
                        p.close()

    def test_00_design_audit_targets_theme_and_full_name(self):
        long_name='Aladağ (SİNANPAŞA MAH. AŞAĞI ZAMBIL KÜME EVLERİ)'
        for width in (320,390,1366):
            for theme in ('light','dark'):
                with self.subTest(width=width,theme=theme):
                    c=self.context(w=width)
                    c.add_init_script(f"if(!localStorage.getItem('tema'))localStorage.setItem('tema','{theme}')")
                    p=self.page(c);self.ready(p)
                    palette={'light':'#f4f6f9','dark':'#121722'}
                    expected=palette[theme]
                    self.assertEqual(p.locator('meta[name=theme-color]').get_attribute('content'),expected)
                    self.assertEqual(p.locator('#openNavBtn').bounding_box()['width'],44)
                    p.locator('#openNavBtn').click();p.locator('#closeNavBtn').wait_for(state='visible')
                    self.assertEqual(p.locator('#closeNavBtn').bounding_box()['height'],44)
                    self.assertEqual(p.locator('#closeNavBtn').evaluate('(e)=>e.offsetWidth'),44)
                    self.assertAlmostEqual(p.locator('#closeNavBtn').bounding_box()['width'],44,places=2)
                    p.keyboard.press('Escape')
                    self.explore(p);p.locator('#kIl').select_option(label='Adana')
                    p.locator('#kIlce').select_option(label='Aladağ')
                    p.locator('#kAra').fill('ZAMBIL')
                    p.wait_for_function("(n)=>{const a=[...document.querySelectorAll('#liste .nm')];return a.length===1&&a[0].textContent===n}",arg=long_name,timeout=5000)
                    self.assertTrue(p.locator('#liste .nm').filter(has_text=long_name).is_visible())
                    self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),width)
                    p.locator('#temaBtn').click();other=palette['dark' if theme=='light' else 'light']
                    p.wait_for_function("(v)=>document.querySelector('meta[name=theme-color]').content===v",arg=other,timeout=5000)
                    p.goto(self.url+'rehberler/Gaziantep-Nizip.html',wait_until='domcontentloaded')
                    p.wait_for_function("(v)=>document.querySelector('meta[name=theme-color]').content===v",arg=other,timeout=5000)
                    self.assertEqual(p.locator('#openNavBtn').bounding_box()['width'],44)
                    p.locator('#openNavBtn').click();p.locator('#closeNavBtn').wait_for(state='visible')
                    self.assertEqual(p.locator('#closeNavBtn').evaluate('(e)=>e.offsetWidth'),44)
                    self.assertAlmostEqual(p.locator('#closeNavBtn').bounding_box()['width'],44,places=2)
                    p.keyboard.press('Escape')
                    p.goto(self.url+'hakkinda.html',wait_until='domcontentloaded')
                    p.wait_for_function("(v)=>document.querySelector('meta[name=theme-color]').content===v",arg=other,timeout=5000)
                    p.goto(self.url+'istasyonlar.html',wait_until='domcontentloaded')
                    p.wait_for_function("(v)=>document.querySelector('meta[name=theme-color]').content===v",arg=other,timeout=5000)
                    p.close()

    def test_00_drawer_keyboard_modal_focus(self):
        for tail in ('','rehberler/index.html','rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
            for width in (390,1366):
                for theme in ('light','dark'):
                    with self.subTest(tail=tail,width=width,theme=theme):
                        c=self.context(w=width)
                        c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,tail)
                        p.wait_for_function("!!window.__atlasFuelDrawerModal")
                        p.evaluate("()=>{const e=document.createElement('div');e.id='existing-inert-test';e.inert=true;document.body.append(e)}")
                        p.locator('#openNavBtn').focus()
                        p.keyboard.press('Enter')
                        p.wait_for_function("document.activeElement.id==='closeNavBtn'")
                        self.assertEqual(p.locator('#navDrawer').get_attribute('role'),'dialog')
                        self.assertEqual(p.locator('#navDrawer').get_attribute('aria-modal'),'true')
                        self.assertTrue(p.locator('#openNavBtn').evaluate("e=>!!e.closest('[inert]')"))
                        p.keyboard.press('Tab')
                        self.assertEqual(p.evaluate("document.activeElement.href"),'https://cisey.github.io/turkiye-atlasi/')
                        p.keyboard.press('Shift+Tab')
                        self.assertEqual(p.evaluate("document.activeElement.id"),'closeNavBtn')
                        p.keyboard.press('Shift+Tab')
                        self.assertTrue(p.evaluate("!!document.activeElement.closest('#navDrawer')"))
                        self.assertNotEqual(p.evaluate("document.activeElement.id"),'closeNavBtn')
                        p.keyboard.press('Tab')
                        self.assertEqual(p.evaluate("document.activeElement.id"),'closeNavBtn')
                        p.keyboard.press('Escape')
                        self.assertEqual(p.locator('#navDrawer').get_attribute('aria-hidden'),'true')
                        self.assertEqual(p.evaluate("document.activeElement.id"),'openNavBtn')
                        self.assertFalse(p.locator('#openNavBtn').evaluate("e=>!!e.closest('[inert]')"))
                        self.assertTrue(p.locator('#existing-inert-test').evaluate('e=>e.inert'))
                        p.locator('#openNavBtn').click()
                        p.wait_for_function("document.activeElement.id==='closeNavBtn'")
                        p.locator('#closeNavBtn').click()
                        self.assertEqual(p.evaluate("document.activeElement.id"),'openNavBtn')
                        p.close()

    def test_00_default_gaziantep_explore_and_remembered_city(self):
        for width in (390,1366):
            for theme in ('light','dark'):
                with self.subTest(width=width,theme=theme):
                    c=self.context(w=width,leaflet=True)
                    c.add_init_script(f"if(!localStorage.getItem('tema'))localStorage.setItem('tema','{theme}')")
                    Handler.delay_fuel=True
                    p=self.page(c)
                    self.assertTrue(p.locator('#sonuc').is_visible())
                    self.assertFalse(p.locator('#baslaKart').is_visible())
                    self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep')
                    self.assertEqual(p.locator('#kIlce').input_value(),'')
                    self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0})
                    self.ready(p); Handler.delay_fuel=False
                    p.wait_for_selector('#liste .row')
                    self.assertEqual(p.evaluate('S.mod'),'kesfet')
                    self.assertEqual(p.evaluate('S.tur'),'yakit')
                    self.assertEqual(p.evaluate('S.markalar.size'),0)
                    self.assertEqual(p.locator('#kIl option').count(),82)
                    self.assertEqual(p.evaluate('kesfetHesapla().length'),163)
                    self.assertEqual(p.locator('#liste .row').count(),30)
                    self.assertTrue(p.evaluate("kesfetHesapla().every(o=>o.x[6]==='Gaziantep'&&o.x[8]===0)"))
                    p.locator('#btnHarita').click()
                    count=p.evaluate('kesfetHesapla().filter(o=>!konumSupheli(o.x)).length')
                    p.wait_for_function('(n)=>kume&&kume.getLayers().length===n',arg=count)
                    p.locator('#btnListe').click()
                    p.locator('#kAra').fill('zzzzzzzzzzzzz')
                    p.wait_for_function("document.querySelectorAll('#liste .row').length===0")
                    self.assertIn('Bu aramada istasyon yok.',p.locator('#liste').inner_text())
                    p.locator('#kAra').fill('');p.wait_for_selector('#liste .row')
                    p.locator('#kIl').select_option('Kocaeli');p.locator('#kIlce').select_option('Derince')
                    p.wait_for_selector('#liste .row')
                    n=p.evaluate('kesfetHesapla().length');self.assertGreater(n,0)
                    p.reload(wait_until='domcontentloaded');self.ready(p)
                    self.assertEqual(p.locator('#kIl').input_value(),'Kocaeli')
                    self.assertEqual(p.locator('#kIlce').input_value(),'Derince')
                    self.assertEqual(p.evaluate('kesfetHesapla().length'),n)
                    self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0})
                    p.locator('#kIl').select_option('')
                    p.reload(wait_until='domcontentloaded');self.ready(p)
                    self.assertEqual(p.locator('#kIl').input_value(),'')
                    self.assertEqual(p.evaluate('kesfetHesapla().length'),8461)
                    self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),width)
                    p.close()

    def test_00_default_explore_deep_link_and_initial_error(self):
        c=self.context();c.add_init_script("localStorage.setItem('akaryakit-sarj-defaults-v2','1');localStorage.setItem('akaryakit-sarj-kesfet-yer-v1',JSON.stringify({il:'Gaziantep',ilce:'Nizip'}));localStorage.setItem('akaryakit',JSON.stringify({tur:'sarj'}))")
        p=self.page(c,'#kesfet=Kocaeli');self.ready(p,'sarj')
        self.assertEqual(p.locator('#kIl').input_value(),'Kocaeli')
        self.assertEqual(p.locator('#kIlce').input_value(),'')
        self.assertEqual(p.evaluate('S.tur'),'sarj')
        self.assertTrue(p.evaluate("kesfetHesapla().length>0&&kesfetHesapla().every(o=>o.x[8]===1&&o.x[6]==='Kocaeli')"))
        self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0})
        p.locator('#kIl').select_option('Gaziantep');self.assertFalse('#kesfet=' in p.url)
        p.close()
        c2=self.context();Handler.broken_fuel=True
        p=self.page(c2);p.wait_for_selector('#veriTekrar',timeout=15000)
        self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep')
        self.assertEqual(p.locator('#liste .row').count(),0)
        self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0})
        Handler.broken_fuel=False;p.locator('#veriTekrar').click();self.ready(p)
        self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep')
        self.assertEqual(p.evaluate('kesfetHesapla().length'),163)
        p.close()

    def test_00_separate_station_cards_mobile_and_existing_desktop(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                for path,selector in (('','#liste .row'),('rehberler/Gaziantep.html','#list .row'),('rehberler/Gaziantep-Nizip.html','#list .row'),('istasyonlar.html','.cards .card')):
                    with self.subTest(w=w,theme=theme,path=path):
                        c=self.context(w=w,leaflet=True);c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,path);cards=p.locator(selector);cards.first.wait_for();p.locator('.atlas-layout-switch').wait_for();
                        for mode in ('mobile','desktop'):
                            p.locator(f'.atlas-layout-switch button[data-layout="{mode}"]').click();p.wait_for_function('(m)=>document.documentElement.dataset.atlasLayout===m',arg=mode)
                            p.wait_for_timeout(300)  # existing guide card background transition
                            boxes=[cards.nth(n).bounding_box() for n in range(3)];style=cards.first.evaluate("e=>{let s=getComputedStyle(e),p=getComputedStyle(e.parentElement);return {radius:s.borderRadius,borders:[s.borderTopWidth,s.borderRightWidth,s.borderBottomWidth,s.borderLeftWidth],padding:s.padding,bg:s.backgroundColor,gap:p.gap,outerBorder:p.borderTopWidth,outerOverflow:p.overflow}}")
                            self.assertEqual(style['radius'],'12px');self.assertEqual(style['gap'],'8px');self.assertEqual(style['outerBorder'],'0px');self.assertEqual(style['outerOverflow'],'visible');self.assertEqual(style['bg'],'rgb(255, 255, 255)' if theme=='light' else 'rgb(27, 35, 49)')
                            if path=='istasyonlar.html':self.assertEqual(style['borders'],['1px','1px','1px','1px']);self.assertEqual(style['padding'],'10px' if w==390 else '12px')
                            else:self.assertEqual(style['borders'],['1px','1px','1px','3px']);self.assertEqual(style['padding'],'10px 12px')
                            if w==390 or mode=='mobile':self.assertAlmostEqual(boxes[1]['y']-boxes[0]['y']-boxes[0]['height'],8,delta=.5)
                            else:self.assertAlmostEqual(boxes[1]['x']-boxes[0]['x']-boxes[0]['width'],8,delta=.5)
                            self.assertTrue(cards.first.locator('a[href*="google.com/maps/dir/"]').count()==1);self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),w)
                        if path=='':
                            self.assertEqual(p.evaluate('kesfetHesapla().length'),163);p.locator('#btnHarita').click();p.wait_for_function('()=>!!kume&&kume.getLayers().length>0');p.locator('#btnListe').click();self.assertEqual(p.evaluate('kesfetHesapla().length'),163)
                        elif path.startswith('rehberler/'):
                            p.locator('#tabs [data-tab="__MAP__"]').click();self.assertTrue(p.locator('#map').is_visible());p.locator('#tabs [data-tab=""]').click();self.assertTrue(cards.first.is_visible())
                        c.close();self.contexts.remove(c)

    def test_00_preheader_directory_320_baseline_diagnostic(self):
        # Reconstruct the exact published #16 CSS; all page HTML and JS were unchanged by this PR.
        baseline=(ROOT/'atlas-family.css').read_text(encoding='utf-8').replace('min-height:53px;padding:3px 8px 4px;background:var(--atlas-panel);border:1px solid var(--atlas-line);border-radius:12px;color:var(--atlas-ink)','min-height:53px;padding:4px 8px;background:var(--atlas-panel);border:1px solid var(--atlas-line);border-top:0;border-radius:0;color:var(--atlas-ink)')
        baseline=baseline[:baseline.index('\n/* On the narrowest directory view,')]
        self.assertEqual(hashlib.sha256(baseline.encode()).hexdigest(),'d1d70e7e7046a3a33662291970dd582df47aa6adadd064fc8a04811a3d3e9ef5')
        for theme in ('light','dark'):
            c=self.context(w=320);c.add_init_script(f"localStorage.setItem('tema','{theme}')");c.route('**/atlas-family.css',lambda r:r.fulfill(status=200,content_type='text/css',body=baseline))
            p=self.page(c,'rehberler/');p.locator('.fuel-atlas-header').wait_for();self.assertEqual(p.locator('.fuel-atlas-header').evaluate('e=>getComputedStyle(e).borderRadius'),'0px')
            info=p.evaluate("""()=>({scrollWidth:document.documentElement.scrollWidth,overflows:[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.right>innerWidth+1&&getComputedStyle(e).visibility==='visible'}).slice(0,10).map(e=>[e.className,e.getBoundingClientRect().right,e.textContent.trim().slice(0,50)])})""")
            print('EXACT #16 DIRECTORY BASELINE',theme,info,flush=True);c.close();self.contexts.remove(c)

    def test_00_rounded_header_all_meaningful_pages(self):
        for w in (320,390,1366):
            for theme in ('light','dark'):
                for path in ('','hakkinda.html','istasyonlar.html','rehberler/','rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
                    with self.subTest(w=w,theme=theme,path=path):
                        c=self.context(w=w);c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,path);header=p.locator('.fuel-atlas-header');header.wait_for();s=header.evaluate("e=>{const s=getComputedStyle(e);return [s.borderRadius,s.borderTopWidth,s.borderRightWidth,s.borderBottomWidth,s.borderLeftWidth,s.borderTopColor,s.backgroundColor]}")
                        self.assertEqual(s,['12px','1px','1px','1px','1px','rgb(203, 213, 225)' if theme=='light' else 'rgb(57, 69, 87)','rgb(255, 255, 255)' if theme=='light' else 'rgb(27, 35, 49)'])
                        box=header.bounding_box();self.assertEqual(round(box['x']),24 if w==1366 else 0);self.assertEqual(round(box['y']),16 if w==1366 else 0);self.assertEqual(round(box['width']),1318 if w==1366 else w);self.assertEqual(round(box['height']),58 if w==1366 else 53)
                        m=header.locator('#openNavBtn');b=header.locator('button').last;a=header.locator('.fuel-header-title a');self.assertEqual(round(m.bounding_box()['height']),44);self.assertEqual(round(b.bounding_box()['height']),44);self.assertEqual(round(m.bounding_box()['y']),23 if w==1366 else 4);self.assertEqual(a.evaluate('e=>e.href'),self.url)
                        self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),w);m.click();self.assertEqual(p.locator('#navDrawer').get_attribute('aria-hidden'),'false');p.keyboard.press('Escape');self.assertEqual(p.locator('#navDrawer').get_attribute('aria-hidden'),'true');b.click();self.assertEqual(p.locator('html').get_attribute('data-tema'),'dark' if theme=='light' else 'light')
                        a.click();p.wait_for_url(self.url);p.locator('.fuel-atlas-header').wait_for();self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),w);c.close();self.contexts.remove(c)

    def test_00_header_title_is_home_link_every_page(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                for path in ('','hakkinda.html','istasyonlar.html','rehberler/','rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
                    with self.subTest(w=w,theme=theme,path=path):
                        c=self.context(w=w);c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,path);header=p.locator('.fuel-atlas-header');header.wait_for();title=header.locator('.fuel-header-title');a=title.locator('a');self.assertEqual(a.count(),1);self.assertEqual(a.inner_text(),'Yakıt ve Şarj Atlası');self.assertEqual(a.evaluate('e=>e.href'),self.url)
                        self.assertEqual(a.evaluate("e=>{let s=getComputedStyle(e);return [s.fontSize,s.fontWeight,s.color,s.textDecorationLine]}"),['17px' if w==390 else '21.6px','700','rgb(17, 24, 39)' if theme=='light' else 'rgb(241, 245, 249)','none'])
                        self.assertGreaterEqual(a.bounding_box()['height'],44);self.assertEqual(round(header.bounding_box()['height']),53 if w==390 else 58);self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),w)
                        if path=='':
                            self.ready(p);p.locator('#kIl').select_option('Kocaeli');p.locator('#kIlce').select_option('Derince');p.wait_for_selector('#liste .row')
                        if w==390:a.click()
                        else:a.focus();self.assertTrue(a.evaluate('e=>e===document.activeElement'));p.keyboard.press('Enter')
                        p.wait_for_url(self.url);self.ready(p);p.wait_for_selector('#liste .row');self.assertEqual(p.locator('#kIl').input_value(),'Kocaeli' if path=='' else 'Gaziantep');self.assertEqual(p.locator('#kIlce').input_value(),'Derince' if path=='' else '');self.assertEqual(p.evaluate('S.mod'),'kesfet')
                        self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0});c.close();self.contexts.remove(c)

    def test_00_drawer_exact_turkey_shell(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                for path in ('','hakkinda.html','istasyonlar.html','rehberler/','rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
                    with self.subTest(w=w,theme=theme,path=path):
                        c=self.context(w=w);c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,path);p.locator('.fuel-atlas-header').wait_for();p.locator('#openNavBtn').click();card=p.locator('#navDrawer .drawer-atlases a').first;card.wait_for();p.wait_for_timeout(250)
                        d=p.locator('#navDrawer');panel=d.locator('.nav-drawer-panel');head=d.locator('.nav-drawer-head');title=d.locator('.nav-brand');close=d.locator('#closeNavBtn');body=d.locator('.nav-drawer-body')
                        self.assertAlmostEqual(panel.bounding_box()['width'],335.39 if w==390 else 340,delta=.5);self.assertEqual(panel.evaluate('e=>getComputedStyle(e).padding'),'16px');self.assertEqual(panel.evaluate('e=>getComputedStyle(e).overflowY'),'auto')
                        self.assertEqual(title.inner_text(),'Yakıt ve Şarj Atlası');self.assertEqual(title.evaluate("e=>[getComputedStyle(e).fontSize,getComputedStyle(e).fontWeight]"),['18.4px','700']);self.assertAlmostEqual(title.bounding_box()['x'],16,delta=.5)
                        self.assertAlmostEqual(close.bounding_box()['x'],274.39 if w==390 else 279,delta=.5);self.assertAlmostEqual(close.bounding_box()['y'],16,delta=.5);self.assertEqual(close.inner_text(),'×');self.assertEqual(close.evaluate("e=>{let s=getComputedStyle(e);return [s.borderRadius,s.fontSize,s.backgroundColor,s.color]}"),['11px','24px','rgb(238, 242, 247)' if theme=='light' else 'rgb(35, 46, 62)','rgb(3, 105, 161)' if theme=='light' else 'rgb(56, 189, 248)'])
                        self.assertAlmostEqual(card.bounding_box()['x'],16,delta=.5);self.assertAlmostEqual(card.bounding_box()['y'],119.55,delta=.5);self.assertAlmostEqual(card.bounding_box()['width'],302.39 if w==390 else 307,delta=.5);self.assertEqual(round(card.bounding_box()['height']),48);self.assertEqual(body.evaluate("e=>[getComputedStyle(e).gap,getComputedStyle(e).overflowY]"),['8px','visible'])
                        for a in d.locator('.nav-primary-link,.nav-quick-btn,#kurBtn').all():self.assertEqual(a.evaluate("e=>{let s=getComputedStyle(e);return [s.minHeight,s.borderRadius,s.fontSize,s.fontWeight,s.color]}"),['48px','10px','14.4px','600','rgb(17, 24, 39)' if theme=='light' else 'rgb(241, 245, 249)'])
                        self.assertEqual(d.locator('.drawer-atlases a').first.get_attribute('href'),'https://cisey.github.io/turkiye-atlasi/');self.assertEqual(d.locator('.nav-quick-btn').count(),1);self.assertEqual(d.locator('.nav-quick-btn').inner_text(),'Hakkında');self.assertEqual(d.locator('[data-nav-mod],.nav-section-label').count(),0);self.assertEqual(d.locator('.nav-drawer-body > div:last-child #kurBtn').count(),1);p.keyboard.press('Escape');self.assertEqual(d.get_attribute('aria-hidden'),'true');c.close();self.contexts.remove(c)

    def test_00_directory_header_has_no_redundant_back(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                with self.subTest(w=w,theme=theme):
                    c=self.context(w=w);c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                    p=self.page(c,'rehberler/');p.locator('.fuel-atlas-header').wait_for();self.assertEqual(p.locator('.top-nav').count(),0)
                    self.assertEqual(p.locator('.fuel-atlas-header .fuel-header-title').inner_text(),'Yakıt ve Şarj Atlası');self.assertEqual(p.locator('footer a').filter(has_text='Ana Uygulamaya Dön').count(),1)
                    self.assertTrue(p.locator('footer a').filter(has_text='Ana Uygulamaya Dön').get_attribute('href').endswith('../'))
                    p.locator('#openNavBtn').click();self.assertEqual(p.locator('#navDrawer .drawer-atlases a').count(),4);self.assertEqual(p.locator('#navDrawer .nav-primary-link').count(),2);p.keyboard.press('Escape')
                    p.locator('footer a').filter(has_text='Ana Uygulamaya Dön').click();p.wait_for_url(self.url)
                    p.goto(self.url+'rehberler/Gaziantep.html');p.locator('.fuel-atlas-header').wait_for();self.assertEqual(p.locator('.top-nav a').filter(has_text='Ana Uygulama').count(),1);self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),w)
                    c.close();self.contexts.remove(c)

    def test_00_root_secondary_links_simplified(self):
        c=self.context();p=self.page(c);self.ready(p)
        self.assertEqual(p.locator('.kap a.pill').filter(has_text='Ana sayfa').count(),0)
        self.assertEqual(p.locator('.kap a.pill[href="./istasyonlar.html"],.kap a.pill[href="./rehberler/"]').count(),0)
        p.locator('#openNavBtn').click();drawer=p.locator('#navDrawer')
        links=drawer.locator('.nav-primary-link');self.assertEqual(links.count(),2);self.assertEqual(links.first.get_attribute('href'),'./rehberler/');self.assertEqual(links.nth(1).get_attribute('href'),'./istasyonlar.html');self.assertEqual(drawer.locator('.nav-drawer-body > div:last-child #kurBtn').count(),1)
        links.nth(1).click();p.wait_for_url('**/istasyonlar.html');self.assertTrue(p.locator('a[href="./"]').filter(has_text='Ana sayfaya dön').is_visible());p.locator('a[href="./"]').filter(has_text='Ana sayfaya dön').click();p.wait_for_url(self.url)
        p.locator('#openNavBtn').click();p.locator('#navDrawer .nav-primary-link').first.click();p.wait_for_url('**/rehberler/');p.locator('#openNavBtn').click();self.assertEqual(p.locator('#navDrawer .nav-primary-link').nth(1).get_attribute('href'),'../istasyonlar.html');p.locator('#navDrawer .nav-primary-link').nth(1).click();p.wait_for_url('**/istasyonlar.html')

    def test_00_exact_v15_tab_cache_and_v18_update(self):
        Handler.previous15=True
        c=self.context(sw=True,leaflet=True);c.add_init_script("if(!localStorage.getItem('akaryakit-sarj-defaults-v2')){localStorage.setItem('akaryakit-sarj-kesfet-yer-v1',JSON.stringify({il:'',ilce:''}));localStorage.setItem('akaryakit',JSON.stringify({tur:'hepsi',markalar:[],oz:0}));}")
        p=self.page(c);self.ready(p);self.assertEqual(p.locator('#kIl').input_value(),'');self.assertEqual(p.evaluate('S.tur'),'hepsi');p.wait_for_function("navigator.serviceWorker.controller!==null",timeout=30000)
        self.assertTrue(p.evaluate("caches.keys().then(keys=>keys.includes('akaryakit-sarj-v15'))"));self.assertIsNone(p.evaluate("localStorage.getItem('akaryakit-sarj-defaults-v2')"))
        Handler.previous15=False
        p.evaluate("navigator.serviceWorker.getRegistration().then(r=>r.update())")
        p.wait_for_function("caches.keys().then(keys=>keys.includes('akaryakit-sarj-v18')&&!keys.includes('akaryakit-sarj-v15'))",timeout=30000)
        p.reload(wait_until='domcontentloaded');self.ready(p);p.wait_for_selector('#liste .row');self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep');self.assertEqual(p.evaluate('S.tur'),'yakit');self.assertEqual(p.evaluate('kesfetHesapla().length'),163);self.assertEqual(p.evaluate("localStorage.getItem('akaryakit-sarj-defaults-v2')"),'1')
        self.assertEqual(p.locator('a.pill').filter(has_text='Ana sayfa').count(),0)
        self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0})

    def test_00_legacy_defaults_migration_once(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                for stored in ('hepsi','sarj'):
                    with self.subTest(w=w,theme=theme,stored=stored):
                        c=self.context(w=w);c.add_init_script(f"if(!localStorage.getItem('akaryakit-sarj-defaults-v2')){{localStorage.setItem('tema','{theme}');localStorage.setItem('akaryakit-sarj-kesfet-yer-v1',JSON.stringify({{il:'',ilce:''}}));localStorage.setItem('akaryakit',JSON.stringify({{tur:'{stored}',oz:16,markalar:[],cap:15,agAd:'ZES'}}));localStorage.setItem('unrelated','keep');}}")
                        p=self.page(c);self.ready(p);p.wait_for_selector('#liste .row')
                        self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep');self.assertEqual(p.evaluate('[S.tur,S.oz,S.ag,kesfetHesapla().length]'),['yakit',0,-1,163]);self.assertEqual(p.evaluate("localStorage.getItem('akaryakit-sarj-defaults-v2')"),'1');self.assertEqual(p.evaluate("localStorage.getItem('unrelated')"),'keep')
                        p.locator('#kIl').select_option('');p.reload(wait_until='domcontentloaded');self.ready(p);self.assertEqual(p.locator('#kIl').input_value(),'');self.assertEqual(p.evaluate('kesfetHesapla().length'),8461)
                        p.locator('#filtreBtn').click();p.locator('#temizleBtn').click();p.wait_for_selector('#liste .row');self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep');self.assertEqual(p.evaluate('kesfetHesapla().length'),163)
                        p.locator('#turChips [data-t="hepsi"]').click();self.ready(p);p.reload(wait_until='domcontentloaded');self.ready(p);self.assertEqual(p.evaluate('S.tur'),'hepsi');self.assertEqual(p.evaluate('kesfetHesapla().length'),250)
                        p.locator('#kIl').select_option('Kocaeli');p.locator('#kIlce').select_option('Derince');p.locator('#filtreBtn').click();p.locator('#temizleBtn').click();p.wait_for_selector('#liste .row');self.assertEqual(p.locator('#kIl').input_value(),'Kocaeli');self.assertEqual(p.locator('#kIlce').input_value(),'Derince');self.assertEqual(p.evaluate('S.tur'),'yakit');c.close();self.contexts.remove(c)
        c=self.context();c.add_init_script("if(!localStorage.getItem('akaryakit-sarj-defaults-v2')){localStorage.setItem('akaryakit-sarj-kesfet-yer-v1',JSON.stringify({il:'Kocaeli',ilce:'Derince'}));localStorage.setItem('akaryakit',JSON.stringify({tur:'hepsi'}))}")
        p=self.page(c);self.ready(p);self.assertEqual(p.locator('#kIl').input_value(),'Kocaeli');self.assertEqual(p.locator('#kIlce').input_value(),'Derince');self.assertEqual(p.evaluate('S.tur'),'yakit')

    def test_00_filter_reset_preserves_explore_place(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                with self.subTest(w=w,theme=theme):
                    c=self.context(w=w);c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                    p=self.page(c);self.ready(p);p.wait_for_selector('#liste .row')
                    self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep')
                    self.assertEqual(p.locator('.atlas-filter-reset').count(),0)
                    p.locator('#filtreBtn').click();p.locator('#markaChips [data-b="0"]').click();p.locator('#ozChips [data-o="1"]').click()
                    p.locator('#kAra').fill('zzzzzzzzzz');p.wait_for_selector('#bosTemizle');p.locator('#temizleBtn').click();p.wait_for_selector('#liste .row')
                    self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep');self.assertEqual(p.evaluate('kesfetHesapla().length'),163)
                    self.assertEqual(p.locator('#kAra').input_value(),'');self.assertEqual(p.evaluate('[S.tur,S.oz,S.markalar.size,S.cap,S.ag]'),['yakit',0,0,15,-1])
                    self.assertEqual(p.locator('.atlas-filter-reset').count(),0)
                    p.locator('#kIl').select_option('Kocaeli');p.locator('#kIlce').select_option('Derince');p.wait_for_selector('#liste .row');n=p.evaluate('kesfetHesapla().length')
                    p.locator('#turChips [data-t="sarj"]').click();self.ready(p);p.locator('#ozChips [data-o="16"]').click();p.locator('.atlas-filter-reset').click();p.wait_for_selector('#liste .row')
                    self.assertEqual(p.locator('#kIl').input_value(),'Kocaeli');self.assertEqual(p.locator('#kIlce').input_value(),'Derince');self.assertEqual(p.evaluate('kesfetHesapla().length'),n)
                    p.reload(wait_until='domcontentloaded');self.ready(p);self.assertEqual(p.locator('#kIl').input_value(),'Kocaeli');self.assertEqual(p.locator('#kIlce').input_value(),'Derince');self.assertEqual(p.evaluate('[S.tur,S.oz,S.markalar.size,S.cap,S.ag]'),['yakit',0,0,15,-1]);self.assertEqual(p.evaluate('kesfetHesapla().length'),n)
                    self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0});c.close();self.contexts.remove(c)

    def test_00_footer_standard_install_action(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                for path in ('','hakkinda.html','istasyonlar.html','rehberler/','rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
                    with self.subTest(w=w,theme=theme,path=path):
                        c=self.context(w=w);c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,path);footer=p.locator('footer.fuel-source-footer');footer.wait_for();self.assertEqual(footer.count(),1)
                        self.assertEqual(round(footer.bounding_box()['width']),374 if w==390 else 1318)
                        props=footer.evaluate("e=>{const s=getComputedStyle(e);return [s.fontSize,s.lineHeight,s.padding,s.textAlign]}")
                        self.assertEqual(props,['11.84px','18.944px','14px 0px 4px','center'])
                        accent=footer.locator('.personal-site');self.assertEqual(accent.inner_text(),'Cisey.github.io');self.assertEqual(accent.get_attribute('href'),'https://cisey.github.io/')
                        github=footer.locator('a[href="https://github.com/cisey/akaryakit-sarj"]');self.assertEqual(github.count(),1)
                        self.assertEqual(github.evaluate("e=>getComputedStyle(e).textDecorationLine"),'underline')
                        self.assertNotEqual(github.evaluate('e=>getComputedStyle(e).color'),accent.evaluate('e=>getComputedStyle(e).color'))
                        self.assertEqual(accent.evaluate('e=>getComputedStyle(e).fontWeight'),'600')
                        self.assertEqual(footer.locator('.atlas-layout-switch button').count(),2)
                        self.assertEqual(footer.locator('.atlas-layout-switch button').evaluate_all("es=>es.map(e=>getComputedStyle(e).borderRadius)"),['10px','10px'])
                        self.assertEqual(p.locator('#kurBtn').count(),1);self.assertEqual(p.locator('footer #kurBtn').count(),0)
                        p.locator('#openNavBtn').click();p.locator('#navDrawer .nav-drawer-body > div:last-child #kurBtn').wait_for(state='visible')
                        p.locator('#kurBtn').click();self.assertTrue(p.locator('.fuel-install-message').is_visible())
                        p.keyboard.press('Escape');self.assertEqual(p.locator('#navDrawer').get_attribute('aria-hidden'),'true')
                        self.assertEqual(p.locator('footer a[href="https://project-osrm.org/"]').count(),1)
                        c.close();self.contexts.remove(c)
        c=self.context();p=self.page(c);p.locator('.fuel-source-footer').wait_for();p.evaluate("window.promptCalls=0;var e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{promptCalls++;return Promise.resolve()};e.userChoice=Promise.resolve({outcome:'accepted'});window.dispatchEvent(e)")
        p.locator('#openNavBtn').click();p.locator('#kurBtn').click();self.assertEqual(p.evaluate('promptCalls'),1)
        p.evaluate("window.dispatchEvent(new Event('appinstalled'))");self.assertFalse(p.locator('#kurBtn').is_visible())

    def test_00_shared_header_all_pages(self):
        for w in (390,1366):
            for theme in ('light','dark'):
                for path in ('','hakkinda.html','istasyonlar.html','rehberler/','rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
                    with self.subTest(w=w,theme=theme,path=path):
                        c=self.context(w=w); c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        p=self.page(c,path); header=p.locator('.fuel-atlas-header'); header.wait_for()
                        self.assertEqual(header.count(),1)
                        self.assertEqual(header.locator('.fuel-header-title').inner_text(),'Yakıt ve Şarj Atlası')
                        box=header.bounding_box(); menu=header.locator('#openNavBtn'); theme_btn=header.locator('button').last
                        self.assertEqual(round(box['x']),0 if w==390 else 24)
                        self.assertEqual(round(box['width']),w if w==390 else w-48)
                        self.assertEqual(round(box['y']),0 if w==390 else 16)
                        self.assertEqual(round(menu.bounding_box()['width']),44); self.assertEqual(round(theme_btn.bounding_box()['width']),44)
                        self.assertEqual(theme_btn.inner_text(),'☾' if theme=='light' else '☀')
                        theme_btn.click(); self.assertEqual(p.locator('html').get_attribute('data-tema'),'dark' if theme=='light' else 'light')
                        menu.click(); drawer=p.locator('#navDrawer'); self.assertEqual(drawer.get_attribute('aria-hidden'),'false')
                        self.assertEqual(drawer.locator('.drawer-atlases a').count(),4); self.assertEqual(drawer.locator('.drawer-atlases a').first.get_attribute('href'),'https://cisey.github.io/turkiye-atlasi/')
                        self.assertEqual(drawer.locator('#navGuideSearch,#navGuideList,#navContextLink').count(),0)
                        self.assertNotIn('Tüm Projeler',drawer.inner_text()); self.assertNotIn('Ana Uygulama',drawer.inner_text())
                        p.keyboard.press('Escape'); self.assertEqual(drawer.get_attribute('aria-hidden'),'true'); self.assertTrue(menu.evaluate('(e)=>e===document.activeElement'))
                        self.assertTrue(p.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                        c.close(); self.contexts.remove(c)

    def test_00_guide_action_placement_and_feature_pills(self):
        for tail in ('rehberler/Gaziantep.html','rehberler/Gaziantep-Nizip.html'):
            for width in (390,1366):
                for theme in ('light','dark'):
                    with self.subTest(tail=tail,width=width,theme=theme):
                        c=self.context(w=width,leaflet=True)
                        c.add_init_script(f"localStorage.setItem('tema','{theme}')")
                        c.add_init_script("""window.shareCalls=[];window.waCalls=[];
                            Object.defineProperty(navigator,'share',{configurable:true,value:(v)=>{shareCalls.push(v);return Promise.resolve()}});
                            window.open=(u,t)=>{waCalls.push([u,t]);return null};""")
                        p=self.page(c,tail);p.wait_for_selector('#list .row')
                        if not p.locator('#fdr').evaluate('e=>e.open'):p.locator('#fdr summary').click()
                        self.assertEqual(p.locator('#fdr #btnSifirla').count(),1)
                        self.assertEqual(p.locator('#fdr #btnYakin,#fdr #btnPaylas,#fdr #btnWa').count(),0)
                        self.assertTrue(p.locator('#btnPaylas').evaluate("e=>!!(document.querySelector('#list').compareDocumentPosition(e)&Node.DOCUMENT_POSITION_FOLLOWING)"))
                        self.assertTrue(p.locator('#btnWa').evaluate("e=>!!(document.querySelector('#list').compareDocumentPosition(e)&Node.DOCUMENT_POSITION_FOLLOWING)"))
                        near=p.locator('#btnYakin').bounding_box()
                        mp=p.locator('#tabs [data-tab="__MAP__"]').bounding_box()
                        self.assertAlmostEqual(near['y'],mp['y'],delta=5)
                        self.assertGreaterEqual(near['x'],mp['x']+mp['width']-1)
                        self.assertEqual(p.evaluate('document.documentElement.scrollWidth'),width)
                        self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0})
                        p.locator('#btnYakin').click()
                        self.assertEqual(p.evaluate('gpsCalls.get'),1)
                        self.assertEqual(p.locator('#sirala').input_value(),'yakin')
                        p.locator('#btnPaylas').click()
                        self.assertEqual(p.evaluate('shareCalls.length'),1)
                        self.assertEqual(p.evaluate('shareCalls[0].url'),p.url)
                        p.locator('#btnWa').click()
                        self.assertEqual(p.evaluate('waCalls.length'),1)
                        self.assertTrue(p.evaluate("waCalls[0][0].startsWith('https://wa.me/?text=')"))
                        self.assertIn(p.url,p.evaluate("decodeURIComponent(waCalls[0][0])"))
                        p.locator('#btnSifirla').click()
                        self.assertEqual(p.locator('#sirala').input_value(),'az')
                        labels=p.locator('#ozChecks label.chk')
                        self.assertEqual(labels.count(),6)
                        def visible_bits():
                            return labels.evaluate_all("(els)=>els.filter(e=>!e.classList.contains('hidden')).map(e=>Number(e.querySelector('input').dataset.o))")
                        self.assertEqual(visible_bits(),[1,2,4,8,16,32])
                        # Native label click and keyboard Space remain independent multi-selects.
                        p.locator('#ozChecks label:has(input[data-o="1"])').click()
                        cb=p.locator('#ozChecks input[data-o="2"]');cb.focus();p.keyboard.press('Space')
                        self.assertTrue(cb.is_checked())
                        self.assertTrue(p.locator('#ozChecks input[data-o="1"]').is_checked())
                        self.assertEqual(p.evaluate("new URLSearchParams(location.hash.slice(1)).get('f')"),'3')
                        selected=p.locator('#ozChecks label:has(input[data-o="1"])')
                        brand=p.locator('#chips button[aria-pressed="true"]').first
                        props="(e)=>{let s=getComputedStyle(e);return [s.borderColor,s.backgroundColor,s.color,s.borderRadius,s.fontSize,s.fontWeight]}"
                        self.assertEqual(selected.evaluate(props),brand.evaluate(props))
                        inactive=p.locator('#ozChecks label:has(input[data-o="4"])')
                        brand_off=p.locator('#chips button[aria-pressed="false"]').first
                        self.assertEqual(inactive.evaluate(props),brand_off.evaluate(props))
                        self.assertEqual(cb.evaluate("e=>getComputedStyle(e).opacity"),'0')
                        self.assertTrue(p.locator('#ozChecks label:has(input[data-o="2"])').evaluate("e=>getComputedStyle(e).outlineStyle==='solid'"))
                        p.locator('#tabs [data-tab="yakit"]').click()
                        self.assertEqual(visible_bits(),[1,2,4,8])
                        self.assertTrue(p.locator('#ozChecks input[data-o="1"]').is_checked())
                        self.assertTrue(p.locator('#ozChecks input[data-o="2"]').is_checked())
                        p.locator('#tabs [data-tab="sarj"]').click()
                        self.assertEqual(visible_bits(),[2,16,32])
                        self.assertFalse(p.locator('#ozChecks input[data-o="1"]').is_checked())
                        p.locator('#ozChecks label:has(input[data-o="16"])').click()
                        p.locator('#ozChecks label:has(input[data-o="32"])').click()
                        self.assertTrue(p.locator('#ozChecks input[data-o="16"]').is_checked())
                        self.assertTrue(p.locator('#ozChecks input[data-o="32"]').is_checked())
                        self.assertEqual(p.evaluate("new URLSearchParams(location.hash.slice(1)).get('f')"),'50')
                        p.locator('#tabs [data-tab=""]').click()
                        self.assertEqual(visible_bits(),[1,2,4,8,16,32])
                        self.assertTrue(p.locator('#ozChecks input[data-o="16"]').is_checked())
                        p.locator('#btnSifirla').click()
                        self.assertEqual(p.locator('#ozChecks input:checked').count(),0)
                        self.assertEqual(p.locator('#ozChecks label.checked').count(),0)
                        p.close()

    def test_01_route_privacy(self):
        c=self.context();p=self.page(c);self.ready(p);p.locator('#modSeg [data-m=rota]').click()
        self.assertEqual(self.requests,[])
        p.locator('#rNr').fill('Varış');p.locator('#rotaBtn').click()
        self.assertIn('Başlangıç yerini',p.locator('#rotaBilgi').inner_text())
        self.assertEqual(self.requests,[])
        p.locator('#rNe').fill('Başlangıç');p.locator('#rotaBtn').click()
        p.wait_for_function('()=>!!R.pts')
        self.assertEqual(len(self.requests),3)
        self.assertIn('/29,41;29.4,41?',self.requests[-1]);self.assertEqual(p.evaluate('gpsCalls'),{'get':0,'watch':0})
        p.locator('#rKonum').check();p.locator('#rotaBtn').click()
        p.wait_for_function('()=>!!R.pts')
        self.assertIn('/29.2,41;29.4,41?',self.requests[-1]);self.assertEqual(p.evaluate('gpsCalls.get'),1)
        self.assertTrue(p.locator('#rNe').is_disabled())

    def test_02_conflicting_coordinates(self):
        c=self.context();p=self.page(c);self.ready(p);self.explore(p)
        p.locator('#kIl').select_option('Ordu');p.locator('#kIlce').select_option('Korgan')
        bad=p.locator('#liste .row').filter(has=p.locator('.atlas-konum-uyari'))
        self.assertGreater(bad.count(),0)
        self.assertEqual(bad.locator('a.git').count(),0)
        self.assertEqual(p.evaluate('konumSupheli(D.find(x=>x[2]===40.132341&&x[3]===39.432565))'),True)
        guide=self.page(c,'rehberler/Ordu-Korgan.html')
        guide.wait_for_selector('#list .row');self.assertGreater(guide.locator('#list .atlas-konum-uyari').count(),0)
        self.assertEqual(guide.locator('#list .row').filter(has=guide.locator('.atlas-konum-uyari')).locator('a.git').count(),0)
        cards=self.page(c,'istasyonlar.html?city=ORDU&district=KORGAN')
        cards.wait_for_selector('.card');self.assertGreater(cards.locator('.card .atlas-konum-uyari').count(),0)
        self.assertEqual(cards.locator('.card').filter(has=cards.locator('.atlas-konum-uyari')).locator('a').count(),0)


    def test_02b_exact_41burda_hold(self):
        for width in (390,1366):
            for theme in ('light','dark'):
                c=self.context(w=width,leaflet=True,cluster=False,gps=(40.765441,29.940809))
                c.add_init_script("localStorage.setItem('tema',"+json.dumps(theme)+")")
                p=self.page(c);self.ready(p);self.explore(p)
                self.filters(p);p.locator('#turChips [data-t=sarj]').click();self.ready(p,'sarj')
                p.locator('#kIl').select_option('Kocaeli');p.locator('#kIlce').select_option('Izmit' if 'Izmit' in p.locator('#kIlce option').all_text_contents() else 'İzmit')
                p.locator('#kAra').fill('41 Burda')
                p.wait_for_function("()=>kesfetHesapla().filter(o=>o.x[11]).length===2")
                p.wait_for_function("()=>document.querySelectorAll('#liste .atlas-konum-uyari').length===2")
                held=p.locator('#liste .row').filter(has=p.locator('.atlas-konum-uyari'))
                self.assertEqual(held.count(),2)
                self.assertEqual(held.locator('a.git').count(),0)
                self.assertEqual(p.evaluate("D.filter(x=>x[2]===40.765441&&x[3]===29.940809).filter(konumSupheli).length"),1)
                self.assertEqual(p.evaluate("D.filter(x=>x[2]===40.765441&&x[3]===29.940809).filter(x=>!konumSupheli(x)).length"),3)
                p.locator('#btnHarita').click()
                self.assertEqual(p.evaluate("kume.getLayers().length"),p.evaluate("kesfetHesapla().filter(o=>!konumSupheli(o.x)).length"))
                nearby=p.evaluate("()=>{S.konum={lat:40.765441,lon:29.940809};S.cap=3;S.mod='yakin';return hesapla().filter(o=>o.x[2]===40.765441&&o.x[3]===29.940809).length}")
                self.assertEqual(nearby,3)
                route=p.evaluate("()=>{R.pts=[[40.74,29.94],[40.78,29.95]];R.cum=[0,km(40.74,29.94,40.78,29.95)];R.koridor=3;R.imza='';rotaHesapla();return [R.liste.filter(o=>o.x[11]).length,R.liste.filter(o=>o.x[2]===40.765441&&o.x[3]===29.940809).length]}")
                self.assertEqual(route,[0,3])
                guide=self.page(c,'rehberler/Kocaeli-Izmit.html')
                guide.wait_for_selector('#list .row')
                held=guide.locator('#list .row').filter(has_text=re.compile('41 burda',re.I)).filter(has=guide.locator('.atlas-konum-uyari'))
                self.assertEqual(held.count(),2)
                self.assertEqual(held.locator('a.git').count(),0)
                cards=self.page(c,'istasyonlar.html?q=41%20Burda')
                cards.wait_for_selector('.card')
                held=cards.locator('.card').filter(has=cards.locator('.atlas-konum-uyari'))
                self.assertEqual(held.count(),2)
                self.assertEqual(held.locator('a').count(),0)

    def test_03_return_to_route_recalculates(self):
        c=self.context();p=self.page(c);self.ready(p);self.manual_route(p)
        before=p.evaluate('R.liste.length');self.assertGreater(before,21)
        p.locator('#modSeg [data-m=kesfet]').click();self.filters(p);p.locator('#markaChips [data-b="0"]').click()
        p.locator('#modSeg [data-m=rota]').click()
        self.assertTrue(p.evaluate('R.liste.length>0&&R.liste.every(o=>o.x[0]===0)'))
        count=p.evaluate('R.liste.length');self.assertLess(count,before)
        p.locator('#modSeg [data-m=kesfet]').click()
        p.locator('#markaChips [data-b="1"]').click()
        p.locator('#modSeg [data-m=rota]').click()
        self.assertTrue(p.evaluate('R.liste.every(o=>[0,1].includes(o.x[0]))'))
        self.assertGreater(p.evaluate('R.liste.length'),count)

    def test_04_offline_charge_failure_has_no_old_cards_and_retry(self):
        c=self.context(sw=True);p=self.page(c);self.ready(p);self.sw_ready(p);self.explore(p)
        self.filters(p);self.assertGreater(p.locator('.atlas-row-fuel').count(),0)
        c.set_offline(True);p.locator('#turChips [data-t=sarj]').click()
        p.wait_for_selector('#veriTekrar',timeout=15000)
        self.assertEqual(p.locator('#liste .row').count(),0);self.assertFalse(p.evaluate('HAZIR.sarj'))
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('akaryakit')).tur"),'yakit')
        c.set_offline(False);p.locator('#veriTekrar').click();self.ready(p,'sarj')
        self.assertEqual(p.locator('#liste .atlas-row-fuel').count(),0)
        self.assertGreater(p.locator('#liste .atlas-row-charge').count(),0)
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('akaryakit')).tur"),'sarj')

    def test_05_real_v11_worker_migration_and_bad_network(self):
        Handler.old=True;c=self.context(sw=True);p=self.page(c);self.sw_ready(p)
        self.assertEqual(p.evaluate("(async()=>{const r=await fetch('istasyonlar_sarj.json');return (await r.json()).length})()"),8536)
        p.evaluate("localStorage.setItem('akaryakit-sarj-defaults-v2','1');localStorage.setItem('akaryakit',JSON.stringify({tur:'sarj'}))")
        self.assertTrue(p.evaluate("async()=>!!(await(await caches.open('akaryakit-sarj-v11')).match(new URL('istasyonlar_sarj.json',location.href).href))"))
        Handler.old=False
        p.evaluate("async()=>{const r=await navigator.serviceWorker.ready;await r.update()}")
        for _ in range(300):
            cache_keys=p.evaluate('caches.keys()')
            if 'akaryakit-sarj-v18' in cache_keys and 'akaryakit-sarj-v11' not in cache_keys:break
            p.wait_for_timeout(100)
        else:self.fail('New worker did not activate: '+str(cache_keys))
        self.assertTrue(p.evaluate("async()=>!!(await(await caches.open('akaryakit-sarj-data-v1')).match(new URL('istasyonlar_sarj.json',location.href).href))"))
        c.set_offline(True);p.reload(wait_until='domcontentloaded');self.ready(p,'sarj')
        self.assertEqual(p.evaluate('D.length'),8536)
        c.set_offline(False);Handler.broken_charge=True;p.reload(wait_until='domcontentloaded');self.ready(p,'sarj')
        self.assertEqual(p.evaluate('D.length'),8536) # invalid network response never overwrites last verified copy

    def test_05b_first_open_remembered_charge_and_rapid_selection(self):
        c=self.context(sw=True)
        c.add_init_script("localStorage.setItem('akaryakit-sarj-defaults-v2','1');if(!localStorage.getItem('akaryakit'))localStorage.setItem('akaryakit',JSON.stringify({tur:'sarj'}))")
        p=self.page(c);self.ready(p,'sarj');self.sw_ready(p)
        self.assertTrue(p.evaluate("async()=>!!(await(await caches.open('akaryakit-sarj-data-v1')).match(new URL('istasyonlar_sarj.json',location.href).href))"))
        c.set_offline(True);p.reload(wait_until='domcontentloaded');self.ready(p,'sarj')
        self.assertEqual(p.evaluate('D.length'),8536)
        c2=self.context();p=self.page(c2);self.ready(p);self.explore(p);self.filters(p)
        Handler.delay_charge=True
        p.locator('#turChips [data-t=sarj]').click()
        p.locator('#turChips [data-t=yakit]').click()
        p.wait_for_function('()=>HAZIR.sarj')
        self.assertTrue(p.locator('#turChips [data-t=yakit]').evaluate("e=>e.classList.contains('on')"))
        self.assertEqual(p.locator('#liste .atlas-row-charge').count(),0)
        self.assertGreater(p.locator('#liste .atlas-row-fuel').count(),0)
        self.assertEqual(p.evaluate("JSON.parse(localStorage.getItem('akaryakit')).tur"),'yakit')

    def test_06_cached_root_query_and_helper(self):
        c=self.context(sw=True);p=self.page(c);self.ready(p);self.sw_ready(p)
        p.goto(self.url+'rehberler/Kocaeli-Derince.html');p.wait_for_selector('#list .row')
        c.set_offline(True)
        p.goto(self.url+'?mod=konum')
        p.wait_for_url(self.url+'?mod=konum')
        p.wait_for_load_state('domcontentloaded')
        p.wait_for_function("()=>location.search==='?mod=konum'&&typeof HAZIR!=='undefined'&&HAZIR.yakit&&!!S.konum")
        self.assertEqual(p.evaluate('typeof globalThis.istasyonGoogleProfili'),'function')
        self.assertFalse(p.evaluate("location.href.includes('offline')"))

    def test_08_mix_filters_and_restore(self):
        c=self.context();p=self.page(c);self.ready(p);self.explore(p);p.locator('#kIl').select_option('');self.filters(p)
        p.locator('#turChips [data-t=hepsi]').click();self.ready(p,'sarj')
        p.locator('#markaChips [data-b="0"]').click()
        zes=p.evaluate("BR.findIndex((b,i)=>i>=FN&&b[0].toLowerCase()==='zes')")
        self.assertGreaterEqual(zes,10);p.locator('#agSel').select_option(str(zes))
        result=p.evaluate("()=>{const l=kesfetHesapla();return [l.filter(o=>o.x[8]===0).length,l.filter(o=>o.x[8]===1).length,l.every(o=>o.x[8]===0?o.x[0]===0:o.x[0]===S.ag)]}")
        self.assertGreater(result[0],0);self.assertGreater(result[1],0);self.assertTrue(result[2])
        p.reload(wait_until='domcontentloaded');self.ready(p,'sarj');self.explore(p);self.filters(p)
        self.assertEqual(p.evaluate('S.tur'),'hepsi');self.assertEqual(p.evaluate('BR[S.ag][0].toLowerCase()'),'zes')
        self.assertTrue(p.evaluate('S.markalar.has(0)'))
        p.locator('#aktifFiltreler button').filter(has_text='Opet').click()
        self.assertFalse(p.evaluate('S.markalar.has(0)'))
        self.assertEqual(p.evaluate('S.tur'),'hepsi')
        p.locator('#aktifFiltreler .atlas-filter-reset').click()
        self.ready(p)
        self.assertEqual(p.evaluate('S.tur'),'yakit')
        self.assertEqual(p.locator('#kIl').input_value(),'Gaziantep');self.assertEqual(p.locator('#aktifFiltreler .atlas-filter-reset').count(),0)
        cards=self.page(c,'istasyonlar.html?city=ORDU&district=KORGAN')
        cards.wait_for_selector('.card')
        cards.locator('#activeFilters button').filter(has_text='KORGAN').click()
        self.assertEqual(cards.locator('#district').input_value(),'')
        self.assertEqual(cards.locator('#city').input_value(),'ORDU')
        cards.locator('#reset').click()
        self.assertFalse(cards.locator('#activeFilters').is_visible())

    def test_09_sparse_route_progress_and_crossing(self):
        c=self.context();p=self.page(c);self.ready(p);self.manual_route(p)
        d=p.evaluate("()=>{S.konum={lat:41,lon:29.2};return kullaniciAlong()}")
        self.assertTrue(16<d<18,d)
        d=p.evaluate("()=>{S.konum={lat:41.1,lon:29.2};return kullaniciAlong()}")
        self.assertIsNone(d)
        ans=p.evaluate("""()=>{R.pts=[[41,29],[41,29.4],[41,29]];R.cum=[0,33.57,67.14];S.konum={lat:41,lon:29.2};return kullaniciAlong()}""")
        self.assertTrue(16<ans<18,ans)

    def test_10_guide_map_dependency_missing(self):
        c=self.context();p=self.page(c,'rehberler/Kocaeli-Derince.html')
        p.wait_for_selector('#list .row');before=p.locator('#list .row').count()
        p.locator('#tabs [data-tab="__MAP__"]').click()
        self.assertEqual(p.locator('#list .row').count(),before);self.assertTrue(p.locator('#list').is_visible())
        self.assertIn('Harita yüklenemedi',p.locator('.sarj-not[role=status]').inner_text())

    def test_11_unlimited_map_markers(self):
        c=self.context(w=1366,h=768,leaflet=True,cluster=False);p=self.page(c);self.ready(p);self.explore(p);p.locator('#kIl').select_option('')
        p.locator('#btnHarita').click()
        p.wait_for_function('()=>!!kume&&kume.getLayers().length>400')
        self.assertEqual(p.evaluate('kume.getLayers().length'),p.evaluate('kesfetHesapla().filter(o=>!konumSupheli(o.x)).length'))
        p.locator('#btnListe').click();p.locator('#modSeg [data-m=yakin]').click();p.locator('#altKonumBtn').click()
        self.filters(p);p.locator('#turChips [data-t=hepsi]').click();self.ready(p,'sarj');p.locator('#btnHarita').click()
        count=p.evaluate('hesapla().length');self.assertGreater(count,150)
        self.assertEqual(p.evaluate('kat.getLayers().length'),count)
        self.assertIn('Haritada',p.locator('#durum').inner_text())
        for limit in (149,150,151):
            p.evaluate("n=>{const row=D.find(x=>x[8]===0&&!konumSupheli(x));D=Array.from({length:n},(_,i)=>{const r=[...row];r[2]=41;r[3]=29.20001+i*0.00001;return r});S.konum={lat:41,lon:29.2};ciz()}",limit)
            self.assertEqual(p.evaluate('kat.getLayers().length'),limit)
        # Add a long, synthetic route (no live route lookup); count layers incl one polyline.
        p.locator('#modSeg [data-m=rota]').click()
        for limit in (299,300,301):
            p.evaluate("""n=>{const row=D.find(x=>x[8]===0&&!konumSupheli(x));D=Array.from({length:n},(_,i)=>{const r=[...row];r[2]=39;r[3]=27.001+i*0.001;return r});R.pts=[[39,27],[39,28]];R.cum=[0,km(39,27,39,28)];R.toplam=R.cum[1];R.sure=600;R.imza='';R.koridor=3;S.konum=null;ciz()}""",limit)
            self.assertEqual(p.evaluate('R.liste.length'),limit)
            self.assertEqual(p.evaluate('kat.getLayers().length-1'),limit)

    def test_11b_actual_cluster_full_data(self):
        c=self.context(w=1366,h=768,leaflet=True,cluster=True);p=self.page(c);self.ready(p);self.explore(p);p.locator('#kIl').select_option('')
        p.locator('#btnHarita').click()
        expected=p.evaluate("kesfetHesapla().filter(o=>!konumSupheli(o.x)).length")
        p.wait_for_function("(n)=>typeof L.markerClusterGroup==='function'&&kume&&kume.getLayers().length===n",arg=expected,timeout=30000)
        self.assertGreater(expected,8000)
        self.assertGreater(p.locator('.leaflet-marker-icon').count(),0)

    def test_13_unsupported_rating_param(self):
        c=self.context();p=self.page(c,'istasyonlar.html?rating=4.5&sort=rating')
        p.wait_for_selector('.card')
        self.assertIn('16.997',p.locator('#count').inner_text())
        self.assertNotIn('rating=',p.url)
        self.assertEqual(p.locator('#sort').input_value(),'name')

    def test_layout_matrix(self):
        for w,h in [(320,800),(390,844),(1366,768),(844,390)]:
            with self.subTest(w=w,h=h):
                c=self.context(w,h);p=self.page(c);self.ready(p);self.explore(p)
                for page in (p,self.page(c,'istasyonlar.html'),self.page(c,'rehberler/Kocaeli-Derince.html')):
                    page.wait_for_selector('.row,.card')
                    self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))
                    page.locator('#temaBtn,#atlasTemaBtn').first.click()
                    self.assertTrue(page.evaluate('document.documentElement.scrollWidth<=innerWidth'))

if __name__=='__main__':unittest.main()
