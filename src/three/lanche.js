import R from '../recipes.json'; import { THREE, sombra } from './motor.js';
export const ALT = R.alt, CAMADAS = Object.fromEntries(R.lanches.map((l) => [l.id, l.camadas]));
export const base = (k) => k.replace(/\d$/, '');
// giro fixo de cada camada, para nada parecer carimbado
const GIRO = { cheddar: .5, prato: -.35, prato2: .7, carne2: 1.8, bacon: .35, bacon2: 1.9, alface: .4, tomate: 1.1, cebola: .2, pao_cima: .6 };
export function alturas(id) { let y = 0; const o = {}; for (const c of CAMADAS[id]) { o[c] = y; y += c === 'pao_cima' ? .68 : ALT[base(c)]; } return { y: o, total: y }; }
// o GLB compactado guarda o deslocamento de cada malha no próprio nó: por isso o clone vai dentro de um grupo, sem mexer nele
export function clonar(M, k) { const o = new THREE.Group(); o.add(M[base(k)].clone(true)); o.name = k; o.rotation.y = o.userData.giro = GIRO[k] || 0; return o; }
// ninguém atravessa ninguém: cada camada para em cima da de baixo, e só inclina se tiver espaço para isso
export function empilhar(c, ks, inclina) { let piso = 0; ks.forEach((k, i) => { const o = c[k]; if (!o.visible) return; if (o.position.y < piso) o.position.y = piso; const folga = o.position.y - piso; if (inclina(k)) o.rotation.z = (i % 2 ? 1 : -1) * Math.min(.26, folga * .16); piso = o.position.y + (ALT[base(k)] || 0); }); }
// cada pouso amassa a pilha inteira de leve, como comida de verdade
export function amassar(g, t, pousos, dur) { let a = 0; for (const [q, f] of pousos) { const k = (t - q) / dur; if (k > 0 && k < 1) a += f * Math.sin(k * Math.PI * 2) * (1 - k); } g.scale.set(1 + a * .45, 1 - a, 1 + a * .45); }
export const peso = (k) => /carne|frango/.test(k) ? .1 : k === 'pao_cima' ? .09 : /cheddar|prato|maionese|molho|barbecue/.test(k) ? .035 : .055;
export const BATATAS = R.batatas, PRATO = R.prato;
export function montar(M, id) { const g = new THREE.Group(), a = alturas(id), c = {}; for (const k of CAMADAS[id]) { const o = c[k] = clonar(M, k); o.position.y = a.y[k]; g.add(o); } const s = sombra(4.2); s.position.y = -.01; g.add(s); return { g, c, a, s }; }
// partículas: gergelim que cai e brasa que sobe
export function poeira(n, { cor = '#FFB347', tam = .05, area = [7, 5, 3], sobe = true } = {}) {
  const p = new Float32Array(n * 3), f = new Float32Array(n); for (let i = 0; i < n; i++) { p.set([(Math.random() - .5) * area[0], (Math.random() - .5) * area[1], (Math.random() - .5) * area[2]], i * 3); f[i] = Math.random(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('fase', new THREE.BufferAttribute(f, 1));
  const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, premultipliedAlpha: true, uniforms: { t: { value: 0 }, cor: { value: new THREE.Color(cor) }, forca: { value: 0 }, tam: { value: tam }, h: { value: area[1] }, px: { value: 800 } },
    vertexShader: `attribute float fase;uniform float t,tam,h,px;varying float v;void main(){vec3 p=position;float k=fract(fase+t*(.05+.09*fase));p.y=(k-.5)*h*${sobe ? '1.' : '-1.'};p.x+=sin(t*(.5+fase)+fase*20.)*.25;p.z+=cos(t*.6+fase*13.)*.2;v=smoothstep(0.,.15,k)*smoothstep(1.,.55,k)*(.5+.5*sin(t*(3.+fase*5.)+fase*30.));vec4 q=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;gl_PointSize=tam*(.4+fase)*px/-q.z;}`,
    fragmentShader: `uniform vec3 cor;uniform float forca;varying float v;void main(){float d=length(gl_PointCoord-.5);float a=smoothstep(.5,.0,d);a=a*a*v*forca;gl_FragColor=vec4(cor*a,a*.55);}` });
  const o = new THREE.Points(g, m); o.frustumCulled = false; return o;
}
