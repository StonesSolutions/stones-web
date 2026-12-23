// ---------- «Tres cifras, una junta» · reel de monitos de PUNTA DE LANZA ----------
// Los tiempos estan en segundos de la voz (audio/words_ref.json). Cada plano: {start, end, tr, draw(ctx, lt, t)}.
const SIN = { hat: 'none', belt: false };
const C = (base, extra) => Object.assign({}, base, extra);
const JEFA = C(SIN, { cols: ['#17251f', '#17251f'] });
const VENTAS = C(SIN, { cols: [ORO, ORO] });
const ALMACEN = C(SIN, { cols: ['#8d9491', '#8d9491'] });
const CONTA = C(SIN, { cols: [JADE, JADE] });
const handheld = (t, a = 4) => shake(t * .35, a, 1, 2);
const habla = (t, f = 11) => (Math.sin(t * f) > 0 ? 'o' : 'smile');
const FIN_VOZ = 28.77;                    // termina la voz; despues viene la tarjeta de cierre
window.cierre = (t) => clamp((t - (FIN_VOZ + .15)) / .45);

function salaJuntas(ctx, pinta) {
  pared(ctx, 1080);
  ventana(ctx, 60, 330, 190, 330); ventana(ctx, 830, 330, 190, 330);
  pizarron(ctx, 300, 300, 480, 310, pinta);
}

const SHOTS = [];
// A — gancho: la directora y las tres cifras que no cuadran
SHOTS.push({ start: 0, end: 3.80, tr: 'whip', draw(ctx, lt, t) {
  const hh = handheld(t, 3);
  const cam = { x: 540 + hh[0], y: 900 + hh[1] - lt * 8, z: 1 + lt * .03, r: Math.sin(t * .5) * .005 };
  ctx.save(); ctx.filter = 'blur(6px)'; applyCam(ctx, cam, .5); pared(ctx, 1180);
  ventana(ctx, 70, 330, 300, 380); pizarron(ctx, 640, 360, 400, 300);
  ctx.restore();
  applyCam(ctx, cam, .8);
  const R = rng(7);
  for (let i = 0; i < 11; i++) {
    const x = 60 + R() * 960, ph = R(), sp = .16 + R() * .12, s = .8 + R() * .7, r0 = R() * 6, w = (R() - .5) * 2.4;
    const y = -260 + ((lt * sp + ph) % 1) * 2500;
    hoja(ctx, x + Math.sin(lt * 1.3 + i) * 40, y, s, r0 + lt * w, 5);
  }
  applyCam(ctx, cam, 1);
  [['100', 250, 480, -.16, 2.25], ['90', 560, 360, .05, 2.55], ['80', 850, 490, .17, 2.85]].forEach(([n, x, y, r, t0]) => {
    const k = kf(lt, [[t0, 0], [t0 + .28, 1, backOut]]); tarjeta(ctx, x, y + (1 - k) * 80, n, k * .9, r);
  });
  const blink = (lt > 1.15 && lt < 1.27) ? 1 : 0;
  drawStick(ctx, C(JEFA, { x: 540, y: 2060, s: 1480, shadow: false, armLen: 1.2, bob: Math.sin(t * 3) * .004, headTilt: Math.sin(t * 1.5) * .03,
    arms: { L: [.25, -.1], R: [.95, -2.1] },
    face: { eyes: lt > 2.2 ? 'half' : 'normal', look: lt > 2.2 ? [0, -.5] : [0, 0], blink, mouth: lt > 2.9 ? 'flat' : 'smirk', browOne: lt > .5 ? 1 : 0 } }));
} });
// B — ventas: cien
SHOTS.push({ start: 3.80, end: 6.22, tr: 'whip', draw(ctx, lt, t) {
  const hh = handheld(t, 3);
  const cam = { x: 540 + hh[0] + lt * 8, y: 940 + hh[1], z: 1.02 + lt * .03, r: 0 };
  applyCam(ctx, cam, 1); pared(ctx, 1130);
  calendario(ctx, 230, 600, 1.15, 'LUN');
  escritorio(ctx, 290, 1190, 440, 200);
  monitor(ctx, 290, 956, 1, (c, w, h) => { c.fillStyle = ORO; for (let i = 0; i < 5; i++) { const bh = 30 + i * 26; c.fillRect(34 + i * 44, h - 26 - bh, 28, bh); } });
  const k = kf(lt, [[1.86, 0], [2.12, 1, backOut]]);           // «cien»
  const up = kf(lt, [[1.6, 0], [1.95, 1]]);
  const salto = k > 0 ? -Math.abs(Math.sin((lt - 1.86) * 9)) * .03 * (1 - inv(1.86, 2.4, lt)) : 0;
  drawStick(ctx, C(VENTAS, { x: 720, y: 1240, s: 520, bob: Math.sin(t * 6) * .006 + salto,
    arms: up > 0 ? { L: [lerp(.3, 2.75, up), lerp(-.1, .25, up)], R: [lerp(.3, 2.75, up), lerp(-.1, .25, up)] } : { L: [.3, -.1], R: [1.2 + Math.sin(t * 7) * .15, -1.6] },
    face: { eyes: k > 0 ? 'happy' : 'normal', look: [-.3, 0], mouth: k > 0 ? 'grin' : habla(t) } }));
  tarjeta(ctx, 720, 560 + (1 - k) * 60, '100', k * 1.12, -.04);
  rotulo(ctx, 770, 345, 'VENTAS', inv(.1, .35, lt));
} });
// C — almacen: noventa
SHOTS.push({ start: 6.22, end: 8.46, tr: 'whip', draw(ctx, lt, t) {
  const hh = handheld(t, 3);
  const cam = { x: 540 + hh[0] - lt * 8, y: 940 + hh[1], z: 1.02 + lt * .03, r: 0 };
  applyCam(ctx, cam, 1); pared(ctx, 1130, '#ebe8de');
  estante(ctx, 560, 1140, 500, 660, 3, 4);
  caja(ctx, 70, 1250, 180, 140); caja(ctx, 95, 1110, 130, 104, '#d8b27c');
  const k = kf(lt, [[1.74, 0], [2.0, 1, backOut]]);            // «noventa»
  const up = kf(lt, [[1.5, 0], [1.85, 1]]);
  drawStick(ctx, C(ALMACEN, { x: 420, y: 1250, s: 520, bob: Math.sin(t * 5) * .005,
    arms: { L: up > 0 ? [lerp(.3, 2.7, up), lerp(-.1, .3, up)] : [.3, -.1], R: up > 0 ? [lerp(1.1, 2.7, up), lerp(-1.5, .3, up)] : [1.1, -1.5] },
    prop: up > 0 ? null : (c, kk, h) => { if (kk !== 'R') return; c.save(); c.translate(h[0], h[1]); c.rotate(-.2); c.beginPath(); c.roundRect(-.06, -.12, .12, .16, .012); c.fillStyle = '#fff'; c.fill(); c.lineWidth = .014; c.strokeStyle = INK; c.stroke(); c.restore(); },
    face: { eyes: 'normal', look: [.3, k > 0 ? -.4 : .2], mouth: k > 0 ? 'flat' : habla(t), browUp: k > 0 ? 1 : 0 } }));
  if (k > 0) sweat(ctx, 530, 780, 30, inv(1.9, 2.1, lt));
  tarjeta(ctx, 420, 570 + (1 - k) * 60, '90', k * 1.12, .04);
  rotulo(ctx, 760, 345, 'ALMACÉN', inv(.1, .35, lt));
} });
// D — contabilidad: ochenta
SHOTS.push({ start: 8.46, end: 11.02, tr: 'whip', draw(ctx, lt, t) {
  const hh = handheld(t, 3);
  const cam = { x: 540 + hh[0] + lt * 6, y: 940 + hh[1], z: 1.02 + lt * .03, r: 0 };
  applyCam(ctx, cam, 1); pared(ctx, 1130);
  ventana(ctx, 700, 430, 270, 340);
  escritorio(ctx, 760, 1190, 460, 200);
  for (let i = 0; i < 7; i++) hoja(ctx, 650 + (i % 2) * 14, 930 - i * 9, .78, Math.PI / 2 + (i % 3 - 1) * .05, 0);
  for (let i = 0; i < 4; i++) hoja(ctx, 870 + (i % 2) * 10, 942 - i * 9, .78, Math.PI / 2 + (i % 3 - 1) * .06, 0);
  const k = kf(lt, [[1.98, 0], [2.24, 1, backOut]]);           // «ochenta»
  const up = kf(lt, [[1.75, 0], [2.1, 1]]);
  drawStick(ctx, C(CONTA, { x: 370, y: 1250, s: 520, bob: Math.sin(t * 5) * .005,
    arms: up > 0 ? { L: [lerp(.3, 2.7, up), lerp(-.1, .3, up)], R: [lerp(.3, 2.7, up), lerp(-.1, .3, up)] } : { L: [1.0 + Math.sin(t * 6) * .1, -1.9], R: [1.0 - Math.sin(t * 6) * .1, -1.9] },
    face: { eyes: k > 0 ? 'half' : 'normal', look: [.3, 0], mouth: k > 0 ? 'frown' : habla(t) } }));
  tarjeta(ctx, 370, 570 + (1 - k) * 60, '80', k * 1.12, -.03);
  rotulo(ctx, 730, 345, 'CONTABILIDAD', inv(.1, .35, lt));
} });
// E — la junta: tres cifras y una discusion
SHOTS.push({ start: 11.02, end: 15.08, tr: 'cut', draw(ctx, lt, t) {
  const calor = inv(1.6, 3.4, lt);
  const hh = handheld(t, 3 + calor * 9);
  const cam = { x: 540 + hh[0], y: 930 + hh[1], z: 1.0 + lt * .028, r: Math.sin(t * 2.2) * .004 * calor };
  applyCam(ctx, cam, 1);
  salaJuntas(ctx, (c, w, h) => { text(c, '¿?', w / 2, h / 2 + 8, 210, 'rgba(3,109,76,.22)', INK, 0, 'Poppins', 700); });
  [[VENTAS, 250, '100', 0], [ALMACEN, 540, '90', 2.1], [CONTA, 830, '80', 4.2]].forEach(([quien, x, n, ph], i) => {
    const entra = kf(lt, [[.15 + i * .25, 0], [.45 + i * .25, 1, backOut]]);
    const w = Math.sin(t * (7 + i) + ph) * (.1 + calor * .35);
    drawStick(ctx, C(quien, { x, y: 1180, s: 430, bob: Math.abs(Math.sin(t * (6 + i) + ph)) * -.012 * (1 + calor * 2), lean: Math.sin(t * 3 + ph) * .04 * calor,
      arms: { L: [2.6 + w, .3], R: [2.6 - w, .3] },
      face: { eyes: calor > .5 ? 'squint' : 'normal', look: [i === 0 ? .6 : i === 2 ? -.6 : Math.sin(t * 3) * .6, 0], mouth: calor > .3 ? (Math.sin(t * 13 + ph) > 0 ? 'teeth' : 'o') : habla(t + ph) } }));
    tarjeta(ctx, x + Math.sin(t * 5 + ph) * 14 * calor, 640 + (1 - entra) * 60 + Math.cos(t * 6 + ph) * 10 * calor, n, entra * .8, Math.sin(t * 4 + ph) * .09 * (.3 + calor));
  });
  mesaJunta(ctx, 540, 1090, 1000, 150);
  const b = kf(lt, [[3.5, 0], [3.72, 1, backOut]]);            // «…la razon»
  if (b > 0) { burst(ctx, 540, 405, 150 * b, 12, '#ffd23a', 5); text(ctx, '¿?', 540, 412, 120 * b, INK, INK, 0, 'Poppins', 700); }
} });
// F — el giro: nadie miente, cada quien captura en su propio archivo
SHOTS.push({ start: 15.08, end: 18.54, tr: 'whip', draw(ctx, lt, t) {
  const hh = handheld(t, 2);
  const cam = { x: 540 + hh[0], y: 950 + hh[1], z: 1.07 - lt * .02, r: 0 };
  applyCam(ctx, cam, 1); pared(ctx, 1160, '#dedacd', JADE_O);
  [[VENTAS, 180, '100', 'ventas'], [ALMACEN, 540, '90', 'almacén'], [CONTA, 900, '80', 'conta']].forEach(([quien, x, n, nombre], i) => {
    escritorio(ctx, x, 1215, 250, 150);
    monitor(ctx, x, 1031, .62, (c, w, h) => { c.fillStyle = '#1f7a4c'; c.fillRect(0, 0, w, 40); c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 4; for (let j = 1; j < 4; j++) { c.beginPath(); c.moveTo(0, 40 + j * 38); c.lineTo(w, 40 + j * 38); c.stroke(); } });
    const enc = lt < 1.15 ? kf(lt, [[.25 + i * .12, 0], [.55 + i * .12, 1]]) : kf(lt, [[1.15, 1], [1.45, 0]]);   // se encogen de hombros en «nadie miente»
    drawStick(ctx, C(quien, { x: x + 4, y: 1330, s: 330, bob: Math.sin(t * 4 + i) * .004,
      arms: enc > 0 ? { L: [lerp(.3, 1.45, enc), lerp(-.1, -1.9, enc)], R: [lerp(.3, 1.45, enc), lerp(-.1, -1.9, enc)] } : { L: [.9 + Math.sin(t * 14 + i) * .08, -1.5], R: [.9 - Math.sin(t * 14 + i) * .08, -1.5] },
      face: { eyes: 'normal', look: enc > 0 ? [0, 0] : [0, .5], mouth: enc > 0 ? 'smile' : 'flat', browUp: enc > 0 ? 1 : 0 } }));
    const k = kf(lt, [[1.3 + i * .3, 0], [1.56 + i * .3, 1, backOut]]);   // «cada quien…»
    if (k > 0) hojaCalc(ctx, x, 640 + (1 - k) * 50 + Math.sin(t * 2 + i) * 6, k * .98, (i - 1) * .05, n, nombre);
  });
  for (const x of [360, 720]) { rrect(ctx, x - 9, 500, 18, 760, 6); fillStroke(ctx, PLATA, 6); }
  oscurece(ctx, .1);
} });
// G — el mecanismo: una sola base de datos
SHOTS.push({ start: 18.54, end: 23.26, tr: 'whip', draw(ctx, lt, t) {
  const cam = { x: 540, y: 960 - lt * 3, z: 1 + lt * .012, r: 0 };
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createRadialGradient(540, 760, 80, 540, 760, 1200); g.addColorStop(0, '#fffdf7'); g.addColorStop(1, '#e6e1d3'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  applyCam(ctx, cam, 1);
  const db = kf(lt, [[.6, 0], [.95, 1, backOut]]);              // «base de datos»
  const a1 = inv(1.86, 2.2, lt), a2 = inv(2.3, 2.9, lt), a3 = inv(3.62, 4.15, lt);
  const pulso = Math.max(kf(lt, [[2.2, 0], [2.3, 1], [2.8, 0]]), kf(lt, [[2.9, 0], [3.0, .7], [3.4, 0]]), kf(lt, [[4.15, 0], [4.25, 1], [4.7, 0]]));
  flecha(ctx, 325, 560, 440, 668, a1); flecha(ctx, 640, 668, 755, 560, a2); flecha(ctx, 540, 912, 540, 968, a3);
  baseDatos(ctx, 540, 760, db * .92, pulso);
  const n1 = kf(lt, [[1.5, 0], [1.78, 1, backOut]]), n2 = kf(lt, [[2.55, 0], [2.85, 1, backOut]]), n3 = kf(lt, [[3.75, 0], [4.05, 1, backOut]]);
  if (n1 > 0) { ctx.save(); ctx.translate(250, 470); ctx.scale(n1, n1); nodo(ctx, 0, 0, 92, 'VENTA', inv(1.86, 2.1, lt), ICONO.venta); ctx.restore(); }
  if (n2 > 0) { ctx.save(); ctx.translate(830, 470); ctx.scale(n2, n2); nodo(ctx, 0, 0, 92, 'INVENTARIO', inv(2.9, 3.1, lt), ICONO.inventario); ctx.restore(); }
  if (n3 > 0) { ctx.save(); ctx.translate(540, 1064); ctx.scale(n3, n3); nodo(ctx, 0, 0, 86, 'FACTURA', inv(4.15, 4.35, lt), ICONO.factura); ctx.restore(); }
  const m = kf(lt, [[2.95, 0], [3.2, 1, backOut]]);            // el inventario baja una unidad
  if (m > 0) { ctx.save(); ctx.translate(930, 372); ctx.scale(m, m); circle(ctx, 0, 0, 46); fillStroke(ctx, INK, 0); text(ctx, '−1', 0, 4, 48, '#fff', INK, 0, 'Poppins', 700); ctx.restore(); }
  palomita(ctx, 632, 990, 40, inv(4.2, 4.45, lt));
} });
// H — una cifra, la misma para todos
SHOTS.push({ start: 23.26, end: 25.26, tr: 'whip', draw(ctx, lt, t) {
  const hh = handheld(t, 2);
  const cam = { x: 540 + hh[0], y: 950 + hh[1], z: 1.0 + lt * .035, r: 0 };
  applyCam(ctx, cam, 1); pared(ctx, 1160);
  rrect(ctx, 150, 340, 780, 470, 30); fillStroke(ctx, '#0d3b2c', 10);
  text(ctx, 'VENTAS DEL MES', 540, 420, 36, PLATA, INK, 0, 'Poppins', 700);
  const k = kf(lt, [[.3, 0], [.6, 1, backOut]]);
  ctx.save(); ctx.translate(540, 610); ctx.scale(.6 + .4 * k, .6 + .4 * k); text(ctx, '100', 0, 0, 270, ORO, INK, 0, 'Poppins', 700); ctx.restore();
  const sa = kf(lt, [[.55, 0], [.75, 1], [1.5, 0]]);
  sparkle(ctx, 820, 470, 60 * sa, sa); sparkle(ctx, 260, 700, 44 * sa, sa);
  [[VENTAS, 230, 0], [ALMACEN, 540, 1.3], [CONTA, 850, 2.6]].forEach(([quien, x, ph]) => {
    drawStick(ctx, C(quien, { x, y: 1270, s: 400, bob: Math.abs(Math.sin(t * 5 + ph)) * -.01,
      arms: { L: [.3, -.1], R: lt > .7 ? [2.6, .3] : [.3, -.1] },
      face: { eyes: lt > .6 ? 'happy' : 'normal', look: [(540 - x) / 500, -.7], mouth: lt > .6 ? 'grin' : 'smile' } }));
  });
} });
// I — la junta ya es para decidir, y cierre de marca
SHOTS.push({ start: 25.26, end: 31.6, tr: 'cut', draw(ctx, lt, t) {
  const hh = handheld(t, 2);
  const cam = { x: 540 + hh[0], y: 930 + hh[1], z: 1.0 + Math.min(lt, 3.6) * .025, r: 0 };
  applyCam(ctx, cam, 1);
  const sube = inv(2.6, 3.3, lt);                              // «es para decidir»
  salaJuntas(ctx, (c, w, h) => {
    c.strokeStyle = JADE; c.lineWidth = 14; c.lineCap = 'round'; c.lineJoin = 'round';
    const P = [[70, 235], [170, 190], [260, 205], [410, 80]];
    c.beginPath(); c.moveTo(P[0][0], P[0][1]);
    const L = sube * 3; for (let i = 1; i < 4; i++) { const k = clamp(L - (i - 1)); if (k <= 0) break; c.lineTo(lerp(P[i - 1][0], P[i][0], k), lerp(P[i - 1][1], P[i][1], k)); }
    c.stroke();
    if (sube >= 1) { c.fillStyle = ORO; c.beginPath(); c.arc(410, 80, 22, 0, TAU); c.fill(); }
  });
  [[VENTAS, 250, 0], [ALMACEN, 540, 1.7], [CONTA, 830, 3.1]].forEach(([quien, x, ph]) => {
    drawStick(ctx, C(quien, { x, y: 1180, s: 430, bob: Math.sin(t * 3 + ph) * .004, headTilt: Math.sin(t * 2.4 + ph) * .05,
      arms: { L: [.3, -.1], R: sube > .9 ? [2.6, .3] : [.3, -.1] },
      face: { eyes: sube > .9 ? 'happy' : 'normal', look: [0, -.5], mouth: 'smile' } }));
  });
  mesaJunta(ctx, 540, 1090, 1000, 150);
  // cierre: sello de PUNTA DE LANZA sobre jade
  const fin = window.cierre(t);
  if (fin > 0) {
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = fin;
    const g = ctx.createRadialGradient(540, 760, 60, 540, 860, 1300); g.addColorStop(0, '#058058'); g.addColorStop(.35, '#036D4C'); g.addColorStop(.75, '#023b2a'); g.addColorStop(1, '#000f0a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    const s = 430 * (.92 + .08 * easeOut(fin));
    if (IMG.sello) ctx.drawImage(IMG.sello, 540 - s / 2, 700 - s / 2, s, s);
    text(ctx, 'Léelo en www.stones.mx/blog', 540, 1030, 50, '#fff', INK, 0, 'Poppins', 300);
    ctx.letterSpacing = '9px'; text(ctx, 'STONES BUSINESS GROUP', 544, 1120, 23, PLATA, INK, 0, 'Poppins', 500); ctx.letterSpacing = '0px';
    ctx.restore();
  }
} });
