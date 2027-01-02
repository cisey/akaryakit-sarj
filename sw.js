// Yakıt ve Şarj Atlası — çevrimdışı önbellek
importScripts('istasyon-veri-ozeti.js','istasyon-veri.js');
const CACHE_PREFIX='akaryakit-sarj-';
const V=CACHE_PREFIX+'v18';
const DATA=CACHE_PREFIX+'data-v1';
const SCOPE=new URL(self.registration.scope);
const KABUK=['./','index.html','hakkinda.html','atlas-family.css','atlas-layout.js',
  'istasyon-google.js','istasyon-konum.js','istasyon-veri-ozeti.js','istasyon-veri.js',
  'manifest.webmanifest','icon-192.png','icon-512.png','istasyonlar.html','rehberler/rehber.js','rehberler/rehber.css'];
const DIS=['https://unpkg.com/leaflet@1.9.4/dist/leaflet.js','https://unpkg.com/leaflet@1.9.4/dist/leaflet.css','https://unpkg.com/leaflet.markercluster@1.5.3/dist/leaflet.markercluster.js','https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.css','https://unpkg.com/leaflet.markercluster@1.5.3/dist/MarkerCluster.Default.css'];
const veriURL=t=>new URL('istasyonlar_'+t+'.json',SCOPE).href;
const turu=u=>['yakit','sarj'].find(t=>u.href===veriURL(t));
const cevrimdisi=()=>new Response('Çevrimdışı veya veri henüz doğrulanmadı',{status:503});
async function dogrulanmis(c,t){
  const r=await c.match(veriURL(t));
  return await istasyonYanitiGecerli(r,t)?r:null;
}
async function oncekiVeri(){
  const target=await caches.open(DATA);
  const oncekiler=(await caches.keys()).filter(n=>n.startsWith(CACHE_PREFIX)&&n!==V&&n!==DATA);
  // Var olan doğru kopyayı bırak. Yalnız aynı veri sürümünün doğrulanmış
  // baytlarını taşı; başarısız taşımada eski önbelleği silme.
  for(const t of ['yakit','sarj']){
    if(await dogrulanmis(target,t))continue;
    for(const ad of oncekiler){
      const r=await dogrulanmis(await caches.open(ad),t);
      if(r){await target.put(veriURL(t),r);break}
    }
  }
  return oncekiler;
}
async function veriGetir(t){
  const c=await caches.open(DATA);
  let y=null;
  try{
    y=await fetch(veriURL(t),{cache:'no-cache'});
    if(await istasyonYanitiGecerli(y,t)){
      // Depolama kotası dolu olsa da çevrimiçi doğrulanmış sonuç kullanılabilir.
      await c.put(veriURL(t),y.clone()).catch(()=>{});return y;
    }
  }catch(e){}
  return await dogrulanmis(c,t)||cevrimdisi();
}
self.addEventListener('install',e=>{
  e.waitUntil((async()=>{
    await oncekiVeri();
    const c=await caches.open(V);
    await Promise.all([c.addAll(KABUK),...DIS.map(u=>c.add(u).catch(()=>{}))]);
    // Varsayılan yakıtı hazırla. Şarjı hiç kullanmayanlar için ağ isteği yok.
    const y=await veriGetir('yakit');
    if(!y.ok)throw new Error('Yakıt verisi hazırlanamadı');
    await self.skipWaiting();
  })());
});
self.addEventListener('activate',e=>{
  e.waitUntil((async()=>{
    let eski=[];
    try{eski=await oncekiVeri();}catch(e){/* taşıma başarısız: eski kopyaları koru */}
    // Başarılı depolama doğrulamasından sonra eski kabukları kaldır.
    await Promise.all(eski.map(x=>caches.delete(x)));
    await self.clients.claim();
  })());
});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  const bizim=u.origin===SCOPE.origin&&u.pathname.startsWith(SCOPE.pathname);
  const leaflet=DIS.includes(u.href);
  if(!bizim&&!leaflet)return;
  const t=turu(u);
  if(t){e.respondWith(veriGetir(t));return}
  e.respondWith((async()=>{
    const c=await caches.open(V);
    let eski=await c.match(r);
    // Sadece bilinen uygulama-kök gezinmesinde sorgu korunarak kabuğa dön.
    if(!eski&&r.mode==='navigate'&&
      (u.pathname===SCOPE.pathname||u.pathname===new URL('index.html',SCOPE).pathname)&&
      u.searchParams.size===1&&u.searchParams.get('mod')==='konum'){
      eski=await c.match(new URL('./',SCOPE).href);
    }
    if(leaflet&&eski)return eski;
    try{
      const y=await (bizim?fetch(r,{cache:'no-cache'}):fetch(r));
      if(y.ok){await c.put(r,y.clone()).catch(()=>{});return y}
      return eski||y;
    }catch(err){return eski||cevrimdisi()}
  })());
});
