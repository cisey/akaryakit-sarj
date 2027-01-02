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

# Exact source-row review keys. No nearest-point or rounded-key matching.
# WAT: official operator card 4163372 contradicts source point (~907 m).
# VOLTRUN: mall access point differs (~1079 m); operator point unconfirmed.
ROW_FIELDS=('tur','m','n','il','ic','e','b')
ROW_HOLDS=frozenset({
    ('sarj','WAT','41 Burda AVM','KOCAELİ','İZMİT',40.748607,29.947478),
    ('sarj','VOLTRUN','41 BURDA AVM','KOCAELİ','İZMİT',40.765441,29.940809),
})

def row_key(row):
    return tuple(row.get(k) for k in ROW_FIELDS)

def row_hold(row):
    return row_key(row) in ROW_HOLDS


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
    return sorted({f'{round(round(a,5)*100000)}:{round(round(b,5)*100000)}' for a,b in bad})

def render(root=ROOT):
    data = {t:(root/f'istasyonlar_{t}.json').read_bytes() for t in ('yakit','sarj')}
    records = {t:json.loads(raw) for t,raw in data.items()}
    bad = incele(records['yakit'], records['sarj'])
    hold_keys=[row_key(r) for rows in records.values() for r in rows if row_hold(r)]
    summary = {'groups':len(bad),'records':sum(map(len,bad.values())),
               'multiProvince':sum(len({r['il'] for r in rows})>1 for rows in bad.values())}
    src = {
        'istasyon-konum.js':
            '// konum_inceleme.py ile üretildi; elle değiştirmeyin. Resmî konum doğrulaması değildir.\n'
            '(() => {\n  const key=(a,b)=>a+":"+b;\n'
            '  const tam=new Set('+json.dumps(sorted(bad),separators=(',',':'))+'.map(([a,b])=>key(a,b)));\n'
            '  const rehber=new Set('+json.dumps(sorted({(round(a,5),round(b,5)) for a,b in bad}),separators=(',',':'))+'.map(([a,b])=>key(a,b)));\n'
            '  const satir=new Set('+json.dumps(sorted(set(hold_keys)),separators=(',',':'))+'.map(r=>JSON.stringify(r)));\n'
            '  globalThis.istasyonSatiriIncele=r=>!!r&&satir.has(JSON.stringify([r.tur,r.m,r.n,r.il,r.ic,r.e,r.b]));\n'
            '  globalThis.istasyonKonumuIncele=(a,b,yuvarlanmis=false)=>!Number.isFinite(a)||!Number.isFinite(b)||(yuvarlanmis?rehber:tam).has(key(a,b));\n})();\n',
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
