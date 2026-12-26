// İstemci ve Service Worker aynı veri sözleşmesini kullanır.
globalThis.istasyonVerisiGecerli = (rows,tur) => Array.isArray(rows)&&
  rows.length===globalThis.istasyonVeriOzeti?.[tur]?.count&&rows.every(x=>
    x&&x.tur===tur&&['m','n','il','ic'].every(k=>typeof x[k]==='string'&&x[k].trim())&&
    Number.isFinite(x.e)&&Math.abs(x.e)<=90&&Number.isFinite(x.b)&&Math.abs(x.b)<=180&&
    Array.isArray(x.f)&&x.f.every(k=>typeof k==='string'));
globalThis.istasyonYanitiGecerli = async (response,tur) => {
  if(!response?.ok)return false;
  try{
    const bytes=await response.clone().arrayBuffer();
    if(!globalThis.crypto?.subtle)return false;
    const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
    if(digest!==globalThis.istasyonVeriOzeti?.[tur]?.sha256)return false;
    return globalThis.istasyonVerisiGecerli(JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(bytes)),tur);
  }catch(e){return false}
};
