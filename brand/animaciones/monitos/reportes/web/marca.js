// ---------- marca: cabecera de PUNTA DE LANZA en cada cuadro y activos para el cierre ----------
const IMG = {};
window.LISTO = Promise.all([['pdl', 'marca/pdl_linea_claro.svg'], ['sello', 'marca/pdl_sello_claro.svg']].map(([k, src]) => new Promise((ok) => {
  const im = new Image(); im.onload = () => { IMG[k] = im; ok(); }; im.onerror = () => ok(); im.src = src;
})).concat([document.fonts.load('300 50px Poppins'), document.fonts.load('500 23px Poppins')]));
window.TAIL = 2.0;                        // segundos de tarjeta de cierre despues de la voz
window.marca = function (ctx, tNew, t) {
  const a = 1 - (window.cierre ? window.cierre(t) : 0);
  if (a <= 0 || !IMG.pdl) return;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a;
  ctx.beginPath(); ctx.roundRect(100, 236, 296, 72, 36); ctx.fillStyle = 'rgba(2,58,41,.94)'; ctx.fill();
  ctx.drawImage(IMG.pdl, 124, 250, 247, 46);
  ctx.restore();
};
