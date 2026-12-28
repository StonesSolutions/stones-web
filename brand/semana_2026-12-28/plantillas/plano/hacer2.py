import re
s = open('reel.py').read()
def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)
def entre(ini, fin, nuevo):
    global s
    a = s.index(ini); b = s.index(fin, a)
    s = s[:a] + nuevo + s[b:]

# ---- docstring y tiempos
a = s.index('"""'); b = s.index('"""', a + 3) + 3
s = s[:a] + '''"""«El penthouse» · reel en PLANO A LÍNEA, versión larga (STONES · STEP BY STEP) · 25.5 s · 1080×1920 · rejilla a 80 BPM.
Dibujo de arquitecto en 2D: trazo marfil y un solo acento de oro sobre papel jade. Una cámara recorre la lámina.

GUION
  0.00–3.00  AZOTEA. El penthouse se traza solo; el agua de la alberca, en oro, se mueve.  «Todos quieren / el penthouse / con alberca.»
  3.00–6.00  Lo que todos piden, anotado junto al penthouse: 1 Tableros con IA · 2 Automatizaciones · 3 Reportes en vivo.
  6.00–6.90  La cámara baja por el corte de la torre hasta los cimientos.
  6.90–10.5  CIMIENTOS: tres pilas.  «Pocos preguntan / por los cimientos.»  Cada pila recibe su nombre: Gente capacitada · Procesos claros · Datos limpios.
  10.5–12.15 Se agrieta «Procesos claros», cede «Datos limpios» y la torre se ladea. La cámara se abre a la lámina completa.
  12.15–15.0 Torre ladeada contra la plomada, puntal y detalle ampliado.  «Sin cimientos, / lo de arriba / se viene abajo.»
  15.0–18.75 Se borra lo roto; se dibujan las nueve fases de STEP BY STEP como hiladas.  «En STONES empezamos / por abajo.»
  18.75–20.25 La torre se endereza; la cámara se abre.
  20.40      «Primero, / los cimientos. / Después, / la alberca.»
  22.00      Cartela de plano: STONES · Método STEP BY STEP · Fases 09 · www.stones.mx
Sonido: pendiente (la música la elige Raúl). Sale mudo para revisar la imagen.

  python3 reel2.py snap 0.5,2.9,...  [etiqueta]     cuadros de revisión
  python3 reel2.py film                             video 9:16 y 4:5
"""''' + s[b:]
rep("W, H, DUR = 1080, 1920, 16.5", "W, H, DUR = 1080, 1920, 25.5")
rep("T_GRIETA, T_CEDE, T_ABRE, T_ANCHA, T_BORRA, T_HIL, T_DER, T_CAR = 4.40, 4.90, 5.25, 6.00, 8.25, 9.00, 11.25, 12.75",
    "T_GRIETA, T_CEDE, T_ABRE, T_ANCHA, T_BORRA, T_HIL, T_DER, T_CAR = 10.5, 11.0, 11.4, 12.15, 15.0, 15.75, 18.75, 22.0\nT_LISTA, T_BAJA0, T_BAJA1, T_FIN, T_PTX = 3.1, 6.0, 6.9, 20.25, [8.0, 8.6, 9.2]")

# ---- cimientos: cada pila con su nombre; sin rótulo abajo
rep("    c = [P('M%d %d h64 V%d h-64 Z' % (fx(0), f0, f1), 2.2)",
    "    vt = lambda i, n, t: '<text transform=\"translate(%.1f %.1f) rotate(-90)\" text-anchor=\"middle\" class=\"pv ap\" data-t=\"%.2f\">%s</text>' % (fx(i) + 37, (f0 + f1) / 2, t, n)\n"
    "    c = [vt(0, 'Gente capacitada', T_PTX[0]), vt(1, 'Procesos claros', T_PTX[1]), P('M%d %d h64 V%d h-64 Z' % (fx(0), f0, f1), 2.2)")
rep("    c.append('<g id=\"pilaR\">%s</g>' % P('M%d %d h64 V%d h-64 Z' % (fx(2), f0, f1), 2.2))",
    "    c.append('<g id=\"pilaR\">%s</g>' % (P('M%d %d h64 V%d h-64 Z' % (fx(2), f0, f1), 2.2) + vt(2, 'Datos limpios', T_PTX[2])))")
entre("    # rótulo bajo la excavación", "    o.append('<g id=\"roto\">%s</g>' % ''.join(c))", "")
entre("    h.append(L(xa + 40, PB + 34, xb - 40, PB + 34", "    o.append('<g id=\"hiladas\">%s</g>' % ''.join(h))", "")

# ---- lo que todos piden
rep("    # ---------- plomada, puntal ----------", '''    # ---------- lo que todos piden (anotación del plano, junto al penthouse) ----------
    li = [texto(590, 424, 'Lo que todos piden', 'cap', t=T_LISTA, ancho=330), L(590, 437, 930, 437, 1.2, .8, t=T_LISTA + .05, d=.35)]
    for i, s_ in enumerate(('Tableros con IA', 'Automatizaciones', 'Reportes en vivo')):
        y, tt = 474 + 40 * i, 3.35 + .75 * i
        li.append('<circle cx="604" cy="%d" r="13" stroke="%s" class="ln ap" data-t="%.2f" style="--w:1.6" fill="none"/>' % (y - 8, INK, tt))
        li.append(texto(604, y - 3, str(i + 1), 'ln2', t=tt + .05, ancho=14, anchor='middle'))
        li.append(texto(632, y, s_, 'li', t=tt + .1, ancho=330))
    o.append('<g id="lista">%s</g>' % ''.join(li))

    # ---------- plomada, puntal ----------''')

# ---- plomada, puntal y detalle: +6.15 s
a = s.index("    # ---------- plomada, puntal ----------"); b = s.index("    # ---------- cartela ----------")
blo = s[a:b]
blo = re.sub(r'(\bt=)([56]\.\d+)', lambda m: m.group(1) + '%.2f' % (float(m.group(2)) + 6.15), blo)
blo = re.sub(r'(data-t=")([56]\.\d+)(")', lambda m: m.group(1) + '%.2f' % (float(m.group(2)) + 6.15) + m.group(3), blo)
blo = blo.replace("'Cimientos · esc. 1:5'", "'Datos limpios · esc. 1:5'")
s = s[:a] + blo + s[b:]

# ---- estilos
rep(".eti{font-size:19px;", ".li{font-size:24px;letter-spacing:.14em;font-weight:400;text-transform:uppercase}.ln2{font-size:13px;font-weight:500}.pv{font-size:15px;letter-spacing:.1em;font-weight:400;text-transform:uppercase}\n.eti{font-size:19px;")
rep(".h span.b{display:block}", ".h span.b{display:block}\n.h.ab{top:1338px;font-size:80px}.h.c{font-size:84px}")

# ---- cámara
entre("seg(0,3.0,{x:800,y:700,s:2.0}", "// la grieta sacude", '''seg(0,3.0,{x:800,y:700,s:2.0},{x:800,y:708,s:2.1},'sine.inOut');
seg(3.0,%(baja0).3f,{x:800,y:708,s:2.1},{x:800,y:712,s:2.16},'sine.inOut');
seg(%(baja0).3f,%(baja1).3f,{x:800,y:712,s:2.16},{x:800,y:1384,s:1.9},'power2.inOut');
seg(%(baja1).3f,%(abre).3f,{x:800,y:1384,s:1.9},{x:800,y:1392,s:2.0},'sine.inOut');
seg(%(abre).3f,%(ancha).3f,{x:800,y:1392,s:2.0},{x:540,y:960,s:1.0},'power3.inOut');
seg(%(ancha).3f,%(borra).3f,{x:540,y:960,s:1.0},{x:540,y:966,s:1.035},'sine.inOut');
seg(%(borra).3f,%(hil).3f,{x:540,y:966,s:1.035},{x:806,y:1404,s:1.72},'power2.inOut');
seg(%(hil).3f,%(der).3f,{x:806,y:1404,s:1.72},{x:806,y:1408,s:1.8},'sine.inOut');
seg(%(der).3f,%(fin).3f,{x:806,y:1408,s:1.8},{x:540,y:960,s:1.0},'power2.inOut');
seg(%(fin).3f,%(dur).3f,{x:540,y:960,s:1.0},{x:540,y:963,s:1.028},'sine.inOut');
tl.to('#lista',{opacity:0,duration:.2,ease:'power2.in'},%(baja0).3f-.2);
''')
rep("tl.to('#ang3',{opacity:1,duration:.2},5.9);", "tl.to('#ang3',{opacity:1,duration:.2},%(ancha).3f-.1);")
rep("ease:'none',repeat:15},0);", "ease:'none',repeat:24},0);")
entre("const f1=M.porPalabra('#t1',0.10);", "M.listo(%(dur).3f);", '''const f1=M.porPalabra('#t1',0.10); M.quieto('#t1',f1+0.05,2.95); M.corta('#t1',3.0);
M.tinta('#t2',%(baja1).3f+0.2,{espera:.12,cada:.1}); M.quieto('#t2',%(baja1).3f+0.9,%(abre).3f-0.2); M.sale('#t2',%(abre).3f+0.05,{dur:.16});
M.tinta('#t4',%(ancha).3f-0.05,{espera:.12,cada:.09}); M.quieto('#t4',%(ancha).3f+0.9,%(borra).3f-0.2); M.sale('#t4',%(borra).3f,{dur:.16});
M.tinta('#t5',%(hil).3f+0.25,{espera:.1,cada:.09}); M.quieto('#t5',%(hil).3f+1.0,%(der).3f-0.2); M.sale('#t5',%(der).3f+0.05,{dur:.16});
M.linea('#t6a',%(fin).3f+0.15,{dur:.2}); M.linea('#t6b',%(fin).3f+0.37,{dur:.2}); M.linea('#t6c',%(fin).3f+0.9,{dur:.2}); M.linea('#t6d',%(fin).3f+1.12,{dur:.2}); M.quieto('#t6',%(fin).3f+1.5,%(dur).3f);
''')
rep("dur=DUR, grieta=T_GRIETA, cede=T_CEDE)", "dur=DUR, grieta=T_GRIETA, cede=T_CEDE, baja0=T_BAJA0, baja1=T_BAJA1, fin=T_FIN)")
rep("""'<div class="h" id="t2">Pocos preguntan<br>por los cimientos.</div>'""", """'<div class="h ab" id="t2">Pocos preguntan<br>por los cimientos.</div>'""")
entre("""         '<div class="h" id="t3" style="visibility:visible">""", """         '<script>' + open(GSAP).read()""",
      """         '<div class="h" id="t4">Sin cimientos,<br>lo de arriba<br>se viene abajo.</div>'
         '<div class="h ab" id="t5">En STONES empezamos<br><em>por abajo.</em></div>'
         '<div class="h c" id="t6" style="visibility:visible"><span class="b" id="t6a">Primero,</span><span class="b" id="t6b">los cimientos.</span><span class="b" id="t6c">Después,</span><span class="b" id="t6d">la alberca.</span></div>'
""")
rep("r = os.path.join(AQUI, 'plano.html')", "r = os.path.join(AQUI, 'plano2.html')")
# ---- desenfoque de movimiento en los barridos
entre("def muestras(t):", "def filma(html", '''def muestras(t):
    if T_BAJA0 + .05 <= t < T_BAJA1 - .04: return 16
    if T_ABRE + .08 <= t < T_ANCHA - .04 or T_BORRA + .08 <= t < T_HIL - .04: return 12
    if T_DER + .15 <= t < T_FIN - .1: return 8
    return 1


''')
s = s.replace("'STONES - El penthouse - plano a linea - reel 9x16.mp4'", "'STONES - El penthouse - plano a linea - version larga - reel 9x16.mp4'")
s = s.replace("'STONES - El penthouse - plano a linea - feed 4x5.mp4'", "'STONES - El penthouse - plano a linea - version larga - feed 4x5.mp4'")
open('reel2.py', 'w').write(s)
print('ok')
