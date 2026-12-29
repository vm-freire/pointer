import L from './lettering.json'; import gsap from 'gsap';
export const emPe = () => innerWidth / innerHeight < .8;
// cada letra vira uma camada própria: o navegador só move, não repinta
const caixa = (l) => l.bb ||= (() => { const n = l.d.match(/-?\d+(\.\d+)?/g).map(Number); let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (let i = 0; i < n.length; i += 2) { x0 = Math.min(x0, n[i]); x1 = Math.max(x1, n[i]); y0 = Math.min(y0, n[i + 1]); y1 = Math.max(y1, n[i + 1]); } return [x0 - 2, y0 - 2, x1 - x0 + 4, y1 - y0 + 4]; })();
export function desenhar(el, nome, cor, inteiro) {
  const f = () => {
    const b = L[nome][emPe() ? 'tall' : 'wide']; if (el._b === b) return; el._b = b; el.querySelector('.desenho')?.remove(); const est = cor ? ` style="fill:${cor}"` : '';
    el.insertAdjacentHTML('beforeend', inteiro ? `<svg class="desenho" viewBox="0 0 ${b.w} ${b.h}" aria-hidden="true">${b.l.map((l) => `<path pathLength="1" d="${l.d}"${est}/>`).join('')}</svg>`
      : `<span class="desenho bloco" aria-hidden="true" style="aspect-ratio:${b.w}/${b.h}">${b.l.map((l) => { const [x, y, w, h] = caixa(l); return `<svg class="letra" viewBox="${x} ${y} ${w} ${h}" style="left:${x / b.w * 100}%;top:${y / b.h * 100}%;width:${w / b.w * 100}%;height:${h / b.h * 100}%"><path d="${l.d}"${est}/></svg>`; }).join('')}</span>`); el._novo?.();
  };
  f(); addEventListener('resize', f); return el;
}
export const letras = (el) => { const l = [...el.querySelectorAll('.letra')]; return l.length ? l : [...el.querySelectorAll('path')]; };
export function cair(el, o = {}) { const p = letras(el); gsap.killTweensOf(p); return gsap.fromTo(p, { yPercent: o.de ?? 130, rotation: (i) => (i % 2 ? 16 : -14), scaleY: 1.35, transformOrigin: '50% 100%', opacity: 1 }, { yPercent: 0, rotation: 0, scaleY: 1, duration: o.dur ?? .85, ease: 'back.out(1.9)', stagger: o.passo ?? .04, delay: o.delay ?? 0 }); }
export function sair(el) { const p = letras(el); gsap.killTweensOf(p); return gsap.to(p, { yPercent: -60, opacity: 0, scaleY: .6, duration: .22, ease: 'power2.in', stagger: .012 }); }
// cobertura que escorre: borda de baixo com gotas arredondadas
export function escorre(cor, semente = 1, pontas = 9) {
  let s = semente * 9301; const r = () => ((s = (s * 9301 + 49297) % 233280) / 233280); const W = 1200, ls = [...Array(pontas)].map(() => .6 + r()), t = ls.reduce((a, b) => a + b), xs = [0]; ls.forEach((l) => xs.push(xs.at(-1) + l / t * W));
  let d = `M0 0V${40 + r() * 30}`, y = 0; for (let i = 0; i < pontas; i++) { const a = xs[i], b = xs[i + 1], w = b - a, f = 70 + r() * 122, v = 34 + r() * 22, g = w * .3; if (!i) d = `M0 0V${v}`; d += `C${a + g * .7} ${v},${a + g * .55} ${f},${a + w * .5} ${f}S${b - g * .7} ${v},${b} ${v}`; y = v; if (i < pontas - 1) d += `L${b} ${v}`; }
  return `<svg viewBox="0 0 1200 200" preserveAspectRatio="none" aria-hidden="true"><path fill="${cor}" d="${d}V0Z"/></svg>`;
}
export function nuvem(cor) { let d = 'M0 200V120', x = 0, i = 0; const R = [92, 130, 78, 146, 104, 84, 150, 96, 120, 88, 130, 100]; while (x < 1200) { const w = R[i % 12]; d += `a${w / 2} ${w * .5 + 10} 0 0 1 ${w} ${i % 3 === 0 ? -14 : i % 3 === 1 ? 22 : -8}`; x += w; i++; } return `<svg viewBox="0 0 1200 200" preserveAspectRatio="none" aria-hidden="true"><path fill="${cor}" d="${d}V200Z"/></svg>`; }
