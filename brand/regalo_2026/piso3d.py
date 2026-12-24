"""Franja de piso de la pagina del regalo: piedras de jade, esferas doradas y ramas de pino.
Uso: python3 piso3d.py <salida.png> <ancho> <alto> <muestras>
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


# composicion (x de -7.5 a 7.5)
piedra(-6.6, 0.3, 0.36, 1.05, 0.80, 0.40, 12)
piedra(-5.25, -0.5, 0.24, 0.62, 0.50, 0.27, -20)
esfera(-5.95, -1.15, 0.24)
esfera(-4.55, -0.95, 0.11)
rama(-4.55, 0.25, 0.10, 14, 1.7, 9)
piedra(-3.15, 0.2, 0.40, 1.10, 0.85, 0.44, -8)
esfera(-2.15, -0.85, 0.19)
piedra(-1.45, 0.45, 0.27, 0.78, 0.62, 0.30, 25)
rama(-0.95, -0.35, 0.08, 168, 1.35, 6, 3)
esfera(-0.25, -1.05, 0.10)
piedra(0.75, 0.5, 0.30, 0.86, 0.70, 0.33, -14)
rama(1.35, -0.25, 0.10, 28, 1.6, 10)
piedra(2.95, 0.35, 0.36, 1.00, 0.80, 0.40, 8)
piedra(2.90, 0.40, 1.00, 0.80, 0.66, 0.30, -30, 3)
esfera(1.95, -1.0, 0.14)
esfera(4.15, -0.9, 0.22)
piedra(5.05, 0.25, 0.26, 0.70, 0.56, 0.29, 18)
rama(5.2, -0.45, 0.09, 160, 1.5, 8)
piedra(6.75, 0.45, 0.38, 1.08, 0.82, 0.42, -10)
esfera(6.05, -1.2, 0.11)
esfera(7.35, -1.0, 0.20)
rama(-7.3, -0.6, 0.08, 20, 1.2, 7, 3)


def area(nombre, loc, apunta, tam, watts, color):
    d = bpy.data.lights.new(nombre, 'AREA')
    d.size = tam
    d.energy = watts
    d.color = color
    o = bpy.data.objects.new(nombre, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(apunta) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


area('Clave', (-7, -7, 9), (0, 0, 0.3), 9, 4200, (1.0, 0.96, 0.9))
area('Contra', (5, 7, 8), (0, 0, 0.3), 6, 900, (1.0, 0.84, 0.55))
area('Cenital', (0, -1, 9), (0, 0, 0.3), 14, 1500, (0.9, 1.0, 0.95))
area('Frente', (0, -12, 2.0), (0, 0, 0.4), 10, 700, (1.0, 0.95, 0.86))

mundo = bpy.data.worlds.new('Mundo')
mundo.use_nodes = True
mundo.node_tree.nodes['Background'].inputs[0].default_value = (0.003, 0.012, 0.008, 1)
scene.world = mundo

cd = bpy.data.cameras.new('Cam')
cd.lens = 36
cd.dof.use_dof = True
cd.dof.focus_distance = 14.4
cd.dof.aperture_fstop = 6.3
cam = bpy.data.objects.new('Cam', cd)
scene.collection.objects.link(cam)
cam.location = (0, -14.5, 1.9)
cam.rotation_euler = (Vector((0, 0, 1.2)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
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
