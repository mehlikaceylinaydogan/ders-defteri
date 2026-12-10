/* Masaustu koprusu (Mac ve Linux). Widget'in HTML'i ile yerel kabuk (Swift / Python) arasinda.
   window.masaustu: yer, http, ac, kopyala, bildir, kapat, platform.
   eskiArayuz:true ise Claude masaustu uygulamasinin "desktop" arayuzunu da taklit eder
   (Takvim ve Ders Defteri'nin Claude surumu hic degismeden calissin diye). */
(() => {
  const U = window.__uyg || {};
  const plat = window.__platform || 'linux';
  document.documentElement.classList.add('host', 'host-' + plat);
  const post = m => window.webkit.messageHandlers.widget.postMessage(JSON.stringify(m));
  let n = 0; const bekleyen = new Map();
  window.__cevap = (id, ok, val) => {
    const w = bekleyen.get(id); if (!w) return; bekleyen.delete(id);
    ok ? w.res(val) : w.rej(new Error(String(val)));
  };
  const ask = (cmd, arg) => new Promise((res, rej) => { const id = ++n; bekleyen.set(id, { res, rej }); post({ id, cmd, arg }); });

  const M = window.masaustu = {
    platform: plat,
    yer: (width, height, acik = true) => ask('place', { width, height, acik }),
    http: url => ask('http', url),
    ac: url => ask('open', url),
    kopyala: t => ask('copy', String(t)),
    bildir: t => ask('notify', String(t)),
    kapat: () => ask('quit'),
    surukle: (phase, dx, dy) => post({ cmd: 'drag', arg: { phase, dx, dy } })
  };

  // Panoya kopyalama
  try { Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText: t => M.kopyala(t), readText: async () => '' } }); } catch (e) {}

  // Baglantilar varsayilan tarayicida acilsin
  document.addEventListener('click', e => {
    const a = e.target.closest && e.target.closest('a[href]');
    if (!a || !/^https?:/i.test(a.href)) return;
    e.preventDefault(); M.ac(a.href);
  }, true);

  // Surukleme: [data-surukle] ogeleri (ve eski arayuzde simge ile panel basligi) tutulup tasinir
  const tutamak = t => t.closest('[data-surukle]') || (U.eskiArayuz && (t.closest('#mini') || (t.closest('.ph') && !t.closest('button,input,a'))));
  let dr = null, moved = false;
  document.addEventListener('mousedown', e => {
    moved = false;
    if (e.button !== 0 || !e.target.closest) return;
    const h = tutamak(e.target); if (!h) return;
    if (e.target.closest('button,input,textarea,a,select') && !e.target.closest('#mini')) return;
    dr = { x: e.screenX, y: e.screenY };
    if (h.tagName !== 'BUTTON') e.preventDefault();
  }, true);
  document.addEventListener('mousemove', e => {
    if (!dr) return;
    const dx = e.screenX - dr.x, dy = e.screenY - dr.y;
    if (!moved && Math.hypot(dx, dy) < 4) return;
    if (!moved) { moved = true; M.surukle('start'); if (plat === 'linux') { dr = null; return; } }
    M.surukle('move', dx, dy);
  }, true);
  document.addEventListener('mouseup', () => { if (dr && moved) M.surukle('end'); dr = null; }, true);
  document.addEventListener('click', e => {
    if (moved) { e.preventDefault(); e.stopImmediatePropagation(); moved = false; }
  }, true);

  // Mac'in otomatik duzeltmesi Enter'i yutmasin (Turkce kelimelerde oneri cikinca Enter oneriyi kabul ediyordu)
  const yazimKapat = () => document.querySelectorAll('input,textarea').forEach(el => {
    if (el.dataset.yk) return; el.dataset.yk = 1;
    el.setAttribute('spellcheck', 'false'); el.setAttribute('autocorrect', 'off'); el.setAttribute('autocapitalize', 'off'); el.setAttribute('autocomplete', 'off');
  });
  document.addEventListener('DOMContentLoaded', () => { yazimKapat(); new MutationObserver(yazimKapat).observe(document.body, { childList: true, subtree: true }); });

  if (!U.eskiArayuz) return;

  /* ---------- Claude "desktop" arayuzu taklidi (Takvim / Ders Defteri) ---------- */
  const emitter = () => { const h = {}; return { on(e, f) { (h[e] || (h[e] = [])).push(f); return this; }, emit(e, ...a) { (h[e] || []).forEach(f => f(...a)); } }; };
  try { localStorage.setItem(U.modAnahtari || 'td-mode', 'window'); } catch (e) {}
  const desk = {
    os: { platform: async () => plat },
    childProcess: {
      spawn(cmd, args) {
        const p = emitter(); p.stdout = emitter();
        M.http(args[args.length - 1]).then(t => { p.stdout.emit('data', t); p.emit('close', 0); }, () => p.emit('close', 1));
        return p;
      }
    },
    permissions: {
      state: async k => k ? (k === 'overlay' ? 'denied' : 'granted') : { overlay: 'denied', notifications: 'granted', 'full-access': 'granted' },
      request: async list => Object.fromEntries(list.map(k => [k, k === 'overlay' ? 'denied' : 'granted'])),
      manage: async () => {}
    },
    window: {
      // Claude surumu buyuk/kucuk pencere ister; burada tasarim boyutlarina cevrilir
      place: o => { const acik = o.width > 200, t = acik ? U.acik : U.kapali; return M.yer(t[0], t[1], acik); },
      setOptions: async () => ({ applied: 'now' }),
      getOptions: async () => ({ applied: {} }),
      setIgnoreMouseEvents: async () => {}
    },
    notification: { show: o => M.bildir(o.body || '') }
  };
  window.claude = { use: async name => name === 'desktop' ? desk : null };
  window.__acKapa = () => (document.body.classList.contains('open') ? document.getElementById('close') : document.getElementById('mini')).click();

  // Panel acikken simgeye tiklamak paneli kapatsin (Windows'taki gibi)
  document.addEventListener('click', e => {
    if (e.target.closest && e.target.closest('#mini') && document.body.classList.contains('open')) {
      e.preventDefault(); e.stopImmediatePropagation(); document.getElementById('close').click();
    }
  }, true);

  // Ayarlar'a "Kapat" dugmesi, Mac'te Ctrl yerine Cmd
  const duzenle = () => {
    const pb = document.getElementById('pb'); if (!pb) return;
    if (plat === 'darwin') {
      const w = document.createTreeWalker(pb, NodeFilter.SHOW_TEXT);
      for (let x; (x = w.nextNode());) if (x.nodeValue.includes('Ctrl+')) x.nodeValue = x.nodeValue.replace(/Ctrl\+/g, '⌘');
    }
    if (document.getElementById('back') && !document.getElementById('hostQuit')) {
      const set = pb.querySelector('.set');
      if (set) set.insertAdjacentHTML('beforeend', '<hr><div class="row"><button class="sm" id="hostQuit">' + (U.kapatYazisi || 'Kapat') + '</button><span class="st">' +
        (plat === 'darwin' ? 'Menü çubuğundaki ' + (U.simge || '') + ' simgesinden de açıp kapatabilirsin.' : 'Uygulamalar menüsünden “' + U.ad + '” ile yeniden açarsın.') + '</span></div>');
    }
  };
  document.addEventListener('click', e => { if (e.target.closest && e.target.closest('#hostQuit')) M.kapat(); });
  document.addEventListener('DOMContentLoaded', () => new MutationObserver(duzenle).observe(document.body, { childList: true, subtree: true }));
})();
