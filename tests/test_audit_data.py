# -*- coding: utf-8 -*-
import collections
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from konum_inceleme import render, incele, keys, row_hold, ROW_FIELDS
from temizle_ilce import hazirla

class AuditData(unittest.TestCase):
    def test_data_schema_and_review(self):
        ds={t:json.loads((ROOT/f'istasyonlar_{t}.json').read_text(encoding='utf8')) for t in ('yakit','sarj')}
        self.assertEqual([len(ds[t]) for t in ds],[8461,8536])
        for tur,rows in ds.items():
            for r in rows:
                self.assertEqual(r['tur'],tur)
                self.assertTrue(all(isinstance(r[k],str) and r[k].strip() for k in ('m','n','il','ic')))
                self.assertTrue(36<=r['e']<=43 and 25<=r['b']<=45)
                self.assertIsInstance(r['f'],list)
        outputs,summary=render(ROOT)
        self.assertEqual(summary,{'groups':58,'records':186,'multiProvince':9})
        for name,s in outputs.items():self.assertEqual((ROOT/name).read_text(encoding='utf8'),s)
        risk=set(keys(incele(ds['yakit'],ds['sarj'])))
        self.assertEqual(sum(f"{round(round(r['e'],5)*100000)}:{round(round(r['b'],5)*100000)}" in risk for r in ds['yakit']+ds['sarj']),186)

    def test_python_javascript_review_key_agreement(self):
        rows=[json.loads((ROOT/f'istasyonlar_{t}.json').read_text(encoding='utf8')) for t in ('yakit','sarj')]
        bad=incele(*rows)
        raw=[(r['e'],r['b']) for r in rows[0]+rows[1]]
        rounded=[(round(a,5),round(b,5)) for a,b in raw]
        expected=[i for i,p in enumerate(raw) if p in bad]
        guide_bad={tuple(round(v,5) for v in p) for p in bad}
        expected_guide=[i for i,p in enumerate(rounded) if p in guide_bad]
        js="""require('./istasyon-konum.js');const {raw,guide}=JSON.parse(require('fs').readFileSync(0,'utf8'));const ids=(d,g)=>d.flatMap(([a,b],i)=>globalThis.istasyonKonumuIncele(a,b,g)?[i]:[]);console.log(JSON.stringify([ids(raw,false),ids(guide,true)]));"""
        r=subprocess.run(['node','-e',js],cwd=ROOT,input=json.dumps({'raw':raw,'guide':rounded}).encode('utf8'),capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr.decode(errors='replace'))
        self.assertEqual(json.loads(r.stdout),[expected,expected_guide])
        self.assertEqual(len(expected),186)
        self.assertEqual(len(expected_guide),186)


    def test_exact_source_row_review_only(self):
        rows=[json.loads((ROOT/f'istasyonlar_{t}.json').read_text(encoding='utf8')) for t in ('yakit','sarj')]
        all_rows=rows[0]+rows[1]
        holds=[r for r in all_rows if row_hold(r)]
        self.assertEqual([(r['m'],r['n']) for r in holds],[('VOLTRUN','41 BURDA AVM'),('WAT','41 Burda AVM')])
        others=[r for r in all_rows if (r['e'],r['b'])==(40.765441,29.940809) and not row_hold(r)]
        self.assertEqual(len(others),3)
        for r in holds:
            for field in ROW_FIELDS:
                changed={**r,field: (r[field]+0.000001 if field in ('e','b') else r[field]+'x')}
                self.assertFalse(row_hold(changed))
        js="require('./istasyon-konum.js');const d=JSON.parse(require('fs').readFileSync(0,'utf8')); console.log(JSON.stringify(d.filter(istasyonSatiriIncele).map(r=>r.m)))"
        r=subprocess.run(['node','-e',js],cwd=ROOT,input=json.dumps(all_rows).encode('utf8'),capture_output=True)
        self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout),['VOLTRUN','WAT'])
        for page in ('Kocaeli.html','Kocaeli-Izmit.html'):
            html=(ROOT/'rehberler'/page).read_text(encoding='utf8')
            self.assertEqual(html.count('"h":1'),2)
        html=(ROOT/'rehberler'/'Kocaeli-Izmit.html').read_text(encoding='utf8')
        for item in re.findall(r'<li>.*?</li>',html):
            if '41 Burda' in item or '41 BURDA' in item:
                self.assertNotIn('maps/dir',item)
                self.assertIn('Konum incelemede',item)
        ld=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',html,re.S).group(1))
        targets=[x['item'] for x in ld['itemListElement'] if '41 Burda' in x['item']['name'] or '41 BURDA' in x['item']['name']]
        self.assertEqual(len(targets),2)
        self.assertTrue(all('url' not in x for x in targets))

    def test_no_cross_province_and_sockets_preserved(self):
        a={'tur':'sarj','m':'Test','n':'A','il':'Ankara','ic':'Çankaya','e':39.9,'b':32.8,'f':['ac'],'kw':22}
        b={**a,'f':['dc'],'kw':180}
        c={**a,'tur':'yakit','il':'İzmir','ic':'','m':'OP'}
        d={**c,'ic':'Çankaya'}
        e={**c,'il':'Geçersiz','ic':'Merkez'}
        iller={'1':'Ankara','2':'İzmir'}
        ilceler=[{'il_id':'1','name':'Çankaya'},{'il_id':'2','name':'Konak'}]
        for inp in ([a,b,c,d,e],[b,a,e,d,c]):
            out,review=hazirla(inp,iller,ilceler)
            self.assertEqual(out['yakit'],[])
            self.assertEqual(sorted(r['kw'] for r in out['sarj']),[22,180])
            self.assertEqual({tuple(r['f']) for r in out['sarj']},{('ac',),('dc',)})
            self.assertEqual(sum(not r['retained'] for r in review),3)
            self.assertEqual(sum(r['reason']=='ayni_ag_yakin_koordinat' for r in review),2)
        self.assertEqual(a['ic'],'Çankaya')  # no input mutation

    def test_review_links_not_published(self):
        rows=[json.loads((ROOT/f'istasyonlar_{t}.json').read_text(encoding='utf8')) for t in ('yakit','sarj')]
        risk=set(keys(incele(*rows)))
        n=0
        url_re=re.compile(r'destination=(-?[0-9.]+),(-?[0-9.]+)')
        for path in (ROOT/'rehberler').glob('*.html'):
            s=path.read_text(encoding='utf8')
            if path.name=='index.html':continue
            n+=1
            self.assertIn('../istasyon-konum.js',s)
            for a,b in url_re.findall(s):
                self.assertNotIn(f'{round(float(a)*100000)}:{round(float(b)*100000)}',risk,path.name)
        self.assertEqual(n,981)

    def test_temporary_generation_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            target=Path(td)/'new'
            args=[sys.executable,'-B',str(ROOT/'rehber_uret.py'),'--output-dir',str(target),'--source-date','2026-12-09','--generated-date','2026-12-26']
            r=subprocess.run(args,cwd=ROOT,capture_output=True)
            self.assertEqual(r.returncode,0,r.stderr.decode(errors='replace'))
            gen={p.name for p in (target/'rehberler').glob('*.html')}
            current={p.name for p in (ROOT/'rehberler').glob('*.html')}
            self.assertEqual(gen,current)
            self.assertEqual(len(gen),982)
            for n in gen:
                self.assertEqual((target/'rehberler'/n).read_text(encoding='utf8'),(ROOT/'rehberler'/n).read_text(encoding='utf8'),n)
            for name in ('sitemap.xml','robots.txt','rehberler/dizin.json'):
                self.assertEqual((target/name).read_text(encoding='utf8'),(ROOT/name).read_text(encoding='utf8'))
            r=subprocess.run(args,cwd=ROOT,capture_output=True)
            self.assertNotEqual(r.returncode,0)
            self.assertTrue((target/'rehberler'/'Kocaeli-Derince.html').is_file())

    def test_inline_script_syntax(self):
        with tempfile.TemporaryDirectory() as td:
            for html in ('index.html','istasyonlar.html','hakkinda.html'):
                text=(ROOT/html).read_text(encoding='utf8')
                scripts=re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',text,re.S)
                for i,js in enumerate(scripts):
                    if not js.strip():continue
                    target=Path(td)/f'{html}-{i}.js';target.write_text(js,encoding='utf8')
                    r=subprocess.run(['node','--check',str(target)],capture_output=True)
                    self.assertEqual(r.returncode,0,r.stderr.decode(errors='replace'))
            for file in ('sw.js','rehberler/rehber.js','istasyon-konum.js','istasyon-veri.js','istasyon-veri-ozeti.js'):
                r=subprocess.run(['node','--check',str(ROOT/file)],capture_output=True)
                self.assertEqual(r.returncode,0,r.stderr.decode(errors='replace'))

if __name__=='__main__':unittest.main()
