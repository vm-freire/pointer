// Provoca falhas de rede e confere se a página abre mesmo assim. uso: URL=... node tools/falhas.mjs [caso,caso]
import puppeteer from 'puppeteer-core';
const CASOS = {
  'normal': () => null,
  'codigo-404-uma-vez': (u, n) => (/assets\/index-.*\.js/.test(u) && n === 1 ? 404 : null),
  'codigo-404-sempre': (u) => (/assets\/index-.*\.js/.test(u) ? 404 : null),
  'sorvete-nunca-chega': (u) => (/doces\.glb/.test(u) ? 'mudo' : null),
  'lanche-engasga-uma-vez': (u, n) => (/comida.*\.glb/.test(u) && n === 1 ? 'mudo' : null),
  'lanche-nunca-chega': (u) => (/comida.*\.glb/.test(u) ? 'mudo' : null),
};
const quer = process.argv[2]?.split(',') || Object.keys(CASOS), fila = [...quer];
const um = async (nome) => {
  const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--mute-audio'] });
  const p = await b.newPage(), conta = {}; await p.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true }); await p.setRequestInterception(true);
  p.on('request', (r) => { const u = r.url(), k = u.split('?')[0]; conta[k] = (conta[k] || 0) + 1; const f = CASOS[nome](u, conta[k]); if (f === 404) r.respond({ status: 404, body: '' }); else if (f !== 'mudo') r.continue(); });
  const t0 = Date.now(); await p.goto(process.env.URL || 'http://localhost:5198/', { waitUntil: 'domcontentloaded' }); let ok = 0;
  while (Date.now() - t0 < 40000) { ok = await p.evaluate(() => !!document.body && !document.body.classList.contains('carregando')).catch(() => 0); if (ok) break; await new Promise((r) => setTimeout(r, 150)); }
  const t = ((Date.now() - t0) / 1000).toFixed(1); await new Promise((r) => setTimeout(r, 1500));
  const e = await p.evaluate(() => ({ sem3d: document.body.classList.contains('sem3d'), barrinha: (() => { const c = document.getElementById('carga'); return !!c && getComputedStyle(c).display !== 'none' && c.getBoundingClientRect().bottom > 5; })(), canvas: !!document.querySelector('.tela3d'), rola: getComputedStyle(document.body).overflowY !== 'hidden' }));
  await p.screenshot({ path: `tools/shots/falha-${nome}.jpg`, type: 'jpeg', quality: 70 });
  console.log(`${ok ? 'ABRIU' : 'PRESA'} ${t}s  ${nome.padEnd(24)} 3D ${e.canvas && !e.sem3d ? 'sim' : 'não'} | barrinha na tela: ${e.barrinha} | rola: ${e.rola}`); await b.close();
};
await Promise.all([0, 1, 2].map(async () => { while (fila.length) await um(fila.shift()); }));
