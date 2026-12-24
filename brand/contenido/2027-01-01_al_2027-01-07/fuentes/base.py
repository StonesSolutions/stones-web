"""Base común de las láminas de la semana: logotipos, hoja de estilo y filmado de páginas."""
import asyncio, os, sys
sys.path.insert(0, '/home/claude/brand/sbs_logo')
import pdl_logo as PDL
from PIL import Image

W, H = 1080, 1350


def logo_pdl(color, alto=46):
    frag, w = PDL.linea_izq(0, 40, 20, color, color)
    return '<svg class="lg" viewBox="0 14 %.1f 52" height="%d" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (w, alto, frag)


def sello_pdl(color, d=220):
    return '<svg viewBox="0 0 %d %d" width="%d" height="%d" xmlns="http://www.w3.org/2000/svg">%s</svg>' % (d, d, d, d, PDL.sello(d / 2, d / 2, d * 0.96, color, color))


CSS_PDL = '''
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:#888}
body{width:1080px;font-family:Poppins,sans-serif;font-weight:300}
.l{width:1080px;height:1350px;position:relative;overflow:hidden;padding:84px 90px 80px;display:flex;flex-direction:column}
.l.n{background:#0a0a0a;color:#fff;--fg:#fff;--sub:#9a9a9a;--ln:rgba(255,255,255,.3);--bg:#0a0a0a;--inv:#0a0a0a}
.l.n:before{content:"";position:absolute;inset:0;background:radial-gradient(90% 60% at 82% 6%,rgba(255,255,255,.13),rgba(255,255,255,0) 70%);pointer-events:none}
.l.b{background:#f6f6f4;color:#0a0a0a;--fg:#0a0a0a;--sub:#767676;--ln:rgba(0,0,0,.28);--bg:#f6f6f4;--inv:#fff}
.l>*{position:relative}
.cab{display:flex;justify-content:space-between;align-items:center}
.cab .ct{font-size:18px;letter-spacing:.3em;font-weight:500;color:var(--sub)}
.pie{margin-top:auto;padding-top:0;display:flex;justify-content:space-between;align-items:center;font-size:15px;letter-spacing:.34em;font-weight:500;color:var(--sub);text-transform:uppercase}
.pie .ds{color:var(--fg);letter-spacing:.3em}
.k{display:flex;align-items:center;gap:20px;font-size:20px;letter-spacing:.32em;font-weight:500;text-transform:uppercase}
.k:before{content:"";width:56px;height:2px;background:var(--fg)}
h1{font-weight:300;font-size:92px;line-height:1.07;letter-spacing:-.012em;margin-top:26px}
h1 em,h2 em{font-style:normal;color:var(--sub)}
h2{font-weight:300;font-size:70px;line-height:1.1;letter-spacing:-.01em}
.sb{font-size:32px;line-height:1.4;color:var(--sub);margin-top:26px;max-width:820px}
.num{font-size:290px;line-height:.86;font-weight:300;letter-spacing:-.03em;margin-left:-10px}
.nom{font-size:62px;font-weight:500;line-height:1.1;margin-top:34px}
.tx{font-size:38px;line-height:1.42;margin-top:26px;max-width:880px}
.tx b{font-weight:500}
.fu{font-size:19px;color:var(--sub);margin-top:28px;letter-spacing:.02em}
.gr{flex:1;display:flex;align-items:center;justify-content:center;min-height:0}
.pil{display:inline-flex;align-items:center;gap:14px;border:1.5px solid var(--fg);border-radius:60px;padding:18px 34px;font-size:25px;font-weight:400;margin-top:40px;align-self:flex-start}
.pil b{font-weight:500}
.sp{flex:1}
.riel{display:flex;align-items:center;margin-top:44px;font-size:20px;letter-spacing:.2em;font-weight:500;color:var(--sub)}
.riel i{flex:1;height:1.5px;background:var(--ln)}
.riel span{display:flex;align-items:center;gap:12px;padding:0 18px}
.riel span:first-child{padding-left:0}
.riel span:last-child{padding-right:0}
.riel span:before{content:"";width:14px;height:14px;border-radius:50%;border:1.5px solid var(--sub)}
.riel span.on{color:var(--fg)}
.riel span.on:before{background:var(--fg);border-color:var(--fg);width:18px;height:18px}
.gde{font-size:210px;line-height:.92;font-weight:300;letter-spacing:-.03em;margin-top:30px;margin-left:-6px;white-space:nowrap}
.gde small{font-size:.42em;letter-spacing:0;margin-left:10px;color:var(--sub)}
.uni{font-size:34px;color:var(--sub);margin-top:18px;line-height:1.35}
.chk{list-style:none;margin-top:44px}
.chk li{display:flex;gap:26px;align-items:flex-start;font-size:37px;line-height:1.3;padding:21px 0;border-top:1.5px solid var(--ln)}
.chk li:last-child{border-bottom:1.5px solid var(--ln)}
.chk li:before{content:"";flex:none;width:36px;height:36px;border:2px solid var(--fg);border-radius:7px;margin-top:5px}
'''


async def _foto(html_path, png_path, ancho, escala=2):
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': ancho, 'height': 1000}, device_scale_factor=escala)
        await pg.goto('file://' + html_path)
        await pg.wait_for_timeout(600)
        await pg.screenshot(path=png_path, full_page=True)
        await b.close()


def rebana(html_path, carpeta, prefijo, n, ancho=1080, alto=1350, calidad=93):
    """Fotografía la página (láminas apiladas) y la corta en n archivos JPG de ancho x alto."""
    tmp = os.path.join(carpeta, '_pag.png')
    asyncio.run(_foto(html_path, tmp, ancho))
    im = Image.open(tmp).convert('RGB')
    assert im.size == (ancho * 2, alto * 2 * n), (im.size, n)
    rutas = []
    for i in range(n):
        s = im.crop((0, i * alto * 2, ancho * 2, (i + 1) * alto * 2)).resize((ancho, alto), Image.LANCZOS)
        r = os.path.join(carpeta, '%s_%02d.jpg' % (prefijo, i + 1))
        s.save(r, 'JPEG', quality=calidad, subsampling=0)
        rutas.append(r)
    os.remove(tmp)
    return rutas


def hoja(rutas, salida, cols=5, lado=432):
    ims = [Image.open(r) for r in rutas]
    w, h = ims[0].size
    th = round(lado * h / w)
    filas = (len(ims) + cols - 1) // cols
    g = 14
    sh = Image.new('RGB', (cols * lado + (cols + 1) * g, filas * th + (filas + 1) * g), (120, 120, 120))
    for i, im in enumerate(ims):
        sh.paste(im.resize((lado, th), Image.LANCZOS), (g + (i % cols) * (lado + g), g + (i // cols) * (th + g)))
    sh.save(salida, quality=88)
    return salida

CSS_PDL += '''
.stk{margin-top:54px}
.stk .r{display:flex;align-items:baseline;justify-content:space-between;border-top:1.5px solid var(--ln);padding:20px 0 16px}
.stk .r:last-child{border-bottom:1.5px solid var(--ln);padding:6px 0 30px}
.stk s{font-size:96px;font-weight:300;line-height:1.1;text-decoration:line-through;text-decoration-thickness:3px;text-decoration-color:var(--fg)}
.stk .v s{color:#6a6a6a}.stk .v2 s{color:#a4a4a4}
.stk b{font-size:290px;font-weight:500;line-height:1;letter-spacing:-.035em;margin-left:-12px}
.stk i{font-style:normal;font-size:20px;letter-spacing:.32em;font-weight:500;color:var(--sub)}
.stk .o i{color:var(--fg)}
.url{display:inline-flex;align-items:center;gap:22px;border:1.5px solid var(--fg);border-radius:70px;padding:24px 40px;font-size:46px;font-weight:300;align-self:flex-start}
.url:before{content:"";width:22px;height:22px;border-radius:50%;border:2px solid var(--fg)}
.url b{font-weight:500}
.eti{font-size:18px;letter-spacing:.32em;font-weight:500;color:var(--sub);text-transform:uppercase;margin-top:20px}
.pills{display:flex;flex-wrap:wrap;gap:16px;align-items:center}
.pills span{border:1.5px solid var(--fg);border-radius:60px;padding:16px 30px;font-size:30px;font-weight:400}
.pills span.s{background:var(--fg);color:var(--bg);font-weight:500}
.pills em{font-style:normal;font-size:44px;font-weight:300;color:var(--sub)}
'''

CSS_PDL += '''
.det{border-top:1.5px solid var(--ln);padding-top:32px}
.det .tx{margin-top:0;font-size:35px}
.det .fu{margin-top:20px}
'''


def filma(html_path, salida, dur, ancho=1080, alto=1920, fps=30, cuadros=None, carpeta_cuadros=None):
    """Filma una página con window.setT(t). Con `cuadros` (lista de segundos) solo saca imágenes de revisión."""
    import subprocess, time
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox', '--force-color-profile=srgb'])
        pg = b.new_page(viewport={'width': ancho, 'height': alto}, device_scale_factor=1)
        pg.goto('file://' + html_path)
        pg.wait_for_timeout(700)
        pg.evaluate('document.fonts.ready')
        pg.evaluate('Promise.all([...document.images].map(i => i.decode().catch(() => null)))')
        if cuadros:
            rutas = []
            for t in cuadros:
                pg.evaluate('setT(%f)' % t)
                r = os.path.join(carpeta_cuadros, 'cuadro_%s.jpg' % ('%.2f' % t).replace('.', '_'))
                pg.screenshot(path=r, type='jpeg', quality=90)
                rutas.append(r)
            b.close()
            return rutas
        t0 = time.time()
        tmp = salida[:-4] + '.tmp.mp4'
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(fps), '-c:v', 'mjpeg', '-i', '-',
                               '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
                               '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
        for n in range(int(round(dur * fps))):
            pg.evaluate('setT(%f)' % (n / fps))
            ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
        ff.stdin.close()
        rc = ff.wait()
        b.close()
        if rc == 0:
            os.replace(tmp, salida)
        print('film rc', rc, '%.0fs' % (time.time() - t0), salida)
        return rc


def tira(rutas, salida, alto=900):
    ims = [Image.open(r) for r in rutas]
    w, h = ims[0].size
    tw = round(alto * w / h)
    sh = Image.new('RGB', (len(ims) * (tw + 12) + 12, alto + 24), (110, 110, 110))
    for i, im in enumerate(ims):
        sh.paste(im.resize((tw, alto), Image.LANCZOS), (12 + i * (tw + 12), 12))
    sh.save(salida, quality=88)
    return salida
