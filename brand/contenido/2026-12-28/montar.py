# -*- coding: utf-8 -*-
"""Monta una toma de voz sobre un reel ya filmado (la imagen no se vuelve a dibujar).
La toma se usa tal cual: solo se parte en las pausas entre frases cuando hace falta mover una frase a su escena.

  python3 montar.py <toma.mp3> <video.mp4> <salida.mp4> "<ini>:<fin>@<segundo_video>" ... [--peso 19]

Cada tramo «ini:fin@seg» toma la voz de <ini> a <fin> (segundos de la toma) y la pone a partir de <seg> (segundos del video).
Volumen: una sola ganancia para toda la pieza hasta -16 LUFS, con un limitador de picos a -1.5 dBFS (sin compresión).
--peso N: recodifica la imagen para que el archivo pese menos de N MB (jsDelivr sirve hasta 20 MB); sin --peso se copia la imagen.
"""
import sys, os, re, json, subprocess


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode().strip())


def lufs(p):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], stderr=subprocess.PIPE).stderr.decode()
    i = re.findall(r'^\s+I:\s+(-?[\d.]+) LUFS', e, re.M)[-1]
    pk = re.findall(r'^\s+Peak:\s+(-?[\d.]+) dBFS', e, re.M)[-1]
    return float(i), float(pk)


def main():
    a = sys.argv[1:]
    peso = None
    if '--peso' in a:
        k = a.index('--peso'); peso = float(a[k + 1]); del a[k:k + 2]
    toma, video, salida = a[0], a[1], a[2]
    tramos = []
    for s in a[3:]:
        m = re.match(r'^([\d.]+):([\d.]+)@([\d.]+)$', s)
        tramos.append(tuple(float(x) for x in m.groups()))
    D = dur(video)
    fin_prev = -1
    for i0, i1, v in tramos:
        assert i1 > i0 and v >= fin_prev - 1e-6, 'tramos encimados: %s' % ((i0, i1, v),)
        fin_prev = v + (i1 - i0)
    assert fin_prev <= D + 0.05, 'la voz (%.2f s) no cabe en el video (%.2f s)' % (fin_prev, D)
    base = os.path.splitext(salida)[0]
    cruda, voz = base + '.voz_cruda.wav', base + '.voz.wav'
    f = ''
    for n, (i0, i1, v) in enumerate(tramos):
        d = i1 - i0
        f += ('[0:a]atrim=%.3f:%.3f,asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.008,afade=t=out:st=%.3f:d=0.012,adelay=%d:all=1[t%d];'
              % (i0, i1, d - 0.012, round(v * 1000), n))
    f += ''.join('[t%d]' % n for n in range(len(tramos))) + ('amix=inputs=%d:normalize=0,' % len(tramos) if len(tramos) > 1 else 'anull,') + 'apad=whole_dur=%.3f[m]' % D
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', toma, '-filter_complex', f, '-map', '[m]', '-t', '%.3f' % D, '-ac', '2', cruda])
    i, pk = lufs(cruda)
    g = -16.0 - i
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', cruda, '-af',
                           'volume=%.2fdB,alimiter=limit=0.84:level=false:attack=3:release=50,aresample=48000' % g, voz])
    i2, pk2 = lufs(voz)
    tmp = base + '.tmp.mp4'
    if peso:
        kb = int((peso * 8 * 1024 * 1024 / D - 200e3) / 1000 * 0.97)          # audio a 192k y un margen
        cv = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '%dk' % kb, '-bufsize', '%dk' % (2 * kb), '-pix_fmt', 'yuv420p',
              '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709']
    else:
        cv = ['-c:v', 'copy']
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', video, '-i', voz, '-map', '0:v', '-map', '1:a'] + cv +
                          ['-c:a', 'aac', '-b:a', '192k', '-t', '%.3f' % D, '-movflags', '+faststart', tmp])
    os.replace(tmp, salida)
    os.remove(cruda)
    print(json.dumps(dict(salida=salida, MB=round(os.path.getsize(salida) / 1048576, 2), dur_video=round(D, 2), dur_salida=round(dur(salida), 2),
                          voz_hasta=round(fin_prev, 2), lufs_antes=i, pico_antes=pk, ganancia_dB=round(g, 2), lufs=i2, pico=pk2), ensure_ascii=False))


if __name__ == '__main__':
    main()
