/* Web Worker: menjalankan Python (Pyodide) di peramban siswa.
 * Masukan input() memakai SharedArrayBuffer + Atomics.wait (butuh cross-origin isolation, diatur di vercel.json).
 *
 * Pesan ke utama:
 *   {t:'ready', version}            Pyodide siap
 *   {t:'ev', list:[{t:'out'|'err', d}]}   keluaran (dikelompokkan)
 *   {t:'need'}                      program menunggu input()
 *   {t:'done', status:{ok,error,hint}}
 *   {t:'fatal', msg}
 */
import { loadPyodide } from '/pyodide/pyodide.mjs';

let pyodide = null, mod = null, ctrl = null, data = null;
let pending = [], lastFlush = 0, size = 0;
const decOut = new TextDecoder(), decErr = new TextDecoder(), decIn = new TextDecoder();

function flush() {
  if (!pending.length) return;
  postMessage({ t: 'ev', list: pending });
  pending = []; size = 0; lastFlush = performance.now();
}
function emit(kind, text) {
  if (!text) return;
  const last = pending[pending.length - 1];
  if (last && last.t === kind) last.d += text; else pending.push({ t: kind, d: text });
  size += text.length;
  if (size > 8192 || performance.now() - lastFlush > 40) flush();
}

async function init(sab) {
  ctrl = new Int32Array(sab, 0, 2);
  data = new Uint8Array(sab, 8);
  pyodide = await loadPyodide({ indexURL: '/pyodide/' });
  const src = await (await fetch('/py/runner.py', { cache: 'no-cache' })).text();
  pyodide.FS.writeFile('/home/pyodide/pylab_runner.py', src);
  mod = pyodide.pyimport('pylab_runner');
  pyodide.setStdout({ write: (buf) => { emit('out', decOut.decode(buf, { stream: true })); return buf.length; } });
  pyodide.setStderr({ write: (buf) => { emit('err', decErr.decode(buf, { stream: true })); return buf.length; } });
  pyodide.setStdin({
    stdin: () => {
      flush();
      Atomics.store(ctrl, 0, 0);
      postMessage({ t: 'need' });
      while (Atomics.wait(ctrl, 0, 0, 1000) === 'timed-out') { /* tunggu siswa mengetik */ }
      const len = Atomics.load(ctrl, 1);
      const text = decIn.decode(data.slice(0, len));
      Atomics.store(ctrl, 0, 0);
      return text;
    },
  });
  const version = pyodide.runPython('import sys; sys.version.split()[0]');
  postMessage({ t: 'ready', version });
}

self.onmessage = async (e) => {
  const m = e.data;
  try {
    if (m.t === 'init') await init(m.sab);
    else if (m.t === 'run') {
      let status;
      try { status = JSON.parse(mod.run(m.code)); }
      catch (err) { status = { ok: false, error: { type: 'Crash', msg: String(err && err.message || err), line: null }, hint: '' }; }
      flush();
      postMessage({ t: 'done', status });
    }
  } catch (err) {
    postMessage({ t: 'fatal', msg: String(err && err.message || err) });
  }
};
