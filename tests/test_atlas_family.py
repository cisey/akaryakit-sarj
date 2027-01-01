"""Fast local contract checks for the Atlas design family (stdlib only)."""
from pathlib import Path
import re
import unittest
ROOT=Path(__file__).resolve().parents[1]

class AtlasFamilyTests(unittest.TestCase):
    def test_palette_and_focus(self):
        css=(ROOT/'atlas-family.css').read_text(encoding='utf8')
        for token in ('#f4f6f9','#121722','#111827','#f1f5f9','#cbd5e1','#394557','#0369a1','#38bdf8','Segoe UI','min-height:44px','outline:3px'):
            self.assertIn(token,css)
        self.assertIn('html[data-tema="light"]',css)
        self.assertIn('html[data-tema="dark"]',css)

    def test_shared_guide_css_and_cache(self):
        guide=ROOT/'rehberler'/'rehber.css'
        self.assertTrue(guide.read_text(encoding='utf8').startswith('@import url("../atlas-family.css");'))
        self.assertTrue((guide.parent/'../atlas-family.css').resolve().is_file())
        for name in ('index.html','hakkinda.html','istasyonlar.html'):
            self.assertIn('href="./atlas-family.css"',(ROOT/name).read_text(encoding='utf8'))
        for name in ('Sakarya-Sapanca.html','Kocaeli.html','index.html'):
            self.assertIn('href="./rehber.css"',(ROOT/'rehberler'/name).read_text(encoding='utf8'))
        sw=(ROOT/'sw.js').read_text(encoding='utf8')
        self.assertIn("CACHE_PREFIX+'v17'",sw)
        self.assertIn("'atlas-family.css'",sw)
        self.assertIn("'atlas-layout.js'",sw)

    def test_layout_shared_paths_and_narrow_mode(self):
        js=(ROOT/'atlas-layout.js').read_text(encoding='utf8')
        self.assertIn('akaryakit-sarj-layout-v1',js)
        self.assertIn('aria-pressed',js)
        for name in ('index.html','istasyonlar.html','hakkinda.html'):
            self.assertIn('src="./atlas-layout.js"',(ROOT/name).read_text(encoding='utf8'))
        self.assertIn("new URL('../atlas-layout.js'",(ROOT/'rehberler'/'rehber.js').read_text(encoding='utf8'))
        css=(ROOT/'atlas-family.css').read_text(encoding='utf8')
        self.assertIn('@media(max-width:899px)',css)
        self.assertIn('data-atlas-layout="mobile"',css)

    def test_other_atlases_drawer(self):
        index=(ROOT/'index.html').read_text(encoding='utf8')
        drawer=index.split('<section class="drawer-atlases"',1)[1].split('</section>',1)[0]
        self.assertIn('Diğer atlaslar',drawer)
        links=re.findall(r'href="([^"]+)"[^>]+style="--atlas-color:([^"]+)"',drawer)
        self.assertEqual(links,[
            ('https://cisey.github.io/turkiye-atlasi/','#0369a1'),
            ('https://cisey.github.io/gezi/','#16a34a'),
            ('https://cisey.github.io/yemek/','#ea580c'),
            ('https://cisey.github.io/konaklama/','#b45309'),
        ])
        self.assertEqual(drawer.count('rel="noopener noreferrer"'),4)
        css=(ROOT/'atlas-family.css').read_text(encoding='utf8')
        self.assertIn('border-inline-start:4px solid var(--atlas-color)',css)
        self.assertIn('min-height:48px',css)
        guide=(ROOT/'rehberler'/'rehber.js').read_text(encoding='utf8')
        guide_drawer=guide.split('<section class="drawer-atlases"',1)[1].split('</section>',1)[0]
        self.assertEqual(re.findall(r'href="([^"]+)"[^>]+style="--atlas-color:([^"]+)"',guide_drawer),links)
        self.assertIn('<h2 class="nav-brand">Yakıt ve Şarj Atlası</h2>',guide)
        self.assertIn('<h2 class="nav-brand">Yakıt ve Şarj Atlası</h2>',index)
        self.assertNotIn('data-nav-mod=',index.split('<div id="navDrawer"',1)[1].split('</nav>',1)[0])

    def test_type_marker_uses_existing_data(self):
        index=(ROOT/'index.html').read_text(encoding='utf8')
        guide=(ROOT/'rehberler'/'rehber.js').read_text(encoding='utf8')
        self.assertEqual(index.count("x[8]===1?'atlas-row-charge':'atlas-row-fuel'"),3)
        self.assertEqual(guide.count("x.t===1?'atlas-row-charge':'atlas-row-fuel'"),1)

if __name__=='__main__':unittest.main()
