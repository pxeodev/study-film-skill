#!/usr/bin/env node
// Render the film to PNG frames. Needs Node 22+ and Chrome or Chromium. No npm packages.
//
//   capture.mjs [film_dir] --spot              one frame per scene, into spot/
//   capture.mjs [film_dir] --at 1200,8000      frames at these milliseconds, into spot/
//   capture.mjs [film_dir]                     every frame, into seq/
//
// Options: --vertical (1080x1920)  --workers 3  --chrome /path/to/chrome
//
// render(t) is pure, so frames do not depend on each other and several browsers can share the work.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { parseArgs } from 'node:util';

const { values: o, positionals } = parseArgs({ allowPositionals: true, options: {
  spot: { type: 'boolean' }, at: { type: 'string' }, vertical: { type: 'boolean' },
  workers: { type: 'string', default: '3' }, chrome: { type: 'string' } } });
const film = resolve(positionals[0] ?? '.'), [W, H] = o.vertical ? [1080, 1920] : [1920, 1080];
const chrome = [o.chrome, process.env.CHROME, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].find(p => p && existsSync(p));
if (!chrome) throw new Error('Chrome not found. Pass --chrome /path/to/chrome.');
const timing = JSON.parse(readFileSync(join(film, 'timing.json'), 'utf8'));

const pad = n => String(n).padStart(6, '0');
let jobs, dir;
if (o.at || o.spot) {
  dir = join(film, 'spot');
  const times = o.at ? o.at.split(',').map(v => Math.round(Number(v))) : timing.scenes.map(s => Math.round(s.start + (s.end - s.start) * 0.85));
  if (times.some(t => !(t >= 0 && t <= timing.total))) throw new Error(`--at takes milliseconds from 0 to ${timing.total}, for example 1200,8000.`);
  jobs = times.map(t => [t, `t${pad(t)}.png`]);
} else {
  dir = join(film, 'seq');
  jobs = Array.from({ length: Math.round(timing.total / 1000 * timing.fps) }, (_, f) => [Math.round(f * 1000 / timing.fps), `f${pad(f)}.png`]);
}
mkdirSync(dir, { recursive: true });
// --at adds to spot/. The other modes start clean, or old frames would end up in the new cut.
if (!o.at) for (const f of readdirSync(dir)) if (/^[ft]\d{6}\.png$/.test(f)) rmSync(join(dir, f));

const sleep = ms => new Promise(r => setTimeout(r, ms));
async function worker(queue) {
  const profile = mkdtempSync(join(tmpdir(), 'film-'));
  const url = pathToFileURL(join(film, 'index.html')).href + '?capture' + (o.vertical ? '&vertical' : '');
  const proc = spawn(chrome, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars',
    '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--no-first-run', '--no-default-browser-check', url], { stdio: 'ignore' });
  const gone = new Promise(r => proc.once('exit', r));
  try {
    const portFile = join(profile, 'DevToolsActivePort');
    let page;
    for (let i = 0; i < 100 && !page; i++) {
      await sleep(100);
      if (!existsSync(portFile)) continue;
      const port = readFileSync(portFile, 'utf8').split('\n')[0];
      const tabs = await fetch(`http://127.0.0.1:${port}/json/list`).then(r => r.json()).catch(() => []);
      page = tabs.find(t => t.type === 'page' && t.url.startsWith('file:'));
    }
    if (!page) throw new Error('Chrome did not open the film.');
    const ws = new WebSocket(page.webSocketDebuggerUrl), waiting = new Map();
    let id = 0;
    await new Promise((ok, bad) => { ws.onopen = ok; ws.onerror = () => bad(new Error('Could not connect to Chrome.')); });
    ws.onmessage = m => {
      const d = JSON.parse(m.data), w = waiting.get(d.id);
      if (w) { waiting.delete(d.id); d.error ? w.bad(new Error(d.error.message)) : w.ok(d.result); }
    };
    ws.onclose = () => { for (const w of waiting.values()) w.bad(new Error('Chrome closed early.')); };
    const send = (method, params = {}) => new Promise((ok, bad) => { waiting.set(++id, { ok, bad }); ws.send(JSON.stringify({ id, method, params })); });
    const run = async expression => {
      const r = await send('Runtime.evaluate', { expression, returnByValue: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
      return r.result.value;
    };
    await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
    let ready = false;
    for (let i = 0; i < 150 && !ready; i++) { ready = await run("document.body?.dataset.ready === '1'"); if (!ready) await sleep(100); }
    if (!ready) throw new Error('The film never set data-ready. Open it in a browser and check the console.');
    const bad = await run('document.body.dataset.error || ""');
    if (bad) throw new Error(bad);
    for (let job; (job = queue.shift());) {
      await run(`void render(${job[0]})`);
      const { data } = await send('Page.captureScreenshot', { format: 'png' });
      writeFileSync(join(dir, job[1]), Buffer.from(data, 'base64'));
      if (queue.length && queue.length % 300 === 0) console.log(`${queue.length} frames left`);
    }
    ws.onclose = null; ws.close();
  } finally {
    proc.kill(); await gone;
    rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  }
}
const began = Date.now(), count = jobs.length, n = Math.max(1, Math.min(Number(o.workers) || 1, count));
// If one browser fails, stop the others and let each close its Chrome before reporting the error.
const results = await Promise.allSettled(Array.from({ length: n }, () => worker(jobs).catch(e => { jobs.length = 0; throw e; })));
const failed = results.find(r => r.status === 'rejected');
if (failed) { console.error(`Capture failed: ${failed.reason.message}`); process.exit(1); }
console.log(`${count} frames in ${((Date.now() - began) / 1000).toFixed(0)}s: ${dir}`);
