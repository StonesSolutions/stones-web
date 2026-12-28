# -*- coding: utf-8 -*-
"""Pone de fondo la canción que eligió Raúl («A Century Of Technology», la pasó él en WAV) bajo la voz de un video ya montado.

La canción: 120 BPM, compases de 2.000 s; primer sonido en 0.25 s; INTRO suave hasta 16.25 s (8 compases); TEMA de 16.25 a 112.25
(48 compases, ciclo de 4: La menor, Do, Sol, Fa) y al final se detiene con cola de reverberación.
El fondo se arma así: [intro, lo que quepa] + [los últimos N compases del tema con su final de verdad]. El tema entra en el segundo
--entra del video (donde llega la solución) y la canción se detiene sola N compases después; el corte cae en la entrada del tema.

  python musica.py --voz voz.wav --video entrada.mp4 --salida salida.mp4 --entra 16.0 --compases 4

La voz manda: la música baja cuando se habla (DUCK dB) y sube en las pausas. Niveles objetivo (LUFS, voz a -16):
intro bajo la voz -28, tema bajo la voz -27. Al final informa lo medido, incluida la distancia voz/música en la banda del habla.
"""
import sys, os, re, json, argparse, subprocess, tempfile
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
PISTA = '/home/claude/musica_raul/ext_806908/A Century Of Technology.wav'
DROP, FIN, BAR = 16.25, 112.25, 2.0
EQ = 'highpass=f=40,lowshelf=f=120:g=-4,equalizer=f=2500:t=q:w=1.0:g=-2.5'
OBJ_INTRO, OBJ_TEMA, DUCK, MARGEN = -28.0, -27.0, 7.0, 14.0     # MARGEN: dB mínimos de la voz sobre la música en la banda del habla (300-4000 Hz)


def cargar(p, filtro=None):
    cmd = ['ffmpeg', '-loglevel', 'error', '-i', p] + (['-af', filtro] if filtro else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(cmd), dtype=np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as t:
        p = t.name
    sf.write(p, x, SR, subtype='FLOAT')
    e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], stderr=subprocess.PIPE).stderr.decode()
    os.remove(p)
    return float(re.findall(r'^\s+I:\s+(-?[\d.]+) LUFS', e, re.M)[-1]), float(re.findall(r'^\s+Peak:\s+(-?[\d.]+) dBFS', e, re.M)[-1])


def banda(x):
    return sosfilt(butter(4, [300, 4000], btype='band', fs=SR, output='sos'), x.mean(axis=1))


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voz', required=True); ap.add_argument('--video', required=True); ap.add_argument('--salida', required=True)
    ap.add_argument('--entra', type=float, required=True); ap.add_argument('--compases', type=int, required=True)
    ap.add_argument('--mas', type=float, default=0.0, help='dB extra a toda la música (positivo = más presente)')
    a = ap.parse_args()
    D = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video]).decode())
    N = int(round(D * SR))
    voz = cargar(a.voz)
    voz = np.vstack([voz, np.zeros((max(0, N - len(voz)), 2))])[:N]
    mus = cargar(PISTA, EQ)

    # ---- armado: intro hasta la entrada + últimos compases con el final de verdad ----
    e = int(round(a.entra * SR)); xf = int(0.008 * SR); g = int(0.002 * SR)
    ini_intro = int(round((DROP - a.entra) * SR))
    assert ini_intro >= 0, 'la intro (16.25 s) no alcanza para que el tema entre en %.2f' % a.entra
    intro = mus[ini_intro:int(round(DROP * SR)) - g].copy()                      # termina 2 ms antes de la entrada
    intro[-xf:] *= np.cos(np.linspace(0, np.pi / 2, xf))[:, None]
    i0 = int(round((FIN - a.compases * BAR) * SR)) - g - xf                       # arranca 10 ms antes de su compás
    tema = mus[i0:].copy()
    tema[:xf] *= np.sin(np.linspace(0, np.pi / 2, xf))[:, None]
    fondo_i, fondo_t = np.zeros((N, 2)), np.zeros((N, 2))
    fondo_i[:len(intro)] = intro[:N]
    p = e - g - xf
    L = min(len(tema), N - p)
    fondo_t[p:p + L] = tema[:L]
    para = a.entra + a.compases * BAR                                              # aquí se detiene la canción
    assert para <= D - 0.3, 'la canción se detendría en %.2f y el video dura %.2f' % (para, D)

    # ---- la voz manda: envolvente de habla y bajada de la música ----
    m = np.abs(voz).max(axis=1); h = int(0.01 * SR); nb = N // h
    r = np.sqrt(np.mean(m[:nb * h].reshape(nb, h) ** 2, axis=1) + 1e-12)
    act = 20 * np.log10(r) > -42
    k = 0
    while k < nb:                                                                  # une pausas de menos de 0.30 s
        if not act[k]:
            j = k
            while j < nb and not act[j]: j += 1
            if 0 < k and j < nb and (j - k) * 0.01 < 0.30: act[k:j] = True
            k = j
        else: k += 1
    act_m = np.repeat(act, h); act_m = np.concatenate([act_m, np.zeros(N - len(act_m), bool)])
    ade = int(0.08 * SR)                                                           # la música empieza a bajar 80 ms antes de la voz
    obj = np.where(np.concatenate([act_m[ade:], np.zeros(ade, bool)]) | act_m, -DUCK, 0.0)
    gd = np.empty(N); y = 0.0; ca, cr = np.exp(-1 / (0.06 * SR)), np.exp(-1 / (0.35 * SR))
    for n in range(N):
        c = ca if obj[n] < y else cr
        y = obj[n] + (y - obj[n]) * c; gd[n] = y
    duck = 10 ** (gd / 20)

    # ---- niveles: se mide la música donde hay voz y se lleva al objetivo ----
    sec_i = act_m & (np.arange(N) < e); sec_t = act_m & (np.arange(N) >= e) & (np.arange(N) < int(para * SR))
    li = lufs((fondo_i * duck[:, None])[sec_i])[0]; lt = lufs((fondo_t * duck[:, None])[sec_t])[0]
    gi, gt = OBJ_INTRO - li + a.mas, OBJ_TEMA - lt + a.mas
    vb0 = banda(voz)                                                               # si la música tapa la banda del habla, se baja hasta dejar MARGEN
    mi = rms_db(vb0[sec_i]) - rms_db(banda(fondo_i * duck[:, None] * 10 ** (gi / 20))[sec_i])
    mt = rms_db(vb0[sec_t]) - rms_db(banda(fondo_t * duck[:, None] * 10 ** (gt / 20))[sec_t])
    gi -= max(0.0, MARGEN - mi - a.mas); gt -= max(0.0, MARGEN - mt - a.mas)
    fondo = (fondo_i * 10 ** (gi / 20) + fondo_t * 10 ** (gt / 20)) * duck[:, None]
    fi = int(0.25 * SR); fondo[:fi] *= np.linspace(0, 1, fi)[:, None]
    fo = int(0.45 * SR); fondo[-fo:] *= np.linspace(1, 0, fo)[:, None]

    sf.write(os.path.splitext(a.salida)[0] + '.fondo.wav', fondo, SR, subtype='PCM_24')
    mez = voz + fondo
    l0, p0 = lufs(mez)
    gf = -16.0 - l0
    base = os.path.splitext(a.salida)[0]
    cruda, final = base + '.mezcla_cruda.wav', base + '.mezcla.wav'
    sf.write(cruda, mez * 10 ** (gf / 20), SR, subtype='FLOAT')
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', cruda, '-af', 'alimiter=limit=0.84:level=false:attack=3:release=50,aresample=48000', '-c:a', 'pcm_s24le', final])
    os.remove(cruda)
    l1, p1 = lufs(cargar(final))
    tmp = base + '.tmp.mp4'
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.video, '-i', final, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                           '-t', '%.3f' % D, '-movflags', '+faststart', tmp])
    os.replace(tmp, a.salida)

    vb, fb = banda(voz), banda(fondo)
    gaps = (~act_m) & (np.arange(N) > int(0.5 * SR)) & (np.arange(N) < int(para * SR))
    inf = dict(salida=a.salida, MB=round(os.path.getsize(a.salida) / 1048576, 2), dur=round(D, 2), entra=a.entra, se_detiene=para,
               habla_s=round(act_m.sum() / SR, 1), ganancia_intro_dB=round(gi, 1), ganancia_tema_dB=round(gt, 1),
               voz_lufs=lufs(voz[act_m])[0], musica_bajo_voz_intro=lufs(fondo[sec_i])[0], musica_bajo_voz_tema=lufs(fondo[sec_t])[0],
               musica_en_pausas=(lufs(fondo[gaps])[0] if gaps.sum() > SR else None),
               banda_habla_voz_menos_musica_intro_dB=round(rms_db(vb[sec_i]) - rms_db(fb[sec_i]), 1),
               banda_habla_voz_menos_musica_tema_dB=round(rms_db(vb[sec_t]) - rms_db(fb[sec_t]), 1),
               mezcla_lufs=l1, mezcla_pico=p1, ajuste_final_dB=round(gf, 2))
    print(json.dumps(inf, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
