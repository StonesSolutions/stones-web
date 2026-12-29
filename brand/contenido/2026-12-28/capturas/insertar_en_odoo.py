# Guion para el corredor de Odoo (acción planificada 120 «Blog: utilidades (temporal)» de www.stones.mx).
# Inserta capturas como <figure> en el cuerpo de un artículo del blog, cada una junto a su ancla de texto.
# Regla de Raúl (28 dic 2026): las imágenes van CENTRADAS, con su pie centrado.
# Uso: cambiar POST, B (liga con el commit) y PASOS; pegar en el editor de código de la acción 120 y «Ejecutar de forma manual».
# Escribe solo si encuentra todas las anclas; si el idioma ya trae la primera figura, lo salta. El resultado queda en el historial: ZZCAP …
C = env['ir.cron'].browse(120)
POST = 25
B = 'https://cdn.jsdelivr.net/gh/StonesSolutions/stones-web@be2f979b37af711fdbb48f0542727f4ced7a5c48/brand/contenido/2026-12-28/capturas/'
def fig(arch, ancho, alt, tit, pie):
    return '<figure class="pdl-captura" style="margin:26px 0 32px;padding:0;"><img src="' + B + arch + '" alt="' + alt + '" loading="lazy" style="display:block;margin:0 auto;width:100%;max-width:' + str(ancho) + 'px;height:auto;border:1px solid #d9d9d5;border-radius:10px;box-shadow:0 6px 22px rgba(0,0,0,.08);"/><figcaption style="margin:12px auto 0;max-width:760px;font-size:.92rem;line-height:1.5;letter-spacing:0;text-transform:none;color:#555;text-align:center;"><strong style="color:#111;">' + tit + '</strong> ' + pie + '</figcaption></figure>'
# (ancla de texto que ya está en el artículo, cierre tras el que o antes del que va la figura, figura)
PASOS = [
    ('negociación que vas a atender', '</li>', fig('fig1-flujo-de-crm.png', 1010, 'Flujo de CRM en Odoo con la oportunidad de ejemplo marcada', 'Paso 1 · En CRM, abre la oportunidad.', 'El reloj gris de la tarjeta avisa que todavía no tiene ninguna actividad programada. Pantallas de Odoo Enterprise en línea, con datos de ejemplo.')),
]
P = env['blog.post'].sudo()
out = []
for lg in env['res.lang'].sudo().search([]).mapped('code'):
    p = P.with_context(lang=lg).browse(POST)
    p.invalidate_recordset(['content'])
    c = str(p.content or '')
    if PASOS[0][2][:60] in c or 'fig1-' in c:
        out.append(lg + ' ya estaba')
        continue
    n = 0
    falta = []
    for ancla, cierre, f in PASOS:
        i = c.find(ancla)
        j = c.find(cierre, i) if i >= 0 else -1
        if j < 0:
            falta.append(ancla[:14])
            continue
        if cierre == '</p>':
            j = j + 4
        c = c[:j] + f + c[j:]
        n += 1
    if n == len(PASOS):
        p.write({'content': c})
    out.append('%s puestas %s faltan %s largo %s' % (lg, n, ','.join(falta), len(c)))
C.message_post(body='ZZ' + 'CAP ' + ' | '.join(out))
