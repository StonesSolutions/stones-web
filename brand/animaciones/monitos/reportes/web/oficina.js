// ---------- oficina de Stones: fondos y utileria para el motor de monitos ----------
// Colores del Manual de Identidad: jade, oro, plata y negro; marfil como fondo claro.
const JADE = '#036D4C', JADE_O = '#024a34', ORO = '#D5B84F', PLATA = '#A4A4A4', MARFIL = '#f3f0e8', PISO = '#d9d1c2', MADERA = '#b88d5e';

function applyCam(ctx, cam, depth = 1) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const z = 1 + (cam.z - 1) * depth;
  ctx.translate(W / 2, H / 2); ctx.rotate((cam.r || 0) * depth); ctx.scale(z, z);
  ctx.translate(-(540 + (cam.x - 540) * depth), -(960 + (cam.y - 960) * depth));
}
function oscurece(ctx, a, col = '#06110d') { if (a <= 0) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = clamp(a); ctx.fillStyle = col; ctx.fillRect(0, 0, W, H); ctx.restore(); }

// pared con zocalo jade, filete dorado y piso
function pared(ctx, y0 = 1100, col = MARFIL, zocalo = JADE) {
  ctx.fillStyle = col; ctx.fillRect(-900, -900, 2900, y0 + 900);
  ctx.strokeStyle = 'rgba(34,28,34,.055)'; ctx.lineWidth = 4;
  for (let x = -780; x < 2000; x += 260) { ctx.beginPath(); ctx.moveTo(x, -900); ctx.lineTo(x, y0 - 170); ctx.stroke(); }
  ctx.fillStyle = zocalo; ctx.fillRect(-900, y0 - 170, 2900, 170);
  ctx.fillStyle = ORO; ctx.fillRect(-900, y0 - 180, 2900, 12);
  ctx.fillStyle = PISO; ctx.fillRect(-900, y0, 2900, 1900);
  ctx.strokeStyle = 'rgba(34,28,34,.09)'; ctx.lineWidth = 4;
  for (let i = 1; i < 10; i++) { const y = y0 + i * i * 13; ctx.beginPath(); ctx.moveTo(-900, y); ctx.lineTo(2000, y); ctx.stroke(); }
  line(ctx, -900, y0, 2000, y0, 7);
}
function ventana(ctx, x, y, w, h) {
  rrect(ctx, x, y, w, h, 14); ctx.fillStyle = '#cfe6dc'; ctx.fill();
  ctx.save(); rrect(ctx, x, y, w, h, 14); ctx.clip();
  ctx.fillStyle = 'rgba(255,255,255,.55)'; path(ctx, [[x + w * .1, y], [x + w * .38, y], [x + w * .08, y + h], [x - w * .2, y + h]]); ctx.fill();
  ctx.restore();
  rrect(ctx, x, y, w, h, 14); fillStroke(ctx, null, 8);
  line(ctx, x + w / 2, y, x + w / 2, y + h, 6); line(ctx, x, y + h / 2, x + w, y + h / 2, 6);
}
function escritorio(ctx, x, y, w = 460, h = 190, col = MADERA) {      // x al centro, y en el piso
  ellipse(ctx, x, y + 6, w * .52, 22); ctx.fillStyle = 'rgba(40,20,30,.16)'; ctx.fill();
  for (const s of [-1, 1]) { rrect(ctx, x + s * (w / 2 - 44) - 13, y - h, 26, h, 6); fillStroke(ctx, '#8a6641', 6); }
  rrect(ctx, x - w / 2, y - h - 34, w, 40, 10); fillStroke(ctx, col, 7);
  ctx.save(); rrect(ctx, x - w / 2, y - h - 34, w, 40, 10); ctx.clip(); ctx.fillStyle = 'rgba(30,10,40,.14)'; ctx.fillRect(x - w / 2, y - h - 10, w, 20); ctx.restore();
}
function monitor(ctx, x, y, s = 1, pinta) {                            // y: superficie del escritorio
  rrect(ctx, x - 14 * s, y - 70 * s, 28 * s, 70 * s, 4); fillStroke(ctx, '#3b4340', 5);
  rrect(ctx, x - 70 * s, y - 14 * s, 140 * s, 16 * s, 6); fillStroke(ctx, '#3b4340', 5);
  rrect(ctx, x - 150 * s, y - 290 * s, 300 * s, 220 * s, 14 * s); fillStroke(ctx, '#1d2622', 7);
  ctx.save(); rrect(ctx, x - 136 * s, y - 276 * s, 272 * s, 192 * s, 6 * s); ctx.fillStyle = '#0d3b2c'; ctx.fill(); ctx.clip();
  if (pinta) { ctx.translate(x - 136 * s, y - 276 * s); ctx.scale(s, s); pinta(ctx, 272, 192); }
  ctx.restore();
}
// tarjeta con una cifra grande (la que cada area defiende)
function tarjeta(ctx, x, y, txt, s = 1, rot = 0, col = '#ffffff', tcol = INK, borde = INK) {
  if (s <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  rrect(ctx, -150, -105, 300, 210, 26); ctx.fillStyle = 'rgba(40,20,30,.18)'; ctx.translate(8, 12); ctx.fill(); ctx.translate(-8, -12);
  rrect(ctx, -150, -105, 300, 210, 26); fillStroke(ctx, col, 9, borde);
  text(ctx, txt, 0, 8, 150, tcol, INK, 0, 'Poppins', 700);
  ctx.restore();
}
function hoja(ctx, x, y, s = 1, rot = 0, n = 5, col = '#ffffff') {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  rrect(ctx, -70, -92, 140, 184, 8); fillStroke(ctx, col, 6);
  ctx.strokeStyle = 'rgba(34,28,34,.35)'; ctx.lineWidth = 6; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) { ctx.beginPath(); ctx.moveTo(-46, -58 + i * 28); ctx.lineTo(i % 3 === 2 ? 10 : 46, -58 + i * 28); ctx.stroke(); }
  ctx.restore();
}
// hoja de calculo: reticula con encabezado y una celda resaltada con su cifra
function hojaCalc(ctx, x, y, s = 1, rot = 0, cifra = '', nombre = '') {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  rrect(ctx, -150, -130, 300, 260, 14); ctx.fillStyle = 'rgba(40,20,30,.2)'; ctx.translate(7, 10); ctx.fill(); ctx.translate(-7, -10);
  rrect(ctx, -150, -130, 300, 260, 14); fillStroke(ctx, '#ffffff', 7);
  ctx.save(); rrect(ctx, -150, -130, 300, 260, 14); ctx.clip();
  ctx.fillStyle = '#1f7a4c'; ctx.fillRect(-150, -130, 300, 46);
  ctx.strokeStyle = 'rgba(34,28,34,.22)'; ctx.lineWidth = 3;
  for (let i = 1; i < 5; i++) { ctx.beginPath(); ctx.moveTo(-150, -84 + i * 43); ctx.lineTo(150, -84 + i * 43); ctx.stroke(); }
  for (let i = 1; i < 4; i++) { ctx.beginPath(); ctx.moveTo(-150 + i * 75, -84); ctx.lineTo(-150 + i * 75, 130); ctx.stroke(); }
  ctx.fillStyle = ORO; ctx.fillRect(0, 2, 75, 43);
  ctx.restore();
  rrect(ctx, 0, 2, 75, 43, 0); fillStroke(ctx, null, 5);
  if (nombre) text(ctx, nombre, -134, -106, 26, '#fff', INK, 0, 'Poppins', 700, 'left');
  if (cifra) text(ctx, cifra, 37, 25, 32, INK, INK, 0, 'Poppins', 700);
  ctx.restore();
}
function caja(ctx, x, y, w, h, col = '#c79a62') {
  rrect(ctx, x, y - h, w, h, 6); fillStroke(ctx, col, 6);
  ctx.fillStyle = 'rgba(255,255,255,.35)'; ctx.fillRect(x + w * .4, y - h + 4, w * .2, h - 8);
  ctx.save(); rrect(ctx, x, y - h, w, h, 6); ctx.clip(); ctx.fillStyle = 'rgba(30,10,40,.13)'; ctx.fillRect(x + w * .7, y - h, w * .3, h); ctx.restore();
}
function estante(ctx, x, y, w, h, filas = 3, seed = 4) {                // x a la izquierda, y en el piso
  const R = rng(seed);
  for (const px of [x, x + w - 18]) { rrect(ctx, px, y - h, 18, h, 4); fillStroke(ctx, '#55605b', 5); }
  for (let f = 0; f < filas; f++) {
    const yy = y - 40 - f * (h - 40) / filas;
    let cx = x + 34;
    while (cx < x + w - 110) { const bw = 70 + R() * 50, bh = 54 + R() * 60; if (R() > .18) caja(ctx, cx, yy, bw, Math.min(bh, (h - 40) / filas - 26), R() > .5 ? '#c79a62' : '#d8b27c'); cx += bw + 14; }
    rrect(ctx, x - 10, yy, w + 20, 16, 4); fillStroke(ctx, '#6b7772', 5);
  }
}
function pizarron(ctx, x, y, w, h, pinta) {
  rrect(ctx, x, y, w, h, 16); fillStroke(ctx, '#ffffff', 9);
  rrect(ctx, x + w * .3, y + h, w * .4, 16, 6); fillStroke(ctx, PLATA, 5);
  if (pinta) { ctx.save(); rrect(ctx, x + 8, y + 8, w - 16, h - 16, 10); ctx.clip(); ctx.translate(x, y); pinta(ctx, w, h); ctx.restore(); }
}
function mesaJunta(ctx, x, y, w = 900, h = 130) {                       // mesa vista de frente
  ellipse(ctx, x, y + h + 40, w * .5, 30); ctx.fillStyle = 'rgba(40,20,30,.16)'; ctx.fill();
  rrect(ctx, x - w * .36, y + 20, w * .72, h + 10, 10); fillStroke(ctx, '#8a6641', 6);
  rrect(ctx, x - w / 2, y, w, 54, 22); fillStroke(ctx, MADERA, 8);
  ctx.save(); rrect(ctx, x - w / 2, y, w, 54, 22); ctx.clip(); ctx.fillStyle = 'rgba(255,255,255,.2)'; ctx.fillRect(x - w / 2, y, w, 16); ctx.restore();
}
function calendario(ctx, x, y, s, txt) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  rrect(ctx, -90, -80, 180, 170, 14); fillStroke(ctx, '#ffffff', 7);
  ctx.save(); rrect(ctx, -90, -80, 180, 170, 14); ctx.clip(); ctx.fillStyle = JADE; ctx.fillRect(-90, -80, 180, 52); ctx.restore();
  rrect(ctx, -90, -80, 180, 170, 14); fillStroke(ctx, null, 7);
  text(ctx, txt, 0, 32, 62, INK, INK, 0, 'Poppins', 700);
  ctx.restore();
}
// rotulo de area: pastilla jade con texto blanco
function rotulo(ctx, x, y, txt, a = 1, col = JADE, tcol = '#fff') {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = clamp(a); ctx.font = '700 44px Poppins'; const w = ctx.measureText(txt).width + 64;
  rrect(ctx, x - w / 2, y - 40, w, 80, 40); fillStroke(ctx, col, 7);
  text(ctx, txt, x, y + 3, 44, tcol, INK, 0, 'Poppins', 700);
  ctx.restore();
}
// base de datos: cilindro jade con aros dorados
function baseDatos(ctx, x, y, s = 1, brillo = 0) {
  if (s <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  if (brillo > 0) { const g = ctx.createRadialGradient(0, 0, 40, 0, 0, 330); g.addColorStop(0, `rgba(213,184,79,${.5 * brillo})`); g.addColorStop(1, 'rgba(213,184,79,0)'); ctx.fillStyle = g; ctx.fillRect(-340, -340, 680, 680); }
  ellipse(ctx, 0, 150, 150, 30); ctx.fillStyle = 'rgba(40,20,30,.18)'; ctx.fill();
  const cuerpo = () => { ctx.beginPath(); ctx.moveTo(-130, -110); ctx.lineTo(-130, 110); ctx.ellipse(0, 110, 130, 42, 0, Math.PI, 0, true); ctx.lineTo(130, -110); ctx.ellipse(0, -110, 130, 42, 0, 0, Math.PI, true); ctx.closePath(); };
  cuerpo(); fillStroke(ctx, JADE, 9);
  ctx.save(); cuerpo(); ctx.clip(); ctx.fillStyle = 'rgba(0,0,0,.2)'; ctx.fillRect(40, -200, 120, 400);
  ctx.strokeStyle = ORO; ctx.lineWidth = 9;
  for (const yy of [-36, 38]) { ctx.beginPath(); ctx.ellipse(0, yy, 130, 42, 0, 0, Math.PI); ctx.stroke(); }
  ctx.restore();
  ellipse(ctx, 0, -110, 130, 42); fillStroke(ctx, '#0a8a62', 9);
  ellipse(ctx, 0, -110, 62, 18); ctx.fillStyle = ORO; ctx.fill();
  ctx.restore();
}
// nodo redondo con icono simple y nombre debajo
function nodo(ctx, x, y, r, nombre, on = 0, icono) {
  ctx.save(); ctx.translate(x, y);
  ellipse(ctx, 0, r + 14, r * .8, 14); ctx.fillStyle = 'rgba(40,20,30,.14)'; ctx.fill();
  circle(ctx, 0, 0, r); fillStroke(ctx, on > 0 ? mezcla('#ffffff', ORO, on) : '#ffffff', 9);
  if (icono) { ctx.save(); ctx.scale(r / 100, r / 100); icono(ctx); ctx.restore(); }
  text(ctx, nombre, 0, r + 62, 40, INK, '#fff', 10, 'Poppins', 700);
  ctx.restore();
}
function mezcla(a, b, t) {
  const h = (c) => { const n = parseInt(c.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
  const A = h(a), B = h(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, B[i], clamp(t)))).join(',')})`;
}
const ICONO = {
  venta(ctx) { ctx.strokeStyle = INK; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(-48, 34); ctx.lineTo(-14, 2); ctx.lineTo(8, 20); ctx.lineTo(46, -32); ctx.stroke(); ctx.beginPath(); ctx.moveTo(20, -34); ctx.lineTo(46, -32); ctx.lineTo(44, -6); ctx.stroke(); },
  inventario(ctx) { for (const [x, y] of [[-46, 2], [4, 2], [-21, -44]]) { rrect(ctx, x, y, 44, 40, 5); fillStroke(ctx, '#d8b27c', 7); } },
  factura(ctx) { rrect(ctx, -36, -50, 72, 100, 8); fillStroke(ctx, '#fff', 8); ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.lineCap = 'round'; for (let i = 0; i < 3; i++) { ctx.beginPath(); ctx.moveTo(-18, -24 + i * 24); ctx.lineTo(i === 2 ? 2 : 18, -24 + i * 24); ctx.stroke(); } },
};
// flecha que se dibuja de 0 a 1
function flecha(ctx, x1, y1, x2, y2, p, col = JADE, lw = 12) {
  if (p <= 0) return;
  const k = clamp(p), ex = lerp(x1, x2, k), ey = lerp(y1, y2, k);
  ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.setLineDash([2, 22]);
  ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(ex, ey); ctx.stroke(); ctx.setLineDash([]);
  const a = Math.atan2(y2 - y1, x2 - x1);
  ctx.translate(ex, ey); ctx.rotate(a); path(ctx, [[10, 0], [-24, -18], [-24, 18]]); ctx.fillStyle = col; ctx.fill();
  ctx.restore();
}
function palomita(ctx, x, y, r, p) {
  if (p <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(backOut(clamp(p)), backOut(clamp(p)));
  circle(ctx, 0, 0, r); fillStroke(ctx, JADE, r * .16);
  ctx.strokeStyle = '#fff'; ctx.lineWidth = r * .26; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(-r * .42, r * .02); ctx.lineTo(-r * .1, r * .34); ctx.lineTo(r * .46, -r * .32); ctx.stroke();
  ctx.restore();
}
