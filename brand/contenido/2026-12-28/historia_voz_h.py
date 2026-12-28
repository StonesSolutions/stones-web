# -*- coding: utf-8 -*-
"""Historia del Tip Odoo del 28 dic 2026 con la VOZ QUE MANDÓ RAÚL (voz_h/original.mp3, una sola toma de 17.55 s).
La toma se respeta entera (sin cortes ni silencios añadidos): es la animación la que se acomoda a la voz.
Los segundos de cada frase salen de medir la envolvente de la toma (ver NOTAS_MOTOR.md, 28 dic 13:40).
Uso:  python3 historia_voz_h.py snap 1.2,3.6 | film"""
import os, sys, time, subprocess
import historia as H
import historia_voz as V

DIR = H.DIR
HTML = os.path.join(DIR, 'historia_voz_h.html')
TOMA = os.path.join(DIR, 'voz_h/original.mp3')
FPS = 30
OFF = 0.74                                    # segundo del video en que arranca el archivo de voz (la 1.ª palabra cae en 0.90)
# inicio de cada frase dentro de la toma
F = dict(a=0.16, b=1.76, b2=3.03, c=5.02, tres=8.89, k1=9.78, k2=10.67, k3=11.29, d=12.27, e=14.90, fin=17.50)
R = {k: v + OFF for k, v in F.items()}
FIN = R['fin'] + 1.35
EXB = 0.70                                    # retraso (en tiempo de animación) del 2.º renglón del texto B: «Sin hilo…» entra cuando se dice
# (tiempo de la animación, tiempo real)
ANC = [(0, 0), (0.9, R['a']), (2.3, R['b'] - 0.30), (2.6, R['b']), (3.2, R['b'] + 0.60), (2.765 + EXB, R['b2'] - 0.02),
       (4.3, R['b2'] + 0.98), (4.6, R['c'] - 0.34), (5.0, R['c']), (6.5, R['tres'] - 0.78), (6.7, R['tres'] - 0.03),
       (6.9, R['k1'] - 0.05), (7.7, R['k2'] - 0.05), (8.5, R['k3'] - 0.05), (10.0, R['d'] - 0.03), (10.65, R['d'] + 0.87),
       (10.7, R['e'] - 0.12), (11.9, R['e'] + 1.10), (14.0, FIN)]
DUR = round(FIN * FPS) / FPS
assert all(a1 > a0 and r1 > r0 for (a0, r0), (a1, r1) in zip(ANC, ANC[1:])), 'anclas fuera de orden'


def anim(tr):
    for (a0, r0), (a1, r1) in zip(ANC, ANC[1:]):
        if tr <= r1:
            return a0 + (a1 - a0) * (tr - r0) / (r1 - r0)
    return ANC[-1][0]


def pagina():
    s = V.pagina()
    RE = [
        # el texto B sale antes y el C entra junto con el hilo (la voz casi no deja pausa entre las dos frases)
        ("PT=[[0.9,2.3],[2.6,4.9],[5.75,9.7],[10.0,99]]", "PT=[[0.9,2.3],[2.6,4.6],[5.0,9.7],[10.0,99]]", 1),
        # la cámara vuelve a su sitio antes de que entre el texto C y el carrete se dibuja ya con la cámara quieta (si no, el carrete pisa el texto)
        ("[4.7,680,540,1.17],[6.3,540,700,1.0]", "[4.15,680,540,1.17],[4.95,540,700,1.0]", 1),
        ("const cp2=io(sg(t,4.6,5.1));", "const cp2=io(sg(t,4.85,5.2));", 1),
        ("ws.forEach((w,j)=>{const p=o3(sg(t,ti+j*.055,ti+j*.055+.5));",
         "ws.forEach((w,j)=>{const tj=ti+j*.055+((i==1&&j>=3)?%.3f:0);const p=o3(sg(t,tj,tj+.5));" % EXB, 1),
    ]
    for a, b, n in RE:
        if s.count(a) != n:
            raise SystemExit('reemplazo no encontrado (%d de %d): %s' % (s.count(a), n, a[:60]))
        s = s.replace(a, b)
    return s


if __name__ == '__main__':
    modo = sys.argv[1]
    open(HTML, 'w', encoding='utf-8').write(pagina())
    print('duración %.2f s · frases (real) %s' % (DUR, {k: round(v, 2) for k, v in R.items()}))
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
                pg.screenshot(path=os.path.join(DIR, 'h_%05.2f.jpg' % tr), type='jpeg', quality=85)
            print('cuadros listos', err)
        else:
            t0 = time.time()
            tmp, mudo = os.path.join(DIR, 'tmp_voz_h.mp4'), os.path.join(DIR, 'mudo_voz_h_9x16.mp4')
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
            if rc:
                sys.exit(1)
        b.close()
    if modo in ('film', 'audio'):
        # la toma entera, sin tocar su ritmo: solo se coloca en su segundo y se sube de volumen con una ganancia fija
        # (medida: -18.4 LUFS, pico -3.6 dBFS  ->  +2.1 dB = -16.3 LUFS, pico -1.5 dBFS). Sin compresión ni normalizado dinámico.
        voz = os.path.join(DIR, 'voz_h/voz_montada.wav')
        f = ('[0:a]aresample=48000,afade=t=in:d=0.01,afade=t=out:st=%.3f:d=0.03,volume=2.1dB,adelay=%d:all=1,apad=whole_dur=%.3f[m]'
             % (F['fin'] - 0.0, round(OFF * 1000), DUR))
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', TOMA, '-filter_complex', f, '-map', '[m]', '-t', '%.3f' % DUR, '-ac', '2', voz])
        fin = os.path.join(DIR, 'entrega', 'PUNTA DE LANZA - Historia Tip Odoo - con voz.mp4')
        subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(DIR, 'mudo_voz_h_9x16.mp4'), '-i', voz, '-map', '0:v', '-map', '1:a',
                               '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', fin + '.tmp.mp4'])
        os.replace(fin + '.tmp.mp4', fin)
        print('listo', fin, os.path.getsize(fin))
