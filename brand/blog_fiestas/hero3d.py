"""Portada del blog Felices fiestas: grafica de pilas de piedras de jade que termina en arbol, esferas doradas, pino y luces.
Uso: python3 hero3d.py <salida.png> <ancho> <alto> <muestras>
"""
import sys, math, random
import bpy, bmesh
from mathutils import Vector, Matrix

OUT, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def lin(c):
    out = []
    for v in c:
        v = v / 255.0
        out.append(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def mat_jade():
    m = bpy.data.materials.new('Jade')
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord')
    oi = n.new('ShaderNodeObjectInfo')
    add = n.new('ShaderNodeVectorMath')
    add.operation = 'ADD'
    l.new(tc.outputs['Object'], add.inputs[0])
    l.new(oi.outputs['Random'], add.inputs[1])
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.6, 1.6, 2.6)
    l.new(add.outputs[0], mp.inputs['Vector'])
    no = n.new('ShaderNodeTexNoise')
    no.inputs['Scale'].default_value = 1.5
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
    no2 = n.new('ShaderNodeTexNoise')
    no2.inputs['Scale'].default_value = 1.3
    no2.inputs['Detail'].default_value = 3.0
    l.new(mp.outputs['Vector'], no2.inputs['Vector'])
    mixv = n.new('ShaderNodeMix')
    mixv.data_type = 'VECTOR'
    mixv.inputs[0].default_value = 0.5
    l.new(mp.outputs['Vector'], mixv.inputs[4])
    l.new(no2.outputs[1], mixv.inputs[5])
    vo = n.new('ShaderNodeTexVoronoi')
    vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = 1.0
    l.new(mixv.outputs[1], vo.inputs['Vector'])
    rv = n.new('ShaderNodeValToRGB')
    ev = rv.color_ramp.elements
    ev[0].position, ev[0].color = 0.0, (1, 1, 1, 1)
    ev[1].position, ev[1].color = 0.014, (0, 0, 0, 1)
    l.new(vo.outputs['Distance'], rv.inputs[0])
    no3 = n.new('ShaderNodeTexNoise')
    no3.inputs['Scale'].default_value = 1.1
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
    b.inputs['Roughness'].default_value = 0.12
    b.inputs['Coat Weight'].default_value = 0.8
    b.inputs['Coat Roughness'].default_value = 0.04
    return m


def mat_simple(nombre, color, metal, rug, coat=0.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(color)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rug
    b.inputs['Coat Weight'].default_value = coat
    return m


JADE = mat_jade()
ORO = mat_simple('Oro', (232, 188, 84), 1.0, 0.16)
PISO = mat_simple('Piso', (8, 62, 44), 0.0, 0.72, 0.0)
PINO = mat_simple('Pino', (30, 120, 62), 0.0, 0.45, 0.15)
TALLO = mat_simple('Tallo', (70, 52, 30), 0.0, 0.6)

bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 30, 0))
bpy.context.active_object.data.materials.append(PISO)

tex = bpy.data.textures.new('Bultos', 'CLOUDS')
tex.noise_scale = 1.4


def piedra(x, y, z, rx, ry, rz, giro=0.0, incl=0.0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(x, y, z))
    o = bpy.context.active_object
    o.scale = (rx, ry, rz)
    o.rotation_euler = (math.radians(incl), 0, math.radians(giro))
    d = o.modifiers.new('Bultos', 'DISPLACE')
    d.texture = tex
    d.strength = 0.22
    d.texture_coords = 'GLOBAL'
    o.data.materials.append(JADE)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def esfera(x, y, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=(x, y, r))
    o = bpy.context.active_object
    o.data.materials.append(ORO)
    for p in o.data.polygons:
        p.use_smooth = True


def aguja(bm, base, direccion, largo, radio):
    d = direccion.normalized()
    a = d.orthogonal().normalized()
    b2 = d.cross(a)
    vs = [bm.verts.new(base + a * radio), bm.verts.new(base + b2 * radio), bm.verts.new(base - a * radio), bm.verts.new(base - b2 * radio)]
    punta = bm.verts.new(base + d * largo)
    for i in range(4):
        bm.faces.new((vs[i], vs[(i + 1) % 4], punta))


def rama(x, y, z, giro, largo=1.5, elev=8.0, ramitas=6):
    bm = bmesh.new()
    tallos = [(Vector((0, 0, 0)), Vector((1, 0, 0)), largo)]
    for i in range(ramitas):
        t = 0.18 + 0.66 * i / max(1, ramitas - 1)
        lado = 1 if i % 2 == 0 else -1
        ang = math.radians(38 * lado + random.uniform(-8, 8))
        d = Vector((math.cos(ang), math.sin(ang), random.uniform(0.02, 0.18)))
        tallos.append((Vector((largo * t, 0, 0)), d, largo * random.uniform(0.34, 0.5) * (1.15 - t)))
    bmt = bmesh.new()
    for (o0, d, L) in tallos:
        d = d.normalized()
        k = 0
        s = 0.06
        while s < L:
            base = o0 + d * s
            giro_a = k * 2.39996
            perp = d.orthogonal().normalized()
            perp = Matrix.Rotation(giro_a, 3, d) @ perp
            dir_a = (d * 0.62 + perp * 0.78).normalized()
            aguja(bm, base, dir_a, random.uniform(0.26, 0.38) * (1.0 - 0.45 * s / L), 0.010)
            s += 0.009
            k += 1
        aguja(bmt, o0, d, L, 0.016)
    me = bpy.data.meshes.new('Rama')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('Rama', me)
    scene.collection.objects.link(o)
    o.data.materials.append(PINO)
    mt = bpy.data.meshes.new('TalloM')
    bmt.to_mesh(mt)
    bmt.free()
    ot = bpy.data.objects.new('TalloO', mt)
    scene.collection.objects.link(ot)
    ot.data.materials.append(TALLO)
    for ob in (o, ot):
        ob.location = (x, y, z)
        ob.rotation_euler = (0, math.radians(-elev), math.radians(giro))



def esfera_z(x, y, z, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r, location=(x, y, z))
    o = bpy.context.active_object
    o.data.materials.append(ORO)
    for p in o.data.polygons:
        p.use_smooth = True


def pila(x, y, n, r0, k=0.86, alto=0.36):
    z = 0.0
    r = r0
    for i in range(n):
        rz = r * alto
        piedra(x + random.uniform(-0.06, 0.06) * min(i, 1), y + random.uniform(-0.04, 0.04), z + rz * 0.93,
               r, r * 0.84, rz, random.uniform(-40, 40), random.uniform(-2.5, 2.5))
        z += rz * 1.80
        r *= k
    return z


# grafica que crece: 1, 2, 3 y 4 piedras, y el arbol
pila(-5.75, 0.55, 1, 0.74)
pila(-4.25, 0.45, 2, 0.78)
pila(-2.65, 0.40, 3, 0.82)
pila(-0.95, 0.35, 4, 0.86)
tope = pila(1.55, 0.25, 8, 1.32, 0.84, 0.35)
esfera_z(1.55, 0.25, tope + 0.15, 0.20)
# lado derecho
piedra(3.95, 0.65, 0.27, 0.74, 0.60, 0.30, -14)
piedra(5.45, 0.35, 0.34, 0.92, 0.74, 0.37, 8)
piedra(5.42, 0.40, 0.93, 0.72, 0.60, 0.27, -30, 3)
# esferas
for (x, y, r) in [(-5.1, -1.05, 0.20), (-3.6, -0.85, 0.11), (-1.95, -1.25, 0.16), (-0.1, -1.0, 0.10), (3.15, -1.15, 0.23),
                  (3.85, -0.6, 0.11), (4.7, -1.1, 0.15), (6.3, -0.9, 0.19), (0.6, -2.5, 0.13), (-6.4, -0.6, 0.13)]:
    esfera(x, y, r)
# pino en el piso
rama(-3.75, -0.2, 0.10, 14, 1.6, 9)
rama(-0.35, -0.6, 0.08, 168, 1.3, 6, 3)
rama(3.3, -0.3, 0.10, 28, 1.5, 10)
rama(4.75, -0.5, 0.09, 160, 1.4, 8)
rama(-6.5, -0.9, 0.08, 20, 1.2, 7, 3)
rama(6.9, 0.2, 0.09, 200, 1.4, 8)
# pino en primer plano, fuera de foco
rama(-3.4, -9.4, 0.75, 20, 2.4, 16, 8)
rama(3.5, -9.6, 0.65, 160, 2.3, 14, 8)
rama(-2.8, -10.2, 0.35, -10, 1.9, 20, 6)
rama(2.6, -10.3, 0.3, 190, 1.8, 18, 6)

# fondo
FONDO = mat_simple('Fondo', (3, 30, 22), 0.0, 0.9)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 52, 20))
w = bpy.context.active_object
w.scale = (220, 80, 1)
w.rotation_euler = (math.radians(90), 0, 0)
w.data.materials.append(FONDO)


def mat_luz(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    for nd in list(nt.nodes):
        nt.nodes.remove(nd)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (color[0], color[1], color[2], 1)
    em.inputs['Strength'].default_value = fuerza
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


LUCES = [mat_luz('L1', (1.0, 0.62, 0.16), 3.2), mat_luz('L2', (1.0, 0.72, 0.26), 5.0),
         mat_luz('L3', (1.0, 0.80, 0.42), 2.0), mat_luz('L4', (1.0, 0.66, 0.2), 1.1)]
random.seed(23)
N = 0
while N < 62:
    x = random.uniform(-24, 24)
    z = 1.0 + 15.0 * (random.random() ** 0.75)
    # dos guirnaldas suaves mas luces sueltas
    if N < 34:
        t = N / 33.0
        x = -22 + 44 * t + random.uniform(-0.8, 0.8)
        z = (11.5 if N % 2 == 0 else 6.2) + 2.6 * math.cos(t * math.pi * (3 if N % 2 == 0 else 4)) + random.uniform(-0.6, 0.6)
    y = random.uniform(36, 48)
    grande = random.random() < 0.28
    r = random.uniform(0.55, 1.05) if grande else random.uniform(0.16, 0.42)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=(x, y, z))
    o = bpy.context.active_object
    o.data.materials.append(LUCES[3] if grande else random.choices(LUCES[:3], weights=[4, 3, 2])[0])
    o.visible_shadow = False
    o.visible_diffuse = False
    N += 1

def area(nombre, loc, apunta, tam, watts, color):
    d = bpy.data.lights.new(nombre, 'AREA')
    d.size = tam
    d.energy = watts
    d.color = color
    o = bpy.data.objects.new(nombre, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(apunta) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


area('Clave', (-7, -7, 9), (0, 0, 1.2), 9, 5200, (1.0, 0.96, 0.9))
area('Contra', (6, 7, 8), (1, 0, 1.5), 6, 1500, (1.0, 0.84, 0.55))
area('Cenital', (0, -1, 10), (0, 0, 0.3), 14, 1700, (0.9, 1.0, 0.95))
area('Frente', (0, -12, 2.4), (0.5, 0, 1.6), 10, 900, (1.0, 0.95, 0.86))
area('Halo', (1.5, 30, 6), (1.5, 52, 7), 22, 16000, (0.30, 1.0, 0.62))

mundo = bpy.data.worlds.new('Mundo')
mundo.use_nodes = True
mundo.node_tree.nodes['Background'].inputs[0].default_value = (0.003, 0.012, 0.008, 1)
scene.world = mundo

cd = bpy.data.cameras.new('Cam')
cd.lens = 40
cd.dof.use_dof = True
cd.dof.focus_distance = 14.9
cd.dof.aperture_fstop = 0.13
cd.dof.aperture_blades = 0
cam = bpy.data.objects.new('Cam', cd)
scene.collection.objects.link(cam)
cam.location = (0.2, -14.5, 2.25)
cam.rotation_euler = (Vector((0.2, 0, 2.05)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

r = scene.render
r.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SPP
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.03
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.film_transparent = False
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
try:
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as ex:
    print('vista', ex)
r.filepath = OUT
bpy.ops.render.render(write_still=True)
print('LISTO', OUT)
