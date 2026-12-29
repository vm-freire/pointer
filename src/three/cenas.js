import gsap from 'gsap'; import { THREE, motor, carregar, registrar, sombra, fraco, calmo } from './motor.js';
import { montar, clonar, alturas, CAMADAS, poeira, base } from './lanche.js'; import { LANCHES } from '../data.js';
const { lerp, clamp, smoothstep: ss } = THREE.MathUtils, D = 13, meiaA = () => Math.tan(THREE.MathUtils.degToRad(motor.cam.fov / 2)) * D;
const olhar = (y, inc) => { motor.cam.position.set(0, y + Math.sin(inc) * D, Math.cos(inc) * D); motor.cam.lookAt(0, y, 0); };
const ZOOM = { saladbacon: 1.22, double: 1.16, classico: 1.06 };
export const rato = { x: 0, y: 0, sx: 0, sy: 0 };

/* ---------- abertura ---------- */
export async function cenaInicio(M) {
  const b = montar(M, 'saladbacon'), g = new THREE.Group(), gira = new THREE.Group(); b.g.position.y = -b.a.total / 2; gira.add(b.g); g.add(gira); const po = poeira(fraco ? 24 : 60, { cor: '#FFE2A8', tam: .06, area: [9, 6, 4] }); g.add(po); po.material.uniforms.forca.value = .5;
  const est = { queda: calmo ? 1 : 0 }, ks = Object.keys(b.c); let esc = 1, dy = 0;
  const cena = { g, est, medir(w, h) { const r = w / h; esc = r < .8 ? clamp(r * 1.62, .5, 1) : clamp(r * .8, .78, 1.3); dy = r < .8 ? -.28 : -.86; po.material.uniforms.px.value = h * motor.dpr * 2; },
    cair() { gsap.fromTo(est, { queda: 0 }, { queda: 1, duration: 1.9, ease: 'none' }); },
    quadro(p, t, dt) {
      const ab = ss(p, .04, .8); ks.forEach((k, i) => { const o = b.c[k], q = clamp((est.queda * 1.9 - i * .085) / .72, 0, 1), cai = q < 1 ? gsap.parseEase('bounce.out')(q) : 1; o.position.y = b.a.y[k] + (1 - cai) * (5 + i * .3) + ab * (i - ks.length * .42) * .34; o.rotation.y = o.userData.giro + ab * (i % 2 ? .9 : -.7) + (1 - cai) * 1.5; o.rotation.x = ab * Math.sin(i * 2.1) * .1; o.visible = q > 0; });
      b.s.material.opacity = est.queda * (1 - ab); rato.sx = lerp(rato.sx, rato.x, 1 - Math.exp(-dt * 4)); rato.sy = lerp(rato.sy, rato.y, 1 - Math.exp(-dt * 4));
      gira.rotation.y = -.35 + t * .12 * (calmo ? 0 : 1) + p * 2.6 + rato.sx * .35; gira.rotation.x = rato.sy * .08 + .04; gira.rotation.z = -.06 * (1 - ab); g.scale.setScalar(esc * (1 + ab * .12)); g.position.y = dy + Math.sin(t * 1.1) * .03 + ab * .5; po.material.uniforms.t.value = t; olhar(0, .13);
    } };
  registrar('inicio', cena); return cena;
}

/* ---------- os 7 lanches ---------- */
export async function cenaLanches(M, ui) {
  const g = new THREE.Group(), gira = new THREE.Group(), pilha = new THREE.Group(); g.add(gira); gira.add(pilha); const sm = sombra(4.2); gira.add(sm); const po = poeira(fraco ? 40 : 110, { cor: '#FF7A1F', tam: .05, area: [8, 6, 4] }); g.add(po);
  const I = {}, todas = new Set(Object.values(CAMADAS).flat()); for (const k of todas) { const o = I[k] = clonar(M, k); o.position.y = 9; o.visible = false; pilha.add(o); }
  const prato = new THREE.Group(); prato.add(M.louca, M.piscina, M.farofa); prato.position.y = -6; prato.visible = false; pilha.add(prato);
  const batatas = [...Array(14)].map((_, i) => { const o = M['batata' + i % 3].clone(true), a = i / 14 * 6.283 + .2, r = 1.62 + (i % 3) * .1; o.userData.fim = [Math.cos(a) * r, .42 + (i % 2) * .14, Math.sin(a) * r]; o.rotation.set(.1 * (i % 3), -a + 1.2 + (i % 4) * .22, .32 + (i % 3) * .1); o.visible = false; pilha.add(o); return o; });
  const N = LANCHES.length, tl = gsap.timeline({ paused: true }), pouso = LANCHES.map(() => ({})), est = { cy: 0, inc: .16, z: 1, afunda: 0 }; let ant = [];
  LANCHES.forEach((l, i) => {
    const t0 = i, cs = CAMADAS[l.id], A = alturas(l.id); let j = cs.findIndex((c, q) => c !== ant[q]); if (j < 0) j = 0; if (i && j === 0) j = 1;
    const fica = new Set(cs.filter((c) => ant.includes(c))), sai = ant.filter((c) => !fica.has(c)), mexe = cs.slice(j), passo = .46 / mexe.length;
    if (i) { mexe.filter((c) => fica.has(c)).forEach((c, q) => { tl.to(I[c].position, { y: A.y[c] + .75 + q * .42 + (c === 'pao_cima' ? .7 : 0), duration: .2, ease: 'power2.out' }, t0 - .04); }); tl.to(I.pao_cima.rotation, { z: -.22, duration: .2, ease: 'power2.out' }, t0 - .04); }
    sai.forEach((c, q) => { const d = q % 2 ? 1 : -1, o = I[c]; tl.to(o.position, { x: d * 5.6, y: '+=1.1', duration: .24, ease: 'power2.in' }, t0 - .02 + q * .015).to(o.rotation, { z: -d * 1.5, y: '+=2', duration: .24, ease: 'power1.in' }, '<').set(o, { visible: false }).set(o.position, { x: 0, y: 9 }).set(o.rotation, { z: 0 }); });
    mexe.forEach((c, q) => {
      const o = I[c], s = t0 + .17 + q * passo, dur = .2, pesado = /carne|frango/.test(c), mole = /cheddar|prato|maionese|molho|barbecue/.test(c); pouso[i][c] = s + dur * .62;
      if (!fica.has(c)) { tl.set(o, { visible: true }, s - .001).fromTo(o.position, { x: 0, y: A.y[c] + 4.6 }, { x: 0, y: A.y[c], duration: dur, ease: pesado ? 'bounce.out' : mole ? 'power2.in' : 'back.out(1.25)', immediateRender: false }, s).fromTo(o.rotation, { z: (q % 2 ? .3 : -.3), y: o.userData.giro + 2 }, { z: 0, y: o.userData.giro, duration: dur, ease: 'power2.out', immediateRender: false }, s); if (mole) tl.fromTo(o.scale, { x: .72, z: .72, y: 1.5 }, { x: 1, y: 1, z: 1, duration: .13, ease: 'back.out(2)', immediateRender: false }, s + dur * .7); }
      else { tl.to(o.position, { y: A.y[c], duration: dur, ease: c === 'pao_cima' ? 'back.out(1.5)' : 'power2.in' }, s); if (c === 'pao_cima') tl.to(o.rotation, { z: 0, duration: dur, ease: 'power2.out' }, s); }
    });
    cs.slice(0, j).forEach((c) => (pouso[i][c] = t0 + .1)); tl.to(est, { cy: A.total / 2, z: ZOOM[l.id] || 1, duration: .4, ease: 'power1.inOut' }, t0 + .1);
    if (l.id === 'piscina') { const f = t0 + .74; tl.set(prato, { visible: true }, f - .1).fromTo(prato.position, { y: -6 }, { y: -.36, duration: .24, ease: 'back.out(1.1)', immediateRender: false }, f - .1).to(est, { inc: .47, z: 1.52, cy: .5, duration: .4, ease: 'power2.inOut' }, f - .06).to(sm.scale, { x: 7.4, y: 7.4, duration: .3 }, f - .1);
      batatas.forEach((o, q) => { const [x, y, z] = o.userData.fim, s = f + .1 + q * .013; tl.set(o, { visible: true }, s).fromTo(o.position, { x: x * 2.4, y: 5, z: z * 2.4 }, { x, y, z, duration: .16, ease: 'power2.in', immediateRender: false }, s); }); pouso[i].piscina = f + .1; pouso[i].farofa = f + .16; pouso[i].batata = f + .24; tl.to({}, { duration: .01 }, t0 + 1.35); }
    ant = cs;
  });
  const total = tl.duration(); let esc = 1, dx = 0, dy = 0, alvo = 0, sua = 0, vel = 0, arr = 0, idx = -1;
  const cena = { g, total, pouso, est, tempoDe: (i) => (i + (i === N - 1 ? 1.3 : .82)) / total,
    medir(w, h) { const r = w / h; esc = r < .8 ? clamp(r * 1.8, .6, 1.1) : clamp(r * .8, .8, 1.34); dx = 0; dy = r < .8 ? .5 : -.1; po.material.uniforms.px.value = h * motor.dpr * 2; ui.medir?.(cena); },
    alt(c, i) { const A = alturas(LANCHES[i].id), y = A.y[c] ?? 0; return y + (c === 'pao_cima' ? .28 : c === 'pao_base' ? .13 : /carne|frango/.test(c) ? .13 : .04); },
    projetar(y, i) { const A = alturas(LANCHES[i].id), v = new THREE.Vector3(0, 0, 0), e = esc / (ZOOM[LANCHES[i].id] || 1); if (LANCHES[i].id === 'piscina') { return { y: null, e }; } olhar(0, .16); motor.cam.updateMatrixWorld(); v.set(dx, (y - A.total / 2) * e + dy, 0).project(motor.cam); const u = new THREE.Vector3(dx + 1.05 * e, 0, 0).project(motor.cam); return { y: (1 - v.y) / 2 * motor.h, x: (u.x + 1) / 2 * motor.w, e }; },
    arrastar(d) { vel = d * .006; arr += vel; },
    quadro(p, t, dt) {
      alvo = p * total; sua = calmo ? alvo : lerp(sua, alvo, 1 - Math.exp(-dt * 9)); if (Math.abs(sua - alvo) > 1.6) sua = alvo + Math.sign(sua - alvo) * 1.6; tl.time(sua); arr += (vel *= Math.exp(-dt * 3));
      const e = esc / est.z; g.scale.setScalar(e); gira.position.set(dx / e, dy / e - est.cy, 0); gira.rotation.y = -.5 + sua * .78 + arr + (calmo ? 0 : t * .08); sm.position.y = prato.visible ? -.37 : -.01; sm.material.opacity = ss(sua, .2, .36); olhar(0, est.inc);
      const i = clamp(Math.floor(sua + .1), 0, N - 1); if (i !== idx) { idx = i; ui.trocar(i, cena); } ui.tempo(sua, i, cena);
      const br = LANCHES[i].id, u = po.material.uniforms; u.t.value = t; u.forca.value = lerp(u.forca.value, br === 'bacon' || br === 'double' ? 1 : br === 'chicken' ? .6 : .12, dt * 3);
    } };
  registrar('lanches', cena); return cena;
}

/* ---------- casquinha e milkshake ---------- */
export async function cenaSorvete() {
  const M = await carregar('doces'), g = new THREE.Group(), cas = new THREE.Group(), mil = new THREE.Group();
  cas.add(M.casca, M.luva, M.sorvete); mil.add(M.shake, M.chantilly, M.calda, M.granulado, M.canudo, M.copo); g.add(cas, mil);
  M.copo.traverse((n) => { if (n.isMesh) { n.material = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .04, metalness: 0, transparent: true, opacity: .2, envMapIntensity: 2.2, side: THREE.DoubleSide, depthWrite: false, clearcoat: 1 }); n.castShadow = false; n.renderOrder = 3; } });
  let H = 1, W = 1, pe = false; const K = (k, p) => { let i = 1; while (i < k.length - 1 && p > k[i][0]) i++; const a = k[i - 1], b = k[i], q = ss(p, a[0], b[0]); return a.slice(1).map((v, n) => lerp(v, b[n + 1], q)); };
  // [progresso, x, y, escala, giro, inclinação] em meias-telas
  const larga = { c: [[0, .55, 2.1, .62, 0, .5], [.16, .42, .05, .66, 5, .16], [.34, .34, .02, .68, 11, -.14], [.52, -.8, -.62, .44, 15, -.5], [.8, -.15, -.24, .47, 18.85, 0], [1, -.15, -.24, .47, 18.85, 0]], m: [[0, .5, -2.6, .6, 0, 0], [.36, .5, -2.6, .6, 0, .3], [.52, .36, -.02, .66, 6, .14], [.66, .30, .05, .62, 10, -.1], [.8, .15, -.3, .45, 12.57, 0], [1, .15, -.3, .45, 12.57, 0]] };
  const alta = { c: [[0, .7, 2, .4, 0, .5], [.16, .06, -.14, .46, 5, .14], [.34, -.1, -.16, .46, 11, -.16], [.52, -.75, .3, .26, 15, -.4], [.8, -.4, -.28, .41, 18.85, 0], [1, -.4, -.28, .41, 18.85, 0]], m: [[0, .5, -2.4, .4, 0, 0], [.36, .5, -2.4, .4, 0, .3], [.52, .06, -.18, .46, 6, .14], [.66, .1, -.14, .46, 10, -.1], [.8, .4, -.35, .41, 12.57, 0], [1, .4, -.35, .41, 12.57, 0]] };
  let sua = 0; const cena = { g, medir(w, h) { H = meiaA(); W = H * w / h; pe = w / h < .8; }, entrar() { sua = -1; },
    quadro(p, t, dt) { sua = sua < 0 || calmo ? p : lerp(sua, p, 1 - Math.exp(-dt * 8)); const k = pe ? alta : larga; for (const [o, q] of [[cas, k.c], [mil, k.m]]) { const [x, y, e, r, i] = K(q, sua), pousa = ss(sua, .78, .84), amassa = Math.sin(clamp((sua - .8) / .09, 0, 1) * Math.PI) * .06; o.position.set(x * W, y * H + (1 - pousa) * Math.sin(t * 1.4) * .04, 0); const s = e * H / 1.55; o.scale.set(s * (1 + amassa), s * (1 - amassa), s * (1 + amassa)); o.rotation.set(0, 0, 0); o.rotateZ(i); o.rotateY(r + (1 - pousa) * t * .1); } olhar(0, .09); } };
  registrar('sorvete', cena); return cena;
}

/* ---------- a moto ---------- */
export async function cenaMoto(rota) {
  const M = await carregar('moto'), g = new THREE.Group(), m = new THREE.Group(), corpo = new THREE.Group(); corpo.add(M.moto, M.roda_f, M.roda_t); m.add(corpo); const s = sombra(1); s.scale.set(4.6, 2.2, 1); s.position.y = .02; m.add(s); g.add(m); M.moto.traverse((n) => { if (n.isMesh) n.receiveShadow = false; });
  const gm = new THREE.BufferGeometry(), pt = [], uv = [], ix = []; for (let i = 0; i <= 12; i++) { const a = (i / 12 - .5) * .82; pt.push(1.4, .04, 0, 1.4 + Math.cos(a) * 6.5, .04, Math.sin(a) * 6.5); uv.push(0, i / 12, 1, i / 12); if (i) { const b = i * 2; ix.push(b - 2, b, b - 1, b - 1, b, b + 1); } }
  gm.setAttribute('position', new THREE.Float32BufferAttribute(pt, 3)); gm.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); gm.setIndex(ix);
  const luz = new THREE.Mesh(gm, new THREE.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 v;void main(){float a=pow(1.-v.x,1.6)*smoothstep(0.,.35,v.y)*smoothstep(1.,.65,v.y)*.62;gl_FragColor=vec4(vec3(1.,.84,.5)*a,a*.5);}' })); luz.renderOrder = -2; m.add(luz);
  const INC = .86, sen = Math.sin(INC); let px = 1, yaw = 0, lean = 0, ult = null, giro = 0;
  const cena = { g, orto: true, medir(w, h) { const c = motor.camO; c.left = -w / 2; c.right = w / 2; c.top = h / 2; c.bottom = -h / 2; c.updateProjectionMatrix(); c.position.set(0, Math.sin(INC) * 20, Math.cos(INC) * 20); c.lookAt(0, 0, 0); c.near = -4000; c.far = 4000; c.updateProjectionMatrix(); px = clamp(w * .06, 34, 80); rota.medir(); },
    quadro(p, t, dt, b) {
      const q = rota.em(-b.top + innerHeight * .52), dx = q.dx, dy = q.dy / sen, alvo = -Math.atan2(dy, dx); if (!ult) yaw = alvo; let d = ((alvo - yaw + Math.PI) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; yaw += d * (1 - Math.exp(-dt * 12));
      const and = ult ? q.s - ult.s : 0; ult = q; giro -= and / (px * .6); lean = lerp(lean, clamp(q.k * 62 * Math.min(1, .55 + Math.abs(and) * .06), -.62, .62), 1 - Math.exp(-dt * 7));
      m.position.set(q.x - motor.w / 2, 0, (q.y + b.top - motor.h / 2) / sen); m.scale.setScalar(px); m.rotation.y = yaw; corpo.rotation.x = lean; corpo.position.y = Math.abs(Math.sin(q.s * .05)) * .02; M.roda_f.rotation.z = M.roda_t.rotation.z = giro; rota.pintar(q);
    } };
  motor.luz.shadow.autoUpdate = true; registrar('entrega', cena); return cena;
}
