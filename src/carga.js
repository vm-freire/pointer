// Tudo o que a página precisa para rolar sem buraco entra na barrinha, com progresso por peso real.
import { toque, parado } from './three/motor.js';
export const leve = toque || innerWidth < 900;
let total = 0, feito = 0, avisa = () => {}; export const aoAndar = (f) => (avisa = f);
const soma = (n) => { feito += n; avisa(Math.min(1, feito / total)); };
// baixa um arquivo contando os bytes; kb é o peso esperado, para a barrinha não pular
export async function baixar(url, kb = 0) {
  total += kb; let conta = 0; const avanca = (n) => { n = Math.min(kb - conta, n); if (n > 0) { conta += n; soma(n); } };
  for (let vez = 0; ; vez++) {
    const c = new AbortController(); let t; const vivo = () => { clearTimeout(t); t = setTimeout(() => c.abort(), 9000); }; // 9 s sem chegar nada = conexão morta
    try {
      vivo(); const r = await fetch(url, { signal: c.signal }); if (!r.ok) throw new Error(`${url} ${r.status}`); let b;
      if (!kb || !r.body) b = await r.blob(); else { const l = r.body.getReader(), p = []; for (;;) { const { done, value } = await l.read(); if (done) break; vivo(); p.push(value); avanca(value.length / 1024); } b = new Blob(p, { type: r.headers.get('content-type') || '' }); }
      clearTimeout(t); avanca(kb); return b;
    } catch (e) { clearTimeout(t); if (vez) throw e; }
  }
}
export const fila = async (itens, junto, faz) => { const q = [...itens]; await Promise.all(Array.from({ length: junto }, async () => { while (q.length) await faz(q.shift()).catch?.(() => {}); })); };

// enquanto a pessoa rola a abertura, o trabalho de fundo espera
export const calma = async () => { while (!parado(350) && scrollY < innerHeight * 2.5) await new Promise((ok) => setTimeout(ok, 120)); };

/* sequência da caneca: os quadros ficam comprimidos na memória e são abertos fora da rolagem, só os vizinhos do atual */
export function sequencia(tela, N, url, kb) {
  const x = tela.getContext('2d'), blob = Array(N), bmp = new Map(), abrindo = new Set(), chave = (i) => i % 6 === 0 || i === N - 1, raio = leve ? 7 : 10; let atual = -1, alvo = 0, cur = 0, sent = 1, perto = false;
  const abrir = async (i) => { if (!blob[i] || bmp.has(i) || abrindo.has(i)) return; abrindo.add(i); try { bmp.set(i, self.createImageBitmap ? await createImageBitmap(blob[i]) : await new Promise((ok, no) => { const m = new Image(); m.onload = () => ok(m); m.onerror = no; m.src = URL.createObjectURL(blob[i]); })); } catch { /* fica o vizinho */ } abrindo.delete(i); };
  const janela = () => { const c = Math.round(cur); for (const [i, b] of bmp) if (!chave(i) && Math.abs(i - c) > raio + 4) { b.close?.(); bmp.delete(i); } for (let d = 0; d <= raio && abrindo.size < 4; d++) { abrir(c + d * sent); if (d < 4) abrir(c - d * sent); } };
  const pega = async (i, k = 0) => { if (!blob[i]) blob[i] = await baixar(url(i), k); };
  return {
    essencial: () => fila([...Array(N).keys()].filter(chave), 6, (i) => pega(i, kb)), resto: () => fila([...Array(N).keys()].filter((i) => !blob[i]), 2, async (i) => { await calma(); await pega(i); }),
    async preparar() { if (perto) return; perto = true; for (let i = 0; i < N; i++) if (chave(i)) await abrir(i); }, ir(q) { alvo = q; },
    quadro(dt) { if (!perto) return; const d = alvo - cur; if (Math.abs(d) > .01) { sent = d < 0 ? -1 : 1; cur += d * (1 - Math.exp(-dt * 13)); } else cur = alvo; janela(); const c = Math.round(cur); let i = -1; for (let k = 0; k < N; k++) { if (bmp.has(c - k)) { i = c - k; break; } if (bmp.has(c + k)) { i = c + k; break; } } if (i < 0 || i === atual) return; atual = i; x.clearRect(0, 0, tela.width, tela.height); x.drawImage(bmp.get(i), 0, 0, tela.width, tela.height); },
  };
}

/* passa cada parte da página uma vez por trás da abertura: letras, recortes e fotos já ficam prontos na placa de vídeo */
export async function ensaio(m, capa, passo) {
  const H = innerHeight, ys = [], quadro = () => new Promise((ok) => { const t = setTimeout(ok, 120); requestAnimationFrame(() => { clearTimeout(t); ok(); }); });
  for (const s of m.children) { const t = s.offsetTop, h = s.offsetHeight; if (!h) continue; ys.push(t); if (h < H * 2.4) for (let y = t + H * .85; y < t + h; y += H * .85) ys.push(y); }
  capa.style.opacity = .99; const t0 = performance.now(); try { for (const y of ys) { if (performance.now() - t0 > 2500) break; m.style.transform = `translateY(${-y}px)`; await quadro(); await quadro(); passo?.((ys.indexOf(y) + 1) / ys.length); } } finally { m.style.transform = ''; capa.style.opacity = ''; }
}
