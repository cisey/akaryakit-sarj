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
