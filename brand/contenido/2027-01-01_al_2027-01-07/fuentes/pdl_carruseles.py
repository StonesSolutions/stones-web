"""Carruseles de PUNTA DE LANZA (blanco y negro) del 2, 4 y 6 de enero de 2027."""
import os, sys
from base import *

AQUI = os.path.dirname(os.path.abspath(__file__))
SBG = 'STONES BUSINESS GROUP'
URL = 'www.stones.mx/blog'


def marco(tema, i, n, cuerpo, ultimo=False):
    col = '#ffffff' if tema == 'n' else '#0a0a0a'
    pie = '<span class="ds">%s</span>' % URL if ultimo else '<span class="ds">Desliza →</span>'
    return '<section class="l %s"><div class="cab">%s<span class="ct">%02d / %02d</span></div>%s<div class="pie"><span>%s</span>%s</div></section>' % (
        tema, logo_pdl(col), i, n, cuerpo, SBG, pie)


def riel(on):
    its = ['2005', '2008', '2014']
    return '<div class="riel">' + '<i></i>'.join('<span class="%s">%s</span>' % ('on' if a == on else '', a) for a in its) + '</div>'


def anio(a, nombre, texto, graf):
    return ('<div style="margin-top:70px"><div class="num" style="font-size:320px">%s</div><div class="nom">%s</div><p class="tx">%s</p></div>'
            '<div class="sp"></div><div>%s</div><div class="sp"></div>%s<div style="height:64px"></div>') % (a, nombre, texto, graf, riel(a))


# ---------- 2 de enero: De TinyERP a Odoo ----------
def car_odoo():
    escala = ('<svg viewBox="0 0 900 210" width="900" height="210" xmlns="http://www.w3.org/2000/svg" font-family="Poppins">'
              '<circle cx="40" cy="105" r="14" fill="#fff"/><circle cx="352" cy="105" r="100" fill="none" stroke="#fff" stroke-width="2"/>'
              '<line x1="74" y1="105" x2="236" y2="105" stroke="#fff" stroke-opacity=".4" stroke-width="1.6" stroke-dasharray="3 9"/>'
              '<g font-size="21" font-weight="500" letter-spacing="6" fill="#9a9a9a"><text x="528" y="88">«TINY»</text><text x="528" y="140" fill="#fff">EMPRESAS GRANDES</text></g>'
              '<circle cx="506" cy="81" r="6" fill="#fff"/><circle cx="506" cy="133" r="6" fill="none" stroke="#fff" stroke-width="1.8"/></svg>')
    L = []
    L.append(('n', '<div class="k" style="margin-top:92px">Dato curioso</div>'
                   '<div class="stk"><div class="r v"><s>TinyERP</s><i>2005</i></div><div class="r v2"><s>OpenERP</s><i>2008</i></div><div class="r o"><b>Odoo</b><i>2014</i></div></div>'
                   '<div class="sp"></div><h2 style="font-size:60px">La historia<br><em>detrás del nombre.</em></h2><div style="height:72px"></div>'))
    L.append(('b', anio('2005', 'TinyERP', 'Fabien Pinckaers empieza a desarrollar el producto. Apunta alto: en 2006 compra un dominio con dedicatoria.',
                        '<div class="url"><span><b>SorrySAP</b>.com</span></div><div class="eti">Dominio comprado en 2006</div>')))
    L.append(('n', anio('2008', 'OpenERP', '«Tiny» no ayudaba a venderle a empresas grandes: ¿por qué pagar millones por un software que se dice pequeño?', escala)))
    L.append(('b', anio('2014', 'Odoo', 'El producto ya no es solo un ERP. La marca necesita espacio para todo lo demás.',
                        '<div class="pills"><span class="s">ERP</span><em>+</em><span>Sitio web</span><span>Comercio electrónico</span><span>Punto de venta</span></div>')))
    L.append(('n', '<div style="margin-top:92px"><div class="k">¿Y qué significa «Odoo»?</div><div class="gde" style="font-size:300px;margin-top:44px">Nada.</div>'
                   '<p class="tx">Oficialmente no tiene significado. Al buscar nombre compraron dos dominios, OpenERP.com y odoo.com, y primero eligieron el otro.</p>'
                   '<p class="fu">Fuente: blog y foro de ayuda de Odoo.</p></div><div class="sp"></div>'
                   '<div class="pil" style="margin-top:0">Lee la edición completa&nbsp;·&nbsp;<b>%s</b></div><div style="height:72px"></div>' % URL))
    return L


# ---------- 4 de enero: Actividades programadas ----------
def car_actividades():
    reloj = '''<svg viewBox="0 0 420 420" width="400" height="400" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="#0a0a0a" stroke-linecap="round">
<circle cx="200" cy="215" r="150" stroke-width="3"/><path d="M200 120 V215 L262 252" stroke-width="5"/>
<g stroke-width="2.4" stroke-opacity=".45"><path d="M200 78v18M200 334v18M63 215h18M319 215h18"/></g>
<circle cx="332" cy="92" r="46" fill="#0a0a0a" stroke="none"/><text x="332" y="108" text-anchor="middle" font-family="Poppins" font-size="46" font-weight="500" fill="#f6f6f4" stroke="none">3</text></svg>'''
    ficha = '''<svg viewBox="0 0 900 330" width="900" height="330" xmlns="http://www.w3.org/2000/svg" font-family="Poppins">
<rect x="1" y="1" width="898" height="328" rx="22" fill="none" stroke="#fff" stroke-opacity=".34" stroke-width="1.6"/>
<g font-size="19" font-weight="500" letter-spacing="4.5" fill="#9a9a9a"><text x="46" y="70">TIPO</text><text x="46" y="170">FECHA LÍMITE</text><text x="46" y="270">ASIGNADA A</text></g>
<g font-size="34" font-weight="300" fill="#fff"><text x="330" y="74">Llamada</text><text x="330" y="174">8 de enero</text><text x="330" y="274">Ventas</text></g>
<g stroke="#fff" stroke-opacity=".22" stroke-width="1.4"><line x1="46" y1="110" x2="854" y2="110"/><line x1="46" y1="210" x2="854" y2="210"/></g>
<rect x="716" y="40" width="138" height="42" rx="21" fill="#fff"/><text x="785" y="68" text-anchor="middle" font-size="18" font-weight="500" letter-spacing="3" fill="#0a0a0a">EJEMPLO</text></svg>'''
    estados = '''<svg viewBox="0 0 900 300" width="900" height="300" xmlns="http://www.w3.org/2000/svg" font-family="Poppins">
<g fill="none" stroke="#0a0a0a" stroke-linecap="round"><circle cx="110" cy="150" r="78" stroke-width="2.6"/><path d="M110 98 V150 L146 172" stroke-width="4"/></g>
<g font-size="30" font-weight="300" fill="#0a0a0a">
<rect x="250" y="34" width="600" height="64" rx="32" fill="#0a0a0a"/><text x="286" y="77" fill="#f6f6f4" font-weight="500">Atrasadas</text>
<rect x="250" y="118" width="600" height="64" rx="32" fill="none" stroke="#0a0a0a" stroke-width="2"/><text x="286" y="161">Para hoy</text>
<rect x="250" y="202" width="600" height="64" rx="32" fill="none" stroke="#0a0a0a" stroke-opacity=".4" stroke-width="2"/><text x="286" y="245" fill="#767676">Futuras</text></g></svg>'''
    cadena = '''<svg viewBox="0 0 900 240" width="900" height="240" xmlns="http://www.w3.org/2000/svg" font-family="Poppins" fill="none">
<g stroke="#fff" stroke-width="2"><line x1="196" y1="100" x2="384" y2="100"/><line x1="516" y1="100" x2="704" y2="100" stroke-dasharray="4 9"/></g>
<circle cx="130" cy="100" r="64" fill="#fff"/><path d="M102 101 l20 20 l38 -42" stroke="#0a0a0a" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="450" cy="100" r="64" stroke="#fff" stroke-width="2.6"/><circle cx="450" cy="100" r="9" fill="#fff"/>
<circle cx="770" cy="100" r="64" stroke="#fff" stroke-opacity=".45" stroke-width="2.2" stroke-dasharray="5 9"/>
<g font-size="19" font-weight="500" letter-spacing="4.5" fill="#9a9a9a" text-anchor="middle"><text x="130" y="214">HECHA</text><text x="450" y="214" fill="#fff">SIGUIENTE</text><text x="770" y="214">LA QUE SIGUE</text></g></svg>'''

    plan = """<svg viewBox="0 0 900 330" width="900" height="330" xmlns="http://www.w3.org/2000/svg" font-family="Poppins">
<line x1="60" y1="52" x2="60" y2="278" stroke="#0a0a0a" stroke-opacity=".35" stroke-width="1.6"/>
<circle cx="60" cy="52" r="13" fill="#0a0a0a"/><circle cx="60" cy="165" r="13" fill="#f6f6f4" stroke="#0a0a0a" stroke-width="2"/><circle cx="60" cy="278" r="13" fill="#f6f6f4" stroke="#0a0a0a" stroke-width="2"/>
<g font-size="19" font-weight="500" letter-spacing="4.5" fill="#767676"><text x="112" y="59">DÍA 0</text><text x="112" y="172">DÍA 3</text><text x="112" y="285">DÍA 7</text></g>
<g font-size="34" font-weight="300" fill="#0a0a0a"><text x="290" y="63">Llamada de bienvenida</text><text x="290" y="176">Enviar propuesta</text><text x="290" y="289">Reunión de seguimiento</text></g>
<rect x="752" y="28" width="138" height="42" rx="21" fill="#0a0a0a"/><text x="821" y="56" text-anchor="middle" font-size="18" font-weight="500" letter-spacing="3" fill="#f6f6f4">EJEMPLO</text></svg>"""

    def paso(n, tit, txt, graf):
        return '<div style="margin-top:70px"><div class="num" style="font-size:230px">%s</div><h2 style="margin-top:30px">%s</h2><p class="tx" style="font-size:36px">%s</p></div><div class="gr">%s</div><div style="height:30px"></div>' % (n, tit, txt, graf)
    L = []
    L.append(('b', '<div class="gr">%s</div><div class="k">Tip Odoo</div><h1 style="font-size:78px">Que ningún seguimiento<br><em>dependa de la memoria.</em></h1><p class="sb">Actividades programadas en Odoo: cuatro pasos y una regla.</p><div style="height:64px"></div>' % reloj))
    L.append(('n', paso('01', 'Programa el<br><em>siguiente paso.</em>', 'En cualquier cotización, factura o tarea: botón <b>Actividades</b>. Eliges tipo, fecha límite y responsable.', ficha)))
    L.append(('b', paso('02', 'Revisa tu día<br><em>en el reloj.</em>', 'El reloj de la barra superior reúne todas tus actividades, de todas las aplicaciones.', estados)))
    L.append(('n', paso('03', 'Al terminar,<br><em>deja la siguiente.</em>', 'Usa <b>«Hecho y programar siguiente»</b>: cierras una actividad y la que sigue queda agendada.', cadena)))
    L.append(('b', paso('04', 'Si el proceso se repite,<br><em>usa un plan.</em>', 'Un <b>plan de actividades</b> programa de una vez toda la secuencia, cada paso con su responsable y su plazo.', plan)))
    L.append(('n', '<div style="margin-top:110px"><div class="k">La regla</div><h1 style="font-size:98px;margin-top:40px">Ningún registro abierto<br><em>sin una actividad siguiente.</em></h1><p class="tx" style="margin-top:44px">La vista de actividades muestra qué registros no tienen nada programado: esos son los que se van a olvidar.</p></div><div class="sp"></div><div class="pil" style="margin-top:0">Lee la edición completa&nbsp;·&nbsp;<b>%s</b></div><div style="height:72px"></div>' % URL))
    return L


# ---------- 6 de enero: Nómina al arrancar el año ----------
def car_nomina():
    cal = ['<svg viewBox="0 0 760 420" width="760" height="420" xmlns="http://www.w3.org/2000/svg">']
    marca = {(0, 4): 1, (1, 1): 2, (2, 5): 2, (3, 0): 1}
    for r in range(4):
        for c in range(7):
            x, y = 6 + c * 108, 6 + r * 104
            m = marca.get((r, c))
            if m == 1:
                cal.append('<rect x="%d" y="%d" width="92" height="88" rx="10" fill="#fff"/>' % (x, y))
            elif m == 2:
                cal.append('<rect x="%d" y="%d" width="92" height="88" rx="10" fill="#8c8c8c"/>' % (x, y))
            else:
                cal.append('<rect x="%d" y="%d" width="92" height="88" rx="10" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="1.5"/>' % (x, y))
    cal.append('</svg>')
    esc = '''<svg viewBox="0 0 900 250" width="900" height="250" xmlns="http://www.w3.org/2000/svg" font-family="Poppins">
<g font-size="20" font-weight="500" letter-spacing="4" fill="#9a9a9a" text-anchor="middle"><text x="110" y="240">2027</text><text x="335" y="240">2028</text><text x="560" y="240">2029</text><text x="785" y="240">2030</text></g>
<rect x="20" y="20" width="180" height="180" rx="8" fill="#fff"/><rect x="245" y="50" width="180" height="150" rx="8" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.8"/><rect x="470" y="80" width="180" height="120" rx="8" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="1.8"/><rect x="695" y="110" width="180" height="90" rx="8" fill="none" stroke="#fff" stroke-opacity=".32" stroke-width="1.8"/>
<g font-size="46" font-weight="300" text-anchor="middle"><text x="110" y="128" fill="#0a0a0a" font-weight="500">46 h</text><text x="335" y="143" fill="#fff">44 h</text><text x="560" y="158" fill="#cfcfcf">42 h</text><text x="785" y="172" fill="#a4a4a4">40 h</text></g></svg>'''

    def dato(k, tit, gde, uni, txt, fu, graf='', tam=250):
        return ('<div style="margin-top:84px"><div class="k">%s</div><h2 style="margin-top:34px">%s</h2><div class="gde" style="font-size:%dpx">%s</div><p class="uni">%s</p>%s</div>'
                '<div class="sp"></div><div class="det"><p class="tx">%s</p><p class="fu">%s</p></div><div style="height:66px"></div>') % (
            k, tit, tam, gde, uni, ('<div style="margin-top:44px">%s</div>' % graf) if graf else '', txt, fu)
    L = []
    L.append(('n', '<div class="gr">%s</div><div class="k">Fiscal y laboral</div><h1 style="font-size:88px">Nómina 2027:<br><em>cuatro cambios<br>con fecha.</em></h1><p class="sb">Qué revisar antes de calcular la primera nómina del año.</p><div style="height:64px"></div>' % ''.join(cal)))
    L.append(('b', dato('01 · Desde el 1 de enero', 'Salario mínimo', '$348.12', 'pesos diarios · 10.5 % más que en 2026', 'En la Zona Libre de la Frontera Norte: <b>$462.91</b>, 5 % más. Revisa a quien gana el mínimo o un mínimo profesional.', 'Fuente: Conasami, Diario Oficial de la Federación del 21 de diciembre de 2026.', '', 262)))
    L.append(('n', dato('02 · Desde el 1 de enero', 'Jornada laboral', '46 h', 'semanales como máximo; antes eran 48', 'Sin reducir el salario. También aplica el registro electrónico de la jornada.', 'Fuente: Ley Federal del Trabajo, decreto publicado el 1 de mayo de 2026.', esc, 250)))
    L.append(('b', dato('03 · Cada enero, hasta 2030', 'Cuotas patronales<br>del IMSS', '8.603<small>%</small>', 'cesantía y vejez, en el rango salarial más alto (4.01 UMA en adelante)', 'En 2026 era 7.513 %. Con un salario mínimo se mantiene en 3.150 %.', 'Fuente: Ley del Seguro Social, reforma publicada el 16 de diciembre de 2020.', '', 250)))
    L.append(('n', dato('04 · Desde el 1 de febrero', 'UMA', '1 feb', 'cambia en febrero, no en enero', 'En enero sigue vigente la de 2026: <b>$117.31</b> diarios. El INEGI publica la nueva en los primeros diez días de enero.', 'Fuente: INEGI.', '', 300)))
    L.append(('b', '<div style="margin-top:84px"><div class="k">Antes de la primera nómina</div><h2 style="margin-top:34px">Lista de revisión</h2><ul class="chk"><li>Salario mínimo y mínimos profesionales</li><li>Horarios y horas extra con tope de 46 h</li><li>Registro electrónico de la jornada</li><li>Tabla de cuotas patronales del IMSS</li><li>UMA nueva con fecha 1 de febrero</li></ul><p class="fu" style="font-size:25px;margin-top:34px">Valida tu caso con tu contador o asesor laboral.</p></div><div class="sp"></div><div class="pil" style="margin-top:0">Lee la edición completa&nbsp;·&nbsp;<b>%s</b></div><div style="height:72px"></div>' % URL))
    return L


def hacer(nombre, laminas):
    carpeta = os.path.join(AQUI, 'pdl', nombre)
    os.makedirs(carpeta, exist_ok=True)
    n = len(laminas)
    html = '<!doctype html><html lang="es"><head><meta charset="utf-8"><style>%s</style></head><body>%s</body></html>' % (
        CSS_PDL, ''.join(marco(t, i + 1, n, c, i == n - 1) for i, (t, c) in enumerate(laminas)))
    hp = os.path.join(carpeta, nombre + '.html')
    open(hp, 'w', encoding='utf-8').write(html)
    rutas = rebana(hp, carpeta, nombre, n)
    hoja(rutas, os.path.join(carpeta, nombre + '_hoja.jpg'), cols=min(n, 3) if n == 6 else n)
    print(nombre, n, 'láminas')


if __name__ == '__main__':
    cuales = sys.argv[1:] or ['odoo', 'actividades', 'nomina']
    if 'odoo' in cuales:
        hacer('2027-01-02_de-tinyerp-a-odoo', car_odoo())
    if 'actividades' in cuales:
        hacer('2027-01-04_actividades-programadas', car_actividades())
    if 'nomina' in cuales:
        hacer('2027-01-06_nomina-2027', car_nomina())
