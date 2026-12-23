// «¿Puede una hoja de calculo sostener a toda tu empresa?» · corto 3D de PUNTA DE LANZA
// Motor: /zach-d-films de claude-animation-skills (Artem Novitckii, MIT). Aqui van el guion visual, la utileria y el estudio con la identidad de Stones.
import * as THREE from 'three';
import { makeHuman } from './human.js';
import { sparks } from './props.js';
import { kf, lerp, smooth, easeOut, easeIn, easeInOut, range, clamp, V, cam, place, shake, ikArm } from './anim.js';

const FIN_VOZ = 12.1;
export const DURATION = 14.3;             // voz + tarjeta de cierre
export const CIERRE = FIN_VOZ + 0.25;      // la tarjeta de cierre entra aqui (la usa index.html)

// [inicio, texto, fin?]
export const CAPTIONS = [
  [0.00, '¿Puede una'], [0.48, 'hoja de cálculo'], [1.36, 'sostener'], [1.92, 'a toda'], [2.32, 'tu empresa?', 3.05],
  [3.20, 'Al principio'], [4.16, 'sí', 4.6],
  [4.72, 'Pero cada área'], [5.60, 'le pone encima'], [6.56, 'su propio'], [7.04, 'archivo', 7.6],
  [7.68, 'Hasta que'], [8.16, 'un día'], [8.72, 'algo'], [8.96, 'se rompe', 9.6],
  [9.76, 'Con una'], [10.16, 'sola base'], [10.88, 'el peso'], [11.36, 'se reparte', 12.25],
];
// [entra, negro, negro, sale]
export const FADES = [[9.56, 9.70, 9.76, 9.92]];

const JADE = 0x036D4C, ORO = 0xD5B84F, PLATA = 0xA4A4A4, MARFIL = 0xf2f0ea, NEGRO = 0x101a16;

// ---------- estudio con la identidad de Stones (cielo jade, piso claro) ----------
function estudio(makeStage, opts) {
  const scene = makeStage(opts);
  const u = scene.userData.sky.material.uniforms;
  u.top.value.set(0x024a34); u.mid.value.set(0x0a7a57); u.horizon.value.set(0xbfe3d3); u.floorC.value.set(0xdcebe2);
  scene.traverse(o => {
    if (o.isMesh && o.material && o.material.isShadowMaterial) o.material.color.set(0x06281c);
    if (o.isHemisphereLight) { o.color.set(0xe8fff4); o.groundColor.set(0x8faa9c); }
  });
  return scene;
}
const sombra = (g) => { g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };

// ---------- personaje: camisa jade, pantalon oscuro, zapatos ----------
function persona() {
  const h = makeHuman('plain');
  let tela = null;
  h.root.traverse(o => { if (o.isMesh && o.material && o.material.color && o.material.color.getHex() === 0x1d1d20) tela = o.material; });
  if (tela) {
    const camisa = tela.clone(); camisa.color.set(0x04664a);
    h.j.spine.traverse(o => { if (o.isMesh && o.material === tela) o.material = camisa; });
  }
  const zapato = new THREE.MeshStandardMaterial({ color: 0x15130f, roughness: .5 });
  for (const k of ['lAn', 'rAn']) h.j[k].traverse(o => { if (o.isMesh) o.material = zapato; });
  return h;
}
const STAND = {
  lSh: [0.05, 0, 0.16], rSh: [0.05, 0, -0.16], lEl: [-0.25, 0, 0], rEl: [-0.25, 0, 0],
  lHip: [0, 0, 0.07], rHip: [0, 0, -0.07], lAn: [0, 0, -0.07], rAn: [0, 0, 0.07],
};
const SUSTO = { ...STAND, lSh: [-2.5, 0, 0.5], rSh: [-2.5, 0, -0.5], lEl: [-0.5, 0, 0], rEl: [-0.5, 0, 0], chest: [-0.14, 0, 0], head: [-0.1, 0, 0] };
function mezcla(a, b, t) { const o = {}; for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) { const va = a[k] || [0, 0, 0], vb = b[k] || [0, 0, 0]; o[k] = [0, 1, 2].map(i => va[i] + (vb[i] - va[i]) * t); } return o; }
function manosEnCadera(h) {
  for (const [s, k] of [[1, 'l'], [-1, 'r']]) {
    h.root.updateMatrixWorld(true);
    const T = h.root.localToWorld(V(s * 0.21, 0.98, 0.03));
    const P = h.root.localToWorld(V(s * 0.75, 1.15, -0.25));
    const hint = h.root.localToWorld(V(-s, 0, 0)).sub(h.root.getWorldPosition(V(0, 0, 0)));
    ikArm(h, k, T, P, hint);
  }
}

// ---------- utileria ----------
function texHoja({ filas = 8, cols = 5, marca = null } = {}) {
  const w = 512, h = 512, c = document.createElement('canvas'); c.width = w; c.height = h; const x = c.getContext('2d');
  x.fillStyle = '#ffffff'; x.fillRect(0, 0, w, h);
  const fh = h / (filas + 1);
  x.fillStyle = '#1f7a4c'; x.fillRect(0, 0, w, fh);
  if (marca) { x.fillStyle = marca; x.fillRect(2 * w / cols, 3 * fh, w / cols, fh); }
  x.strokeStyle = 'rgba(20,30,25,.3)'; x.lineWidth = 4;
  for (let i = 1; i <= filas; i++) { x.beginPath(); x.moveTo(0, i * fh); x.lineTo(w, i * fh); x.stroke(); }
  for (let i = 1; i < cols; i++) { x.beginPath(); x.moveTo(i * w / cols, fh); x.lineTo(i * w / cols, h); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
// la «hoja de calculo»: una mesa de tablero delgado y patas flacas; el tablero son dos mitades para poder romperse
const MESA_Y = 0.8, MESA_W = 1.0, MESA_D = 0.62;
function mesa() {
  const g = new THREE.Group();
  const blanco = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .6 });
  const mitades = [];
  for (const s of [-1, 1]) {
    const piv = new THREE.Group(); piv.position.set(s * MESA_W / 2, MESA_Y, 0);            // gira desde la orilla
    const cara = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .55, map: texHoja({ cols: 3, marca: s < 0 ? '#D5B84F' : null }) });
    const m = new THREE.Mesh(new THREE.BoxGeometry(MESA_W / 2, 0.035, MESA_D), [blanco, blanco, cara, blanco, blanco, blanco]);
    m.position.set(-s * MESA_W / 4, 0, 0); piv.add(m); g.add(piv); mitades.push(piv);
  }
  const metal = new THREE.MeshStandardMaterial({ color: PLATA, metalness: .9, roughness: .35 });
  const patas = [];
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
    const piv = new THREE.Group(); piv.position.set(sx * (MESA_W / 2 - .05), MESA_Y - .02, sz * (MESA_D / 2 - .05));
    const p = new THREE.Mesh(new THREE.CylinderGeometry(.011, .011, MESA_Y - .02, 12), metal); p.position.y = -(MESA_Y - .02) / 2; piv.add(p);
    piv.userData.sx = sx; g.add(piv); patas.push(piv);
  }
  g.userData = { mitades, patas };
  return sombra(g);
}
// un «archivo»: bloque de color con una hoja de calculo al frente
const COLORES = [ORO, PLATA, NEGRO, MARFIL, 0x0a8a62];
const CAJA = [0.34, 0.24, 0.26];
function archivo(i) {
  const lado = new THREE.MeshStandardMaterial({ color: COLORES[i % 5], roughness: .5, metalness: i % 5 === 1 ? .6 : .05 });
  const frente = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .55, map: texHoja({ filas: 5, cols: 4, marca: i % 2 ? '#D5B84F' : null }) });
  const m = new THREE.Mesh(new THREE.BoxGeometry(...CAJA), [lado, lado, lado, lado, frente, lado]);
  m.castShadow = true; m.receiveShadow = true;
  return m;
}
// donde descansa cada archivo en la torre (sobre la mesa)
const TORRE = [0, 1, 2, 3, 4].map(i => ({ x: [0, .05, -.04, .06, -.02][i], y: MESA_Y + .0175 + CAJA[1] / 2 + i * CAJA[1], ry: [0, .22, -.18, .3, -.1][i] }));
// caida con un rebote corto: devuelve la altura sobre el punto de reposo
const cae = (lt, t0, alto = 1.5, dur = .42) => lt < t0 ? alto : lt < t0 + dur ? alto * (1 - easeIn((lt - t0) / dur)) : Math.max(0, .035 * Math.sin((lt - t0 - dur) * 22) * Math.exp(-(lt - t0 - dur) * 9));
// la base: plataforma jade con filete dorado
function base() {
  const g = new THREE.Group();
  const jade = new THREE.MeshPhysicalMaterial({ color: 0x025a3f, roughness: .45, metalness: .2, clearcoat: .5, clearcoatRoughness: .4 });
  const c = new THREE.Mesh(new THREE.CylinderGeometry(.92, .96, .34, 72), jade); c.position.y = .17; g.add(c);
  const oro = new THREE.MeshStandardMaterial({ color: ORO, metalness: 1, roughness: .3 });
  const aro = new THREE.Mesh(new THREE.TorusGeometry(.925, .018, 12, 96), oro); aro.rotation.x = Math.PI / 2; aro.position.y = .345; g.add(aro);
  const aro2 = new THREE.Mesh(new THREE.TorusGeometry(.95, .014, 12, 96), oro); aro2.rotation.x = Math.PI / 2; aro2.position.y = .06; g.add(aro2);
  return sombra(g);
}

// ============ 1: la hoja de calculo y la pregunta ============
function plano1({ makeStage }) {
  const scene = estudio(makeStage, { shadowSize: 2.6 });
  const m = mesa(); scene.add(m);
  const man = persona(); man.root.position.set(0, 0, -0.62); scene.add(man.root);
  const c = cam(40);
  return { scene, camera: c, update(t) {
    const mira = kf(t, [[0, 0], [1.3, 0], [1.9, 1]]);                       // de la mesa a la camara en «sostener»
    man.setPose({ ...STAND, chest: [Math.sin(t * 1.6) * .012 + .08 * (1 - mira), 0, 0], neck: [.22 * (1 - mira), 0, 0], head: [.3 * (1 - mira) - .03 * mira, 0, .06 * mira] });
    manosEnCadera(man);
    man.setMouth(.25 * mira);
    const sh = shake(t, .7, 1);
    place(c, [0.55 - t * .05 + sh[0], 1.58 + sh[1], 3.5 - t * .2], [0, 0.98, -0.2]);
    return { dof: { focus: 3.4, aperture: .0006, maxblur: .006 } };
  } };
}
// ============ 2: al principio, si ============
function plano2({ makeStage }) {
  const scene = estudio(makeStage, { shadowSize: 2.6 });
  const m = mesa(); scene.add(m);
  const a = archivo(0); scene.add(a);
  const man = persona(); man.root.position.set(-0.05, 0, -0.62); scene.add(man.root);
  const c = cam(38);
  return { scene, camera: c, update(t) {
    const h = cae(t, .12, 1.3, .4);
    a.position.set(TORRE[0].x, TORRE[0].y + h, 0); a.rotation.y = TORRE[0].ry;
    const golpe = t > .52 ? Math.exp(-(t - .52) * 7) * Math.sin((t - .52) * 26) : 0;
    m.position.y = -.008 * golpe;
    const ok = smooth(range(t, .6, 1.0));
    man.setPose({ ...STAND, chest: [.06 - .04 * ok, 0, 0], neck: [.2 - .15 * ok, 0, 0], head: [.25 - .3 * ok + Math.sin(t * 9) * .05 * ok, 0, 0] });
    manosEnCadera(man);
    man.setMouth(.12 * ok);
    const sh = shake(t, .7, 2);
    place(c, [1.25 + sh[0], 1.42 + sh[1], 2.75 - t * .1], [0, 1.0, -0.15]);
    return { dof: { focus: 3.0, aperture: .0006, maxblur: .006 } };
  } };
}
// ============ 3: cada area le pone encima su propio archivo ============
function plano3({ makeStage }) {
  const scene = estudio(makeStage, { shadowSize: 3 });
  const m = mesa(); scene.add(m);
  const cajas = [0, 1, 2, 3, 4].map(i => { const a = archivo(i); scene.add(a); return a; });
  const man = persona(); man.root.position.set(-0.95, 0, -0.25); man.root.rotation.y = .75; scene.add(man.root);
  const c = cam(44);
  const T0 = [-9, .22, 1.0, 1.82, 2.3];                                      // «cada area» · «le pone encima» · «su propio» · «archivo»
  return { scene, camera: c, update(t) {
    let peso = 0;
    cajas.forEach((a, i) => {
      const h = i === 0 ? 0 : cae(t, T0[i], 1.6, .4);
      if (i > 0 && t > T0[i] + .4) peso += 1;
      a.position.set(TORRE[i].x, TORRE[i].y + h, 0); a.rotation.y = TORRE[i].ry;
      a.visible = i === 0 || t > T0[i] - .02;
    });
    const tiembla = peso * .006 * Math.sin(t * 31);
    m.rotation.z = tiembla; cajas.forEach(a => { a.position.x += tiembla * 1.2 * (a.position.y - MESA_Y); });
    m.userData.patas.forEach(p => { p.rotation.z = -p.userData.sx * peso * .018; });
    const miedo = smooth(range(t, .9, 2.4));
    man.setPose(mezcla({ ...STAND, neck: [-.1, 0, 0], head: [-.12, 0, 0] }, SUSTO, miedo * .85));
    man.setMouth(.2 + .7 * miedo);
    const sh = shake(t, 1 + peso * .5, 3);
    place(c, [1.15 + sh[0], 0.62 + sh[1] + t * .03, 3.0 + t * .22], [-0.12, 1.2 + t * .1, 0]);
    return {};
  } };
}
// ============ 4: hasta que un dia, algo se rompe ============
function plano4({ makeStage }) {
  const scene = estudio(makeStage, { shadowSize: 3.2 });
  const m = mesa(); scene.add(m);
  const cajas = [0, 1, 2, 3, 4].map(i => { const a = archivo(i); scene.add(a); return a; });
  const gota = new THREE.Mesh(new THREE.BoxGeometry(.14, .012, .1), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .5, map: texHoja({ filas: 4, cols: 3, marca: '#D5B84F' }) }));
  gota.castShadow = true; scene.add(gota);                                   // una sola hoja mas
  const polvo = sparks(90, { speed: 2.2, spread: 1.3, gravity: -5, life: .7, color: [1, .86, .45], size: .022, seed: 4, dir: new THREE.Vector3(0, 1, .3) });
  polvo.position.set(0, MESA_Y, 0); scene.add(polvo);
  const man = persona(); man.root.position.set(-1.0, 0, -0.2); man.root.rotation.y = .8; scene.add(man.root);
  const c = cam(44);
  const TR = 1.12;                                                           // el quiebre, en «se rompe»
  const cima = TORRE[4].y + CAJA[1] / 2;
  return { scene, camera: c, update(t) {
    const k = t - TR;                                                        // tiempo desde el quiebre, en camara lenta
    const lento = k > 0 ? k * .55 : 0;
    // la ultima hoja baja flotando y toca la cima justo antes del quiebre
    const gy = k < 0 ? lerp(cima + 1.0, cima + .006, easeInOut(range(t, 0, TR))) : cima + .006 - 4.9 * lento * lento * 1.4;
    gota.position.set(.04 + Math.sin(t * 5) * .05 * (k < 0 ? 1 - range(t, 0, TR) : 0), gy, .02); gota.rotation.set(Math.sin(t * 6) * .25 * (k < 0 ? 1 : 0), .4, k > 0 ? lento * 3 : 0);
    // el tablero se parte en V y las patas se abren
    const th = k > 0 ? Math.min(1.05, 5.5 * lento * lento + .9 * lento) : .012 * Math.sin(t * 34) * range(t, .2, TR);
    m.userData.mitades.forEach((p, i) => { p.rotation.z = (i === 0 ? -1 : 1) * th; });
    m.userData.patas.forEach(p => { p.rotation.z = -p.userData.sx * (.07 + (k > 0 ? Math.min(.9, lento * 1.6) : 0)); });
    // la torre cae: cada archivo se desliza al centro, gira y baja
    cajas.forEach((a, i) => {
      const y0 = TORRE[i].y, d = k > 0 ? Math.max(0, lento - i * .018) : 0;
      const y = Math.max(CAJA[1] / 2 + i * .012, y0 - 4.9 * d * d * 2.2 - (k > 0 ? Math.sin(Math.min(th, 1)) * .2 : 0));
      const lado = (i % 2 ? 1 : -1) * (.25 + i * .12);
      a.position.set(TORRE[i].x + lado * easeOut(range(d, 0, .5)) + (k < 0 ? .004 * Math.sin(t * 34 + i) * range(t, .2, TR) * (i + 1) : 0), y, (i % 3 - 1) * .18 * easeOut(range(d, 0, .5)));
      a.rotation.set((i % 2 ? .9 : -.7) * easeOut(range(d, 0, .55)), TORRE[i].ry + d * (i % 2 ? 2 : -2), (i % 2 ? -1.1 : 1.3) * easeOut(range(d, 0, .55)));
    });
    polvo.update(k > 0 ? lento * 1.3 : -1);
    man.setPose(mezcla(SUSTO, { ...SUSTO, chest: [-.3, 0, 0], lSh: [-2.9, 0, .7], rSh: [-2.9, 0, -.7] }, k > 0 ? smooth(range(k, 0, .3)) : 0));
    man.setMouth(k > 0 ? 1 : .75);
    man.root.position.x = -1.0 - (k > 0 ? .12 * easeOut(range(k, 0, .4)) : 0);
    const amp = k > 0 ? 7 * Math.exp(-k * 3.2) : .8 + range(t, .5, TR) * 1.5;
    const sh = shake(t * (k > 0 ? 3 : 1), amp, 5);
    place(c, [1.45 + sh[0], 1.05 + sh[1], 3.55 - t * .12], [-0.1, 1.05 - (k > 0 ? Math.min(.3, lento * .5) : 0), 0]);
    return { bloom: k > 0 ? .5 : .35 };
  } };
}
// ============ 5: con una sola base, el peso se reparte ============
function plano5({ makeStage }) {
  const scene = estudio(makeStage, { shadowSize: 3.4 });
  const b = base(); scene.add(b);
  const R = .56, cajas = [0, 1, 2, 3, 4].map(i => { const a = archivo(i); scene.add(a); return a; });
  const man = persona(); man.root.position.set(0, 0, -1.4); scene.add(man.root);            // detras de la base, de frente
  const c = cam(46);
  return { scene, camera: c, update(t) {
    cajas.forEach((a, i) => {
      const ang = -Math.PI / 2 + (i - 2) * .62;                              // en abanico, cada uno con su lugar
      const h = cae(t, .18 + i * .2, 1.5, .38);
      a.position.set(Math.cos(ang) * R * (i === 2 ? .0 : 1), .34 + CAJA[1] / 2 + h, -Math.sin(ang) * R * (i === 2 ? 0 : .8) - (i === 2 ? .1 : 0));
      a.rotation.y = -(i - 2) * .32;
    });
    man.setPose({ ...STAND, chest: [Math.sin(t * 1.6) * .012 + .05, 0, 0], neck: [.12, 0, 0], head: [.14 - .16 * smooth(range(t, 1.3, 1.9)), 0, 0] });
    manosEnCadera(man);
    man.setMouth(.08);
    const az = .3 - t * .07, D = 5.3 - Math.min(t, 2.6) * .14;
    const sh = shake(t, .6, 7);
    place(c, [Math.sin(az) * D + sh[0], 1.75 + sh[1], Math.cos(az) * D - .3], [0, .82, -.35]);
    return { dof: { focus: D, aperture: .0005, maxblur: .005 } };
  } };
}

export const SHOTS = [
  { start: 0.0, end: 3.15, build: plano1 },
  { start: 3.15, end: 4.66, build: plano2 },
  { start: 4.66, end: 7.62, build: plano3 },
  { start: 7.62, end: 9.74, build: plano4 },
  { start: 9.74, end: DURATION + 1, build: plano5 },
];
