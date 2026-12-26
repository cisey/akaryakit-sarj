#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""İl/ilçe adlarını verilen sözlüğe göre güvenli normalize et.
Konumu başka ilden veya en yakın istasyondan tahmin etmez. Belirsiz kayıtlar
ve ortak konumlar inceleme JSON'una gerekçeleriyle yazılır; kaynak silinmez.
"""
import argparse
import collections
import json
import math
import re
from pathlib import Path

TAKMA={'eyup':'eyupsultan','dogubeyazit':'dogubayazit','s karahisar':'sebinkarahisar',
       'm kemalpasa':'mustafakemalpasa','s kochisar':'sereflikochisar',
       'konyaeregli':'eregli','ondokuzmayis':'ondokuz mayis','mayis':'ondokuz mayis'}

def fold(s):
    s=str(s or '').replace('İ','i').replace('I','i').replace('ı','i').lower()
    return re.sub(r'[^a-z0-9]+',' ',s.translate(str.maketrans('çğöşü','cgosu'))).strip()

def phpmyadmin(path):
    for obj in json.loads(path.read_text(encoding='utf8')):
        if obj.get('type')=='table':return obj['data']
    raise ValueError('İl/ilçe sözlüğü tablosu yok')

def hazirla(rows,iller,ilceler):
    il_resmi={fold(v):v for v in iller.values()}
    sozluk=collections.defaultdict(dict)
    for x in ilceler:
        sozluk[fold(iller[x['il_id']])][fold(x['name'])]=x['name']
    result={'yakit':[],'sarj':[]}
    review=[]
    groups=collections.defaultdict(list)
    networks=collections.defaultdict(list)
    def not_et(i,reason,source,retained):
        review.append({'index':i,'reason':reason,'retained':retained,'record':source})
    for i,source in enumerate(rows):
        x=dict(source)
        if x.get('tur') not in result:
            not_et(i,'gecersiz_tur',source,False);continue
        if any(not isinstance(x.get(k),(int,float)) or isinstance(x.get(k),bool) or not math.isfinite(x[k])
               for k in ('e','b')) or not(-90<=x['e']<=90 and -180<=x['b']<=180):
            not_et(i,'gecersiz_koordinat',source,False);continue
        ilf=fold(x.get('il'))
        if ilf not in il_resmi:
            not_et(i,'il_dogrulanamadi',source,False);continue
        sz=sozluk[ilf]
        k=fold(re.sub(r'\(.*?\)','',str(x.get('ic') or '')))
        # Yalnız sözlükte gerçekten bulunan adayları kabul et. İl adını
        # kaldırırken de tüm kalan dizinin bir ilçe adı olması şart.
        variants=[k]
        if k==ilf: variants.append('merkez')
        if k.startswith(ilf+' '):variants.append(k[len(ilf)+1:])
        if k.endswith(' '+ilf):variants.append(k[:-(len(ilf)+1)])
        # Tam ilçe adı varsa öncelikli; iki olası ilçe eşleştirmesi olursa incele.
        found={sz[key] for v in variants for key in [v,TAKMA.get(v,v)] if key in sz}
        if len(found)!=1:
            not_et(i,'ilce_dogrulanamadi',source,False);continue
        x['il']=il_resmi[ilf];x['ic']=next(iter(found))
        x['n']=re.sub(r'^XXX+\s*-\s*','',str(x.get('n') or ''),flags=re.I).strip()
        if not x['n'] or not isinstance(x.get('m'),str) or not x['m'].strip() or not isinstance(x.get('f'),list):
            not_et(i,'gecersiz_kayit',source,False);continue
        result[x['tur']].append(x)
        groups[(x['e'],x['b'])].append((i,source,x))
        if x['tur']=='sarj':
            networks[(x['m'],round(x['e'],4),round(x['b'],4))].append((i,source,x))
    for items in groups.values():
        if len({(r['il'],r['ic']) for _,_,r in items})>1:
            for i,source,_ in items:not_et(i,'celiskili_il_ilce',source,True)
    for items in networks.values():
        if len(items)>1:
            # Ayrı soketler, güçler ve işletmeler aynı konumu paylaşabilir.
            # Kimlik teyidi olmadığından hiçbiri otomatik silinmez.
            for i,source,_ in items:not_et(i,'ayni_ag_yakin_koordinat',source,True)
    # Son çıktı çiftlerinin sözlüğe ait olduğunu yeniden doğrula.
    for rs in result.values():
        for row in rs:
            assert row['ic'] in sozluk[fold(row['il'])].values()
    return result,review

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('giris','ilce','il','yakit','sarj'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--review',type=Path,required=True)
    args=parser.parse_args()
    sources={args.giris.resolve(),args.ilce.resolve(),args.il.resolve()}
    outputs=[args.yakit.resolve(),args.sarj.resolve(),args.review.resolve()]
    if len(set(outputs))!=3 or sources.intersection(outputs) or any(p.exists() for p in outputs):
        parser.error('Üç farklı yeni çıktı dosyası gerekli; mevcut dosya değiştirilemez.')
    rows=json.loads(args.giris.read_text(encoding='utf8'))
    iller={x['id']:x['name'] for x in phpmyadmin(args.il)}
    result,review=hazirla(rows,iller,phpmyadmin(args.ilce))
    for path,obj in zip(outputs,[result['yakit'],result['sarj'],review]):
        with path.open('x',encoding='utf8',newline='\n') as f:
            json.dump(obj,f,ensure_ascii=False,separators=(',',':'))
    print('Yazılan:',len(result['yakit']),len(result['sarj']),'İnceleme:',len(review))

if __name__=='__main__':
    main()
