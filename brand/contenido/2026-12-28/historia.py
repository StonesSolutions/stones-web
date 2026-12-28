# -*- coding: utf-8 -*-
"""PUNTA DE LANZA · historia de Instagram del Tip Odoo del 28 dic 2026
«Actividades en Odoo CRM: que ninguna oportunidad se quede sin seguimiento».
Idea: una cotización sin seguimiento es un papalote sin hilo; en Odoo CRM el hilo se llama actividad
y tiene tres nudos (qué sigue, quién, cuándo). Plano a línea en blanco y negro, 1080x1920, 14 s.
Uso:  python3 historia.py html | snap 1.2,3.6 | film"""
import os, sys, time, subprocess

DIR = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(DIR, 'historia.html')
FPS, DUR = 30, 14.0
LOGO = '/home/claude/brand/sbs_logo/out_pdl/pdl_linea_claro.svg'


def logo():
    s = open(LOGO, encoding='utf-8').read()
    s = s[s.find('<svg'):]
    return s.replace('#D5B84F', '#ffffff').replace('<svg', '<svg id="lg"', 1)


PAG = r"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#0A0A0B}
body{font-family:'Poppins',sans-serif;color:#F2F2EE;-webkit-font-smoothing:antialiased}
#fondo{position:absolute;inset:0;background:radial-gradient(ellipse 90% 62% at 52% 38%,#1B1B1D 0%,#111112 52%,#070708 100%)}
svg.capa{position:absolute;left:0;top:0;width:1080px;height:1920px}
#cab{position:absolute;left:100px;top:252px;width:880px;height:50px}
#cab #lg{position:absolute;left:0;top:-4px;height:54px;width:auto}
#cab .d{position:absolute;right:0;top:9px;font-weight:500;font-size:24px;letter-spacing:3.6px;color:#A3A39F;white-space:nowrap}
#regla{position:absolute;left:100px;top:322px;width:880px;height:2px;background:#F2F2EE;opacity:.28;transform-origin:0 50%}
.ph{position:absolute;left:100px;top:1178px;width:880px}
.ph .a{font-weight:500;font-size:58px;line-height:70px;letter-spacing:-1.1px;white-space:nowrap}
.ph .b{margin-top:10px;font-weight:300;font-size:38px;line-height:50px;color:#B9B9B5;white-space:nowrap}
.ph .w{display:inline-block;will-change:transform,opacity}
#cta{position:absolute;left:100px;top:1332px;width:880px;text-align:center;font-weight:500;font-size:25px;letter-spacing:4px;color:#C9C9C5;white-space:nowrap}
</style></head><body>
<div id="fondo"></div>
<svg class="capa" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
<defs>
<pattern id="cuad" width="60" height="60" patternUnits="userSpaceOnUse"><path d="M60 0H0V60" fill="none" stroke="#fff" stroke-width="1" opacity=".05"/></pattern>
<pattern id="cuad5" width="300" height="300" patternUnits="userSpaceOnUse"><path d="M300 0H0V300" fill="none" stroke="#fff" stroke-width="1.2" opacity=".07"/></pattern>
<filter id="mano" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence id="tur" type="fractalNoise" baseFrequency="0.016" numOctaves="2" seed="3" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="grano" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="11"/><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  1.3 1.3 1.3 0 -1.92"/></filter>
<clipPath id="faceta"><path d="M0 -40 L120 -40 L0 190 Z"/></clipPath>
<linearGradient id="vel" gradientUnits="userSpaceOnUse" x1="0" y1="1120" x2="0" y2="1200"><stop offset="0" stop-color="#0A0A0B" stop-opacity="0"/><stop offset="1" stop-color="#0A0A0B" stop-opacity=".92"/></linearGradient>
</defs>
<g id="papel"><rect width="1080" height="1920" fill="url(#cuad)"/><rect width="1080" height="1920" fill="url(#cuad5)"/></g>
<g id="viento" stroke="#F2F2EE" stroke-width="2" stroke-linecap="round" fill="none"></g>
<g id="mundo">
 <g id="trazos" filter="url(#mano)" fill="none" stroke="#F2F2EE" stroke-linecap="round" stroke-linejoin="round">
  <path id="hilo" pathLength="1" stroke-width="3.4"/>
  <g id="carrete" stroke-width="3">
   <circle id="c1" cx="700" cy="1040" r="30" pathLength="1"/><circle cx="700" cy="1040" r="9" fill="#F2F2EE" stroke="none" id="c2"/>
   <path id="c3" d="M658 1040H742M700 998V1082" stroke-width="1.6" opacity=".5"/>
  </g>
  <g id="guias" stroke-width="2"></g>
  <g id="pap">
   <path id="suelto" stroke-width="2.6"/>
   <path id="cola" stroke-width="2.6"/>
   <g id="monos" stroke-width="2.6"></g>
   <path class="dib" pathLength="1" d="M0 -190 L120 -40 L0 190 L-120 -40 Z" stroke-width="4" fill="#111112"/>
   <path class="dib" pathLength="1" d="M0 -190 V190" stroke-width="2.4"/>
   <path class="dib" pathLength="1" d="M-120 -40 H120" stroke-width="2.4"/>
   <g id="raya" clip-path="url(#faceta)" stroke-width="1.4" opacity=".55"></g>
   <circle id="cruz" cx="0" cy="-40" r="8" stroke-width="2.2" fill="#111112"/>
   <path id="etq" pathLength="1" d="M-60 -115 L-112 -150 H-140" stroke-width="1.8"/>
  </g>
 </g>
 <g id="nudos"></g>
 <g id="rot" font-family="Poppins" fill="#F2F2EE">
  <text id="tq" text-anchor="end" font-weight="500" font-size="25" letter-spacing="3.6" fill="#C9C9C5">COTIZACIÓN</text>
  <text id="teq" x="700" y="1104" text-anchor="middle" font-weight="500" font-size="22" letter-spacing="3.6" fill="#A3A39F">TU EQUIPO</text>
 </g>
</g>
<rect x="0" y="1120" width="1080" height="800" fill="url(#vel)"/>
<g id="marco" fill="none" stroke="#F2F2EE" font-family="Poppins"><rect x="56" y="56" width="968" height="1808" stroke-width="1.5" opacity=".16"/><path d="M100 1596H980" stroke-width="1.5" opacity=".22"/><g stroke="none" fill="#82827E" font-weight="500" font-size="20" letter-spacing="3.4"><text x="100" y="1640">PLANO 28.12 · TIP ODOO</text><text x="100" y="1674">ACTIVIDADES EN ODOO CRM</text><text x="980" y="1640" text-anchor="end">WWW.STONES.MX/BLOG</text><text x="980" y="1674" text-anchor="end">ESC. 1:1</text></g></g>
<g id="corte" fill="none" stroke="#F2F2EE" stroke-width="2.4" stroke-linecap="round" opacity=".9">
 <path pathLength="1" d="M230 1418 V1392 H256"/><path pathLength="1" d="M850 1418 V1392 H824"/>
 <path pathLength="1" d="M230 1474 V1500 H256"/><path pathLength="1" d="M850 1474 V1500 H824"/>
</g>
<g id="flecha" fill="none" stroke="#F2F2EE" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M0 -13 V13 M-9 4 L0 13 L9 4"/></g>
<rect width="1080" height="1920" filter="url(#grano)" opacity=".33" style="mix-blend-mode:screen"/>
</svg>
<div id="cab">__LOGO__<div class="d">TIP ODOO · LUN 28 DIC</div></div>
<div id="regla"></div>
<div class="ph"><div class="a">Enviaste la cotización.</div><div class="b">Hasta ahí, todo bien.</div></div>
<div class="ph"><div class="a">¿Y el seguimiento?</div><div class="b">Sin hilo, se la lleva el viento.</div></div>
<div class="ph"><div class="a">En Odoo CRM, ese hilo<br>se llama actividad.</div></div>
<div class="ph"><div class="a">Que ninguna oportunidad<br>se quede sin seguimiento.</div></div>
<div id="cta">LEE EL TIP COMPLETO</div>
<script>
const NS='http://www.w3.org/2000/svg',$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sg=(t,a,b)=>cl((t-a)/(b-a)),lerp=(a,b,p)=>a+(b-a)*p;
const o3=x=>1-Math.pow(1-x,3),io=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const ob=x=>{const c=1.9;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
function kf(K,t){if(t<=K[0][0])return K[0].slice(1);for(let i=1;i<K.length;i++){if(t<=K[i][0]){const p=io(sg(t,K[i-1][0],K[i][0]));return K[i].slice(1).map((v,j)=>lerp(K[i-1][j+1],v,p));}}return K[K.length-1].slice(1);}
const el=(n,a,p)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e;};
// --- piezas fijas ---
const raya=$('#raya');for(let i=-8;i<14;i++)el('path',{d:`M${-60+i*22} -60 l160 260`},raya);
const monos=$('#monos'),MO=[4,7,10].map(j=>({j,e:el('path',{d:'M-13 -8 L13 8 M-13 8 L13 -8'},monos)}));
const viento=$('#viento'),VI=[[360,150,90,.20,0],[468,205,130,.13,300],[590,170,70,.17,720],[705,225,110,.12,120],[840,160,80,.16,560],[960,190,120,.10,900],[1085,140,60,.09,400]].map(v=>({v,e:el('path',{},viento)}));
const NY=[675,794,912],NU=[.74,.5,.26],NA=[6.9,7.7,8.5];
const NT=[['01 · QUÉ SIGUE','El siguiente paso, por escrito.'],['02 · QUIÉN','Una persona responsable.'],['03 · CUÁNDO','Una fecha en el calendario.']];
const guias=$('#guias'),nudos=$('#nudos'),rot=$('#rot');
const NO=NT.map((n,i)=>({g:el('path',{pathLength:1},guias),
  an:el('circle',{r:13,fill:'none',stroke:'#F2F2EE','stroke-width':1.6},nudos),
  pt:el('circle',{r:11,fill:'#FFFFFF'},nudos),
  k:(e=>{e.textContent=n[0];return e})(el('text',{x:100,y:NY[i]-16,'font-weight':500,'font-size':24,'letter-spacing':3.6,fill:'#A3A39F'},rot)),
  l:(e=>{e.textContent=n[1];return e})(el('text',{x:100,y:NY[i]+44,'font-weight':300,'font-size':35,fill:'#F2F2EE'},rot))}));
$$('.ph .a,.ph .b').forEach(d=>{d.innerHTML=d.innerHTML.split('<br>').map(l=>l.split(' ').map(w=>'<span class="w">'+w+'</span>').join(' ')).join('<br>');});
const PH=$$('.ph'),PT=[[0.9,2.3],[2.6,4.9],[5.75,9.7],[10.0,99]];
const KK=[[0.2,540,900,1.12,-12],[1.9,540,650,1.12,-5],[2.5,548,640,1.12,-4],[4.8,840,440,.56,-16],[5.5,850,430,.54,-18],[6.5,770,520,.90,-26],[14,770,514,.90,-25]];
const CK=[[0,540,700,1.05],[2.4,540,700,1.0],[4.7,680,540,1.17],[6.3,540,700,1.0],[10,540,700,1.0],[14,540,694,1.035]];
const S=[700,1040];
window.setT=function(t){
  // papel y trazo vivo
  $('#tur').setAttribute('seed',3+Math.floor(t*5)%3);
  VI.forEach(o=>{const[y,sp,len,op,ph]=o.v;const x=((ph+t*sp)%1500)-240;o.e.setAttribute('d',`M${x} ${y+6*Math.sin(t*1.3+ph)} h${len}`);o.e.setAttribute('opacity',op*sg(t,.2,1.0)*(1+1.6*sg(t,2.4,3.4)*(1-sg(t,5.0,6.2))));});
  $('#marco').setAttribute('opacity',sg(t,.1,1.2));
  // cabecera
  const hc=o3(sg(t,.05,.7));$('#cab').style.opacity=hc;$('#cab').style.transform=`translateY(${(1-hc)*-14}px)`;
  $('#regla').style.transform=`scaleX(${io(sg(t,.2,1.1))})`;
  // cámara
  let[fx,fy,cs]=kf(CK,t);NA.forEach(a=>{cs+=.022*Math.exp(-Math.pow((t-a-.25)/.28,2));});
  $('#mundo').setAttribute('transform',`translate(540 700) scale(${cs}) translate(${-fx} ${-fy})`);
  // papalote
  let[kx,ky,ks,kr]=kf(KK,t);const ra=1+1.3*sg(t,2.5,3.3)*(1-sg(t,5.2,6.3));
  kx+=10*ra*Math.sin(1.7*t);ky+=7*ra*Math.sin(2.3*t+1);kr+=3.2*ra*Math.sin(1.3*t+.5);
  $('#pap').setAttribute('transform',`translate(${kx} ${ky}) rotate(${kr}) scale(${ks})`);
  const pd=o3(sg(t,.25,1.5));$$('.dib').forEach((p,i)=>{p.setAttribute('stroke-dasharray','1');p.setAttribute('stroke-dashoffset',1-o3(sg(t,.25+i*.18,1.3+i*.18)));});
  $$('.dib')[0].setAttribute('fill-opacity',sg(t,1.0,1.5));
  raya.setAttribute('opacity',.55*sg(t,1.3,1.9));$('#cruz').setAttribute('opacity',sg(t,1.0,1.3));
  // cola
  let d='';const cp=o3(sg(t,.9,1.8));for(let j=0;j<=11*cp;j++){const x=22*Math.sin(j*.7-3.4*t)*(j/11)*1.5,y=190+j*17;d+=(j?'L':'M')+x.toFixed(1)+' '+y;}
  $('#cola').setAttribute('d',d||'M0 190');
  MO.forEach(m=>{const j=m.j,x=22*Math.sin(j*.7-3.4*t)*(j/11)*1.5,y=190+j*17;m.e.setAttribute('transform',`translate(${x} ${y}) rotate(${20*Math.cos(j*.7-3.4*t)})`);m.e.setAttribute('opacity',j<=11*cp?1:0);});
  // etiqueta
  const ep=io(sg(t,1.5,2.0));$('#etq').setAttribute('stroke-dasharray','1');$('#etq').setAttribute('stroke-dashoffset',1-ep);
  const a=kr*Math.PI/180,rx=(x,y)=>[kx+ks*(x*Math.cos(a)-y*Math.sin(a)),ky+ks*(x*Math.sin(a)+y*Math.cos(a))];
  const q=rx(-150,-142);const tq=$('#tq');tq.setAttribute('x',q[0]);tq.setAttribute('y',q[1]);tq.setAttribute('opacity',sg(t,1.85,2.2));tq.setAttribute('font-size',25*Math.max(.8,ks));
  // hilo suelto (sin nadie que lo sostenga)
  let ds='';const sp=o3(sg(t,1.1,1.9))*(1-sg(t,4.95,5.3));for(let j=0;j<=8;j++){const x=16*Math.sin(j*.9+3*t)*(j/8),y=34+j*15*sp;ds+=(j?'L':'M')+x.toFixed(1)+' '+y.toFixed(1);}
  $('#suelto').setAttribute('d',ds);$('#suelto').setAttribute('opacity',sp>0.02?1:0);
  // carrete e hilo
  const cp2=io(sg(t,4.6,5.1));$('#c1').setAttribute('stroke-dasharray','1');$('#c1').setAttribute('stroke-dashoffset',1-cp2);$('#c2').setAttribute('opacity',cp2);$('#c3').setAttribute('opacity',.5*cp2);
  $('#carrete').setAttribute('transform',`rotate(${-70*sg(t,5.3,6.5)+4*Math.sin(2*t)} 700 1040)`);
  $('#teq').setAttribute('opacity',sg(t,5.0,5.5));
  const B=rx(0,34),C=[(S[0]+B[0])/2+40+12*Math.sin(1.1*t),(S[1]+B[1])/2+10];
  const hp=io(sg(t,4.95,5.65));const hilo=$('#hilo');hilo.setAttribute('d',`M${S[0]} ${S[1]} Q${C[0]} ${C[1]} ${B[0]} ${B[1]}`);hilo.setAttribute('stroke-dasharray',hp+' 1');hilo.setAttribute('opacity',hp>0?1:0);
  // nudos y notas
  NO.forEach((o,i)=>{const u=NU[i],x=(1-u)*(1-u)*S[0]+2*(1-u)*u*C[0]+u*u*B[0],y=(1-u)*(1-u)*S[1]+2*(1-u)*u*C[1]+u*u*B[1],ta=NA[i];
    const p=sg(t,ta,ta+.38),s=p<=0?0:ob(p);o.pt.setAttribute('transform',`translate(${x} ${y}) scale(${s})`);
    const an=sg(t,ta+.05,ta+.9);o.an.setAttribute('transform',`translate(${x} ${y}) scale(${1+2.2*o3(an)})`);o.an.setAttribute('opacity',an<=0?0:.8*(1-an));
    const gp=io(sg(t,ta+.1,ta+.6));o.g.setAttribute('d',`M${x-16} ${y} L610 ${NY[i]} H100`);o.g.setAttribute('stroke-dasharray',gp+' 1');o.g.setAttribute('opacity',gp>0?.75:0);
    const tp=o3(sg(t,ta+.3,ta+.8)),dm=1-.38*sg(t,10.0,10.8);
    o.k.setAttribute('opacity',tp*dm);o.l.setAttribute('opacity',tp*dm);o.k.setAttribute('transform',`translate(0 ${(1-tp)*14})`);o.l.setAttribute('transform',`translate(0 ${(1-tp)*18})`);});
  // textos
  PH.forEach((ph,i)=>{const[ti,to]=PT[i];const ws=[...ph.querySelectorAll('.w')];const out=sg(t,to,to+.35);
    ws.forEach((w,j)=>{const p=o3(sg(t,ti+j*.055,ti+j*.055+.5));w.style.opacity=p*(1-out);w.style.transform=`translateY(${(1-p)*30-out*16}px)`;});
    ph.style.visibility=(t<ti||t>to+.36)?'hidden':'visible';});
  // cierre: llamada, flecha y marcas de corte para el sticker de enlace
  const cq=o3(sg(t,10.7,11.3));$('#cta').style.opacity=cq;$('#cta').style.transform=`translateY(${(1-cq)*16}px)`;
  $$('#corte path').forEach((p,i)=>{const c=io(sg(t,11.0+i*.07,11.5+i*.07));p.setAttribute('stroke-dasharray',c+' 1');p.setAttribute('opacity',c>0?1:0);});
  const br=1+.035*Math.sin(3.2*t);$('#corte').setAttribute('transform',`translate(540 1446) scale(${br}) translate(-540 -1446)`);
  $('#flecha').setAttribute('transform',`translate(540 ${1446+7*Math.sin(4.2*t)})`);$('#flecha').setAttribute('opacity',sg(t,11.3,11.7)*.9);
};
setT(0);
</script></body></html>"""


def pagina():
    return PAG.replace('__LOGO__', logo())


def navegador(pw):
    return pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])


if __name__ == '__main__':
    modo = sys.argv[1]
    open(HTML, 'w', encoding='utf-8').write(pagina())
    if modo == 'html':
        sys.exit(0)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = navegador(pw)
        pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
        err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto('file://' + HTML)
        pg.wait_for_timeout(700)
        pg.evaluate('document.fonts.ready')
        if err:
            print('ERRORES DE PÁGINA:', err); sys.exit(1)
        if modo == 'snap':
            for t in [float(x) for x in sys.argv[2].split(',')]:
                pg.evaluate('setT(%f)' % t)
                pg.screenshot(path=os.path.join(DIR, 'c_%05.2f.jpg' % t), type='jpeg', quality=88)
            print('cuadros listos', err)
        else:
            t0 = time.time()
            tmp, fin = os.path.join(DIR, 'tmp_mudo.mp4'), os.path.join(DIR, 'mudo_9x16.mp4')
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                                   '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
                                   '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
            for n in range(int(DUR * FPS)):
                pg.evaluate('setT(%f)' % (n / FPS))
                ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
            ff.stdin.close()
            rc = ff.wait()
            if rc == 0:
                os.replace(tmp, fin)
            print('film rc', rc, '%.0fs' % (time.time() - t0), err)
        b.close()
