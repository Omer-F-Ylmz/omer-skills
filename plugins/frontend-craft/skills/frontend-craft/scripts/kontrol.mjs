import { spawn, execFileSync, execSync } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const arg = process.argv.slice(2);
const secenek = ad => { const i = arg.indexOf(ad); return i < 0 ? null : arg.splice(i, 2)[1]; };
const dis = secenek('--url');
const mod = secenek('--mod') || 'dev';
const senaryo = secenek('--senaryo');
const sayfa = secenek('--sayfa') || '';
const kok = path.resolve(arg[0] || '.');
const etiket = arg[1] || 'tur';
const burasi = path.dirname(fileURLToPath(import.meta.url));
if (!fs.existsSync(path.join(burasi, '../node_modules/puppeteer'))) execSync('npm ci --ignore-scripts', { cwd: path.join(burasi, '..'), stdio: 'ignore' });
const { default: puppeteer } = await import('puppeteer');
const tur = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.svg': 'image/svg+xml', '.webp': 'image/webp', '.avif': 'image/avif', '.woff2': 'font/woff2', '.woff': 'font/woff', '.json': 'application/json', '.ico': 'image/x-icon', '.mp4': 'video/mp4', '.glb': 'model/gltf-binary' };

const sunucu = dis ? null : http.createServer((q, y) => {
  let p = decodeURIComponent(new URL(q.url, 'http://x').pathname);
  if (p.endsWith('/')) p += 'index.html';
  const d = path.join(kok, p);
  if (!d.startsWith(kok)) { y.writeHead(403); return y.end(); }
  fs.readFile(d, (h, v) => { y.writeHead(h ? 404 : 200, { 'Content-Type': tur[path.extname(d).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' }); y.end(h ? '404' : v); });
});
if (sunucu) await new Promise(r => sunucu.listen(0, '127.0.0.1', r));
const url = dis || `http://127.0.0.1:${sunucu.address().port}/${sayfa}`;
const dizin = path.join(kok, '.screens');
fs.mkdirSync(dizin, { recursive: true });
const n = fs.readdirSync(dizin).reduce((m, f) => Math.max(m, +(f.match(/^(\d+)-/) || [0, 0])[1]), 0) + 1;
const ad = x => path.join(dizin, `${n}-${etiket}-${x}.png`);

const ac = () => puppeteer.launch({ args: ['--ignore-certificate-errors'] });
const tarayici = await ac().catch(() => {
  execFileSync(process.execPath, [path.join(burasi, '../node_modules/puppeteer/lib/puppeteer/node/cli.js'), 'browsers', 'install', 'chrome'], { stdio: 'ignore' });
  return ac();
});
const sorun = [];
const resim = {};
for (const w of [390, 768, 1440]) {
  const s = await tarayici.newPage();
  s.on('console', m => m.type() === 'error' && sorun.push(`${w} console: ${m.text().slice(0, 160)}`));
  s.on('pageerror', h => sorun.push(`${w} hata: ${String(h.message).slice(0, 160)}`));
  s.on('response', r => r.status() >= 400 && !r.url().endsWith('/favicon.ico') && sorun.push(`${w} ${r.status()}: ${r.url().slice(0, 120)}`));
  await s.setViewport({ width: w, height: 900, isMobile: w < 768, hasTouch: w < 768 });
  await s.goto(url, { waitUntil: 'networkidle0', timeout: 45000 });
  await s.evaluate(async () => { await document.fonts.ready; for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 60)); } scrollTo(0, 0); await new Promise(r => setTimeout(r, 400)); });
  const o = await s.evaluate(() => {
    const g = innerWidth, t = [];
    for (const e of document.querySelectorAll('body *')) { const k = e.getBoundingClientRect(); if (k.width && k.right > g + 1 && getComputedStyle(e).position !== 'fixed' && !e.closest('svg')) t.push(`${e.tagName.toLowerCase()}.${String(e.className).split(' ')[0]}`); }
    const kucuk = [...document.querySelectorAll('a,button,[role=button],input,select,textarea')].filter(e => { const k = e.getBoundingClientRect(); return k.width && k.height && (k.height < 24 || (g < 768 && e.matches('button,[role=button],input,select') && k.height < 44 && !e.closest('label'))); }).map(e => (e.innerText || e.name || e.type || e.tagName).trim().slice(0, 24));
    return { yatay: document.documentElement.scrollWidth > g, t: t.slice(0, 4), kucuk: kucuk.slice(0, 5) };
  });
  if (o.yatay) sorun.push(`${w} yatay taşma: ${o.t.join(', ')}`);
  if (o.kucuk.length) sorun.push(`${w} küçük dokunma hedefi: ${o.kucuk.join(' | ')}`);
  resim[w] = Buffer.from(await s.screenshot({ path: ad(w), fullPage: true })).toString('base64');
  await s.close();
}

if (senaryo) {
  const s = await tarayici.newPage();
  await s.setViewport({ width: 1440, height: 900 });
  s.on('pageerror', h => sorun.push(`senaryo hata: ${String(h.message).slice(0, 160)}`));
  await s.goto(url, { waitUntil: 'networkidle0' });
  try { const m = await import('file:///' + path.resolve(senaryo).replaceAll('\\', '/')); console.log('SENARYO:', JSON.stringify(await m.default(s, { ekran: x => s.screenshot({ path: ad(x) }) }))); } catch (h) { sorun.push(`senaryo: ${String(h.message).slice(0, 300)}`); }
  await s.close();
}

const b = await tarayici.newPage();
await b.setContent(`<body style="margin:0;display:inline-flex;gap:16px;background:#888;align-items:flex-start"><img id=a src="data:image/png;base64,${resim[1440]}" style="height:1900px"><img src="data:image/png;base64,${resim[390]}" style="height:1900px"></body>`);
await b.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
await b.evaluate(() => { const [x, y] = document.images; const h = Math.min(1900, x.naturalHeight); x.style.height = h + 'px'; y.style.height = Math.min(1900, y.naturalHeight) + 'px'; });
const k = await b.evaluate(() => { const r = document.body.getBoundingClientRect(); return { width: Math.ceil(r.width), height: Math.ceil(r.height) }; });
await b.setViewport(k);
await b.screenshot({ path: ad('ozet') });
await tarayici.close();

const kos = (d, ...a) => new Promise(r => { const p = spawn(process.execPath, [path.join(burasi, d), url, ...a], { cwd: kok }); let c = ''; p.stdout.on('data', x => c += x); p.stderr.on('data', x => c += x); p.on('close', kod => r([kod, c])); });
const [[dk, denetim], [, slop]] = await Promise.all([kos('audit.mjs', mod), kos('slop.mjs')]);
sunucu?.close();
console.log('BAK:', ad('ozet'), '(1440 + 390 yan yana; ayrıntı için aynı adla -390 / -768 / -1440)');
console.log('OLCUM:', sorun.length ? '\n- ' + [...new Set(sorun)].join('\n- ') : 'taşma, konsol hatası, kırık kaynak yok');
console.log('AUDIT:', dk ? denetim.slice(denetim.lastIndexOf('FAIL')).trim() : 'PASS', '|', (denetim.match(/^SLOP: .*/m) || [''])[0]);
console.log('SLOP.MJS:', slop.trim().replaceAll('\n', ' '));
process.exit(0);
