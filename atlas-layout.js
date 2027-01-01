/* Atlas layout preference: one shared state for the fuel app, guides and station cards. */
(function () {
  'use strict';
  if (window.__atlasFuelLayout) return;
  window.__atlasFuelLayout = true;
  const KEY = 'akaryakit-sarj-layout-v1';
  const media = window.matchMedia('(min-width: 768px)');
  let installEvent = null;
  window.addEventListener('beforeinstallprompt',event=>{event.preventDefault();installEvent=event;});
  window.addEventListener('appinstalled',()=>{installEvent=null;document.getElementById('kurBtn')?.setAttribute('hidden','');});
  let preference = null;
  try { const value = localStorage.getItem(KEY); if (value === 'mobile' || value === 'desktop') preference = value; } catch (_) {}
  function syncThemeColor() {
    let meta = document.querySelector('meta[name="theme-color"]');
    if (!meta) { meta = document.createElement('meta'); meta.name = 'theme-color'; document.head.append(meta); }
    meta.content = document.documentElement.dataset.tema === 'light' ? '#f4f6f9' : '#121722';
  }
  syncThemeColor();
  new MutationObserver(syncThemeColor).observe(document.documentElement, { attributes: true, attributeFilter: ['data-tema'] });
  // The root app and generated guides share one modal drawer keyboard contract.
  let activeDrawer = null, opener = null, focusFrame = 0;
  const previousInert = new Map();
  function drawerTabbables(drawer) {
    return [...drawer.querySelectorAll('a[href],button,input,select,textarea,[tabindex]')]
      .filter(el => !el.disabled && el.tabIndex >= 0 && !el.closest('[inert]') &&
        el.getClientRects().length && getComputedStyle(el).visibility === 'visible');
  }
  function restoreDrawerFocus(drawer) {
    if (activeDrawer !== drawer) return;
    cancelAnimationFrame(focusFrame);
    const target = opener;
    activeDrawer = null; opener = null;
    previousInert.forEach((value, el) => { el.inert = value; });
    previousInert.clear();
    if (target && target.isConnected) target.focus({ preventScroll: true });
  }
  function activateDrawer(drawer) {
    if (!drawer || activeDrawer === drawer) return;
    if (activeDrawer) restoreDrawerFocus(activeDrawer);
    activeDrawer = drawer; opener = document.getElementById('openNavBtn');
    for (const el of document.body.children) {
      if (el === drawer || el.matches('script,style,link,template,noscript')) continue;
      previousInert.set(el, el.inert); el.inert = true;
    }
    const focusClose = () => {
      if (activeDrawer !== drawer) return;
      const close = drawer.querySelector('#closeNavBtn') || drawerTabbables(drawer)[0];
      if (close && getComputedStyle(close).visibility === 'visible') close.focus({ preventScroll: true });
      else focusFrame = requestAnimationFrame(focusClose);
    };
    focusClose();
  }
  document.addEventListener('keydown', event => {
    if (event.key !== 'Tab' || !activeDrawer) return;
    const items = drawerTabbables(activeDrawer);
    if (!items.length) { event.preventDefault(); return; }
    const first = items[0], last = items.at(-1), current = document.activeElement;
    if (!items.includes(current) || (event.shiftKey ? current === first : current === last)) {
      event.preventDefault(); (event.shiftKey ? last : first).focus();
    }
  });
  window.__atlasFuelDrawerModal = { open: activateDrawer, close: restoreDrawerFocus };
  // Guides may dynamically load this script just after the menu has opened.
  const currentDrawer = document.getElementById('navDrawer');
  if (currentDrawer?.classList.contains('open')) activateDrawer(currentDrawer);
  function apply() {
    const mode = preference || (media.matches ? 'desktop' : 'mobile');
    const previous = document.documentElement.dataset.atlasLayout;
    document.documentElement.dataset.atlasLayout = mode;
    document.querySelectorAll('.atlas-layout-switch button').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.layout === mode));
    });
    if (mode !== previous) window.dispatchEvent(new CustomEvent('atlas-layout-change', { detail: { mode } }));
  }
  function mountHeader() {
    if (document.querySelector('.fuel-atlas-header')) return;
    const root = document.querySelector('.ust');
    const guide = document.querySelector('.top-nav');
    const station = document.body.classList.contains('atlas-station-list');
    const header = document.createElement('header'); header.className = 'fuel-atlas-header';
    let menu = document.getElementById('openNavBtn');
    let theme = document.getElementById('temaBtn') || document.getElementById('atlasTemaBtn');
    const newMenu = !menu;
    if (!menu) { menu = document.createElement('button'); menu.id = 'openNavBtn'; menu.type = 'button'; }
    menu.className = 'fuel-header-control'; menu.setAttribute('aria-label', 'Menü'); menu.title = 'Menü';
    menu.setAttribute('aria-controls', 'navDrawer'); menu.setAttribute('aria-expanded', 'false');
    menu.innerHTML = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>';
    let title = root?.querySelector('h1') || document.createElement('strong');
    title.className = 'fuel-header-title'; title.textContent = 'Yakıt ve Şarj Atlası';
    if (!theme) {
      theme = document.createElement('button'); theme.id = 'temaBtn'; theme.type = 'button';
      theme.addEventListener('click', () => {
        const next = document.documentElement.dataset.tema === 'light' ? 'dark' : 'light';
        document.documentElement.dataset.tema = next;
        try { localStorage.setItem('tema', next); } catch (_) {}
      });
    }
    theme.className = 'fuel-header-control';
    function renderTheme() {
      const light = document.documentElement.dataset.tema === 'light';
      theme.textContent = light ? '☾' : '☀'; theme.title = light ? 'Koyu temaya geç' : 'Açık temaya geç';
      theme.setAttribute('aria-label', theme.title);
    }
    renderTheme(); new MutationObserver(renderTheme).observe(document.documentElement, {attributes:true,attributeFilter:['data-tema']});
    header.append(menu,title,theme); document.body.prepend(header);
    if (root) root.remove();
    if (guide) { document.body.classList.add('fuel-guide-page'); guide.classList.add('fuel-secondary-nav'); if (!guide.querySelector('a[href],button,input,select')) guide.remove(); }
    if (station) {
      const old = document.querySelector('body > header:not(.fuel-atlas-header)');
      const nav = old?.querySelector('nav'); nav?.querySelector('strong')?.remove();
      if (nav) { nav.classList.add('fuel-secondary-nav'); old.replaceWith(nav); }
    }
    if (newMenu) {
      const drawer = document.createElement('div'); drawer.id = 'navDrawer'; drawer.className = 'nav-drawer fuel-generic-drawer';
      drawer.setAttribute('role','dialog'); drawer.setAttribute('aria-modal','true'); drawer.setAttribute('aria-hidden','true'); drawer.setAttribute('aria-label','Yakıt ve Şarj Atlası menüsü');
      drawer.innerHTML = `  <div class="nav-drawer-backdrop" data-close-nav="true"></div>
  <nav class="nav-drawer-panel" aria-label="Site menüsü ve ilçe sayfaları">
    <div class="nav-drawer-head">
      <div class="nav-brand"><span aria-hidden="true">⛽</span><span>Yakıt ve Şarj Atlası</span></div>
      <button id="closeNavBtn" type="button" class="nav-close" aria-label="Menüyü kapat">✕</button>
    </div>
    <div class="nav-drawer-body">
      <section class="drawer-atlases" aria-labelledby="otherAtlasesTitle">
        <h3 id="otherAtlasesTitle">Diğer atlaslar</h3>
        <a href="https://cisey.github.io/turkiye-atlasi/" target="_blank" rel="noopener noreferrer" style="--atlas-color:#0369a1">Türkiye Atlası <span aria-hidden="true">↗</span></a>
        <a href="https://cisey.github.io/gezi/" target="_blank" rel="noopener noreferrer" style="--atlas-color:#16a34a">Gezi Atlası <span aria-hidden="true">↗</span></a>
        <a href="https://cisey.github.io/yemek/" target="_blank" rel="noopener noreferrer" style="--atlas-color:#ea580c">Lezzet Atlası <span aria-hidden="true">↗</span></a>
        <a href="https://cisey.github.io/konaklama/" target="_blank" rel="noopener noreferrer" style="--atlas-color:#b45309">Konaklama Atlası <span aria-hidden="true">↗</span></a>
      </section>
      <a href="./rehberler/" class="nav-primary-link">
        <span>📚 Tüm İl &amp; İlçe Sayfaları</span>
        <small id="navTotalMeta">81 İl →</small>
      </a>
      <a href="./istasyonlar.html" class="nav-primary-link" data-station-cards><span>İstasyon Kartları</span><small aria-hidden="true">→</small></a>
      <div class="nav-quick-grid" style="margin-top:-2px">
        <a class="nav-quick-btn" href="./hakkinda.html">ℹ️ Hakkında</a>
        <a class="nav-quick-btn" href="./?mod=konum">📍 Canlı Konum</a>
      </div>
    </div>
  </nav>`;
      document.body.append(drawer);
      function open() { drawer.classList.add('open'); drawer.setAttribute('aria-hidden','false'); menu.setAttribute('aria-expanded','true'); activateDrawer(drawer); }
      function close() { restoreDrawerFocus(drawer); drawer.classList.remove('open'); drawer.setAttribute('aria-hidden','true'); menu.setAttribute('aria-expanded','false'); }
      menu.addEventListener('click',open); drawer.querySelectorAll('#closeNavBtn,[data-close-nav]').forEach(el=>el.addEventListener('click',close));
      document.addEventListener('keydown',e=>{if(e.key==='Escape'&&drawer.classList.contains('open'))close()});
    }
  }
  function mountInstall() {
    const panel=document.querySelector('#navDrawer .nav-drawer-body');
    if(!panel||panel.querySelector('#kurBtn'))return;
    const wrapper=document.createElement('div');wrapper.className='fuel-install-area';
    const button=document.createElement('button');button.type='button';button.id='kurBtn';button.className='fuel-install-action';button.textContent='Ana ekrana ekle';
    const message=document.createElement('p');message.hidden=true;message.className='fuel-install-message';message.setAttribute('role','status');message.textContent='Tarayıcının menüsünden Ana ekrana ekle veya Uygulamayı yükle seçeneğini kullanabilirsin. Bu seçenek yoksa tarayıcın bu kurulumu desteklemiyor olabilir.';
    if(window.matchMedia('(display-mode: standalone)').matches||navigator.standalone===true)button.hidden=true;
    button.addEventListener('click',async()=>{if(!installEvent){message.hidden=!message.hidden;return} const event=installEvent;installEvent=null;try{await event.prompt();await event.userChoice;}catch(_){message.hidden=false;}});
    wrapper.append(button,message);panel.append(wrapper);
  }
  function mount() {
    mountHeader(); mountInstall();
    const footer = document.querySelector('footer');
    if (!footer || footer.querySelector('.atlas-layout-switch')) { apply(); return; }
    const project='https://cisey.github.io/',repository='https://github.com/cisey/akaryakit-sarj';
    const guide=document.body.classList.contains('fuel-guide-page');
    const base=guide?new URL('../',location.href):new URL('./',location.href);
    const info=new URL('hakkinda.html',base).href;
    const keep=[...footer.querySelectorAll('a')].filter(a=>a.href!==project&&a.href!==repository&&a.href!==info);
    footer.classList.add('fuel-source-footer');footer.replaceChildren();
    const row=(...parts)=>{const p=document.createElement('p');p.append(...parts);footer.append(p);return p;};
    const link=(label,href,external=false)=>{const a=document.createElement('a');a.textContent=label;a.href=href;if(external){a.target='_blank';a.rel='noopener noreferrer';}return a;};
    if(keep.length){const parts=[];keep.forEach((a,i)=>{if(i)parts.push(' · ');a.removeAttribute('style');parts.push(a);});row(...parts);}
    row('İstasyon verileri: Yakıt ve Şarj Atlası veri seti');
    row('Rota hesaplama: ',link('OSRM','https://project-osrm.org/',true),' · Yer arama: ',link('Nominatim','https://nominatim.org/',true));
    row('Harita: ',link('© OpenStreetMap katkıcıları','https://www.openstreetmap.org/copyright',true),' (ODbL) · ',link('Leaflet','https://leafletjs.com/',true));
    row(link('Hakkında ve kaynaklar',info),' · ',link('Gizlilik',info+'#gizlilik'),' · ',link('GitHub',repository,true)).dataset.atlasFooterLinks='';
    const personal=link('Cisey.github.io',project,true);personal.className='personal-site';row('Projeler: ',personal);
    const group = document.createElement('div'); group.className = 'atlas-layout-switch';
    group.setAttribute('role', 'group'); group.setAttribute('aria-label', 'Görünüm');
    for (const [mode, text] of [['mobile','Mobil'],['desktop','Masaüstü']]) {
      if(mode==='desktop'){const dot=document.createElement('span');dot.setAttribute('aria-hidden','true');dot.textContent='·';group.append(dot);}
      const button = document.createElement('button'); button.type = 'button'; button.dataset.layout = mode;
      button.textContent = text; button.setAttribute('aria-pressed','false');
      button.addEventListener('click', () => {
        preference = mode; try { localStorage.setItem(KEY, mode); } catch (_) {} apply();
      });
      group.append(button);
    }
    footer.append(group);document.body.append(footer);apply();
  }
  apply();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount, { once: true }); else mount();
  const onResize = () => { if (!preference) apply(); };
  if (media.addEventListener) media.addEventListener('change', onResize); else media.addListener(onResize);
  window.addEventListener('storage', event => {
    if (event.key !== KEY && event.key !== null) return;
    preference = event.newValue === 'mobile' || event.newValue === 'desktop' ? event.newValue : null; apply();
  });
})();
