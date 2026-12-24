"""Story/reel de STONES del 4 de enero: STEP BY STEP, la pila crece fase por fase (21 s, con música)."""
import os, sys
from base import filma, tira
from stones_step import FASES

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(AQUI, 'stones', '2027-01-04_step-by-step')
HTML = os.path.join(DIR, 'story.html')
DUR = 21.0


def pagina():
    pilas = ''.join('<img class="pila" id="p%d" src="file://%s/piedras/pila_%d_ok.png">' % (i, AQUI, i) for i in range(1, 10))
    nums = ''.join('<div class="num" id="n%d">%d</div>' % (i, i) for i in range(1, 10))
    txs = ''.join('<div class="tx" id="t%d"><div class="fase">Fase %02d de 09</div><div class="nom">%s%s</div></div>' % (
        i, i, a, ('<br><em>%s</em>' % b) if b else '') for i, (a, b, d) in enumerate(FASES, 1))
    pts = ''.join('<i id="d%d"></i>' % i for i in range(1, 10))
    return '''<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;position:relative;overflow:hidden;color:#fff;font-family:Poppins,sans-serif;font-weight:300;
  background:radial-gradient(100% 52% at 50% 80%,#0c6b4c 0%,#07503a 30%,#043626 58%,#021f17 82%,#01140f 100%)}
.logo{position:absolute;left:50%;top:252px;width:204px;margin-left:-102px}
.num{position:absolute;left:0;right:0;top:640px;text-align:center;font-size:560px;line-height:1;font-weight:500;letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.8px rgba(213,184,79,.6);opacity:0}
.esc{position:absolute;left:64px;top:484px;width:850px;height:1133px;transform-origin:476px 996px}
.pila{position:absolute;left:0;top:0;width:850px;height:1133px;opacity:0}
.tx{position:absolute;left:0;right:0;top:338px;text-align:center;opacity:0}
.fase{font-size:20px;letter-spacing:.34em;font-weight:500;color:#D5B84F;text-transform:uppercase}
.nom{font-size:78px;line-height:1.08;letter-spacing:-.014em;margin-top:22px}
.nom em{font-style:normal;color:#D5B84F}
.pts{position:absolute;left:0;right:0;top:1528px;display:flex;gap:15px;align-items:center;justify-content:center;opacity:0}
.pts i{width:11px;height:11px;border-radius:50%;border:1.5px solid rgba(255,255,255,.55)}
.ini{position:absolute;left:0;right:0;top:620px;text-align:center;opacity:0}
.ini .kk{font-size:21px;letter-spacing:.36em;font-weight:500;color:#D5B84F}
.ini h1{font-weight:300;font-size:168px;line-height:1.02;letter-spacing:.01em;margin-top:30px}
.ini h1 em{font-style:normal;color:#D5B84F}
.ini p{font-size:40px;line-height:1.36;margin-top:40px;color:rgba(255,255,255,.88)}
.fin{position:absolute;left:0;right:0;top:330px;text-align:center;opacity:0}
.fin .kk{font-size:20px;letter-spacing:.34em;font-weight:500;color:#D5B84F}
.fin h2{font-weight:300;font-size:80px;line-height:1.08;margin-top:22px;letter-spacing:-.012em}
.fin h2 em{font-style:normal;color:#D5B84F}
.web{position:absolute;left:0;right:0;top:1516px;text-align:center;font-size:30px;letter-spacing:.2em;font-weight:500;color:#D5B84F;opacity:0}
</style></head><body>
<img class="logo" src="file:///home/claude/brand/logo_white.png">
@@NUMS@@
<div class="esc">@@PILAS@@</div>
@@TXS@@
<div class="pts">@@PTS@@</div>
<div class="ini"><div class="kk">NUESTRA METODOLOGÍA</div><h1>STEP<br>BY <em>STEP</em></h1><p>Nueve fases para<br>implementar Odoo.</p></div>
<div class="fin"><div class="kk">STEP BY STEP</div><h2>Piedra<br><em>sobre piedra.</em></h2></div>
<div class="web">WWW.STONES.MX</div>
<script>
const c=x=>x<0?0:x>1?1:x, eo=x=>1-Math.pow(1-c(x),3), io=x=>{x=c(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const $=s=>document.querySelector(s);
const T0=3.0, PASO=1.5, FIN=T0+9*PASO;          // 16.5
function ap(el,p,dy){el.style.opacity=p;el.style.transform='translateY('+((1-p)*dy)+'px)'}
window.setT=function(t){
  // entrada
  const ini=$('.ini'); const e=eo((t-.15)/.6)*(1-io((t-2.55)/.4)); ini.style.opacity=e; ini.style.transform='translateY('+((1-eo((t-.15)/.6))*30-io((t-2.55)/.4)*40)+'px)';
  // fases
  for(let i=1;i<=9;i++){
    const a=T0+(i-1)*PASO, b=a+PASO;
    // la pila i aparece en a y se queda (la tapa la siguiente); la ultima se queda hasta el final
    $('#p'+i).style.opacity=eo((t-a+.05)/.32)*(i===9?1:1-c((t-b-.3)/.12));
    const ult=i===9;
    const sal=ult?io((t-FIN+.1)/.35):io((t-b+.14)/.16);
    ap($('#t'+i),eo((t-a)/.3)*(1-sal),26); if(sal>0)$('#t'+i).style.transform='translateY('+(-sal*22)+'px)';
    $('#n'+i).style.opacity=eo((t-a)/.35)*(1-(ult?io((t-FIN+.1)/.4):io((t-b+.12)/.2)));
    const d=$('#d'+i); const on=t>=a&&(t<b||ult); d.style.background=on?'#D5B84F':(t>=b?'rgba(255,255,255,.55)':'transparent'); d.style.borderColor=on?'#D5B84F':'rgba(255,255,255,.55)'; d.style.transform='scale('+(on?1.35:1)+')';
  }
  $('.pts').style.opacity=eo((t-T0+.1)/.4)*(1-io((t-FIN-.1)/.4));
  // pulso de la pila en cada fase
  let k=1; if(t>=T0&&t<FIN){const lt=(t-T0)%PASO; k=1+.016*Math.exp(-lt*7)*Math.sin(Math.min(lt*9,Math.PI));} 
  const zoom=1+.03*io((t-FIN)/3.5);
  $('.esc').style.transform='scale('+(k*zoom)+')';
  // cierre
  ap($('.fin'),eo((t-FIN-.25)/.5),26); ap($('.web'),eo((t-FIN-.8)/.5),16);
};
setT(0);
</script></body></html>'''.replace('@@NUMS@@', nums).replace('@@PILAS@@', pilas).replace('@@TXS@@', txs).replace('@@PTS@@', pts)


if __name__ == '__main__':
    os.makedirs(DIR, exist_ok=True)
    open(HTML, 'w', encoding='utf-8').write(pagina())
    if sys.argv[1] == 'snap':
        r = filma(HTML, None, DUR, cuadros=[float(x) for x in sys.argv[2].split(',')], carpeta_cuadros=DIR)
        tira(r, '/tmp/story_tira.jpg', 760)
    else:
        filma(HTML, os.path.join(DIR, 'story_mudo.mp4'), DUR)
