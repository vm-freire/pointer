import gsap from 'gsap'; import { THREE, motor, registrar, sombra, fraco, calmo } from './motor.js';
import { montar, clonar, alturas, CAMADAS, poeira, empilhar, amassar, peso, BATATAS, PRATO } from './lanche.js'; import { LANCHES } from '../data.js';
const { lerp, clamp, smoothstep: ss } = THREE.MathUtils, D = 13, meiaA = () => Math.tan(THREE.MathUtils.degToRad(motor.cam.fov / 2)) * D;
const olhar = (y, inc) => { motor.cam.position.set(0, y + Math.sin(inc) * D, Math.cos(inc) * D); motor.cam.lookAt(0, y, 0); };
const ZOOM = { saladbacon: 1.22, double: 1.16, classico: 1.06 };
export const rato = { x: 0, y: 0, sx: 0, sy: 0 };

/* ---------- abertura ---------- */
export async function cenaInicio(M) {
  const b = montar(M, 'saladbacon'), g = new THREE.Group(), gira = new THREE.Group(); b.g.position.y = -b.a.total / 2; gira.add(b.g); g.add(gira); const po = poeira(fraco ? 24 : 60, { cor: '#FFE2A8', tam: .06, area: [9, 6, 4] }); g.add(po); po.material.uniforms.forca.value = .5;
  const est = { queda: calmo ? 1 : 0 }, ks = Object.keys(b.c), pousos = ks.map((k, i) => [i * .085 + .5, peso(k)]); let esc = 1, dy = 0, sua = 0;
  const cena = { g, est, medir(w, h) { const r = w / h; esc = r < .8 ? clamp(r * 1.62, .5, 1) : clamp(r * .8, .78, 1.3); dy = r < .8 ? -.28 : -.86; this.pontos(h); }, pontos(h) { po.material.uniforms.px.value = h * motor.dpr * 2; },
    cair() { gsap.fromTo(est, { queda: 0 }, { queda: 1, duration: 1.9, ease: 'none' }); },
    quadro(alvo, t, dt) {
      const p = sua = calmo ? alvo : lerp(sua, alvo, 1 - Math.exp(-dt * 11)), ab = ss(p, .04, .8); ks.forEach((k, i) => { const o = b.c[k], q = clamp((est.queda * 1.9 - i * .085) / .5, 0, 1), cai = q * q; o.position.y = b.a.y[k] + (1 - cai) * (5 + i * .3) + ab * (i - ks.length * .42) * .34; o.rotation.y = o.userData.giro + ab * (i % 2 ? .9 : -.7) + (1 - cai) * 1.5; o.rotation.x = ab * Math.sin(i * 2.1) * .1; o.visible = q > 0; });
      if (ab < .001) empilhar(b.c, ks, () => true); amassar(b.g, est.queda * 1.9, pousos, .3);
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
  const cima = new THREE.Vector3(0, 1, 0), batatas = BATATAS.map(([n, fim, d]) => { const o = new THREE.Group(), x = new THREE.Vector3(...d), z = x.clone().cross(cima).normalize(); o.add(M['batata' + n].clone(true)); o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, z.clone().cross(x), z)); o.userData.fim = fim; o.visible = false; pilha.add(o); return o; });
  const N = LANCHES.length, tl = gsap.timeline({ paused: true }), pouso = LANCHES.map(() => ({})), quedas = [], est = { cy: 0, inc: .16, z: 1, sobe: 0 }; let ant = [];
  // ritmo de cada lanche: o pão de cima sobe, o que não serve sai de lado, o que falta cai na ordem, de baixo para cima
  LANCHES.forEach((l, i) => {
    const t0 = i, cs = CAMADAS[l.id], A = alturas(l.id), Aa = i && alturas(LANCHES[i - 1].id); let j = 0; while (cs[j] === ant[j] && cs[j] !== 'pao_cima') j++;
    if (i) {
      tl.fromTo(I.pao_cima.position, { y: Aa.y.pao_cima }, { y: Aa.y.pao_cima + 5.8, duration: .2, ease: 'power2.out', immediateRender: false }, t0 - .16);
      const sai = ant.slice(j).filter((c) => c !== 'pao_cima'); sai.forEach((c, q) => { const d = q % 2 ? 1 : -1, o = I[c], s = t0 - .13 + (sai.length - 1 - q) * .012, g = o.userData.giro; tl.fromTo(o.position, { x: 0, y: Aa.y[c] }, { x: d * 5.8, y: Aa.y[c] + .15 + .16 * q, duration: .2, ease: 'power2.in', immediateRender: false }, s).fromTo(o.rotation, { z: 0, y: g }, { z: -d * 1.3, y: g + 1.4, duration: .2, ease: 'power4.in', immediateRender: false }, s).set(o, { visible: false }, s + .2).set(o.position, { x: 0, y: 9 }, s + .2).set(o.rotation, { z: 0 }, s + .2); });
    }
    const mexe = cs.slice(j), passo = .4 / mexe.length, dur = .2;
    mexe.forEach((c, q) => {
      const o = I[c], s = t0 + .17 + q * passo, g = o.userData.giro, alto = c === 'pao_cima' ? 5.8 : 5; pouso[i][c] = s + dur * .9; quedas.push([s + dur, peso(c)]);
      if (!i || c !== 'pao_cima') tl.set(o, { visible: true }, s - .001); tl.fromTo(o.position, { x: 0, y: A.y[c] + alto }, { x: 0, y: A.y[c], duration: dur, ease: 'power2.in', immediateRender: false }, s).fromTo(o.rotation, { y: g + 1.5 }, { y: g, duration: dur, ease: 'power1.out', immediateRender: false }, s);
      if (/cheddar|prato|maionese|molho|barbecue/.test(c)) tl.fromTo(o.scale, { x: .84, z: .84, y: 1.3 }, { x: 1, y: 1, z: 1, duration: dur, ease: 'power2.in', immediateRender: false }, s);
    });
    cs.slice(0, j).forEach((c) => (pouso[i][c] = t0 + .1)); tl.to(est, { cy: A.total / 2, z: ZOOM[l.id] || 1, duration: .4, ease: 'power1.inOut' }, t0 + .1);
    if (l.id === 'piscina') { const f = t0 + .74; tl.set(prato, { visible: true }, f - .1).fromTo(prato.position, { y: -6 }, { y: PRATO, duration: .24, ease: 'power3.out', immediateRender: false }, f - .1).to(est, { inc: .47, z: 1.52, cy: .5, sobe: 1, duration: .4, ease: 'power2.inOut' }, f - .06).to(sm.scale, { x: 7.4, y: 7.4, duration: .3 }, f - .1);
      batatas.forEach((o, q) => { const [x, y, z] = o.userData.fim, s = f + .1 + q * .013; tl.set(o, { visible: true }, s).fromTo(o.position, { x: x * 1.25, y: y + 5, z: z * 1.25 }, { x, y, z, duration: .16, ease: 'power2.in', immediateRender: false }, s); }); pouso[i].piscina = f + .1; pouso[i].farofa = f + .16; pouso[i].batata = f + .24; tl.to({}, { duration: .01 }, t0 + 1.62); }
    ant = cs;
  });
  const total = tl.duration(); let esc = 1, dx = 0, dy = 0, alvo = 0, sua = 0, vel = 0, arr = 0, idx = -1;
  const cena = { g, total, pouso, est, tempoDe: (i) => (i + (i === N - 1 ? 1.3 : .8)) / total,
    medir(w, h) { const r = w / h; esc = r < .8 ? clamp(r * 1.8, .6, 1.1) : clamp(r * .8, .8, 1.34); dx = 0; dy = r < .8 ? .5 : -.1; this.pontos(h); ui.medir?.(cena); }, pontos(h) { po.material.uniforms.px.value = h * motor.dpr * 2; },
    alt(c, i) { const A = alturas(LANCHES[i].id), y = A.y[c] ?? 0; return y + (c === 'pao_cima' ? .28 : c === 'pao_base' ? .13 : /carne|frango/.test(c) ? .13 : .04); },
    projetar(y, i) { const A = alturas(LANCHES[i].id), v = new THREE.Vector3(0, 0, 0), e = esc / (ZOOM[LANCHES[i].id] || 1); if (LANCHES[i].id === 'piscina') { return { y: null, e }; } olhar(0, .16); motor.cam.updateMatrixWorld(); v.set(dx, (y - A.total / 2) * e + dy, 0).project(motor.cam); const u = new THREE.Vector3(dx + 1.05 * e, 0, 0).project(motor.cam); return { y: (1 - v.y) / 2 * motor.h, x: (u.x + 1) / 2 * motor.w, e }; },
    arrastar(d) { vel = d * .006; arr += vel; },
    quadro(p, t, dt) {
      alvo = p * total; sua = calmo ? alvo : lerp(sua, alvo, 1 - Math.exp(-dt * 9)); if (Math.abs(sua - alvo) > 1.6) sua = alvo + Math.sign(sua - alvo) * 1.6; tl.time(sua); arr += (vel *= Math.exp(-dt * 3));
      const m = clamp(Math.floor(sua - .16), 0, N - 1), entra = sua < m + .84; empilhar(I, CAMADAS[LANCHES[m].id], (k) => entra || k === 'pao_cima'); amassar(pilha, sua, quedas, .11);
      const e = esc / est.z; g.scale.setScalar(e); gira.position.set(dx / e, dy / e - est.cy + (motor.h > motor.w * 1.25 ? est.sobe * .3 : 0), 0); gira.rotation.y = -.5 + sua * .78 + arr + (calmo ? 0 : t * .08); sm.position.y = prato.visible ? PRATO - .01 : -.01; sm.material.opacity = ss(sua, .2, .36); olhar(0, est.inc);
      const i = clamp(Math.floor(sua + .1), 0, N - 1); if (i !== idx) { idx = i; ui.trocar(i, cena); } ui.tempo(sua, i, cena);
      const br = LANCHES[i].id, u = po.material.uniforms; u.t.value = t; u.forca.value = lerp(u.forca.value, br === 'bacon' || br === 'double' ? 1 : br === 'chicken' ? .6 : .12, dt * 3);
    } };
  registrar('lanches', cena); return cena;
}

/* ---------- casquinha e milkshake ---------- */
export function cenaSorvete(M) {
  const g = new THREE.Group(), cas = new THREE.Group(), mil = new THREE.Group();
  cas.add(M.casca, M.luva, M.sorvete); mil.add(M.shake, M.chantilly, M.calda, M.granulado, M.canudo, M.copo); g.add(cas, mil);
  M.copo.traverse((n) => { if (n.isMesh) { n.material = new THREE.MeshPhysicalMaterial({ color: '#ffffff', roughness: .04, metalness: 0, transparent: true, opacity: .2, envMapIntensity: 2.2, side: THREE.DoubleSide, depthWrite: false, clearcoat: 1 }); n.castShadow = false; n.renderOrder = 3; } });
  let H = 1, W = 1, pe = false; const K = (k, p) => { let i = 1; while (i < k.length - 1 && p > k[i][0]) i++; const a = k[i - 1], b = k[i], q = ss(p, a[0], b[0]); return a.slice(1).map((v, n) => lerp(v, b[n + 1], q)); };
  // [progresso, x, y, escala, giro, inclinação] em meias-telas
  const larga = { c: [[0, .42, .02, .66, 3, .2], [.24, .34, .02, .68, 9, -.14], [.43, -.8, -.62, .44, 13, -.5], [.74, -.15, -.24, .47, 18.85, 0], [1, -.15, -.24, .47, 18.85, 0]], m: [[0, .5, -2.6, .6, 0, 0], [.25, .5, -2.6, .6, 0, .3], [.43, .36, -.02, .66, 6, .14], [.58, .30, .05, .62, 10, -.1], [.74, .15, -.3, .45, 12.57, 0], [1, .15, -.3, .45, 12.57, 0]] };
  const alta = { c: [[0, .06, -.14, .46, 3, .18], [.24, -.1, -.16, .46, 9, -.16], [.43, -.75, .3, .26, 13, -.4], [.74, -.4, -.28, .41, 18.85, 0], [1, -.4, -.28, .41, 18.85, 0]], m: [[0, .5, -2.4, .4, 0, 0], [.25, .5, -2.4, .4, 0, .3], [.43, .06, -.18, .46, 6, .14], [.58, .1, -.14, .46, 10, -.1], [.74, .4, -.35, .41, 12.57, 0], [1, .4, -.35, .41, 12.57, 0]] };
  let sua = 0; const cena = { g, medir(w, h) { H = meiaA(); W = H * w / h; pe = w / h < .8; }, entrar() { sua = -1; },
    quadro(p, t, dt, b) { const vem = clamp(b.top / innerHeight, 0, 1); sua = sua < 0 || calmo ? p : lerp(sua, p, 1 - Math.exp(-dt * 8)); const k = pe ? alta : larga; for (const [o, q] of [[cas, k.c], [mil, k.m]]) { const [x, y, e, r, i] = K(q, sua), pousa = ss(sua, .72, .78), amassa = Math.sin(clamp((sua - .74) / .09, 0, 1) * Math.PI) * .06; o.position.set(x * W, (y + (o === cas ? vem * (pe ? .5 : .28) : 0)) * H + (1 - pousa) * Math.sin(t * 1.4) * .04, 0); const s = e * H / 1.55; o.scale.set(s * (1 + amassa), s * (1 - amassa), s * (1 + amassa)); o.rotation.set(0, 0, 0); o.rotateZ(i); o.rotateY(r - vem * 3.4 + (1 - pousa) * t * .1); } olhar(0, .09); } };
  registrar('sorvete', cena); return cena;
}

/* ---------- a moto ---------- */
export function cenaMoto(M, rota) {
  const g = new THREE.Group(), m = new THREE.Group(), corpo = new THREE.Group(); corpo.add(M.moto, M.roda_f, M.roda_t); m.add(corpo); const s = sombra(1); s.scale.set(4.6, 2.2, 1); s.position.y = .02; m.add(s); g.add(m); M.moto.traverse((n) => { if (n.isMesh) n.receiveShadow = false; });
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
  registrar('entrega', cena); return cena;
}
