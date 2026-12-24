"""Materiales y utilidades 3D comunes (jade, oro, luces, cámara, render)."""
import sys, math, random
import bpy
from mathutils import Vector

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
tex = bpy.data.textures.new('Bultos', 'CLOUDS')
tex.noise_scale = 1.4


def piedra(x, y, z, rx, ry, rz, giro=0.0, incl=0.0, mat=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(x, y, z))
    o = bpy.context.active_object
    o.scale = (rx, ry, rz)
    o.rotation_euler = (math.radians(incl), 0, math.radians(giro))
    d = o.modifiers.new('Bultos', 'DISPLACE')
    d.texture = tex
    d.strength = 0.22
    d.texture_coords = 'GLOBAL'
    o.data.materials.append(mat or JADE)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def esfera_z(x, y, z, r):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=(x, y, z))
    o = bpy.context.active_object
    o.data.materials.append(ORO)
    for p in o.data.polygons:
        p.use_smooth = True


def area(nombre, loc, apunta, tam, watts, color):
    d = bpy.data.lights.new(nombre, 'AREA')
    d.size = tam
    d.energy = watts
    d.color = color
    o = bpy.data.objects.new(nombre, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(apunta) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def camara(loc, mira, lente, foco=None, fstop=None):
    cd = bpy.data.cameras.new('Cam')
    cd.lens = lente
    if foco:
        cd.dof.use_dof = True
        cd.dof.focus_distance = foco
        cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new('Cam', cd)
    scene.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam


OUT_RUTA = ['']


def render(W, H, SPP, transparente):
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
    r.film_transparent = transparente
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA' if transparente else 'RGB'
    try:
        scene.view_settings.view_transform = 'AgX'
        scene.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as ex:
        print('vista', ex)
    r.filepath = OUT_RUTA[0]
    bpy.ops.render.render(write_still=True)
    print('LISTO', OUT_RUTA[0])


def mundo(color, fuerza=1.0):
    m = bpy.data.worlds.new('Mundo')
    m.use_nodes = True
    bg = m.node_tree.nodes['Background']
    bg.inputs[0].default_value = (color[0], color[1], color[2], 1)
    bg.inputs[1].default_value = fuerza
    scene.world = m


