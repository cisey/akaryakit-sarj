/* Atlas layout preference: one shared state for the fuel app, guides and station cards. */
(function () {
  'use strict';
  if (window.__atlasFuelLayout) return;
  window.__atlasFuelLayout = true;
  const KEY = 'akaryakit-sarj-layout-v1';
  const media = window.matchMedia('(min-width: 768px)');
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
  function mount() {
    const footer = document.querySelector('footer');
    if (!footer || footer.querySelector('.atlas-layout-switch')) { apply(); return; }
    const group = document.createElement('div'); group.className = 'atlas-layout-switch';
    group.setAttribute('role', 'group'); group.setAttribute('aria-label', 'Ekran düzeni');
    const label = document.createElement('span'); label.textContent = 'Görünüm'; group.append(label);
    for (const [mode, text] of [['mobile','Mobil'],['desktop','Masaüstü']]) {
      const button = document.createElement('button'); button.type = 'button'; button.dataset.layout = mode;
      button.textContent = text; button.setAttribute('aria-pressed','false');
      button.addEventListener('click', () => {
        preference = mode; try { localStorage.setItem(KEY, mode); } catch (_) {} apply();
      });
      group.append(button);
    }
    footer.append(group); apply();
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
