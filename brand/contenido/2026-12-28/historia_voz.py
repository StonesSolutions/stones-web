# -*- coding: utf-8 -*-
"""Versión con voz de la historia del Tip Odoo del 28 dic 2026 (para publicar por Metricool: sin sticker,
con la liga escrita dentro de las marcas de corte). Estira la línea de tiempo de historia.py para que cada
frase de la voz (voz/audio/line_XX.wav, Kokoro em_alex) caiga con su imagen, filma y monta el audio.
Uso:  python3 historia_voz.py snap 1.2,3.6 | film"""
import os, sys, json, time, subprocess
import historia as H

DIR = H.DIR
HTML = os.path.join(DIR, 'historia_voz.html')
FPS = 30
L = json.load(open(os.path.join(DIR, 'voz/audio/lines.json'), encoding='utf-8'))
d = [x['dur'] for x in L]
K3 = (0.74, 1.30, 1.70)                       # dentro de la frase 3: inicio de «qué sigue», «quién», «y cuándo»

R1 = max(2.5, 0.9 + d[0] + 0.45)
s1 = R1 + 0.1
R2 = max(R1 + 2.5, s1 + d[1] + 0.35)
s2 = R2 + 0.75
s3 = max(R2 + 1.7, s2 + d[2] + 0.15)
R4 = s3 + d[3] + 0.75
s4 = R4 + 0.05
s5 = s4 + d[4] + 0.30
FIN = s5 + d[5] + 1.4
INI = [0.9, s1, s2, s3, s4, s5]               # arranque de cada frase, en segundos reales
# (tiempo de la animación, tiempo real)
ANC = [(0, 0), (0.9, 0.9), (2.5, R1), (2.6, s1), (3.3, s1 + 0.9), (5.0, R2), (5.75, s2), (6.35, s2 + 0.8),
       (6.7, s3), (6.9, s3 + K3[0]), (7.7, s3 + K3[1]), (8.5, s3 + K3[2]), (10.0, R4), (10.65, R4 + 0.9),
       (10.7, s5 - 0.15), (11.9, s5 + 1.07), (14.0, FIN)]
DUR = round(FIN * FPS) / FPS


def anim(tr):
    for (a0, r0), (a1, r1) in zip(ANC, ANC[1:]):
        if tr <= r1:
            return a0 + (a1 - a0) * (tr - r0) / (r1 - r0)
    return ANC[-1][0]


def pagina():
    s = H.pagina()
    R = [
        ("window.setT=function(t){", "window.setT=function(t,u){if(u===undefined)u=t;", 1),
        ("3+Math.floor(t*5)%3", "3+Math.floor(u*5)%3", 1),
        ("const x=((ph+t*sp)%1500)-240;o.e.setAttribute('d',`M${x} ${y+6*Math.sin(t*1.3+ph)} h${len}`)",
         "const x=((ph+u*sp)%1500)-240;o.e.setAttribute('d',`M${x} ${y+6*Math.sin(u*1.3+ph)} h${len}`)", 1),
        ("kx+=10*ra*Math.sin(1.7*t);ky+=7*ra*Math.sin(2.3*t+1);kr+=3.2*ra*Math.sin(1.3*t+.5);",
         "kx+=10*ra*Math.sin(1.7*u);ky+=7*ra*Math.sin(2.3*u+1);kr+=3.2*ra*Math.sin(1.3*u+.5);", 1),
        ("Math.sin(j*.7-3.4*t)", "Math.sin(j*.7-3.4*u)", 2),
        ("Math.cos(j*.7-3.4*t)", "Math.cos(j*.7-3.4*u)", 1),
        ("Math.sin(j*.9+3*t)", "Math.sin(j*.9+3*u)", 1),
        ("+4*Math.sin(2*t)}", "+4*Math.sin(2*u)}", 1),
        ("12*Math.sin(1.1*t)", "12*Math.sin(1.1*u)", 1),
        ("Math.sin(3.2*t)", "Math.sin(3.2*u)", 1),
        ('<div id="cta">LEE EL TIP COMPLETO</div>', '<div id="cta">LEE EL TIP COMPLETO EN</div><div id="url">www.stones.mx/blog</div>', 1),
        ("#cta{", "#url{position:absolute;left:100px;top:1417px;width:880px;text-align:center;font-weight:500;font-size:42px;line-height:58px;letter-spacing:.6px;white-space:nowrap}\n#cta{", 1),
        ("$('#flecha').setAttribute('transform',`translate(540 ${1446+7*Math.sin(4.2*t)})`);$('#flecha').setAttribute('opacity',sg(t,11.3,11.7)*.9);",
         "$('#flecha').setAttribute('opacity',0);const uq=o3(sg(t,11.25,11.8));$('#url').style.opacity=uq;$('#url').style.transform=`translateY(${(1-uq)*14}px)`;", 1),
    ]
    for a, b, n in R:
        if s.count(a) != n:
            raise SystemExit('reemplazo no encontrado (%d de %d): %s' % (s.count(a), n, a[:60]))
        s = s.replace(a, b)
    return s


if __name__ == '__main__':
    modo = sys.argv[1]
    open(HTML, 'w', encoding='utf-8').write(pagina())
    print('duración %.2f s · frases en %s' % (DUR, ['%.2f' % x for x in INI]))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = H.navegador(pw)
        pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=1)
        err = []
        pg.on('pageerror', lambda e: err.append(str(e)))
        pg.goto('file://' + HTML)
        pg.wait_for_timeout(700)
        pg.evaluate('document.fonts.ready')
        if err:
            print('ERRORES DE PÁGINA:', err); sys.exit(1)
        if modo == 'snap':
            for tr in [float(x) for x in sys.argv[2].split(',')]:
                pg.evaluate('setT(%f,%f)' % (anim(tr), tr))
                pg.screenshot(path=os.path.join(DIR, 'v_%05.2f.jpg' % tr), type='jpeg', quality=88)
            print('cuadros listos', err)
        else:
            t0 = time.time()
            tmp, mudo = os.path.join(DIR, 'tmp_voz.mp4'), os.path.join(DIR, 'mudo_voz_9x16.mp4')
            ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(FPS), '-c:v', 'mjpeg', '-i', '-',
                                   '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709',
                                   '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
            for n in range(int(round(DUR * FPS))):
                tr = n / FPS
                pg.evaluate('setT(%f,%f)' % (anim(tr), tr))
                ff.stdin.write(pg.screenshot(type='jpeg', quality=92))
            ff.stdin.close()
            rc = ff.wait()
            if rc == 0:
                os.replace(tmp, mudo)
            print('film rc', rc, '%.0fs' % (time.time() - t0), err)
        b.close()
    if modo == 'film':
        # voz: cada frase en su segundo, nivelada a -16 LUFS, y montada sin recodificar la imagen
        cmd = ['ffmpeg', '-y', '-loglevel', 'error']
        for i in range(len(L)):
            cmd += ['-i', os.path.join(DIR, 'voz/audio/line_%02d.wav' % i)]
        f = ''.join('[%d:a]adelay=%d:all=1[a%d];' % (i, round(INI[i] * 1000), i) for i in range(len(L)))
        f += ''.join('[a%d]' % i for i in range(len(L))) + 'amix=inputs=%d:normalize=0,apad=whole_dur=%.3f,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[m]' % (len(L), DUR)
        voz = os.path.join(DIR, 'voz/voz_montada.wav')
        subprocess.check_call(cmd + ['-filter_complex', f, '-map', '[m]', '-t', '%.3f' % DUR, '-ac', '2', voz])
        fin = os.path.join(DIR, 'entrega', 'PUNTA DE LANZA - Historia Tip Odoo - con voz.mp4')
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(DIR, 'mudo_voz_9x16.mp4'), '-i', voz, '-map', '0:v', '-map', '1:a',
                               '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', fin + '.tmp.mp4'])
        os.replace(fin + '.tmp.mp4', fin)
        print('listo', fin, os.path.getsize(fin))
