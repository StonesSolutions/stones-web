"""Video de PUNTA DE LANZA del 7 de enero: «¿Cuánto cuesta Odoo? Los tres componentes del precio».
   python3 pdl_video.py html            -> escribe la página
   python3 pdl_video.py snap 1.9,4.5    -> cuadros de revisión
   python3 pdl_video.py film            -> video 9:16 de 15 s (sin sonido)
"""
import os, sys, subprocess, time
from base import logo_pdl

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(AQUI, 'pdl', '2027-01-07_cuanto-cuesta-odoo')
HTML = os.path.join(DIR, 'video.html')
DUR, FPS = 15.0, 30

ITEMS = [
    ('01', 'POR USUARIO', 'Licencias', 'El plan depende de las aplicaciones que uses.'),
    ('02', 'POR HORAS', 'Implementación', 'Según los módulos y lo que haya que adaptar.'),
    ('03', 'DESPUÉS DEL ARRANQUE', 'Soporte y evolución', 'Ajustes, capacitación y nuevas fases.'),
    ('=', 'TOTAL', 'Depende de tu operación.', 'Compara propuestas componente por componente.'),
]


def pagina():
    filas = ''.join('<div class="it%s"><div class="ln"><span>%s</span><i></i><span>%s</span></div><div class="nm">%s</div><div class="ds">%s</div></div>' % (
        ' tot' if n == '=' else '', n, tag, nom, des) for (n, tag, nom, des) in ITEMS)
    zig = ''.join('L%d,%d ' % (x, 0 if (x // 20) % 2 else 18) for x in range(0, 841, 20))
    return '''<!doctype html><html lang="es"><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1920px;background:#0a0a0a;color:#fff;font-family:Poppins,sans-serif;font-weight:300;overflow:hidden;position:relative}
body:before{content:"";position:absolute;inset:0;background:radial-gradient(80% 45% at 80% 12%,rgba(255,255,255,.12),rgba(255,255,255,0) 70%)}
.cab{position:absolute;left:100px;right:100px;top:352px;display:flex;justify-content:space-between;align-items:center}
.cab .k{font-size:18px;letter-spacing:.32em;font-weight:500;color:#9a9a9a}
.q{position:absolute;left:96px;top:500px;font-size:178px;line-height:1.04;letter-spacing:-.025em}
.q span{display:block;opacity:0}
.q .o{font-weight:500}
.sub{position:absolute;left:100px;top:1110px;font-size:46px;color:#a4a4a4;opacity:0}
.h{position:absolute;left:100px;top:444px;font-size:68px;letter-spacing:-.012em;opacity:0;white-space:nowrap}
.h b{font-weight:500}
.papel{position:absolute;left:120px;width:840px;top:590px;background:#f4f4f1;color:#0a0a0a;overflow:hidden;height:0;box-shadow:0 30px 80px rgba(0,0,0,.6)}
.papel svg{position:absolute;left:0;bottom:0}
.int{padding-top:14px}
.it{height:196px;padding:26px 46px 0;border-bottom:2px dashed rgba(0,0,0,.25)}
.it.tot{border-bottom:0}
.ln{display:flex;align-items:center;gap:18px;font-size:19px;letter-spacing:.3em;font-weight:500;color:#6a6a6a;opacity:0}
.ln i{flex:1;border-top:2px dotted rgba(0,0,0,.35);transform-origin:left center}
.ln span:last-child{color:#0a0a0a}
.nm{font-size:56px;font-weight:500;line-height:1.12;letter-spacing:-.012em;margin-top:12px;opacity:0;white-space:nowrap}
.tot .nm{font-size:52px}
.ds{font-size:28px;color:#4d4d4d;margin-top:8px;opacity:0;white-space:nowrap}
.cta{position:absolute;left:0;right:0;top:1442px;text-align:center;font-size:27px;color:#a4a4a4;opacity:0}
.cta b{font-weight:500;color:#fff}
</style></head><body>
<div class="cab">@@LOGO@@<span class="k">PREGUNTAS FRECUENTES</span></div>
<div class="q"><span>¿Cuánto</span><span>cuesta</span><span class="o">Odoo?</span></div>
<div class="sub">Depende de tres componentes.</div>
<div class="h">¿Cuánto cuesta <b>Odoo</b>?</div>
<div class="papel"><div class="int">@@FILAS@@</div><svg width="840" height="18" viewBox="0 0 840 18"><path d="M0,18 @@ZIG@@L840,18Z" fill="#0a0a0a"/></svg></div>
<div class="cta">Lee la edición completa&nbsp;&nbsp;·&nbsp;&nbsp;<b>www.stones.mx/blog</b></div>
<script>
const c=x=>x<0?0:x>1?1:x, eo=x=>1-Math.pow(1-c(x),3), io=x=>{x=c(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2};
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
function ap(el,p,dy){el.style.opacity=p;el.style.transform='translateY('+((1-p)*dy)+'px)'}
const T=[3.0,6.0,9.0,12.0];
window.setT=function(t){
  const w=$$('.q span'); [0.12,0.75,1.5].forEach((t0,i)=>ap(w[i],eo((t-t0)/.5),46));
  const sal=1-io((t-2.5)/.4);
  $('.q').style.opacity=sal; $('.q').style.transform='translateY('+(-(1-sal)*40)+'px)';
  $('.sub').style.opacity=eo((t-2.05)/.4)*sal; $('.sub').style.transform='translateY('+(-(1-sal)*40)+'px)';
  ap($('.h'),eo((t-2.86)/.45),26);
  let h=0; T.forEach(t0=>{h+=196*io((t-t0)/.6)});
  const e=io((t-3.0)/.3); $('.papel').style.height=((14+18)*e+h)+'px';
  $$('.it').forEach((it,i)=>{const t0=T[i];
    const ln=it.querySelector('.ln'); ln.style.opacity=eo((t-t0-.28)/.35); ln.querySelector('i').style.transform='scaleX('+io((t-t0-.3)/.7)+')';
    ap(it.querySelector('.nm'),eo((t-t0-.42)/.45),18); ap(it.querySelector('.ds'),eo((t-t0-.78)/.45),12)});
  ap($('.cta'),eo((t-13.2)/.5),14);
};
setT(0);
</script></body></html>'''.replace('@@LOGO@@', logo_pdl('#ffffff', 46)).replace('@@FILAS@@', filas).replace('@@ZIG@@', zig)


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
        pg.goto('file://' + HTML)
        pg.wait_for_timeout(600)
        pg.evaluate('document.fonts.ready')
        if modo == 'snap':
            for t in [float(x) for x in sys.argv[2].split(',')]:
                pg.evaluate('setT(%f)' % t)
                pg.screenshot(path=os.path.join(DIR, 'cuadro_%s.jpg' % str(t).replace('.', '_')), type='jpeg', quality=90)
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
            print('film rc', rc, '%.0fs' % (time.time() - t0))
        b.close()
