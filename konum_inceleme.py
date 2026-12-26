#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mevcut iki dosyadaki çelişkileri değiştirmeden inceleme tablosu üretir.
Kullanım: python konum_inceleme.py --check (CI) veya --write (veri güncellemesi).
Coğrafi/işletme doğrulaması değildir. Yalnız tam aynı koordinatta farklı
il/ilçe çifti olan kayıtların yol tarifi kilidini ve veri bütünlük özetini üretir.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def incele(fuel, charge):
    groups = collections.defaultdict(list)
    for row in fuel + charge:
        groups[(row['e'], row['b'])].append(row)
    bad = {point: rows for point, rows in groups.items()
           if len({(r['il'], r['ic']) for r in rows}) > 1}
    return bad

def keys(bad):
    # Rehberler koordinatları 5 basamakta gösterir; tam kaynak ve rehber
    # koordinatlarının ikisini de aynı güvenli anahtar uzayında tut.
    return sorted({f'{round(a*100000)}:{round(b*100000)}' for a,b in bad})

def render(root=ROOT):
    data = {t:(root/f'istasyonlar_{t}.json').read_bytes() for t in ('yakit','sarj')}
    records = {t:json.loads(raw) for t,raw in data.items()}
    bad = incele(records['yakit'], records['sarj'])
    summary = {'groups':len(bad),'records':sum(map(len,bad.values())),
               'multiProvince':sum(len({r['il'] for r in rows})>1 for rows in bad.values())}
    src = {
        'istasyon-konum.js':
            '// konum_inceleme.py ile üretildi; elle değiştirmeyin. Resmî konum doğrulaması değildir.\n'
            '(() => {\n  const anahtarlar=new Set('+json.dumps(keys(bad),separators=(',',':'))+');\n'
            '  globalThis.istasyonKonumuIncele=(a,b)=>!Number.isFinite(a)||!Number.isFinite(b)||anahtarlar.has(Math.round(a*100000)+":"+Math.round(b*100000));\n})();\n',
        'istasyon-veri-ozeti.js':
            '// konum_inceleme.py ile üretildi; veri ve konum inceleme haritası aynı sürüm.\n'
            'globalThis.istasyonVeriOzeti='+json.dumps({t:{'sha256':hashlib.sha256(raw).hexdigest(),'count':len(records[t])} for t,raw in data.items()},separators=(',',':'))+';\n',
    }
    return src,summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--check',action='store_true')
    group.add_argument('--write',action='store_true')
    args=parser.parse_args()
    sources,summary=render()
    for name,body in sources.items():
        path=ROOT/name
        if args.write:
            path.write_text(body,encoding='utf8',newline='\n')
        elif not path.is_file() or path.read_text(encoding='utf8')!=body:
            raise SystemExit(name+' güncel değil; veri inceleme özetini ve risk haritasını birlikte üretin.')
    print(json.dumps(summary,ensure_ascii=False))

if __name__=='__main__':
    main()
