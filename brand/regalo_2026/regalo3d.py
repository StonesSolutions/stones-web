"""Caja de regalo STONES en 3D (jade pulido con vetas doradas, liston y mono de saten dorado).
Uso: python3 regalo3d.py <carpeta_salida> <ancho> <alto> <muestras> <cuadros separados por coma | all>
"""
import sys, math, os
import bpy, bmesh
from mathutils import Vector

OUT = sys.argv[1]
W, H, SPP = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
SEL = sys.argv[5] if len(sys.argv) > 5 else 'all'
N = 26  # cuadros de la secuencia

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
os.makedirs(OUT, exist_ok=True)


def lin(c):
    """sRGB 0-255 -> lineal"""
    out = []
    for v in c:
        v = v / 255.0
        out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


# ---------------------------------------------------------------- materiales
def mat_jade():
    m = bpy.data.materials.new('Jade')
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.9, 0.9, 0.9)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    # nubes de jade
    no = n.new('ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 1.35
    no.inputs['Detail'].default_value = 9.0
    no.inputs['Roughness'].default_value = 0.64
    no.inputs['Distortion'].default_value = 1.9
    l.new(mp.outputs['Vector'], no.inputs['Vector'])
    rp = n.new('ShaderNodeValToRGB')
    e = rp.color_ramp.elements
    e[0].position, e[0].color = 0.32, lin((1, 30, 21))
    e[1].position, e[1].color = 0.54, lin((3, 80, 56))
    e3 = e.new(0.70); e3.color = lin((10, 118, 84))
    e4 = e.new(0.86); e4.color = lin((70, 170, 130))
    l.new(no.outputs[0], rp.inputs[0])
    # vetas doradas (kintsugi): bordes de un voronoi deformado
    no2 = n.new('ShaderNodeTexNoise')
    no2.inputs['Scale'].default_value = 1.1
    no2.inputs['Detail'].default_value = 3.0
    l.new(mp.outputs['Vector'], no2.inputs['Vector'])
    mixv = n.new('ShaderNodeMix')
    mixv.data_type = 'VECTOR'
    mixv.inputs[0].default_value = 0.55
    l.new(mp.outputs['Vector'], mixv.inputs[4])
    l.new(no2.outputs[1], mixv.inputs[5])
    vo = n.new('ShaderNodeTexVoronoi')
    vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = 0.62
    l.new(mixv.outputs[1], vo.inputs['Vector'])
    rv = n.new('ShaderNodeValToRGB')
    ev = rv.color_ramp.elements
    ev[0].position, ev[0].color = 0.0, (1, 1, 1, 1)
    ev[1].position, ev[1].color = 0.0095, (0, 0, 0, 1)
    l.new(vo.outputs['Distance'], rv.inputs[0])
    no3 = n.new('ShaderNodeTexNoise')
    no3.inputs['Scale'].default_value = 0.8
    no3.inputs['Detail'].default_value = 2.0
    l.new(mp.outputs['Vector'], no3.inputs['Vector'])
    rm = n.new('ShaderNodeValToRGB')
    em = rm.color_ramp.elements
    em[0].position, em[0].color = 0.40, (0, 0, 0, 1)
    em[1].position, em[1].color = 0.50, (1, 1, 1, 1)
    l.new(no3.outputs[0], rm.inputs[0])
    mul = n.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    l.new(rv.outputs[0], mul.inputs[0])
    l.new(rm.outputs[0], mul.inputs[1])
    mc = n.new('ShaderNodeMix')
    mc.data_type = 'RGBA'
    l.new(mul.outputs[0], mc.inputs[0])
    l.new(rp.outputs[0], mc.inputs[6])
    mc.inputs[7].default_value = lin((236, 196, 92))
    l.new(mc.outputs[2], b.inputs['Base Color'])
    l.new(mul.outputs[0], b.inputs['Metallic'])
    b.inputs['Roughness'].default_value = 0.13
    b.inputs['Coat Weight'].default_value = 0.7
    b.inputs['Coat Roughness'].default_value = 0.04
    return m


def mat_oro(nombre='Oro', rug=0.30):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = lin((226, 184, 82))
    b.inputs['Metallic'].default_value = 1.0
    b.inputs['Roughness'].default_value = rug
    # trama fina de saten
    tc = n.new('ShaderNodeTexCoord')
    wv = n.new('ShaderNodeTexWave')
    wv.inputs['Scale'].default_value = 90.0
    wv.inputs['Distortion'].default_value = 0.4
    l.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = n.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.06
    l.new(wv.outputs[1], bp.inputs['Height'])
    l.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def mat_interior():
    m = bpy.data.materials.new('Interior')
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin((244, 208, 112))
    b.inputs['Metallic'].default_value = 0.55
    b.inputs['Roughness'].default_value = 0.42
    b.inputs['Emission Color'].default_value = lin((255, 222, 140))
    b.inputs['Emission Strength'].default_value = 0.0
    return m


JADE, ORO, ORO2, INT = mat_jade(), mat_oro('Oro', 0.38), mat_oro('OroMono', 0.26), mat_interior()


# ---------------------------------------------------------------- geometria
def caja(nombre, dims, loc, abrir, grosor, mat, padre, mat_int=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = nombre
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    quitar = [f for f in bm.faces if (f.normal.z > 0.9 if abrir == 'arriba' else f.normal.z < -0.9)]
    bmesh.ops.delete(bm, geom=quitar, context='FACES')
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.append(mat)
    if mat_int is not None:
        o.data.materials.append(mat_int)
    s = o.modifiers.new('Grosor', 'SOLIDIFY')
    s.thickness = grosor
    s.offset = -1.0
    if mat_int is not None:
        s.material_offset = 1
        s.material_offset_rim = 0
    bv = o.modifiers.new('Bisel', 'BEVEL')
    bv.width = 0.035
    bv.segments = 4
    bv.limit_method = 'ANGLE'
    o.parent = padre
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def placa(nombre, dims, loc, mat, padre):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = nombre
    o.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat)
    bv = o.modifiers.new('Bisel', 'BEVEL')
    bv.width = 0.006
    bv.segments = 2
    o.parent = padre
    return o


def cinta(nombre, pts, medio_ancho, mat, padre, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Cinta: curva 2D (plano XY local) extruida en Z local."""
    cu = bpy.data.curves.new(nombre, 'CURVE')
    cu.dimensions = '2D'
    cu.fill_mode = 'NONE'
    cu.extrude = medio_ancho
    cu.resolution_u = 24
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = (p[0], p[1], 0)
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(nombre, cu)
    scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.location = loc
    o.rotation_euler = rot
    s = o.modifiers.new('Grosor', 'SOLIDIFY')
    s.thickness = 0.022
    o.parent = padre
    return o


raiz = bpy.data.objects.new('Regalo', None)
scene.collection.objects.link(raiz)
tapa = bpy.data.objects.new('Tapa', None)
scene.collection.objects.link(tapa)
tapa.parent = raiz

A, ALTO = 2.0, 1.44           # caja
AT, HT = 2.17, 0.42           # tapa
ZT = ALTO - 0.27 + HT / 2     # centro de la tapa cerrada
AN = 0.40                     # ancho del liston
e = 0.009

cuerpo = caja('Cuerpo', (A, A, ALTO), (0, 0, ALTO / 2), 'arriba', 0.07, JADE, raiz, INT)
for i, (dx, dy) in enumerate([(0, -1), (0, 1), (-1, 0), (1, 0)]):
    dims = (AN, 2 * e, ALTO - 0.02) if dx == 0 else (2 * e, AN, ALTO - 0.02)
    placa('ListonC%d' % i, dims, (dx * (A / 2 + e), dy * (A / 2 + e), ALTO / 2), ORO, raiz)

tapa_o = caja('TapaCaja', (AT, AT, HT), (0, 0, 0), 'abajo', 0.06, JADE, tapa)
for i, (dx, dy) in enumerate([(0, -1), (0, 1), (-1, 0), (1, 0)]):
    dims = (AN, 2 * e, HT + 1.6 * e) if dx == 0 else (2 * e, AN, HT + 1.6 * e)
    placa('ListonT%d' % i, dims, (dx * (AT / 2 + e), dy * (AT / 2 + e), 0.8 * e), ORO, tapa)
placa('ListonTX', (AT + 0.4 * e, AN, 2 * e), (0, 0, HT / 2 + 0.6 * e), ORO, tapa)
placa('ListonTY', (AN, AT + 0.4 * e, 2 * e), (0, 0, HT / 2 + 0.6 * e), ORO, tapa)

# mono: dos lazos grandes, dos chicos, dos caidas y el nudo
zt = HT / 2 + 2 * e
lazo = [(0.0, 0.06), (0.52, 0.66), (1.02, 0.46), (0.92, 0.10), (0.0, 0.0)]
lazo2 = [(0.0, 0.05), (0.40, 0.50), (0.78, 0.36), (0.70, 0.08), (0.0, 0.0)]
caida = [(0.0, 0.05), (0.50, 0.12), (0.98, 0.03), (1.13, -0.20)]
R90 = math.radians(90)
cinta('LazoD', lazo, 0.19, ORO2, tapa, (0, 0, zt), (R90, 0, 0))
cinta('LazoI', lazo, 0.19, ORO2, tapa, (0, 0, zt), (R90, 0, math.radians(180)))
cinta('LazoF', lazo2, 0.15, ORO2, tapa, (0, 0, zt), (R90, 0, math.radians(62)))
cinta('LazoA', lazo2, 0.15, ORO2, tapa, (0, 0, zt), (R90, 0, math.radians(-118)))
cinta('CaidaF', caida, 0.16, ORO2, tapa, (0, 0, zt), (R90, 0, math.radians(-90)))
cinta('CaidaA', caida, 0.16, ORO2, tapa, (0, 0, zt), (R90, 0, math.radians(118)))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, zt + 0.13))
nudo = bpy.context.active_object
nudo.scale = (0.30, 0.44, 0.27)
bpy.ops.object.transform_apply(scale=True)
nudo.data.materials.append(ORO2)
bn = nudo.modifiers.new('Bisel', 'BEVEL')
bn.width = 0.09
bn.segments = 5
nudo.parent = tapa
for p in nudo.data.polygons:
    p.use_smooth = True

# ---------------------------------------------------------------- luces y camara
def area(nombre, loc, apunta, tam, watts, color):
    d = bpy.data.lights.new(nombre, 'AREA')
    d.size = tam
    d.energy = watts
    d.color = color
    o = bpy.data.objects.new(nombre, d)
    scene.collection.objects.link(o)
    o.location = loc
    v = Vector(apunta) - Vector(loc)
    o.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler()
    return o


OBJ = (0, 0, 1.74)
area('Clave', (-4.5, -6.5, 8.0), OBJ, 6.0, 1500, (1.0, 0.96, 0.90))
area('Relleno', (6.5, -4.0, 2.5), OBJ, 8.0, 420, (0.86, 1.0, 0.93))
area('Contra', (3.0, 6.5, 6.0), OBJ, 4.5, 1300, (1.0, 0.84, 0.55))
area('Cenital', (0.0, -1.0, 9.5), OBJ, 5.0, 520, (1.0, 0.98, 0.94))
area('Frente', (0.0, -9.0, 1.2), OBJ, 5.0, 300, (1.0, 0.95, 0.85))
area('Piso', (0.0, -6.0, -4.5), (0, 0, 0.6), 12.0, 520, (0.80, 1.0, 0.88))

ld = bpy.data.lights.new('Dentro', 'POINT')
ld.color = (1.0, 0.82, 0.45)
ld.shadow_soft_size = 0.30
ld.energy = 0.0
luz = bpy.data.objects.new('Dentro', ld)
scene.collection.objects.link(luz)
luz.location = (0, 0, 0.30)
luz.parent = raiz

mundo = bpy.data.worlds.new('Mundo')
mundo.use_nodes = True
mundo.node_tree.nodes['Background'].inputs[0].default_value = (0.010, 0.030, 0.022, 1)
mundo.node_tree.nodes['Background'].inputs[1].default_value = 1.0
scene.world = mundo

cd = bpy.data.cameras.new('Cam')
cd.lens = 93
cam = bpy.data.objects.new('Cam', cd)
scene.collection.objects.link(cam)
ELEV, DIST = math.radians(22), 13.5
cam.location = (OBJ[0], OBJ[1] - DIST * math.cos(ELEV), OBJ[2] + DIST * math.sin(ELEV))
cam.rotation_euler = (Vector(OBJ) - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

# ---------------------------------------------------------------- render
r = scene.render
r.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SPP
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.glossy_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
r.threads_mode = 'FIXED'
r.threads = 2
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.film_transparent = True
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex:
    print('vista', ex)


def suave(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def rebote(t):
    t = max(0.0, min(1.0, t))
    c1 = 1.55
    c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2


def pose(f):
    u = f / (N - 1.0)
    # anticipacion: se aplasta un poco y brinca
    a = math.sin(min(1.0, u / 0.16) * math.pi)
    raiz.scale = (1 + 0.035 * a, 1 + 0.035 * a, 1 - 0.05 * a)
    raiz.rotation_euler = (0, 0, math.radians(40 - 24 * suave(u)))
    t = (u - 0.12) / 0.56
    ab = rebote(t) if t > 0 else 0.0
    sv = suave(t)
    flota = 0.05 * math.sin((u - 0.68) / 0.32 * math.pi * 2) if u > 0.68 else 0.0
    tapa.location = (0.10 * sv, 0.62 * sv, ZT + 1.20 * ab + flota)
    tapa.rotation_euler = (math.radians(17 * sv), math.radians(-7 * sv), math.radians(-14 * sv))
    ld.energy = 42.0 * sv
    INT.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.22 * sv


frames = range(N) if SEL == 'all' else [int(x) for x in SEL.split(',')]
for f in frames:
    pose(f)
    r.filepath = os.path.join(OUT, 'c_%02d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('CUADRO', f, flush=True)
