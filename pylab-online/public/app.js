/* PyLab — compiler Python & ujian praktik (frontend, tanpa dependensi) */
'use strict';
(() => {
  // ------------------------------------------------------------------
  // Ikon (gaya Lucide, digambar ulang inline agar bisa offline)
  // ------------------------------------------------------------------
  const ICONS = {
    play: '<path d="M6 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L7.5 3.64A1 1 0 0 0 6 4.5Z"/>',
    stop: '<rect x="5" y="5" width="14" height="14" rx="2"/>',
    download: '<path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/>',
    open: '<path d="m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2"/>',
    plus: '<path d="M5 12h14"/><path d="M12 5v14"/>',
    minus: '<path d="M5 12h14"/>',
    file: '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>',
    trash: '<path d="M3 6h18"/><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"/><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    alert: '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    lock: '<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
    refresh: '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    copy: '<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
    send: '<path d="M14.54 21.69a.5.5 0 0 0 .94-.03l6.5-19a.5.5 0 0 0-.64-.64l-19 6.5a.5.5 0 0 0-.03.94l7.93 3.18a2 2 0 0 1 1.11 1.11z"/><path d="m21.85 2.15-10.94 10.94"/>',
    terminal: '<path d="m4 17 6-6-6-6"/><path d="M12 19h8"/>',
    eraser: '<path d="m7 21-4.3-4.3c-1-1-1-2.5 0-3.4l9.6-9.6c1-1 2.5-1 3.4 0l5.6 5.6c1 1 1 2.5 0 3.4L13 21"/><path d="M22 21H7"/><path d="m5 11 9 9"/>',
    edit: '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    panel: '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/>',
    chart: '<path d="M3 3v18h18"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    table: '<path d="M12 3v18"/><rect width="18" height="18" x="3" y="3" rx="2"/><path d="M3 9h18"/><path d="M3 15h18"/>',
    users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    sliders: '<path d="M20 7h-9"/><path d="M14 17H5"/><circle cx="17" cy="17" r="3"/><circle cx="7" cy="7" r="3"/>',
    award: '<circle cx="12" cy="8" r="6"/><path d="M15.48 12.89 17 22l-5-3-5 3 1.52-9.11"/>',
    clip: '<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
    compare: '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7"/><path d="M11 18H8a2 2 0 0 1-2-2V9"/>',
    history: '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/>',
    code: '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    type: '<path d="M4 7V4h16v3"/><path d="M9 20h6"/><path d="M12 4v16"/>',
    flag: '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><path d="M4 22v-7"/>',
    hand: '<path d="M18 11V6a2 2 0 0 0-4 0v5"/><path d="M14 10V4a2 2 0 0 0-4 0v6"/><path d="M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>',
    book: '<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>',
    wifi: '<path d="M12 20h.01"/><path d="M2 8.82a15 15 0 0 1 20 0"/><path d="M5 12.86a10 10 0 0 1 14 0"/><path d="M8.5 16.43a5 5 0 0 1 7 0"/>',
  };
  const icon = (name, cls = '') => `<svg class="i ${cls}" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name] || ''}</svg>`;

  // ------------------------------------------------------------------
  // Utilitas
  // ------------------------------------------------------------------
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => [...el.querySelectorAll(s)];
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const h = (html) => { const t = document.createElement('template'); t.innerHTML = html.trim(); return t.content.firstElementChild; };
  const debounce = (fn, ms) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); }; };
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const fmtNum = (n) => (n === null || n === undefined ? '–' : (Math.round(n * 10) / 10).toLocaleString('id-ID'));
  const fmtTime = (ts) => ts ? new Date(ts * 1000).toLocaleString('id-ID', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : '–';
  const clock = () => new Date().toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit', second: '2-digit' });

  const store = {
    get(k, d = null) { try { const v = localStorage.getItem('pylab.' + k); return v === null ? d : JSON.parse(v); } catch { return d; } },
    set(k, v) { try { localStorage.setItem('pylab.' + k, JSON.stringify(v)); return true; } catch { toast('Penyimpanan peramban penuh. Unduh berkasmu agar tidak hilang.', 'bad'); return false; } },
  };
  const DEVICE = store.get('device') || (() => { const d = Math.random().toString(36).slice(2) + Date.now().toString(36); store.set('device', d); return d; })();

  async function api(path, { method = 'GET', body, admin = false } = {}) {
    const headers = { 'X-Device': DEVICE };
    const code = store.get('examCode'); if (code) headers['X-Exam-Code'] = code;
    if (body !== undefined) headers['Content-Type'] = 'application/json';
    if (admin) headers['X-Admin-Token'] = sessionStorage.getItem('pylab.admin') || '';
    let res;
    try {
      res = await fetch(path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined, cache: 'no-store' });
    } catch {
      const e = new Error('Tidak dapat terhubung ke server. Periksa koneksi internet.'); e.network = true; throw e;
    }
    let data = null;
    try { data = await res.json(); } catch { data = {}; }
    if (!res.ok) {
      const e = new Error(data.error || `Kesalahan server (${res.status})`); e.status = res.status; e.needCode = !!data.need_code;
      if (admin && res.status === 401) { sessionStorage.removeItem('pylab.admin'); setTimeout(() => Admin.render(), 0); }
      throw e;
    }
    return data;
  }

  function toast(msg, kind = 'info', ms = 3200) {
    const ic = kind === 'ok' ? 'check' : kind === 'bad' ? 'alert' : 'info';
    const el = h(`<div class="toast ${kind}" role="status">${icon(ic)}<span>${esc(msg)}</span></div>`);
    $('#toasts').append(el);
    setTimeout(() => { el.classList.add('out'); setTimeout(() => el.remove(), 200); }, ms);
  }

  function download(name, text, type = 'text/x-python') {
    const blob = new Blob([text], { type: type + ';charset=utf-8' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 2000);
  }

  function pickFile(accept = '.py,.txt', binary = false) {
    return new Promise((resolve) => {
      const inp = document.createElement('input');
      inp.type = 'file'; inp.accept = accept;
      inp.onchange = () => {
        const f = inp.files[0]; if (!f) return resolve(null);
        const max = binary ? 3000000 : 500000;
        if (f.size > max) { toast(`Berkas terlalu besar (maks ${binary ? '3 MB' : '500 KB'}).`, 'bad'); return resolve(null); }
        const r = new FileReader();
        if (binary) {
          r.onload = () => {
            const u8 = new Uint8Array(r.result); let bin = '';
            for (let i = 0; i < u8.length; i += 8192) bin += String.fromCharCode.apply(null, u8.subarray(i, i + 8192));
            resolve({ name: f.name, b64: btoa(bin), text: /\.json$/i.test(f.name) ? new TextDecoder().decode(u8) : '' });
          };
          r.readAsArrayBuffer(f);
        } else {
          r.onload = () => resolve({ name: f.name, text: String(r.result).replace(/\\r\\n/g, '\\n') });
          r.onload = () => resolve({ name: f.name, text: String(r.result).replace(/\r\n/g, '\n') });
        }
      };
      inp.click();
    });
  }

  function modal({ title, body, foot = '', wide = false, onClose }) {
    const dlg = h(`<dialog class="modal ${wide ? 'wide' : ''}">
      <div class="modal-head"><h2>${title}</h2><span class="grow"></span><button class="icon-btn sm" data-close aria-label="Tutup">${icon('x')}</button></div>
      <div class="modal-body"></div><div class="modal-foot"></div></dialog>`);
    const setBody = (b) => { const mb = $('.modal-body', dlg); mb.innerHTML = ''; typeof b === 'string' ? (mb.innerHTML = b) : mb.append(b); };
    const setFoot = (f) => { const mf = $('.modal-foot', dlg); mf.innerHTML = f; mf.classList.toggle('hidden', !f); };
    setBody(body); setFoot(foot);
    document.body.append(dlg);
    dlg.addEventListener('click', (e) => { if (e.target.closest('[data-close]')) dlg.close(); });
    dlg.addEventListener('close', () => { dlg.remove(); onClose && onClose(); });
    dlg.showModal();
    return { dlg, setBody, setFoot, close: () => dlg.close(), setTitle: (t) => { $('.modal-head h2', dlg).innerHTML = t; } };
  }

  function confirmBox(title, text, okLabel = 'Ya', danger = false) {
    return new Promise((resolve) => {
      let ok = false;
      const m = modal({
        title, body: `<p style="margin:0;color:var(--text-2)">${text}</p>`,
        foot: `<button class="btn ghost" data-close>Batal</button><button class="btn ${danger ? 'danger' : 'primary'}" data-ok>${okLabel}</button>`,
        onClose: () => resolve(ok),
      });
      $('[data-ok]', m.dlg).onclick = () => { ok = true; m.close(); };
    });
  }

  function promptBox(title, label, value = '') {
    return new Promise((resolve) => {
      let out = null;
      const m = modal({
        title, body: `<div class="field"><label>${label}</label><input class="input mono" value="${esc(value)}"></div>`,
        foot: '<button class="btn ghost" data-close>Batal</button><button class="btn primary" data-ok>Simpan</button>',
        onClose: () => resolve(out),
      });
      const inp = $('input', m.dlg);
      inp.focus(); inp.select();
      const ok = () => { out = inp.value.trim(); m.close(); };
      $('[data-ok]', m.dlg).onclick = ok;
      inp.onkeydown = (e) => { if (e.key === 'Enter') ok(); };
    });
  }

  // Kode ujian: dibagikan guru di kelas; diminta sekali lalu diingat di peramban
  async function withCode(fn) {
    for (let i = 0; i < 4; i++) {
      try { return await fn(); }
      catch (e) {
        if (!e.needCode) throw e;
        const v = await promptBox('Masukkan kode ujian', i ? 'Kode salah. Tanyakan ke guru, lalu coba lagi:' : 'Kode ujian dibagikan guru di kelas:', '');
        if (!v) throw new Error('Kode ujian diperlukan untuk mengumpulkan jawaban.');
        store.set('examCode', v.toUpperCase());
      }
    }
    throw new Error('Kode ujian salah.');
  }

  function makeSplit(container, gutter, varName, { axis = 'x', key, px = false, min = 0.15, max = 0.85, target } = {}) {
    const tgt = target || container;
    const saved = key && store.get('split.' + key);
    if (saved) tgt.style.setProperty(varName, saved);
    gutter.setAttribute('role', 'separator');
    gutter.setAttribute('aria-orientation', axis === 'x' ? 'vertical' : 'horizontal');
    gutter.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      gutter.setPointerCapture(e.pointerId);
      gutter.classList.add('dragging');
      const rect = container.getBoundingClientRect();
      const vertStack = getComputedStyle(container).gridTemplateRows.split(' ').length === 3 && axis === 'x' && innerWidth <= 900;
      const move = (ev) => {
        const useY = axis === 'y' || vertStack;
        let f = useY ? (ev.clientY - rect.top) / rect.height : (ev.clientX - rect.left) / rect.width;
        f = Math.min(max, Math.max(min, f));
        const val = px ? Math.round(f * rect.width) + 'px' : (f * 100).toFixed(1) + '%';
        tgt.style.setProperty(varName, val);
      };
      const up = () => {
        gutter.classList.remove('dragging');
        gutter.removeEventListener('pointermove', move);
        gutter.removeEventListener('pointerup', up);
        if (key) store.set('split.' + key, tgt.style.getPropertyValue(varName));
      };
      gutter.addEventListener('pointermove', move);
      gutter.addEventListener('pointerup', up);
    });
  }

  // ------------------------------------------------------------------
  // Pewarnaan sintaks Python
  // ------------------------------------------------------------------
  const KW = new Set('and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield match case'.split(' '));
  const CONSTS = new Set(['True', 'False', 'None']);
  const BI = new Set('print input int float str bool len range list dict set tuple type round abs min max sum sorted enumerate zip map filter open format isinstance chr ord pow divmod reversed any all hex bin oct id help super object Exception ValueError TypeError NameError ZeroDivisionError KeyError IndexError'.split(' '));
  const PY_RE = /(#[^\n]*)|((?:\b[rRbBuUfF]{1,2})?(?:"""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?))|(\b\d[\d_]*(?:\.\d*)?(?:[eE][+-]?\d+)?j?|\.\d+)|(@[A-Za-z_]\w*)|([A-Za-z_]\w*)(\s*\()?|([+\-*/%=<>!&|^~]+)/g;
  function highlight(src) {
    let out = '', last = 0, m;
    PY_RE.lastIndex = 0;
    while ((m = PY_RE.exec(src))) {
      out += esc(src.slice(last, m.index));
      const [tok, com, str, num, dec, ident, paren, op] = m;
      if (com) out += `<span class="tk-com">${esc(com)}</span>`;
      else if (str) out += `<span class="tk-str">${esc(str)}</span>`;
      else if (num) out += `<span class="tk-num">${esc(num)}</span>`;
      else if (dec) out += `<span class="tk-dec">${esc(dec)}</span>`;
      else if (ident) {
        const cls = CONSTS.has(ident) ? 'const' : KW.has(ident) ? 'kw' : BI.has(ident) ? 'bi' : ident === 'self' ? 'self' : paren ? 'fn' : '';
        out += cls ? `<span class="tk-${cls}">${esc(ident)}</span>` : esc(ident);
        if (paren) out += esc(paren);
      } else if (op) out += `<span class="tk-op">${esc(op)}</span>`;
      else out += esc(tok);
      last = PY_RE.lastIndex;
    }
    return out + esc(src.slice(last));
  }

  // ------------------------------------------------------------------
  // Editor kode
  // ------------------------------------------------------------------
  let fontSize = store.get('fontSize', 14);
  document.documentElement.style.setProperty('--code-size', fontSize + 'px');
  const editors = new Set();

  class Editor {
    constructor({ value = '', readOnly = false, onChange, onRun, onSave, label = 'Editor kode Python' } = {}) {
      this.opts = { onChange, onRun, onSave };
      this.el = h(`<div class="ed">
        <div class="ed-gut" aria-hidden="true"><div class="ed-gut-inner"></div></div>
        <div class="ed-body"><pre class="ed-hl" aria-hidden="true"></pre>
        <textarea class="ed-ta" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" wrap="off" aria-label="${esc(label)}"></textarea></div></div>`);
      this.ta = $('.ed-ta', this.el); this.hl = $('.ed-hl', this.el); this.gut = $('.ed-gut-inner', this.el);
      this.ta.value = value; this.ta.readOnly = readOnly;
      this.errLine = null; this.curLine = 1; this.lines = 0;
      this.ta.addEventListener('input', () => { this.errLine = null; this.render(); this.opts.onChange && this.opts.onChange(this.ta.value); });
      this.ta.addEventListener('scroll', () => this.sync());
      this.ta.addEventListener('keydown', (e) => this.onKey(e));
      const cur = () => requestAnimationFrame(() => this.cursor());
      ['keyup', 'click', 'focus', 'select'].forEach((ev) => this.ta.addEventListener(ev, cur));
      editors.add(this);
      this.render();
    }
    get value() { return this.ta.value; }
    set value(v) { this.ta.value = v; this.errLine = null; this.render(); }
    focus() { this.ta.focus(); }
    lh() { return fontSize * 1.6; }
    render() {
      const v = this.ta.value;
      this.hl.innerHTML = highlight(v) + '\n ';
      const n = v.split('\n').length;
      if (n !== this.lines) {
        this.lines = n;
        let g = '';
        for (let i = 1; i <= n; i++) g += `<div data-l="${i}">${i}</div>`;
        this.gut.innerHTML = g;
      }
      this.marks();
      this.sync();
    }
    marks() {
      $$('.ed-mark', this.hl).forEach((m) => m.remove());
      $$('.err, .cur', this.gut).forEach((d) => d.classList.remove('err', 'cur'));
      const top = (l) => 10 + (l - 1) * this.lh();
      if (document.activeElement === this.ta && !this.ta.readOnly) {
        const c = h(`<div class="ed-mark cur" style="top:${top(this.curLine)}px"></div>`);
        this.hl.prepend(c);
        const g = this.gut.children[this.curLine - 1]; g && g.classList.add('cur');
      }
      if (this.errLine) {
        this.hl.prepend(h(`<div class="ed-mark err" style="top:${top(this.errLine)}px"></div>`));
        const g = this.gut.children[this.errLine - 1]; g && g.classList.add('err');
      }
    }
    sync() {
      this.hl.scrollTop = this.ta.scrollTop; this.hl.scrollLeft = this.ta.scrollLeft;
      this.gut.style.transform = `translateY(${-this.ta.scrollTop}px)`;
    }
    cursor() {
      const s = this.ta.selectionStart, v = this.ta.value;
      const line = v.slice(0, s).split('\n').length;
      const col = s - (v.lastIndexOf('\n', s - 1) + 1) + 1;
      if (line !== this.curLine || !$('.ed-mark.cur', this.hl)) { this.curLine = line; this.marks(); }
      if (document.activeElement === this.ta) $('#sbPos').textContent = `Baris ${line}, Kol ${col}`;
    }
    markError(line) {
      this.errLine = line || null; this.marks();
      if (line) this.revealLine(line);
    }
    revealLine(line) {
      const y = (line - 1) * this.lh();
      if (y < this.ta.scrollTop || y > this.ta.scrollTop + this.ta.clientHeight - 60) this.ta.scrollTop = Math.max(0, y - this.ta.clientHeight / 3);
    }
    goTo(line) {
      const v = this.ta.value; let pos = 0;
      for (let i = 1; i < line; i++) { const n = v.indexOf('\n', pos); if (n < 0) break; pos = n + 1; }
      this.ta.focus(); this.ta.setSelectionRange(pos, pos); this.revealLine(line); this.cursor();
    }
    insert(text) {
      this.ta.focus();
      const ok = text === '' ? document.execCommand('delete') : document.execCommand('insertText', false, text);
      if (!ok) {
        const { selectionStart: s, selectionEnd: e } = this.ta;
        this.ta.setRangeText(text, s, e, 'end');
        this.ta.dispatchEvent(new Event('input'));
      }
    }
    lineRange() {
      const v = this.ta.value, s = this.ta.selectionStart; let e = this.ta.selectionEnd;
      if (e > s && v[e - 1] === '\n') e--;
      const a = v.lastIndexOf('\n', s - 1) + 1; let b = v.indexOf('\n', e); if (b < 0) b = v.length;
      return [a, b];
    }
    replaceLines(fn) {
      const [a, b] = this.lineRange();
      const v = this.ta.value; const block = v.slice(a, b); const nb = fn(block.split('\n')).join('\n');
      this.ta.setSelectionRange(a, b); this.insert(nb); this.ta.setSelectionRange(a, a + nb.length);
    }
    onKey(e) {
      const ta = this.ta, mod = e.ctrlKey || e.metaKey;
      if (mod && e.key === 'Enter') { e.preventDefault(); this.opts.onRun && this.opts.onRun(); return; }
      if (mod && (e.key === 's' || e.key === 'S')) { e.preventDefault(); this.opts.onSave && this.opts.onSave(); return; }
      if (ta.readOnly) return;
      const s = ta.selectionStart, en = ta.selectionEnd, v = ta.value;
      const lineStart = v.lastIndexOf('\n', s - 1) + 1;
      if (mod && e.key === '/') {
        e.preventDefault();
        this.replaceLines((ls) => {
          const all = ls.filter((l) => l.trim()).every((l) => /^\s*#/.test(l));
          return ls.map((l) => (!l.trim() ? l : all ? l.replace(/^(\s*)# ?/, '$1') : l.replace(/^(\s*)/, '$1# ')));
        });
        return;
      }
      if (e.key === 'Tab') {
        e.preventDefault();
        if (e.shiftKey) this.replaceLines((ls) => ls.map((l) => l.replace(/^( {1,4}|\t)/, '')));
        else if (s !== en && v.slice(s, en).includes('\n')) this.replaceLines((ls) => ls.map((l) => '    ' + l));
        else this.insert(' '.repeat(4 - ((s - lineStart) % 4)));
        return;
      }
      if (e.key === 'Enter' && !e.altKey && !e.shiftKey) {
        e.preventDefault();
        const line = v.slice(lineStart, s);
        let ind = (line.match(/^[ \t]*/) || [''])[0];
        if (/:\s*(#.*)?$/.test(line)) ind += '    ';
        const pair = { '(': ')', '[': ']', '{': '}' }[v[s - 1]];
        if (pair && v[s] === pair && s === en) { this.insert('\n' + ind + '    \n' + ind); ta.setSelectionRange(s + ind.length + 5, s + ind.length + 5); return; }
        this.insert('\n' + ind);
        return;
      }
      if (e.key === 'Backspace' && s === en && s > lineStart) {
        const before = v.slice(lineStart, s);
        if (/^ +$/.test(before)) { e.preventDefault(); const d = before.length % 4 || 4; ta.setSelectionRange(s - d, s); this.insert(''); return; }
        const pairs = { '(': ')', '[': ']', '{': '}', '"': '"', "'": "'" };
        if (pairs[v[s - 1]] && v[s] === pairs[v[s - 1]]) { e.preventDefault(); ta.setSelectionRange(s - 1, s + 1); this.insert(''); return; }
      }
      if (mod || e.altKey) return;
      const open = { '(': ')', '[': ']', '{': '}' };
      if (open[e.key]) {
        e.preventDefault();
        if (s !== en) { const sel = v.slice(s, en); this.insert(e.key + sel + open[e.key]); ta.setSelectionRange(s + 1, s + 1 + sel.length); }
        else if (!v[s] || /[\s)\]},:]/.test(v[s])) { this.insert(e.key + open[e.key]); ta.setSelectionRange(s + 1, s + 1); }
        else this.insert(e.key);
        return;
      }
      if (')]}'.includes(e.key) && s === en && v[s] === e.key) { e.preventDefault(); ta.setSelectionRange(s + 1, s + 1); this.cursor(); return; }
      if (e.key === '"' || e.key === "'") {
        if (s === en && v[s] === e.key) { e.preventDefault(); ta.setSelectionRange(s + 1, s + 1); this.cursor(); return; }
        if (s !== en) { e.preventDefault(); const sel = v.slice(s, en); this.insert(e.key + sel + e.key); return; }
        const prev = v[s - 1] || ' ', next = v[s] || ' ';
        if (/[\s(\[{,=:+]/.test(prev) && /[\s)\]},:]/.test(next)) { e.preventDefault(); this.insert(e.key + e.key); ta.setSelectionRange(s + 1, s + 1); return; }
      }
    }
  }

  function setFontSize(n) {
    fontSize = Math.max(11, Math.min(24, n));
    store.set('fontSize', fontSize);
    document.documentElement.style.setProperty('--code-size', fontSize + 'px');
    editors.forEach((ed) => ed.render());
  }

  // ------------------------------------------------------------------
  // Konsol
  // ------------------------------------------------------------------
  class Console {
    constructor({ extraHead = '', historyKey = 'hist' } = {}) {
      this.el = h(`<div class="con">
        <div class="pane-head"><span class="pane-title">${icon('terminal', 'sm')}Konsol</span>
          <span class="con-state" aria-live="polite"><i class="dot"></i><span>Siap</span></span>
          <span class="grow"></span>${extraHead}
          <button class="icon-btn sm" data-act="copy" title="Salin keluaran" aria-label="Salin keluaran">${icon('copy', 'sm')}</button>
          <button class="icon-btn sm" data-act="clear" title="Bersihkan konsol" aria-label="Bersihkan konsol">${icon('eraser', 'sm')}</button>
        </div><div class="con-out" role="log" aria-label="Keluaran program"></div></div>`);
      this.out = $('.con-out', this.el); this.state = $('.con-state', this.el);
      this.inp = h('<input class="con-in" aria-label="Ketik input program lalu tekan Enter" autocomplete="off" spellcheck="false">');
      this.historyKey = historyKey; this.hist = store.get(historyKey, []); this.hi = -1;
      this.onInput = null;
      this.inp.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          e.preventDefault(); const t = this.inp.value; this.inp.value = '';
          if (t.trim()) { this.hist = [t, ...this.hist.filter((x) => x !== t)].slice(0, 40); store.set(this.historyKey, this.hist); }
          this.hi = -1; this.onInput && this.onInput(t);
        } else if (e.key === 'ArrowUp' && this.hist.length) {
          e.preventDefault(); this.hi = Math.min(this.hist.length - 1, this.hi + 1); this.inp.value = this.hist[this.hi];
        } else if (e.key === 'ArrowDown') {
          e.preventDefault(); this.hi = Math.max(-1, this.hi - 1); this.inp.value = this.hi < 0 ? '' : this.hist[this.hi];
        }
      });
      this.out.addEventListener('mouseup', () => { if (this.inp.isConnected && !getSelection().toString()) this.inp.focus(); });
      $('[data-act=clear]', this.el).onclick = () => this.clear(true);
      $('[data-act=copy]', this.el).onclick = () => copyText(this.out.innerText.trim() || '', 'Keluaran konsol disalin');
      this.clear(true);
    }
    clear(empty) {
      this.out.innerHTML = '';
      if (empty) this.out.append(h(`<div class="con-empty"><span>Keluaran program akan tampil di sini.</span>
        <span>Tekan <kbd>Ctrl</kbd> + <kbd>Enter</kbd> untuk menjalankan. Saat program meminta input, ketik langsung di konsol lalu tekan <kbd>Enter</kbd>. Tombol <kbd>↑</kbd> memanggil input sebelumnya.</span></div>`));
      if (this.inp.isConnected) this.out.append(this.inp);
    }
    write(text, cls = 'o-out') {
      text = String(text).replace(/\r/g, '');
      if (!text) return;
      const nearBottom = this.out.scrollHeight - this.out.scrollTop - this.out.clientHeight < 40;
      const ref = this.inp.isConnected ? this.inp : null;
      const prev = ref ? ref.previousSibling : this.out.lastChild;
      if (prev && prev.nodeType === 1 && prev.tagName === 'SPAN' && prev.className === cls) prev.textContent += text;
      else { const sp = document.createElement('span'); sp.className = cls; sp.textContent = text; this.out.insertBefore(sp, ref); }
      if (nearBottom) this.out.scrollTop = this.out.scrollHeight;
    }
    card(el) { this.out.insertBefore(el, this.inp.isConnected ? this.inp : null); this.out.scrollTop = this.out.scrollHeight; }
    showInput(on) {
      if (on) { this.out.append(this.inp); this.inp.value = ''; this.inp.focus({ preventScroll: true }); }
      else this.inp.remove();
    }
    setState(kind, label) { this.state.className = 'con-state ' + kind; $('span', this.state).textContent = label; }
  }

  // ------------------------------------------------------------------
  // Menjalankan program: Python (Pyodide) berjalan di dalam peramban siswa
  // ------------------------------------------------------------------
  const Engine = {
    worker: null, ready: null, version: '', failed: null, cb: null, status: 'loading',
    start() {
      this.status = 'loading'; this.failed = null;
      let resolve, reject;
      this.ready = new Promise((a, b) => { resolve = a; reject = b; });
      this.ready.catch(() => {});
      if (typeof SharedArrayBuffer === 'undefined' || !self.crossOriginIsolated) {
        this.fail('Peramban ini belum mengizinkan Python berjalan (butuh halaman terisolasi). Coba muat ulang, atau pakai Chrome/Edge/Firefox versi terbaru.', reject);
        return;
      }
      this.sab = new SharedArrayBuffer(8 + 65536);
      this.ctrl = new Int32Array(this.sab, 0, 2); this.data = new Uint8Array(this.sab, 8);
      const w = new Worker('/worker.js', { type: 'module' }); this.worker = w;
      w.onmessage = (e) => {
        const m = e.data;
        if (m.t === 'ready') { this.version = m.version; this.status = 'ready'; resolve(); this.updateBar(); }
        else if (m.t === 'fatal') { if (this.status === 'loading') this.fail('Python gagal dimuat: ' + m.msg, reject); else this.cb && this.cb(m); }
        else this.cb && this.cb(m);
      };
      w.onerror = (e) => { if (this.status === 'loading') this.fail('Python gagal dimuat (' + (e.message || 'kesalahan worker') + '). Periksa koneksi lalu muat ulang.', reject); };
      w.postMessage({ t: 'init', sab: this.sab });
      this.updateBar();
    },
    fail(msg, reject) { this.status = 'failed'; this.failed = msg; reject(new Error(msg)); this.updateBar(); },
    restart() { try { this.worker && this.worker.terminate(); } catch { /* */ } this.cb = null; this.start(); },
    send(text) {
      const bytes = new TextEncoder().encode(text.slice(0, 4000) + '\n');
      this.data.set(bytes.subarray(0, 65536)); Atomics.store(this.ctrl, 1, Math.min(bytes.length, 65536));
      Atomics.store(this.ctrl, 0, 1); Atomics.notify(this.ctrl, 0);
    },
    updateBar() {
      const el = $('#sbPy'); if (!el) return;
      el.textContent = this.status === 'ready' ? `Python ${this.version} (di peramban)` : this.status === 'failed' ? 'Python gagal dimuat' : 'Memuat Python…';
    },
  };

  const OUT_CAP = 256 * 1024, CPU_LIMIT = 15;
  class Runner {
    constructor({ con, editor, mode = 'free', examId = null, onDone, onBusy }) {
      Object.assign(this, { con, editor, mode, examId, onDone, onBusy });
      this.active = false; this.queue = []; this.waiting = false;
      con.onInput = (t) => this.send(t);
    }
    async run() {
      if (this.active) await this.stop(true);
      const code = this.editor.value;
      const con = this.con;
      con.clear(false); this.editor.markError(null);
      this.tr = { inputs: [], output: '', code, completed: false, error: null, id: null };
      this.queue = []; this.waiting = false; this.cpu = 0; this.outSize = 0;
      this.active = true; this.t0 = performance.now(); this.lastOut = '';
      this.onBusy && this.onBusy(true);
      if (Engine.status !== 'ready') {
        con.setState('running', 'Memuat Python…');
        try { await Engine.ready; }
        catch (e) { con.write(e.message + '\n', 'o-err'); con.setState('bad', 'Gagal'); this.active = false; this.onBusy && this.onBusy(false); return; }
        if (!this.active) return;
      }
      this.t0 = performance.now();
      con.setState('running', 'Berjalan'); con.showInput(true);
      this.tick = setInterval(() => this.updateState(), 250);
      Engine.cb = (m) => this.onMsg(m);
      Engine.worker.postMessage({ t: 'run', code });
    }
    onMsg(m) {
      if (!this.active) return;
      if (m.t === 'ev') {
        for (const ev of m.list) {
          this.outSize += ev.d.length;
          if (this.outSize > OUT_CAP) { this.cut('Keluaran terlalu banyak (lebih dari 256 ribu karakter). Periksa apakah ada perulangan tanpa akhir.'); return; }
          this.handle(ev);
        }
      } else if (m.t === 'need') { this.waiting = true; this.updateState(); this.feed(); }
      else if (m.t === 'done') this.done(m.status);
      else if (m.t === 'fatal') { this.con.write('\n[Python berhenti tiba-tiba: ' + m.msg + ']\n', 'o-err'); this.finish({ ok: false }); Engine.restart(); }
    }
    handle(ev) {
      const con = this.con, tr = this.tr;
      if (ev.t === 'out') { con.write(ev.d, 'o-out'); tr.output += ev.d; this.lastOut = ev.d; }
      else if (ev.t === 'err') { con.write(ev.d, 'o-err'); this.lastOut = '\n'; }
    }
    hint(d) {
      const card = h(`<div class="hint-card" role="alert"><b>${esc(d.type === 'TimeLimit' ? 'Waktu habis' : d.type)}</b>${d.line ? ` di <button class="go" type="button">baris ${d.line}</button>` : ''}
        <div>${esc(d.hint || d.msg || '')}</div></div>`);
      const go = $('.go', card); if (go) go.onclick = () => this.editor.goTo(d.line);
      this.con.card(card);
      if (d.line) this.editor.markError(d.line);
    }
    done(st) {
      const err = st.error;
      if (err) { this.tr.error = { type: err.type, msg: err.msg, line: err.line }; this.hint({ ...err, hint: st.hint }); }
      this.finish({ ok: st.ok });
    }
    cut(msg) {
      this.tr.error = { type: 'TimeLimit', msg, line: null };
      this.con.write('\n', 'o-sys'); this.hint({ type: 'TimeLimit', msg, hint: msg });
      this.finish({ ok: false }); Engine.restart();
    }
    updateState() {
      if (!this.active) return;
      if (Engine.status !== 'ready') return;
      if (!this.waiting) {
        this.cpu += 0.25;
        if (this.cpu > CPU_LIMIT) { this.cut(`Program berjalan lebih dari ${CPU_LIMIT} detik tanpa selesai. Kemungkinan ada perulangan tanpa akhir. Periksa kondisi while/for-mu.`); return; }
      }
      const secs = ((performance.now() - this.t0) / 1000).toFixed(1);
      this.con.setState(this.waiting ? 'waiting' : 'running', this.waiting ? `Menunggu input · ${secs} dtk` : `Berjalan · ${secs} dtk`);
    }
    finish(d) {
      if (!this.active) return;
      this.active = false; this.waiting = false; clearInterval(this.tick); this.con.showInput(false);
      Engine.cb = null;
      const secs = ((performance.now() - this.t0) / 1000).toFixed(2);
      this.con.write(`\n${d.ok ? 'Program selesai' : 'Program berhenti'} · ${secs} dtk\n`, 'o-sys');
      this.con.setState(d.ok ? 'ok' : 'bad', d.ok ? `Selesai · ${secs} dtk` : `Berhenti · ${secs} dtk`);
      this.tr.completed = !!d.ok; this.tr.at = Date.now();
      this.onBusy && this.onBusy(false);
      this.onDone && this.onDone(this.tr);
    }
    send(text) {
      if (!this.active) return;
      this.queue.push(text); this.feed();
    }
    feed() {
      if (!this.waiting || !this.queue.length) return;
      const text = this.queue.shift();
      this.waiting = false; this.lastOut = '\n';
      this.con.write(text + '\n', 'o-in'); this.tr.inputs.push(text); this.tr.output += text + '\n';
      Engine.send(text);
    }
    async stop(silent) {
      if (!this.active) return;
      Engine.restart();
      if (silent) { this.active = false; this.waiting = false; clearInterval(this.tick); this.con.showInput(false); this.onBusy && this.onBusy(false); return; }
      this.tr.error = { type: 'Dihentikan', msg: 'Dihentikan', line: null };
      this.hint({ type: 'Dihentikan', msg: 'Program dihentikan.', hint: 'Program dihentikan oleh kamu.' });
      this.finish({ ok: false });
    }
  }
  Engine.start();

  function runButtons(scope) {
    return {
      busy(on) {
        $$('[data-act=run]', scope).forEach((b) => { b.innerHTML = on ? `${icon('refresh')}<span class="lbl">Ulangi</span>` : `${icon('play')}<span class="lbl">Jalankan</span> <kbd>Ctrl+↵</kbd>`; });
        $$('[data-act=stop]', scope).forEach((b) => { b.disabled = !on; });
      },
    };
  }

  // ------------------------------------------------------------------
  // Halaman Compiler
  // ------------------------------------------------------------------
  const STARTER = `# Selamat datang di PyLab!
# Tekan Ctrl+Enter atau tombol Jalankan untuk menjalankan program.

nama = input("Siapa namamu? ")
umur = int(input("Berapa umurmu? "))

print("Halo,", nama)
print("Lima tahun lagi umurmu", umur + 5, "tahun")
`;

  const Compiler = {
    init() {
      const root = $('#view-compiler');
      this.files = store.get('files', null);
      if (!this.files || !this.files.length) this.files = [{ id: 'f' + Date.now(), name: 'latihan.py', code: STARTER, updated: Date.now() }];
      this.activeId = store.get('activeFile', this.files[0].id);
      if (!this.files.find((f) => f.id === this.activeId)) this.activeId = this.files[0].id;
      root.innerHTML = `
        <aside class="sidebar" aria-label="Daftar berkas">
          <div class="pane-head"><span class="pane-title">Berkas</span><span class="grow"></span>
            <button class="icon-btn sm" data-act="new" title="Berkas baru" aria-label="Berkas baru">${icon('plus', 'sm')}</button>
            <button class="icon-btn sm" data-act="open" title="Buka .py dari laptop" aria-label="Buka berkas dari laptop">${icon('open', 'sm')}</button>
          </div>
          <ul class="files" role="listbox" aria-label="Berkas"></ul>
          <div class="side-foot">Berkas tersimpan otomatis di <b>peramban ini</b>. Tekan <b>Unduh</b> (<span class="kbd">Ctrl+S</span>) untuk menyimpan salinan <b>.py</b> ke laptop.</div>
        </aside>
        <div class="work">
          <div class="toolbar">
            <button class="icon-btn" data-act="side" title="Tampilkan/sembunyikan daftar berkas" aria-label="Tampilkan/sembunyikan daftar berkas">${icon('panel')}</button>
            <label class="fname" title="Ganti nama berkas">${icon('file', 'sm')}<input aria-label="Nama berkas" spellcheck="false"></label>
            <span class="grow"></span>
            <button class="icon-btn" data-act="font-" title="Perkecil huruf" aria-label="Perkecil huruf">${icon('minus', 'sm')}</button>
            <button class="icon-btn" data-act="font+" title="Perbesar huruf" aria-label="Perbesar huruf">${icon('plus', 'sm')}</button>
            <span class="sep"></span>
            <button class="btn ghost" data-act="open">${icon('open')}<span class="lbl">Buka</span></button>
            <button class="btn ghost" data-act="download">${icon('download')}<span class="lbl">Unduh .py</span></button>
            <span class="sep"></span>
            <button class="btn" data-act="stop" disabled>${icon('stop')}<span class="lbl">Stop</span></button>
            <button class="btn run" data-act="run"></button>
          </div>
          <div class="split h"><div class="slot-ed" style="display:grid;min-height:0;min-width:0"></div><div class="gutter-drag"></div><div class="slot-con" style="display:grid;min-height:0;min-width:0"></div></div>
        </div>`;
      this.root = root;
      this.ed = new Editor({
        value: this.active().code,
        onChange: debounce((v) => this.save(v), 300),
        onRun: () => this.runner.run(),
        onSave: () => this.download(),
      });
      this.con = new Console({ historyKey: 'hist.free' });
      $('.slot-ed', root).append(this.ed.el);
      $('.slot-con', root).append(this.con.el);
      this.btns = runButtons(root);
      this.runner = new Runner({ con: this.con, editor: this.ed, onBusy: (b) => this.btns.busy(b) });
      this.btns.busy(false);
      makeSplit($('.split', root), $('.split > .gutter-drag', root), '--split', { key: 'compiler' });
      root.addEventListener('click', (e) => {
        const b = e.target.closest('[data-act]'); if (!b) return;
        const a = b.dataset.act;
        if (a === 'run') this.runner.run();
        else if (a === 'stop') this.runner.stop();
        else if (a === 'new') this.newFile();
        else if (a === 'open') this.openFile();
        else if (a === 'download') this.download();
        else if (a === 'side') { root.classList.toggle(innerWidth <= 900 ? 'show-side' : 'no-side'); }
        else if (a === 'font-') setFontSize(fontSize - 1);
        else if (a === 'font+') setFontSize(fontSize + 1);
      });
      const fn = $('.fname input', root);
      fn.addEventListener('change', () => this.rename(this.activeId, fn.value));
      fn.addEventListener('keydown', (e) => { if (e.key === 'Enter') { fn.blur(); this.ed.focus(); } });
      this.renderFiles();
    },
    active() { return this.files.find((f) => f.id === this.activeId); },
    persist() { store.set('files', this.files); store.set('activeFile', this.activeId); },
    save(v) {
      const f = this.active(); if (!f) return;
      f.code = v; f.updated = Date.now(); this.persist();
      $('#sbSave').textContent = `Tersimpan otomatis ${clock()}`;
    },
    renderFiles() {
      const ul = $('.files', this.root);
      ul.innerHTML = this.files.map((f) => `
        <li class="file ${f.id === this.activeId ? 'active' : ''}" data-id="${f.id}" role="option" aria-selected="${f.id === this.activeId}" tabindex="0">
          ${icon('file', 'sm py')}<span class="name">${esc(f.name)}</span>
          <span class="acts"><button class="icon-btn sm" data-fact="rename" aria-label="Ganti nama ${esc(f.name)}" title="Ganti nama">${icon('edit', 'sm')}</button>
          <button class="icon-btn sm" data-fact="del" aria-label="Hapus ${esc(f.name)}" title="Hapus">${icon('trash', 'sm')}</button></span></li>`).join('');
      $$('.file', ul).forEach((li) => {
        li.onclick = (e) => {
          const act = e.target.closest('[data-fact]');
          if (act) { e.stopPropagation(); act.dataset.fact === 'del' ? this.remove(li.dataset.id) : this.renamePrompt(li.dataset.id); return; }
          this.select(li.dataset.id);
        };
        li.onkeydown = (e) => { if (e.key === 'Enter') this.select(li.dataset.id); };
      });
      $('.fname input', this.root).value = this.active().name;
    },
    select(id) {
      if (id === this.activeId) return;
      this.save(this.ed.value);
      this.activeId = id; this.persist();
      this.ed.value = this.active().code;
      this.renderFiles(); this.ed.focus();
    },
    uniqueName(name) {
      name = (name || 'program').replace(/[\\/:*?"<>|]/g, '').trim() || 'program';
      if (!/\.py$/i.test(name)) name += '.py';
      const base = name.replace(/\.py$/i, ''); let n = name, i = 2;
      while (this.files.some((f) => f.name.toLowerCase() === n.toLowerCase())) n = `${base}_${i++}.py`;
      return n;
    },
    newFile(name = 'program.py', code = '') {
      this.save(this.ed.value);
      const f = { id: 'f' + Date.now() + Math.random().toString(36).slice(2, 5), name: this.uniqueName(name), code, updated: Date.now() };
      this.files.unshift(f); this.activeId = f.id; this.persist();
      this.ed.value = code; this.renderFiles(); this.ed.focus();
    },
    async openFile() {
      const f = await pickFile(); if (!f) return;
      this.newFile(f.name, f.text); toast(`${f.name} dibuka`, 'ok');
    },
    async renamePrompt(id) {
      const f = this.files.find((x) => x.id === id);
      const n = await promptBox('Ganti nama berkas', 'Nama berkas', f.name);
      if (n) this.rename(id, n);
    },
    rename(id, name) {
      const f = this.files.find((x) => x.id === id); if (!f) return;
      name = name.trim();
      if (!name || name === f.name) { this.renderFiles(); return; }
      const old = f.name; f.name = '';
      f.name = this.uniqueName(name); if (!f.name) f.name = old;
      this.persist(); this.renderFiles();
    },
    async remove(id) {
      const f = this.files.find((x) => x.id === id);
      if (!(await confirmBox('Hapus berkas?', `Berkas <b>${esc(f.name)}</b> akan dihapus dari peramban ini. Unduh dulu bila masih diperlukan.`, 'Hapus', true))) return;
      this.files = this.files.filter((x) => x.id !== id);
      if (!this.files.length) this.files = [{ id: 'f' + Date.now(), name: 'program.py', code: '', updated: Date.now() }];
      if (this.activeId === id) { this.activeId = this.files[0].id; this.ed.value = this.active().code; }
      this.persist(); this.renderFiles();
    },
    download() {
      this.save(this.ed.value);
      const f = this.active(); download(f.name, f.code);
      toast(`${f.name} diunduh ke folder Unduhan`, 'ok');
    },
  };

  // ------------------------------------------------------------------
  // Data siswa (untuk identitas pengumpulan)
  // ------------------------------------------------------------------
  let SISWA = null;
  async function loadSiswa(force) {
    if (!SISWA || force) SISWA = (await withCode(() => api('/api/siswa'))).kelas;
    return SISWA;
  }

  // ------------------------------------------------------------------
  // Tampilan hasil penilaian
  // ------------------------------------------------------------------
  function scoreClass(s, max) { return s >= max ? 'full' : s <= 0 ? 'zero' : 'part'; }
  function predikat(score, kkm = 75) {
    if (score >= 90) return 'Sangat baik'; if (score >= 80) return 'Baik'; if (score >= kkm) return 'Cukup'; return 'Perlu perbaikan';
  }
  function transcriptHtml(text) {
    return esc(text || '');
  }

  function renderResult(sub, { admin = false, override = {} } = {}) {
    const r = sub.result;
    if (!r) return '<div class="empty">Belum ada hasil penilaian.</div>';
    const low = r.total < 75;
    const run = (r.info && r.info.run) || null;
    const se = r.info && r.info.syntax_error;
    const secs = r.sections.map((sec) => `
      <div class="card r-sec">
        <div class="card-head"><h2>${esc(sec.key)}. ${esc(sec.title)}</h2><span class="grow"></span><b class="mono tnum">${fmtNum(sec.score)} <small class="muted">/ ${sec.max}</small></b></div>
        ${sec.items.map((it) => {
          const cls = scoreClass(it.score, it.max);
          const pct = Math.round((it.score / it.max) * 100);
          const ovSel = admin ? `<select class="select ov-select" data-ov="${it.key}" aria-label="Koreksi skor ${esc(it.aspek)}">
              <option value="">Otomatis (${fmtNum(it.auto ?? it.score)})</option>
              ${it.levels.map((l) => `<option value="${l}" ${override[it.key] === l ? 'selected' : ''}>${l}</option>`).join('')}</select>` : '';
          return `<div class="r-item">
            <span class="no">${it.no}</span>
            <div><div class="asp">${esc(it.aspek)}${it.manual ? ' <span class="chip info">dikoreksi guru</span>' : ''}${admin && it.flag ? ` <span class="chip warn" title="${esc(it.flag)}">${icon('flag', 'sm')}cek</span>` : ''}</div>
              <ul>${(it.notes || []).map((n) => `<li>${esc(n)}</li>`).join('')}</ul>
              ${it.tips && it.tips.length && it.score < it.max ? `<ul class="tips">${it.tips.map((n) => `<li>${esc(n)}</li>`).join('')}</ul>` : ''}
              ${admin ? `<div class="help" style="margin-top:4px">${esc(it.kriteria)}</div>` : ''}
            </div>
            <div class="r-score ${cls}">${fmtNum(it.score)}<small>/${it.max}</small>
              <div class="mini-bar"><i style="width:${pct}%"></i></div>${ovSel ? `<div style="margin-top:8px">${ovSel}</div>` : ''}</div>
          </div>`;
        }).join('')}
      </div>`).join('');
    const transcript = run ? `<details class="transcript" ${admin ? 'open' : ''}><summary>Hasil uji otomatis dengan data pengujian</summary>
        <pre class="box">${transcriptHtml(run.transcript)}${run.stderr ? `<span class="o-err">${esc(run.stderr)}</span>` : ''}</pre></details>` : '';
    return `<div class="result ${admin ? 'is-admin' : ''}">
      <div class="card score-card">
        <div class="muted" style="font-size:12px;font-weight:600">NILAI AKHIR</div>
        <div class="score-big">${fmtNum(r.total)}<small> /100</small></div>
        <div class="score-bar ${low ? 'low' : ''}"><i style="width:${Math.min(100, r.total)}%"></i></div>
        <b>${predikat(r.total)}</b>
        <div class="sec-sums">${r.sections.map((s) => `<div><span>${s.key}. ${esc(s.title)}</span><b>${fmtNum(s.score)}/${s.max}</b></div>`).join('')}</div>
        ${se ? `<div class="hint-card" style="margin-top:12px"><b>SyntaxError</b>${se.line ? ` baris ${se.line}` : ''}<div>${esc(se.msg)}</div></div>` : ''}
        <div class="help" style="margin-top:12px">Dikumpulkan ${fmtTime(sub.updated_at)}${sub.attempts > 1 ? ` · pengumpulan ke-${sub.attempts}` : ''}</div>
      </div>
      <div>${secs}${transcript}</div></div>`;
  }

  // ------------------------------------------------------------------
  // Halaman Ujian
  // ------------------------------------------------------------------
  const Exam = {
    async init() {
      const root = $('#view-ujian');
      this.root = root;
      root.innerHTML = '<div class="empty" style="grid-column:1/-1">Memuat soal…</div>';
      let info;
      try { info = await api('/api/info'); }
      catch (e) { root.innerHTML = `<div class="empty" style="grid-column:1/-1">${icon('alert')}<b>Gagal memuat ujian</b>${esc(e.message)}</div>`; return; }
      if (!info.exam) { root.innerHTML = `<div class="empty" style="grid-column:1/-1">${icon('clip')}<b>Belum ada ujian aktif</b></div>`; return; }
      this.exam = await api('/api/exam/' + info.exam.id);
      const ex = this.exam;
      this.key = 'exam.' + ex.id;
      this.draft = store.get(this.key, null) || { code: ex.starter, explain: {}, lastRun: null };
      this.draft.explain = this.draft.explain || {};
      root.innerHTML = `
        <aside class="soal" aria-label="Soal ujian">
          <div class="soal-head">
            <div class="soal-kicker">${esc(ex.subtitle)}<span class="grow"></span><span class="chip" data-open-chip></span></div>
            <h1>${esc(ex.title)}</h1>
            <div class="soal-meta"><span>${esc(ex.mapel)}</span><span>·</span><span>Kerjakan di editor, jalankan dengan data uji, lalu <b>Kumpulkan</b>.</span></div>
            <div class="tabs" role="tablist">
              <button class="tab" role="tab" data-tab="soal" aria-selected="true">${icon('book', 'sm')}Soal</button>
              <button class="tab" role="tab" data-tab="jelas" aria-selected="false">${icon('edit', 'sm')}Penjelasan <span class="count" data-jcount>0/3</span></button>
              <button class="tab" role="tab" data-tab="rubrik" aria-selected="false">${icon('table', 'sm')}Rubrik</button>
            </div>
          </div>
          <div class="soal-body">
            <div data-panel="soal" class="prose">${ex.soal_html}</div>
            <div data-panel="jelas" class="hidden">
              <p class="help" style="margin-top:0">Bagian C rubrik (10 poin). Jelaskan dengan kalimatmu sendiri dan sebutkan contoh dari programmu. Tersimpan otomatis.</p>
              <div class="explain-form">${ex.explain_fields.map((f) => `
                <div class="field"><label for="ex-${f.key}">${esc(f.label)}</label>
                  <textarea class="textarea" id="ex-${f.key}" data-explain="${f.key}" placeholder="${esc(f.hint)}"></textarea>
                  <div class="meta"><span></span><span data-len="${f.key}"></span></div></div>`).join('')}
              </div>
            </div>
            <div data-panel="rubrik" class="hidden"><div class="rubric-list">${ex.rubric.map((sec) => `
              <div class="rubric-sec"><span>${esc(sec.key)}. ${esc(sec.title)}</span><span>${sec.max}</span></div>
              ${sec.items.map((it) => `<div class="rubric-item"><span class="no">${it.no}</span><div><b>${esc(it.aspek)}</b><p>${esc(it.kriteria)}</p></div><span class="mx">${it.max}</span></div>`).join('')}`).join('')}
            </div></div>
          </div>
        </aside>
        <div class="gutter-drag"></div>
        <div class="exam-work">
          <div class="toolbar">
            <button class="icon-btn" data-act="side" title="Tampilkan/sembunyikan soal" aria-label="Tampilkan/sembunyikan soal">${icon('panel')}</button>
            <span class="fname" style="pointer-events:none">${icon('file', 'sm')}<span class="mono" style="font-size:13px">ujian_${ex.id.replace(/-/g, '_')}.py</span></span>
            <span class="grow"></span>
            <button class="btn ghost" data-act="open" title="Muat .py dari laptop">${icon('open')}<span class="lbl">Buka</span></button>
            <button class="btn ghost" data-act="download" title="Simpan salinan ke laptop">${icon('download')}<span class="lbl">Unduh .py</span></button>
            <span class="sep"></span>
            <button class="btn" data-act="stop" disabled>${icon('stop')}<span class="lbl">Stop</span></button>
            <button class="btn run" data-act="run"></button>
            <button class="btn primary" data-act="submit">${icon('send')}<span class="lbl">Kumpulkan</span></button>
          </div>
          <div class="split v"><div class="slot-ed" style="display:grid;min-height:0;min-width:0"></div><div class="gutter-drag"></div><div class="slot-con" style="display:grid;min-height:0;min-width:0"></div></div>
        </div>`;
      this.ed = new Editor({
        value: this.draft.code,
        onChange: debounce((v) => { this.draft.code = v; this.persist(); this.updateEvidence(); }, 300),
        onRun: () => this.runner.run(),
        onSave: () => this.download(),
        label: 'Editor jawaban ujian',
      });
      this.con = new Console({ historyKey: 'hist.exam', extraHead: '<span class="chip evid" data-evid title="Bukti eksekusi untuk aspek B rubrik"></span>' });
      $('.slot-ed', root).append(this.ed.el);
      $('.slot-con', root).append(this.con.el);
      this.btns = runButtons(root);
      this.runner = new Runner({
        con: this.con, editor: this.ed, mode: 'exam', examId: ex.id, onBusy: (b) => this.btns.busy(b),
        onDone: (tr) => { this.draft.lastRun = { ...tr, output: tr.output.slice(0, 30000) }; this.persist(); this.updateEvidence(); },
      });
      this.btns.busy(false);
      makeSplit($('.split', root), $('.split > .gutter-drag', root), '--split', { axis: 'y', key: 'exam-v' });
      makeSplit(root, $(':scope > .gutter-drag', root), '--soal-w', { key: 'exam-soal', px: true, min: 0.2, max: 0.6 });
      root.addEventListener('click', (e) => {
        const t = e.target.closest('[data-tab]');
        if (t) { this.tab(t.dataset.tab); return; }
        const b = e.target.closest('[data-act]'); if (!b) return;
        const a = b.dataset.act;
        if (a === 'run') this.runner.run();
        else if (a === 'stop') this.runner.stop();
        else if (a === 'download') this.download();
        else if (a === 'open') this.openFile();
        else if (a === 'submit') this.submit();
        else if (a === 'side') root.classList.toggle('no-side');
      });
      $$('[data-explain]', root).forEach((ta) => {
        ta.value = this.draft.explain[ta.dataset.explain] || '';
        ta.addEventListener('input', debounce(() => { this.draft.explain[ta.dataset.explain] = ta.value; this.persist(); this.updateExplainCount(); }, 250));
      });
      this.setOpen(info.exam_open);
      this.updateExplainCount(); this.updateEvidence();
    },
    tab(name) {
      $$('[data-tab]', this.root).forEach((t) => t.setAttribute('aria-selected', String(t.dataset.tab === name)));
      $$('[data-panel]', this.root).forEach((p) => p.classList.toggle('hidden', p.dataset.panel !== name));
    },
    setOpen(open) {
      this.open = open;
      const c = $('[data-open-chip]', this.root); if (!c) return;
      c.className = 'chip ' + (open ? 'ok' : 'bad');
      c.innerHTML = `<i class="dot"></i>${open ? 'Dibuka' : 'Ditutup'}`;
    },
    persist() {
      store.set(this.key, this.draft);
      $('#sbSave').textContent = `Jawaban tersimpan otomatis ${clock()}`;
    },
    updateExplainCount() {
      const n = this.exam.explain_fields.filter((f) => (this.draft.explain[f.key] || '').trim().length >= 8).length;
      const c = $('[data-jcount]', this.root); c.textContent = `${n}/3`; c.classList.toggle('done', n === 3);
      this.exam.explain_fields.forEach((f) => { const l = $(`[data-len="${f.key}"]`, this.root); if (l) l.textContent = `${(this.draft.explain[f.key] || '').length} karakter`; });
      return n;
    },
    evidence() {
      const lr = this.draft.lastRun;
      if (!lr) return { level: 'none', text: 'Belum dijalankan', ok: false };
      const same = lr.code === this.ed.value;
      const tv = this.exam.test_values;
      const digits = (s) => String(s).replace(/[^\d]/g, '');
      let matched = 0;
      for (const [k, v] of Object.entries(tv)) {
        if (k === 'nama') { if (lr.inputs.some((x) => x.toLowerCase().includes(v.toLowerCase()))) matched++; }
        else if (lr.inputs.some((x) => digits(x) === v || parseFloat(x) === parseFloat(v))) matched++;
      }
      const ran = lr.completed && !lr.error;
      if (!same) return { level: 'warn', text: 'Kode berubah · jalankan ulang', ok: false, matched };
      if (!ran) return { level: 'bad', text: 'Program error · perbaiki', ok: false, matched };
      if (matched < 8) return { level: 'warn', text: `Data uji ${matched}/8`, ok: false, matched };
      return { level: 'ok', text: 'Bukti lengkap', ok: true, matched };
    },
    updateEvidence() {
      const ev = this.evidence();
      const c = $('[data-evid]', this.root); if (!c) return;
      c.className = 'chip evid ' + (ev.level === 'ok' ? 'ok' : ev.level === 'bad' ? 'bad' : ev.level === 'warn' ? 'warn' : '');
      c.innerHTML = `${icon(ev.ok ? 'check' : 'info', 'sm')}Bukti: ${esc(ev.text)}`;
    },
    download() {
      this.draft.code = this.ed.value; this.persist();
      download(`ujian_${this.exam.id.replace(/-/g, '_')}.py`, this.ed.value);
      toast('Jawaban diunduh ke folder Unduhan', 'ok');
    },
    async openFile() {
      const f = await pickFile(); if (!f) return;
      if (!(await confirmBox('Ganti isi editor?', `Kode di editor ujian akan diganti dengan isi <b>${esc(f.name)}</b>.`, 'Ganti'))) return;
      this.ed.value = f.text; this.draft.code = f.text; this.persist(); this.updateEvidence();
    },
    async submit() {
      let info;
      try { info = await api('/api/info'); this.setOpen(info.exam_open); } catch (e) { toast(e.message, 'bad'); return; }
      if (!info.exam_open) { toast('Pengumpulan sedang ditutup oleh guru.', 'bad'); return; }
      this.draft.code = this.ed.value; this.persist();
      if (!this.ed.value.trim() || this.ed.value.trim() === this.exam.starter.trim()) { toast('Kode jawabanmu masih kosong.', 'bad'); return; }
      let kelasList;
      try { kelasList = await loadSiswa(); } catch (e) { toast(e.message, 'bad'); return; }
      SubmitDialog.open(this, kelasList, info);
    },
  };

  const SubmitDialog = {
    open(exam, kelasList, info) {
      const ident = store.get('identity', {});
      const ev = exam.evidence();
      const nj = exam.updateExplainCount();
      const lines = exam.ed.value.split('\n').filter((l) => l.trim() && !l.trim().startsWith('#')).length;
      const groups = {};
      kelasList.forEach((k) => (groups[k.tingkat] = groups[k.tingkat] || []).push(k));
      const body = h(`<div style="display:flex;flex-direction:column;gap:14px">
        <div class="field"><label for="sub-kelas">1. Pilih kelas</label>
          <select class="select" id="sub-kelas"><option value="">— pilih kelas —</option>
          ${Object.entries(groups).map(([t, ks]) => `<optgroup label="Kelas ${t}">${ks.map((k) => `<option value="${esc(k.kelas)}">${esc(k.kelas)}</option>`).join('')}</optgroup>`).join('')}</select></div>
        <div class="field"><label for="sub-cari">2. Pilih nama</label>
          <div class="search" style="width:100%">${icon('search', 'sm')}<input class="input" id="sub-cari" placeholder="Pilih kelas dulu" disabled style="width:100%" autocomplete="off"></div>
          <div class="name-list" role="listbox" aria-label="Nama siswa"><div class="none">Pilih kelas terlebih dahulu.</div></div></div>
        <div class="checklist">
          <div>${icon('check', 'ok')}Kode program · ${lines} baris</div>
          <div>${icon(ev.ok ? 'check' : 'alert', ev.ok ? 'ok' : 'warn')}Bukti hasil program · ${esc(ev.text)}</div>
          <div>${icon(nj === 3 ? 'check' : 'alert', nj === 3 ? 'ok' : 'warn')}Penjelasan singkat · ${nj}/3 terisi</div>
        </div>
        ${!ev.ok || nj < 3 ? `<p class="help" style="margin:-6px 0 0">${!ev.ok ? 'Jalankan program versi terakhir dengan data uji dari soal agar aspek <b>Bukti</b> mendapat nilai penuh. ' : ''}${nj < 3 ? 'Lengkapi tab <b>Penjelasan</b>. ' : ''}Kamu tetap boleh mengumpulkan sekarang${info.allow_resubmit ? ' dan mengumpulkan ulang nanti' : ''}.</p>` : ''}
        <label class="check"><input type="checkbox" id="sub-ok"><span>Identitas di atas benar dan jawaban ini adalah pekerjaanku sendiri.</span></label>
      </div>`);
      const m = modal({
        title: `Kumpulkan jawaban · ${esc(exam.exam.title)}`, body,
        foot: `<button class="btn ghost" data-close>Batal</button><button class="btn primary" data-go disabled>${icon('send')}Kumpulkan</button>`,
      });
      const sel = $('#sub-kelas', body), cari = $('#sub-cari', body), list = $('.name-list', body), ok = $('#sub-ok', body), go = $('[data-go]', m.dlg);
      let chosen = null;
      const refresh = () => { go.disabled = !(sel.value && chosen && ok.checked); };
      const renderNames = () => {
        const k = kelasList.find((x) => x.kelas === sel.value);
        if (!k) { list.innerHTML = '<div class="none">Pilih kelas terlebih dahulu.</div>'; cari.disabled = true; cari.placeholder = 'Pilih kelas dulu'; return; }
        cari.disabled = false; cari.placeholder = `Cari nama di ${k.kelas} (${k.siswa.length} siswa)`;
        const q = cari.value.trim().toLowerCase();
        const items = k.siswa.filter((s) => !q || s.nama.toLowerCase().includes(q));
        list.innerHTML = items.length ? items.map((s) => `<button type="button" role="option" data-id="${s.id}" aria-selected="${chosen === s.id}">${esc(s.nama)}</button>`).join('') : '<div class="none">Nama tidak ditemukan.</div>';
      };
      sel.onchange = () => { chosen = null; cari.value = ''; renderNames(); refresh(); if (sel.value) cari.focus(); };
      cari.oninput = renderNames;
      list.onclick = (e) => { const b = e.target.closest('[data-id]'); if (!b) return; chosen = b.dataset.id; renderNames(); refresh(); };
      ok.onchange = refresh;
      if (ident.kelas && kelasList.some((k) => k.kelas === ident.kelas)) {
        sel.value = ident.kelas; chosen = ident.siswa_id; renderNames();
        const b = $(`[data-id="${chosen}"]`, list); if (!b) chosen = null; else b.scrollIntoView({ block: 'nearest' });
      }
      refresh();
      go.onclick = async () => {
        go.disabled = true; go.innerHTML = `${icon('refresh')}Menilai…`;
        const lr = exam.draft.lastRun;
        try {
          const res = await withCode(() => api(`/api/exam/${exam.exam.id}/submit`, {
            method: 'POST', body: {
              kelas: sel.value, siswa_id: chosen, code: exam.ed.value, explain: exam.draft.explain, device: DEVICE,
              client_evidence: lr ? { inputs: lr.inputs, output: lr.output, completed: lr.completed, error: lr.error, same_code: lr.code === exam.ed.value } : null,
            },
          }));
          store.set('identity', { kelas: sel.value, siswa_id: chosen });
          const toks = store.get('tokens', []).filter((t) => t.token !== res.token);
          toks.unshift({ token: res.token, exam_id: exam.exam.id, nama: res.nama, kelas: res.kelas, at: Date.now() });
          store.set('tokens', toks.slice(0, 30));
          m.setTitle(`${icon('check')} Jawaban terkirim`);
          m.dlg.classList.add('wide');
          if (res.submission) m.setBody(`<p style="margin:0">Terima kasih, <b>${esc(res.nama)}</b> (${esc(res.kelas)}). Berikut hasil penilaian otomatis berdasarkan rubrik:</p>${renderResult(res.submission)}`);
          else m.setBody(`<div class="empty">${icon('check')}<b>Jawaban ${esc(res.nama)} sudah diterima</b>Nilai akan tampil di menu <b>Nilai Saya</b> setelah dirilis guru.</div>`);
          m.setFoot(`<button class="btn" data-close>Tutup</button><a class="btn primary" href="#/nilai" data-close>${icon('award')}Buka Nilai Saya</a>`);
          toast('Jawaban berhasil dikumpulkan', 'ok');
        } catch (e) {
          toast(e.message, 'bad', 5000); go.disabled = false; go.innerHTML = `${icon('send')}Kumpulkan`;
        }
      };
    },
  };

  // ------------------------------------------------------------------
  // Halaman Nilai Saya
  // ------------------------------------------------------------------
  const Nilai = {
    async render() {
      const root = $('#view-nilai');
      const toks = store.get('tokens', []);
      root.innerHTML = `<div class="page"><div class="page-inner">
        <div class="page-head"><div><h1>Nilai Saya</h1><p>Hasil ujian yang dikumpulkan dari perangkat ini.</p></div><span class="grow"></span>
        <button class="btn" data-act="reload">${icon('refresh')}Muat ulang</button></div><div data-body></div></div></div>`;
      $('[data-act=reload]', root).onclick = () => this.render();
      const body = $('[data-body]', root);
      if (!toks.length) {
        body.innerHTML = `<div class="card empty">${icon('award')}<b>Belum ada pengumpulan dari perangkat ini</b>Setelah mengumpulkan di menu <a href="#/ujian">Ujian</a>, nilai dan rincian penilaiannya muncul di sini.</div>`;
        return;
      }
      body.innerHTML = '<div class="card empty">Memuat…</div>';
      let data;
      try { data = await api('/api/results', { method: 'POST', body: { tokens: toks.map((t) => t.token) } }); }
      catch (e) { body.innerHTML = `<div class="card empty">${icon('alert')}<b>Gagal memuat</b>${esc(e.message)}</div>`; return; }
      const list = data.results;
      if (!list.length) { body.innerHTML = `<div class="card empty">${icon('info')}<b>Data tidak ditemukan</b>Pengumpulan mungkin sudah dihapus guru.</div>`; return; }
      body.innerHTML = `<div class="my-list"><div class="card" style="overflow:hidden">${list.map((r, i) => `
        <button class="my-item ${i === 0 ? 'active' : ''}" data-i="${i}"><div><b>${esc(r.nama)}</b><div class="help">${esc(r.kelas)} · ${fmtTime(r.updated_at)}</div></div>
        <span class="sc">${r.hidden ? '<span class="chip">belum dirilis</span>' : fmtNum(r.score)}</span></button>`).join('')}</div><div data-detail></div></div>`;
      const show = (i) => {
        $$('.my-item', body).forEach((b) => b.classList.toggle('active', +b.dataset.i === i));
        const r = list[i];
        $('[data-detail]', body).innerHTML = r.hidden
          ? `<div class="card empty">${icon('lock')}<b>Nilai belum dirilis</b>Jawaban sudah diterima. Guru akan merilis nilai setelah pemeriksaan.</div>`
          : renderResult(r);
      };
      $$('.my-item', body).forEach((b) => (b.onclick = () => show(+b.dataset.i)));
      show(0);
    },
  };

  // ------------------------------------------------------------------
  // Halaman Admin
  // ------------------------------------------------------------------
  const Admin = {
    tab: 'ringkasan',
    kelas: '',
    get token() { return sessionStorage.getItem('pylab.admin'); },
    async render() {
      const root = $('#view-admin');
      if (!this.token) return this.login(root);
      root.classList.remove('locked');
      try { this.ov = await api('/api/admin/overview', { admin: true }); }
      catch (e) { if (!this.token) return; root.innerHTML = `<div class="empty">${icon('alert')}<b>Gagal memuat</b>${esc(e.message)}</div>`; return; }
      const ov = this.ov;
      const groups = {};
      ov.kelas.forEach((k) => (groups[k.tingkat] = groups[k.tingkat] || []).push(k));
      const aktif = ov.settings.tingkat.split(',');
      root.innerHTML = `
        <div class="admin-bar">
          <div class="tabs" role="tablist">
            ${[['ringkasan', 'chart', 'Ringkasan'], ['kumpul', 'users', 'Pengumpulan'], ['rekap', 'table', 'Rekap Nilai'], ['atur', 'sliders', 'Pengaturan']]
              .map(([k, ic, l]) => `<button class="tab" role="tab" data-atab="${k}" aria-selected="${this.tab === k}">${icon(ic, 'sm')}${l}</button>`).join('')}
          </div>
          <span class="grow"></span>
          <select class="select" data-kelas aria-label="Filter kelas">
            <option value="">Semua peserta (${aktif.join(', ')})</option>
            <optgroup label="Per tingkat">${Object.keys(groups).map((t) => `<option value="tingkat:${t}">Tingkat ${t}</option>`).join('')}</optgroup>
            ${Object.entries(groups).map(([t, ks]) => `<optgroup label="Kelas ${t}">${ks.map((k) => `<option value="${esc(k.kelas)}">${esc(k.kelas)} (${k.jumlah})</option>`).join('')}</optgroup>`).join('')}
          </select>
          <button class="icon-btn" data-act="refresh" title="Muat ulang" aria-label="Muat ulang">${icon('refresh')}</button>
          <button class="btn ghost" data-act="logout">${icon('logout')}<span class="lbl">Keluar</span></button>
        </div>
        <div class="page"><div class="page-inner" data-abody></div></div>`;
      const sel = $('[data-kelas]', root); sel.value = this.kelas;
      sel.onchange = () => { this.kelas = sel.value; this.show(); };
      $$('[data-atab]', root).forEach((b) => (b.onclick = () => { this.tab = b.dataset.atab; $$('[data-atab]', root).forEach((x) => x.setAttribute('aria-selected', String(x === b))); this.show(); }));
      $('[data-act=refresh]', root).onclick = () => this.show();
      $('[data-act=logout]', root).onclick = async () => { try { await api('/api/admin/logout', { method: 'POST', body: {}, admin: true }); } catch { /* */ } sessionStorage.removeItem('pylab.admin'); this.render(); };
      this.show();
    },
    login(root) {
      root.classList.add('locked');
      root.innerHTML = `<div class="login"><form class="card" autocomplete="off">
        <span class="brand-mark" style="width:36px;height:36px;border-radius:9px">${icon('lock')}</span>
        <h1>Halaman Guru</h1><p class="help" style="margin:0 0 14px">Masukkan PIN admin untuk melihat nilai, kode siswa, dan analisis.</p>
        <div class="field"><label for="pin">PIN</label><input class="input pin-input" id="pin" type="password" inputmode="numeric" maxlength="12" autocomplete="off" required></div>
        <p class="help" data-err style="color:var(--danger);min-height:18px;margin:8px 0"></p>
        <button class="btn primary" style="width:100%;height:36px">Masuk</button>
        <p class="help" style="margin:12px 0 0">PIN ditentukan guru saat memasang PyLab online (variabel ADMIN_PIN di Vercel).</p></form></div>`;
      const f = $('form', root), pin = $('#pin', root);
      pin.style.color = 'var(--text)'; pin.style.setProperty('--x', '1');
      $('.brand-mark .i', root).style.cssText = 'color:var(--accent);width:18px;height:18px';
      setTimeout(() => pin.focus(), 50);
      f.onsubmit = async (e) => {
        e.preventDefault();
        try { const r = await api('/api/admin/login', { method: 'POST', body: { pin: pin.value } }); sessionStorage.setItem('pylab.admin', r.token); this.render(); }
        catch (err) { $('[data-err]', root).textContent = err.message; pin.select(); }
      };
    },
    q() { return this.kelas ? `?kelas=${encodeURIComponent(this.kelas)}` : ''; },
    body() { return $('[data-abody]', $('#view-admin')); },
    async show() {
      const b = this.body(); if (!b) return;
      b.innerHTML = '<div class="card empty">Memuat…</div>';
      try {
        if (this.tab === 'ringkasan') await this.ringkasan(b);
        else if (this.tab === 'kumpul') await this.kumpul(b);
        else if (this.tab === 'rekap') await this.rekap(b);
        else await this.atur(b);
      } catch (e) { b.innerHTML = `<div class="card empty">${icon('alert')}<b>Gagal memuat</b>${esc(e.message)}</div>`; }
    },
    kelasLabel() { return this.kelas ? this.kelas.replace('tingkat:', 'Tingkat ') : 'semua peserta'; },

    async ringkasan(b) {
      const a = await api('/api/admin/analytics' + this.q(), { admin: true });
      const maxH = Math.max(1, ...a.hist);
      const pctSub = a.students ? Math.round((a.submitted / a.students) * 100) : 0;
      const items = [...a.per_item].sort((x, y) => x.pct - y.pct);
      b.innerHTML = `
        <div class="page-head"><div><h1>Ringkasan</h1><p>${esc(this.ov.exams[0] ? this.ov.exams[0].title : '')} · ${esc(this.kelasLabel())} · KKM ${a.kkm}</p></div><span class="grow"></span></div>
        <div class="kpis">
          <div class="card kpi"><div class="k">Terkumpul</div><div class="v">${a.submitted}<span class="muted" style="font-size:14px"> / ${a.students}</span></div><div class="s">${pctSub}% siswa</div></div>
          <div class="card kpi"><div class="k">Rata-rata</div><div class="v">${fmtNum(a.avg)}</div><div class="s">simpangan ${fmtNum(a.stdev)}</div></div>
          <div class="card kpi"><div class="k">Median</div><div class="v">${fmtNum(a.median)}</div><div class="s">nilai tengah</div></div>
          <div class="card kpi"><div class="k">Tertinggi</div><div class="v">${fmtNum(a.max)}</div><div class="s">terendah ${fmtNum(a.min)}</div></div>
          <div class="card kpi"><div class="k">Tuntas (≥ ${a.kkm})</div><div class="v">${a.tuntas}</div><div class="s">${a.submitted ? Math.round((a.tuntas / a.submitted) * 100) : 0}% dari yang mengumpulkan</div></div>
          <div class="card kpi"><div class="k">Belum tuntas</div><div class="v" style="color:${a.submitted - a.tuntas ? 'var(--danger)' : 'inherit'}">${a.submitted - a.tuntas}</div><div class="s">perlu remedial</div></div>
        </div>
        <div class="grid-2">
          <div class="card"><div class="card-head">${icon('chart', 'sm')}<h2>Distribusi nilai</h2></div><div class="card-body">
            ${a.submitted ? `<div class="hist">${a.hist.map((n, i) => `<div class="b" title="${i * 10}–${i === 9 ? 100 : i * 10 + 9}: ${n} siswa"><span class="n">${n || ''}</span><div class="bar ${i * 10 + 9 < a.kkm ? 'low' : ''}" style="height:${(n / maxH) * 100}%"></div></div>`).join('')}</div>
            <div class="hist-x">${a.hist.map((_, i) => `<span>${i * 10}</span>`).join('')}</div>
            <p class="help" style="margin:8px 0 0">Batang oranye berada di bawah KKM.</p>` : '<div class="empty">Belum ada pengumpulan.</div>'}
          </div></div>
          <div class="card"><div class="card-head">${icon('flag', 'sm')}<h2>Capaian per aspek rubrik</h2><span class="grow"></span><span class="help">urut dari terlemah</span></div><div class="card-body">
            ${a.submitted ? `<div class="hbars">${items.map((it) => `<div class="hbar"><span class="t" title="${esc(it.aspek)}">${it.no}. ${esc(it.aspek)}</span>
              <span class="tr"><i class="${it.pct < 50 ? 'low' : it.pct < 75 ? 'mid' : ''}" style="width:${it.pct}%"></i></span><span class="p">${Math.round(it.pct)}%</span></div>`).join('')}</div>` : '<div class="empty">Belum ada data.</div>'}
          </div></div>
          <div class="card"><div class="card-head">${icon('users', 'sm')}<h2>Per kelas</h2></div>
            <div class="tbl-wrap" style="max-height:340px"><table class="tbl"><thead><tr><th>Kelas</th><th class="num">Kumpul</th><th class="num">Rata²</th><th class="num">Min</th><th class="num">Maks</th><th class="num">Tuntas</th></tr></thead><tbody>
            ${a.per_class.map((c) => `<tr class="click" data-k="${esc(c.kelas)}"><td><b>${esc(c.kelas)}</b></td><td class="num">${c.submitted}/${c.total}</td><td class="num">${fmtNum(c.avg)}</td><td class="num">${fmtNum(c.min)}</td><td class="num">${fmtNum(c.max)}</td><td class="num">${c.tuntas}</td></tr>`).join('') || '<tr><td colspan="6" class="muted">Tidak ada data.</td></tr>'}
            </tbody></table></div></div>
          <div class="card"><div class="card-head">${icon('alert', 'sm')}<h2>Temuan &amp; kemiripan kode</h2></div><div class="card-body">
            ${a.issues.length ? `<div class="hbars" style="margin-bottom:14px">${a.issues.map(([k, v]) => `<div class="hbar"><span class="t">${esc(k)}</span><span class="tr"><i class="low" style="width:${(v / a.submitted) * 100}%"></i></span><span class="p">${v}</span></div>`).join('')}</div>` : '<p class="help" style="margin-top:0">Tidak ada temuan umum.</p>'}
            <div class="label" style="margin-bottom:6px">Pasangan kode sangat mirip (≥ 85%)</div>
            ${a.similar.length ? `<table class="tbl"><tbody>${a.similar.slice(0, 12).map((p) => `<tr><td><a href="javascript:void 0" data-sub="${p.a.id}">${esc(p.a.nama)}</a> <span class="muted">${esc(p.a.kelas)}</span></td><td class="muted">↔</td><td><a href="javascript:void 0" data-sub="${p.b.id}">${esc(p.b.nama)}</a> <span class="muted">${esc(p.b.kelas)}</span></td><td class="num"><b>${Math.round(p.ratio * 100)}%</b></td></tr>`).join('')}</tbody></table>` : '<p class="help" style="margin:0">Tidak ditemukan kode yang sangat mirip.</p>'}
          </div></div>
        </div>`;
      $$('tr[data-k]', b).forEach((tr) => (tr.onclick = () => { this.kelas = tr.dataset.k; $('[data-kelas]').value = this.kelas; this.show(); }));
      $$('[data-sub]', b).forEach((x) => (x.onclick = () => this.drawer(+x.dataset.sub)));
    },

    async kumpul(b) {
      const d = await api('/api/admin/submissions' + this.q(), { admin: true });
      const kkm = +this.ov.settings.kkm;
      b.innerHTML = `
        <div class="page-head"><div><h1>Pengumpulan</h1><p>${d.items.length} jawaban · ${esc(this.kelasLabel())}. Klik baris untuk melihat kode, uji otomatis, dan mengoreksi skor.</p></div><span class="grow"></span>
          <div class="search">${icon('search', 'sm')}<input class="input" data-q placeholder="Cari nama…"></div>
          <button class="btn" data-act="regrade">${icon('refresh')}Nilai ulang semua</button></div>
        <div class="card"><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Nama</th><th>Kelas</th><th class="num">Nilai</th><th class="num">A /85</th><th class="num">B /5</th><th class="num">C /10</th><th>Penanda</th><th class="num">Ke-</th><th>Waktu</th></tr></thead>
        <tbody>${d.items.map((r) => `<tr class="click" data-id="${r.id}" data-name="${esc(r.nama.toLowerCase())}">
          <td><b>${esc(r.nama)}</b></td><td>${esc(r.kelas)}</td>
          <td class="num"><span class="score-pill ${r.score < kkm ? 'low' : ''}">${fmtNum(r.score)}</span></td>
          <td class="num">${fmtNum(r.sections.A)}</td><td class="num">${fmtNum(r.sections.B)}</td><td class="num">${fmtNum(r.sections.C)}</td>
          <td><span class="flags">${r.flags.map((f) => ({ batasan: '<span class="chip bad">if/for/def</span>', error: '<span class="chip bad">error</span>', manual: '<span class="chip info">dikoreksi</span>', 'tanpa-bukti': '<span class="chip warn">tanpa bukti</span>' }[f] || '')).join('')}</span></td>
          <td class="num">${r.attempts}</td><td class="muted">${fmtTime(r.updated_at)}</td></tr>`).join('') || '<tr><td colspan="9" class="empty">Belum ada pengumpulan.</td></tr>'}</tbody></table></div></div>`;
      $('[data-q]', b).oninput = (e) => { const q = e.target.value.toLowerCase(); $$('tr[data-id]', b).forEach((tr) => tr.classList.toggle('hidden', !tr.dataset.name.includes(q))); };
      $$('tr[data-id]', b).forEach((tr) => (tr.onclick = () => this.drawer(+tr.dataset.id)));
      $('[data-act=regrade]', b).onclick = async (e) => {
        if (!(await confirmBox('Nilai ulang semua?', `Semua jawaban (${esc(this.kelasLabel())}) akan dinilai ulang otomatis. Koreksi manual guru tetap dipertahankan.`, 'Nilai ulang'))) return;
        e.target.disabled = true;
        try { const r = await api('/api/admin/regrade-all' + this.q(), { method: 'POST', body: {}, admin: true }); toast(`${r.count} jawaban dinilai ulang`, 'ok'); this.show(); }
        catch (err) { toast(err.message, 'bad'); e.target.disabled = false; }
      };
    },

    async rekap(b) {
      const d = await api('/api/admin/rekap' + this.q(), { admin: true });
      const done = d.rows.filter((r) => r.status === 'Sudah').length;
      b.innerHTML = `
        <div class="page-head"><div><h1>Rekap Nilai Rapor</h1><p>${esc(this.kelasLabel())} · ${done}/${d.rows.length} sudah mengumpulkan · nilai dibulatkan untuk rapor.</p></div><span class="grow"></span>
          <button class="btn" data-act="copy" title="Salin kolom nilai sesuai urutan, siap ditempel ke Excel/aplikasi rapor">${icon('copy')}Salin kolom nilai</button>
          <button class="btn" data-act="csv">${icon('download')}CSV</button>
          <button class="btn primary" data-act="xlsx">${icon('download')}Unduh Excel</button></div>
        ${!this.kelas ? `<p class="help" style="margin-top:-6px">${icon('info', 'sm')} Pilih satu kelas di kanan atas agar urutan nama sama dengan daftar rapor kelas.</p>` : ''}
        <div class="card"><div class="tbl-wrap"><table class="tbl"><thead><tr><th class="num">No</th><th>NIS</th><th>Nama</th><th>Kelas</th><th class="num">Nilai</th><th class="c">Predikat</th><th>Status</th><th>Catatan</th></tr></thead>
        <tbody>${d.rows.map((r, i) => `<tr ${r.sub_id ? `class="click" data-id="${r.sub_id}"` : ''}><td class="num muted">${i + 1}</td><td class="mono muted">${esc(r.nis)}</td><td><b>${esc(r.nama)}</b></td><td>${esc(r.kelas)}</td>
          <td class="num"><span class="score-pill ${r.nilai === null ? 'none' : r.nilai < d.kkm ? 'low' : ''}">${r.nilai ?? '–'}</span></td><td class="c">${r.predikat}</td>
          <td>${r.status === 'Sudah' ? '<span class="chip ok">Sudah</span>' : '<span class="chip">Belum</span>'}</td><td class="muted">${esc(r.note || '')}</td></tr>`).join('')}</tbody></table></div></div>`;
      $$('tr[data-id]', b).forEach((tr) => (tr.onclick = () => this.drawer(+tr.dataset.id)));
      const url = (fmt) => `/api/admin/export?format=${fmt}&t=${encodeURIComponent(this.token)}${this.kelas ? '&kelas=' + encodeURIComponent(this.kelas) : ''}`;
      $('[data-act=xlsx]', b).onclick = () => { location.href = url('xlsx'); };
      $('[data-act=csv]', b).onclick = () => { location.href = url('csv'); };
      $('[data-act=copy]', b).onclick = () => copyText(d.rows.map((r) => (r.nilai ?? '')).join('\n'), `${d.rows.length} nilai disalin (urutan sesuai tabel)`);
    },

    async atur(b) {
      const ov = await api('/api/admin/overview', { admin: true });
      this.ov = ov;
      const s = ov.settings, aktif = s.tingkat.split(',');
      b.innerHTML = `
        <div class="page-head"><div><h1>Pengaturan</h1><p>Penilai Python ${esc(ov.python)} · ${ov.kelas.reduce((n, k) => n + k.jumlah, 0)} siswa terdaftar di ${ov.kelas.length} kelas.</p></div></div>
        <div class="settings-grid">
          <div class="card"><div class="card-head">${icon('clip', 'sm')}<h2>Ujian</h2></div><div class="card-body">
            ${[['exam_open', 'Pengumpulan dibuka', 'Siswa dapat menekan Kumpulkan.'], ['show_scores', 'Tampilkan nilai ke siswa', 'Nilai & rincian langsung tampil setelah mengumpulkan.'], ['allow_resubmit', 'Izinkan kumpul ulang', 'Pengumpulan terakhir yang dipakai; riwayat tetap tersimpan.']]
              .map(([k, t, d]) => `<div class="set-row"><div class="t"><b>${t}</b><span>${d}</span></div><label class="switch"><input type="checkbox" data-set="${k}" ${s[k] === '1' ? 'checked' : ''}><span class="track"></span></label></div>`).join('')}
            <div class="set-row"><div class="t"><b>KKM</b><span>Batas tuntas untuk analisis & predikat.</span></div><input class="input" type="number" min="0" max="100" style="width:80px" data-kkm value="${esc(s.kkm)}"></div>
            <div class="set-row"><div class="t"><b>Tingkat peserta</b><span>Kelas yang muncul saat siswa memilih identitas.</span></div>
              <div style="display:flex;gap:12px">${['X', 'XI', 'XII'].map((t) => `<label class="check"><input type="checkbox" data-tingkat="${t}" ${aktif.includes(t) ? 'checked' : ''}>${t}</label>`).join('')}</div></div>
          </div></div>
          <div class="card"><div class="card-head">${icon('lock', 'sm')}<h2>Kode ujian</h2></div><div class="card-body">
            <p class="help" style="margin:0 0 10px">Siswa memasukkan kode ini sekali saat mengumpulkan jawaban, supaya orang di luar kelas tidak bisa memakai tautan ujian. Bagikan di kelas (tulis di papan tulis).</p>
            <div class="code-big mono" data-code>${esc(s.exam_code || '— nonaktif —')}</div>
            <div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap">
              <button class="btn" data-act="newcode">${icon('refresh', 'sm')}Buat kode baru</button>
              <button class="btn ghost" data-act="setcode">Atur sendiri</button>
              <button class="btn ghost" data-act="nocode">Nonaktifkan</button>
            </div>
          </div></div>
          <div class="card"><div class="card-head">${icon('users', 'sm')}<h2>Daftar siswa</h2></div><div class="card-body">
            <p class="help" style="margin:0 0 10px">${ov.roster_count ? `<b>${ov.roster_count}</b> siswa di <b>${ov.kelas.length}</b> kelas tersimpan.` : '<b style="color:var(--danger)">Belum ada daftar siswa.</b> Unggah dulu agar siswa bisa memilih kelas dan nama.'}
              Unggah <b>ROMBEL.xlsx</b> (sheet X, XI, XII) atau <b>siswa.json</b>. Data lama diganti. Nilai yang sudah masuk tidak terhapus.</p>
            <button class="btn" data-act="roster">${icon('file', 'sm')}Unggah daftar siswa…</button>
          </div></div>
          <div class="card"><div class="card-head">${icon('lock', 'sm')}<h2>PIN admin</h2></div><div class="card-body">
            <p class="help" style="margin:0">Pada versi online, PIN diatur lewat variabel <span class="mono">ADMIN_PIN</span> di pengaturan proyek Vercel (Settings → Environment Variables), lalu Redeploy.</p>
          </div></div>
          <div class="card"><div class="card-head">${icon('refresh', 'sm')}<h2>Pemeliharaan</h2></div><div class="card-body">
            <div class="set-row"><div class="t"><b>Nilai ulang semua jawaban</b><span>Jalankan ulang penilaian otomatis untuk semua kelas. Koreksi manual dipertahankan.</span></div><button class="btn" data-act="regrade">Nilai ulang</button></div>
          </div></div>
        </div>`;
      const save = async (patch, msg = 'Pengaturan disimpan') => {
        try { const r = await api('/api/admin/settings', { method: 'POST', body: patch, admin: true }); this.ov.settings = r.settings; toast(msg, 'ok'); }
        catch (e) { toast(e.message, 'bad'); }
      };
      $$('[data-set]', b).forEach((c) => (c.onchange = () => save({ [c.dataset.set]: c.checked })));
      $('[data-kkm]', b).onchange = (e) => save({ kkm: e.target.value });
      $$('[data-tingkat]', b).forEach((c) => (c.onchange = () => save({ tingkat: $$('[data-tingkat]', b).filter((x) => x.checked).map((x) => x.dataset.tingkat) })));
      const refreshCode = async (patch, msg) => { await save(patch, msg); $('[data-code]', b).textContent = this.ov.settings.exam_code || '— nonaktif —'; };
      $('[data-act=newcode]', b).onclick = () => refreshCode({ regen_code: true }, 'Kode ujian baru dibuat');
      $('[data-act=nocode]', b).onclick = async () => { if (await confirmBox('Nonaktifkan kode ujian?', 'Siapa pun yang memegang tautan ini bisa membuka daftar siswa dan mengumpulkan jawaban.', 'Nonaktifkan', true)) refreshCode({ exam_code: '' }, 'Kode ujian dinonaktifkan'); };
      $('[data-act=setcode]', b).onclick = async () => { const v = await promptBox('Atur kode ujian', 'Kode 3–12 huruf/angka:', this.ov.settings.exam_code || ''); if (v) refreshCode({ exam_code: v }, 'Kode ujian diganti'); };
      $('[data-act=roster]', b).onclick = async () => {
        const f = await pickFile('.xlsx,.json', true); if (!f) return;
        const m = modal({ title: 'Mengunggah daftar siswa…', body: '<p style="margin:0">Memproses berkas, mohon tunggu.</p>', foot: '' });
        try {
          const kind = /\.json$/i.test(f.name) ? 'json' : 'xlsx';
          const r = await api('/api/admin/siswa', { method: 'POST', body: { kind, data: kind === 'json' ? f.text : f.b64 }, admin: true });
          m.close(); toast(`${r.siswa} siswa di ${r.kelas} kelas tersimpan`, 'ok'); SISWA = null; this.atur(b);
        } catch (e) { m.close(); toast(e.message, 'bad', 6000); }
      };
      $('[data-act=regrade]', b).onclick = async (e) => {
        if (!(await confirmBox('Nilai ulang semua?', 'Proses ini bisa memakan waktu beberapa menit untuk ratusan jawaban.', 'Nilai ulang'))) return;
        e.target.disabled = true; e.target.textContent = 'Memproses…';
        try { const r = await api('/api/admin/regrade-all', { method: 'POST', body: {}, admin: true }); toast(`${r.count} jawaban dinilai ulang`, 'ok'); }
        catch (err) { toast(err.message, 'bad'); }
        e.target.disabled = false; e.target.textContent = 'Nilai ulang';
      };
    },

    async drawer(id) {
      let d;
      try { d = await api('/api/admin/submission/' + id, { admin: true }); } catch (e) { toast(e.message, 'bad'); return; }
      $$('.drawer, .drawer-bg').forEach((x) => x.remove());
      const kkm = +this.ov.settings.kkm;
      const bg = h('<div class="drawer-bg"></div>');
      const dr = h(`<aside class="drawer" role="dialog" aria-modal="true" aria-label="Detail jawaban ${esc(d.nama)}">
        <div class="drawer-head"><div><h2>${esc(d.nama)}</h2><div class="sub"><span>${esc(d.kelas)}</span><span>NIS ${esc(d.nis)}</span><span>${fmtTime(d.updated_at)}</span><span>pengumpulan ke-${d.attempts}</span><span class="mono">${esc(d.ip || '')}</span></div></div>
          <div class="big" style="color:${d.score < kkm ? 'var(--danger)' : 'var(--ok)'}" data-total>${fmtNum(d.score)}<small>dari 100</small></div>
          <button class="icon-btn" data-x aria-label="Tutup">${icon('x')}</button></div>
        <div class="drawer-tabs tabs" role="tablist">
          ${[['nilai', 'Penilaian'], ['kode', 'Kode'], ['jelas', 'Penjelasan'], ['riwayat', `Riwayat (${d.history.length})`]].map(([k, l], i) => `<button class="tab" data-dtab="${k}" aria-selected="${i === 0}">${l}</button>`).join('')}
          ${d.similar.length ? `<span class="chip warn" style="margin:auto 0 auto auto" title="Kode mirip dengan jawaban lain">${icon('compare', 'sm')}mirip ${Math.round(d.similar[0].ratio * 100)}%</span>` : ''}
        </div>
        <div class="drawer-body"></div>
        <div class="drawer-foot">
          <button class="btn danger" data-act="del">${icon('trash')}Hapus</button>
          <button class="btn" data-act="regrade">${icon('refresh')}Nilai ulang</button>
          <span class="grow"></span>
          <button class="btn" data-act="dl">${icon('download')}Unduh .py</button>
          <button class="btn primary" data-act="save">${icon('check')}Simpan koreksi</button>
        </div></aside>`);
      document.body.append(bg, dr);
      requestAnimationFrame(() => { bg.classList.add('show'); dr.classList.add('show'); });
      const close = () => { bg.remove(); dr.remove(); document.removeEventListener('keydown', onKey); };
      const onKey = (e) => { if (e.key === 'Escape' && !document.querySelector('dialog[open]')) close(); };
      document.addEventListener('keydown', onKey);
      bg.onclick = close; $('[data-x]', dr).onclick = close;
      const body = $('.drawer-body', dr);
      const ov = { ...d.override };
      let note = d.note || '';
      const tabs = {
        nilai: () => {
          body.innerHTML = `${d.similar.length ? `<div class="hint-card" style="background:var(--warn-soft);border-color:transparent;margin:0 0 12px"><b style="color:var(--warn)">Kode mirip</b> dengan: ${d.similar.map((s) => `<a href="javascript:void 0" data-sub="${s.id}">${esc(s.nama)} (${esc(s.kelas)}) ${Math.round(s.ratio * 100)}%</a>`).join(', ')}</div>` : ''}
            ${renderResult(d, { admin: true, override: ov })}
            <div class="field" style="margin-top:12px"><label for="gnote">Catatan guru (ikut di ekspor rapor)</label><textarea class="textarea" id="gnote" style="min-height:60px">${esc(note)}</textarea></div>`;
          $$('[data-ov]', body).forEach((s) => (s.onchange = () => { if (s.value === '') delete ov[s.dataset.ov]; else ov[s.dataset.ov] = +s.value; }));
          $('#gnote', body).oninput = (e) => { note = e.target.value; };
          $$('[data-sub]', body).forEach((x) => (x.onclick = () => this.drawer(+x.dataset.sub)));
        },
        kode: () => {
          body.innerHTML = `<div class="toolbar-row" style="margin-bottom:8px"><span class="help">${d.code.split('\n').length} baris · hanya baca</span><span class="grow"></span><button class="btn sm" data-act="copycode">${icon('copy', 'sm')}Salin</button></div><div class="code-view"></div>`;
          const ed = new Editor({ value: d.code, readOnly: true, label: 'Kode siswa' });
          $('.code-view', body).append(ed.el);
          const err = d.result && d.result.info && d.result.info.run && d.result.info.run.error;
          if (err && err.line) ed.markError(err.line);
          else if (d.result && d.result.info && d.result.info.syntax_error) ed.markError(d.result.info.syntax_error.line);
          $('[data-act=copycode]', body).onclick = () => copyText(d.code, 'Kode disalin');
        },
        jelas: () => {
          const ex = d.explain || {};
          body.innerHTML = [['variabel', 'Variabel'], ['tipe', 'Tipe data'], ['operator', 'Operator']].map(([k, l]) => `<div class="card" style="margin-bottom:10px"><div class="card-head"><h2>${l}</h2></div><div class="card-body" style="white-space:pre-wrap">${ex[k] ? esc(ex[k]) : '<span class="muted">(kosong)</span>'}</div></div>`).join('')
            + `<div class="card"><div class="card-head"><h2>Bukti eksekusi siswa</h2><span class="grow"></span>${d.evidence.exists ? `<span class="chip ${d.evidence.same_code ? 'ok' : 'warn'}">${d.evidence.same_code ? 'kode sama' : 'kode berbeda'}</span>${d.evidence.verified === false ? '<span class="chip warn">dari peramban</span>' : ''}` : '<span class="chip">tidak ada</span>'}</div>
              <div class="card-body">${d.evidence.exists ? `<div class="help" style="margin-bottom:6px">Input yang diketik: <span class="mono">${esc((d.evidence.inputs || []).join(' | '))}</span></div><pre class="box">${esc(d.evidence.output || '')}</pre>` : '<span class="muted">Siswa belum menjalankan program di mode ujian sebelum mengumpulkan.</span>'}</div></div>`;
        },
        riwayat: () => {
          body.innerHTML = `<table class="tbl"><thead><tr><th>Waktu</th><th class="num">Nilai otomatis</th><th>IP</th><th></th></tr></thead><tbody>${d.history.map((x, i) => `<tr><td>${fmtTime(x.created_at)}</td><td class="num">${fmtNum(x.score)}</td><td class="mono muted">${esc(x.ip || '')}</td><td style="text-align:right"><button class="btn sm" data-h="${i}">${icon('code', 'sm')}Lihat kode</button></td></tr>`).join('')}</tbody></table><div data-hcode style="margin-top:10px"></div>`;
          $$('[data-h]', body).forEach((bt) => (bt.onclick = () => { $('[data-hcode]', body).innerHTML = `<pre class="box" style="max-height:50vh">${esc(d.history[+bt.dataset.h].code)}</pre>`; }));
        },
      };
      $$('[data-dtab]', dr).forEach((t) => (t.onclick = () => { $$('[data-dtab]', dr).forEach((x) => x.setAttribute('aria-selected', String(x === t))); tabs[t.dataset.dtab](); }));
      tabs.nilai();
      $('[data-act=dl]', dr).onclick = () => download(`${d.kelas}_${d.nama}.py`.replace(/[\\/:*?"<>|]/g, '').replace(/\s+/g, '_'), d.code);
      $('[data-act=save]', dr).onclick = async () => {
        try {
          const r = await api(`/api/admin/submission/${id}/override`, { method: 'POST', body: { override: ov, note }, admin: true });
          toast(`Koreksi disimpan · nilai ${fmtNum(r.score)}`, 'ok'); close(); this.drawer(id); this.show();
        } catch (e) { toast(e.message, 'bad'); }
      };
      $('[data-act=regrade]', dr).onclick = async (e) => {
        e.target.disabled = true;
        try { const r = await api(`/api/admin/submission/${id}/regrade`, { method: 'POST', body: {}, admin: true }); toast(`Dinilai ulang · ${fmtNum(r.score)}`, 'ok'); close(); this.drawer(id); this.show(); }
        catch (err) { toast(err.message, 'bad'); e.target.disabled = false; }
      };
      $('[data-act=del]', dr).onclick = async () => {
        if (!(await confirmBox('Hapus jawaban?', `Jawaban <b>${esc(d.nama)}</b> beserta riwayatnya akan dihapus permanen dan tidak bisa dikembalikan. Siswa perlu mengumpulkan ulang.`, 'Hapus permanen', true))) return;
        try { await api('/api/admin/submission/' + id, { method: 'DELETE', admin: true }); toast('Jawaban dihapus', 'ok'); close(); this.show(); }
        catch (e) { toast(e.message, 'bad'); }
      };
    },
  };

  // ------------------------------------------------------------------
  // Tema, router, status koneksi
  // ------------------------------------------------------------------
  function paintThemeBtn() {
    const dark = document.documentElement.dataset.theme === 'dark';
    $('#themeBtn').innerHTML = icon(dark ? 'sun' : 'moon');
    $('#themeBtn').title = dark ? 'Tema terang' : 'Tema gelap';
  }
  $('#themeBtn').onclick = () => {
    const t = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
    document.documentElement.dataset.theme = t; localStorage.setItem('pylab.theme', t); paintThemeBtn();
  };
  paintThemeBtn();

  const inited = {};
  const LABELS = { compiler: 'Compiler', ujian: 'Mode ujian', nilai: 'Nilai saya', admin: 'Admin' };
  async function route() {
    $$('dialog[open]').forEach((d) => d.close());
    $$('.drawer, .drawer-bg').forEach((x) => x.remove());
    const name = (location.hash.replace(/^#\/?/, '') || 'compiler').split('/')[0];
    const page = LABELS[name] ? name : 'compiler';
    $$('.view').forEach((v) => v.classList.toggle('active', v.id === 'view-' + page));
    $$('.nav a').forEach((a) => a.classList.toggle('active', a.dataset.route === page));
    $('#sbMode').textContent = LABELS[page];
    $('#sbPos').textContent = '';
    document.title = `PyLab · ${LABELS[page]}`;
    if (page === 'compiler' && !inited.compiler) { inited.compiler = true; Compiler.init(); }
    if (page === 'ujian' && !inited.ujian) { inited.ujian = true; await Exam.init(); }
    if (page === 'nilai') Nilai.render();
    if (page === 'admin') Admin.render();
  }
  window.addEventListener('hashchange', route);
  route();

  async function ping() {
    const el = $('#sbConn');
    let ok = false;
    try {
      const info = await api('/api/info');
      el.className = 'sb-item on'; $('span', el).textContent = 'Terhubung ke server';
      if (inited.ujian && Exam.exam) Exam.setOpen(info.exam_open);
      ok = true;
    } catch {
      el.className = 'sb-item off'; $('span', el).textContent = 'Tidak ada koneksi — kodemu tetap tersimpan di peramban';
    }
    setTimeout(ping, ok ? 60000 : 5000);
  }
  ping();
  window.addEventListener('beforeunload', () => {
    if (inited.compiler) Compiler.save(Compiler.ed.value);
    if (inited.ujian && Exam.ed) { Exam.draft.code = Exam.ed.value; store.set(Exam.key, Exam.draft); }
  });
})();
