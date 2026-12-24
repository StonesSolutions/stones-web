"""STONES, 6 de enero, Día de Reyes: «Tres regalos para tu operación: orden, visibilidad y tiempo».
   python3 stones_reyes.py feed            -> imagen 1080x1350
   python3 stones_reyes.py story           -> imagen 1080x1920 + video de 9 s (sin sonido)
   python3 stones_reyes.py snap feed|story -> solo la imagen
"""
import os, sys
from base import filma

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(AQUI, 'stones', '2027-01-06_dia-de-reyes')
# posiciones medidas en cada render: x de las tres esferas y el alto donde termina cada una
GEO = {
    'feed':  dict(H=1350, logo=86,  est=276, kk=452, h1=492, tam=86, ety=796, xs=[222, 537, 858], tops=[880, 862, 878], img='reyes_feed.png'),
    'story': dict(H=1920, logo=250, est=510, kk=722, h1=766, tam=94, ety=1312, xs=[221, 538, 862], tops=[1396, 1377, 1395], img='reyes_story.png'),
}


def pagina(fmt):
    g = GEO[fmt]
    ets = ''.join('<div class="et" id="e%d" style="left:%dpx;top:%dpx"><span>%s</span><i style="height:%dpx"></i></div>' % (
        k, g['xs'][k] - 150, g['ety'], n, g['tops'][k] - g['ety'] - 40) for k, n in enumerate(['Orden', 'Visibilidad', 'Tiempo']))
    return '''<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:@@H@@px;position:relative;overflow:hidden;color:#fff;font-family:Poppins,sans-serif;font-weight:300;background:#021a13}
.esc{position:absolute;left:0;top:0;width:1080px;height:@@H@@px;transform-origin:50% 72%}
.fondo{position:absolute;left:0;top:0;width:1080px;height:@@H@@px}
.velo{position:absolute;left:0;right:0;top:0;height:60%;background:linear-gradient(180deg,rgba(1,16,12,.55) 0%,rgba(1,16,12,0) 100%)}
.logo{position:absolute;left:50%;top:@@LOGO@@px;width:190px;margin-left:-95px}
.est{position:absolute;left:340px;top:@@EST@@px;width:400px;height:400px;margin-top:-200px}
.kk{position:absolute;left:0;right:0;top:@@KK@@px;text-align:center;font-size:20px;letter-spacing:.38em;font-weight:500;color:#D5B84F}
h1{position:absolute;left:0;right:0;top:@@H1@@px;text-align:center;font-weight:300;font-size:@@TAM@@px;line-height:1.1;letter-spacing:-.012em}
h1 em{font-style:normal;color:#D5B84F}
.et{position:absolute;width:300px;text-align:center}
.et span{display:block;font-size:20px;letter-spacing:.34em;font-weight:500;text-transform:uppercase;padding-left:.34em}
.et i{display:block;width:1.5px;margin:14px auto 0;background:linear-gradient(180deg,rgba(213,184,79,0),#D5B84F)}
</style></head><body>
<div class="esc"><img class="fondo" src="file://@@AQUI@@/piedras/@@IMG@@">@@ETS@@</div>
<div class="velo"></div>
<img class="logo" src="file:///home/claude/brand/logo_white.png">
<svg class="est" viewBox="-200 -200 400 400"><defs>
<radialGradient id="g"><stop offset="0" stop-color="#F6E7A6" stop-opacity=".55"/><stop offset=".35" stop-color="#D5B84F" stop-opacity=".16"/><stop offset="1" stop-color="#D5B84F" stop-opacity="0"/></radialGradient>
<linearGradient id="o" x1="0" y1="-1" x2="0" y2="1"><stop offset="0" stop-color="#FBF1C4"/><stop offset="1" stop-color="#D5B84F"/></linearGradient></defs>
<circle id="halo" r="180" fill="url(#g)"/>
<g id="rayos"><path d="M0,-150 Q3.5,-3.5 74,0 Q3.5,3.5 0,150 Q-3.5,3.5 -74,0 Q-3.5,-3.5 0,-150Z" fill="url(#o)"/>
<path d="M0,-34 Q3,-3 34,0 Q3,3 0,34 Q-3,3 -34,0 Q-3,-3 0,-34Z" fill="#F6E7A6" opacity=".85" transform="rotate(45)"/></g>
<circle r="5" fill="#fff"/></svg>
<div class="kk">FELIZ DÍA DE REYES</div>
<h1>Tres regalos<br><em>para tu operación.</em></h1>
<script>
const c=x=>x<0?0:x>1?1:x, eo=x=>1-Math.pow(1-c(x),3), io=x=>{x=c(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const $=s=>document.querySelector(s);
function ap(el,p,dy){el.style.opacity=p;el.style.transform='translateY('+((1-p)*dy)+'px)'}
window.setT=function(t){
  const e=eo((t-.2)/.9), br=1+.06*Math.sin(t*2.1)+.03*Math.sin(t*5.3);
  $('.est').style.opacity=e; $('#rayos').setAttribute('transform','scale('+(.6+.4*e)*br+')'); $('#halo').setAttribute('r',180*(.9+.1*Math.sin(t*2.1))*e);
  $('.esc').style.transform='scale('+(1.045-.045*io(t/9))+')';
  ap($('.logo'),eo((t-.1)/.6),0);
  ap($('.kk'),eo((t-.9)/.6),16); ap($('h1'),eo((t-1.25)/.7),24);
  [3.0,3.75,4.5].forEach((t0,k)=>{const el=$('#e'+k); const p=eo((t-t0)/.5); el.style.opacity=p; el.style.transform='translateY('+((1-p)*-14)+'px)';});
};
setT(99);
</script></body></html>'''.replace('@@H@@', str(g['H'])).replace('@@LOGO@@', str(g['logo'])).replace('@@EST@@', str(g['est'])).replace('@@KK@@', str(g['kk'])) \
        .replace('@@H1@@', str(g['h1'])).replace('@@TAM@@', str(g['tam'])).replace('@@AQUI@@', AQUI).replace('@@IMG@@', g['img']).replace('@@ETS@@', ets)


if __name__ == '__main__':
    modo = sys.argv[1]
    fmt = sys.argv[2] if modo == 'snap' else modo
    g = GEO[fmt]
    hp = os.path.join(DIR, fmt + '.html')
    open(hp, 'w', encoding='utf-8').write(pagina(fmt))
    r = filma(hp, None, 9, alto=g['H'], cuadros=[99.0], carpeta_cuadros=DIR)
    final = os.path.join(DIR, 'STONES - Dia de Reyes - %s.jpg' % ('feed 4x5' if fmt == 'feed' else 'story 9x16'))
    os.replace(r[0], final)
    print(final)
    if modo == 'story':
        filma(hp, os.path.join(DIR, 'story_mudo.mp4'), 9.0, alto=1920)
