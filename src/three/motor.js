// Um renderer só. O canvas muda de casa conforme a cena que está na tela.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const mem = navigator.deviceMemory || 8, nuc = navigator.hardwareConcurrency || 8;
export const toque = matchMedia('(pointer: coarse)').matches;
export const calmo = matchMedia('(prefers-reduced-motion: reduce)').matches;
export const fraco = mem <= 3 || nuc <= 4;

export const motor = { ok: false, w: 1, h: 1, cenas: {}, ativa: null, dpr: 1 };
const AJUSTE = { // o que o real-time precisa para ficar com cara de comida
  pao: { roughness: .4, envMapIntensity: 1.15, tinta: '#FFE6C4' }, carne: { roughness: .5, envMapIntensity: 1.25 }, frango: { roughness: .55, envMapIntensity: 1 },
  cheddar: { roughness: .3, brilho: ['#F08A10', .1] }, prato: { roughness: .32, brilho: ['#F2B93B', .08] }, piscina: { roughness: .16, brilho: ['#F08A10', .12] },
  cebola: { roughness: .3 }, tomate: { roughness: .24 }, picles: { roughness: .28 }, bacon: { roughness: .36 }, alface: { roughness: .42, brilho: ['#2E4A10', .1] },
};

export async function ligar() {
  const r = new THREE.WebGLRenderer({ antialias: !fraco, alpha: true, powerPreference: 'high-performance' });
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.02;
  r.shadowMap.enabled = !fraco; r.shadowMap.type = THREE.PCFSoftShadowMap; r.setClearColor(0, 0);
  r.domElement.className = 'tela3d'; r.domElement.setAttribute('aria-hidden', 'true');
  motor.r = r; motor.dprMax = Math.min(devicePixelRatio || 1, fraco ? 1.25 : toque ? 1.75 : 2); motor.dpr = motor.dprMax;
  const s = motor.s = new THREE.Scene(); motor.cam = new THREE.PerspectiveCamera(26, 1, .1, 100); motor.camO = new THREE.OrthographicCamera(-1, 1, 1, -1, -50, 100);
  s.environment = estudio(r); s.environmentIntensity = .56;
  const k = motor.luz = new THREE.DirectionalLight('#FFEBD0', 2.15); k.position.set(-3.2, 6.2, 4.6); k.castShadow = !fraco; k.shadow.mapSize.setScalar(toque ? 768 : 1024); k.shadow.radius = 5; k.shadow.bias = -.0006; k.shadow.normalBias = .03;
  Object.assign(k.shadow.camera, { left: -3.4, right: 3.4, top: 4.2, bottom: -3.4, near: .5, far: 18 }); s.add(k, k.target);
  const c = motor.contra = new THREE.DirectionalLight('#FFB468', 1.7); c.position.set(4, 2.6, -4.5); s.add(c);
  addEventListener('resize', medir); medir(); motor.ok = true; return motor;
}
function estudio(r) {
  const s = new THREE.Scene(), g = new THREE.BoxGeometry(), add = (x, y, z, w, h, d, c, i) => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(i) })); m.position.set(x, y, z); m.scale.set(w, h, d); s.add(m); };
  const cx = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#6E4526', side: THREE.BackSide })); cx.scale.set(20, 12, 20); s.add(cx);
  add(0, -5.8, 0, 20, .2, 20, '#8A5A34', 1.3); add(-7, 3.5, 4, .2, 5, 6, '#FFF3E0', 9); add(8, 2, 1, .2, 6, 3, '#FFB46B', 7); add(0, 5.8, 0, 7, .2, 7, '#FFF6EA', 5); add(1, 2, -9, 9, 4, .2, '#FFCF94', 4); add(3, 0, 9.5, 2, 5, .2, '#FFE9D0', 2.2);
  const p = new THREE.PMREMGenerator(r), t = p.fromScene(s, .035).texture; p.dispose(); return t;
}
export function medir() { const w = innerWidth, h = motor.r ? (motor.r.domElement.parentElement?.clientHeight || innerHeight) : innerHeight; if (!motor.r) return; if (motor.w === w && Math.abs(motor.h - h) < 1 && motor._d === motor.dpr) return; motor.w = w; motor.h = h; motor._d = motor.dpr; motor.r.setPixelRatio(motor.dpr); motor.r.setSize(w, h, false); motor.cam.aspect = w / h; motor.cam.updateProjectionMatrix(); for (const c of Object.values(motor.cenas)) c.medir?.(w, h); }

const L = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), cache = {};
export function carregar(nome, prog) {
  return cache[nome] ||= new Promise((ok, no) => L.load(`/models/${nome}.glb`, (g) => {
    const o = {}; g.scene.traverse((n) => {
      if (n.isMesh) { n.castShadow = n.receiveShadow = !fraco; const a = AJUSTE[n.material.name.split(/[._]/)[0]]; if (a) { const { brilho, tinta, ...k } = a; if (tinta) n.material.color.set(/cima/.test(n.name + n.parent?.name) ? '#F3B06A' : tinta); Object.assign(n.material, k); if (brilho) { n.material.emissive.set(brilho[0]); n.material.emissiveIntensity = brilho[1]; } } if (n.material.map) n.material.map.anisotropy = 4; }
    });
    g.scene.updateMatrixWorld(true); for (const n of [...g.scene.children]) o[n.name] = n; ok(o);
  }, (e) => e.total && prog?.(e.loaded / e.total), no));
}
let sombraT; export function sombra(escala = 3) {
  if (!sombraT) { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 8, 64, 64, 64); g.addColorStop(0, 'rgba(20,8,2,.72)'); g.addColorStop(.45, 'rgba(20,8,2,.34)'); g.addColorStop(1, 'rgba(20,8,2,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); sombraT = new THREE.CanvasTexture(c); sombraT.colorSpace = THREE.SRGBColorSpace; }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: sombraT, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.scale.setScalar(escala); m.renderOrder = -1; return m;
}
export function registrar(nome, cena) { const sec = document.querySelector(`[data-cena="${nome}"]`); cena.palco = sec.querySelector('.vaga3d').parentElement; cena.vaga = sec.querySelector('.vaga3d'); cena.sec = sec; cena.g.visible = false; motor.s.add(cena.g); motor.cenas[nome] = cena; cena.medir?.(motor.w, motor.h); }

let ant = 0, lento = 0, rapido = 0;
export function quadro(t) {
  if (!motor.ok) return; const dt = Math.min(.05, (t - ant) || .016); const bruto = t - ant; ant = t; const H = innerHeight; let m = null, mv = H * .02;
  for (const c of Object.values(motor.cenas)) { const b = c.palco.getBoundingClientRect(), v = Math.min(H, b.bottom) - Math.max(0, b.top); if (v > mv) { mv = v; m = c; } }
  if (m !== motor.ativa) { if (motor.ativa) motor.ativa.g.visible = false; motor.ativa = m; if (m) { m.vaga.appendChild(motor.r.domElement); m.g.visible = true; medir(); m.entrar?.(); } }
  if (!m) return;
  // qualidade se ajusta sozinha ao aparelho
  if (bruto > .001 && bruto < .2 && document.visibilityState === 'visible') { if (bruto > .024) lento++; else if (bruto < .0145) rapido++; if (lento > 40) { if (motor.dpr > .9) { motor.dpr = Math.max(.85, motor.dpr - .25); medir(); } lento = rapido = 0; } if (rapido > 600) { if (motor.dpr < motor.dprMax) { motor.dpr = Math.min(motor.dprMax, motor.dpr + .25); medir(); } lento = rapido = 0; } }
  const b = m.sec.getBoundingClientRect(), p = Math.min(1, Math.max(0, -b.top / Math.max(1, b.height - H)));
  m.quadro(p, t, dt, b); motor.r.render(motor.s, m.orto ? motor.camO : motor.cam);
}
export { THREE };
