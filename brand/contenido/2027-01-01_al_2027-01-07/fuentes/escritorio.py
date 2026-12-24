"""Escritorio de noche para el reel «Pregúntale a tu Odoo» (Blender/Cycles). Tres capas con fondo transparente:
   python3 escritorio.py placa  <salida.png> <ancho> <alto> <muestras>   escritorio + monitor (sin libro, taza ni piedra, pero con sus sombras y reflejos)
   python3 escritorio.py fijos  <salida.png> ...                         libro y taza
   python3 escritorio.py piedra <salida.png> ...                         la piedra de jade (mascota)
"""
import sys, math
sys.path.insert(0, '/home/claude/brand/semana_ene1')
import bpy
from mathutils import Vector
import comun3d as C
from comun3d import scene, lin, mat_simple, JADE, ORO, area, camara, mundo

CAPA, OUT = sys.argv[1], sys.argv[2]
W, H, SPP = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
C.OUT_RUTA[0] = OUT


def caja(nombre, tam, loc, mat, padre=None, bisel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = nombre
    o.scale = tam
    if bisel:
        bpy.ops.object.transform_apply(scale=True)
        m = o.modifiers.new('B', 'BEVEL'); m.width = bisel; m.segments = 3
    o.data.materials.append(mat)
    if padre:
        o.parent = padre
    return o


def suave(o):
    for p in o.data.polygons:
        p.use_smooth = True


GRUPOS = {'placa': [], 'fijos': [], 'piedra': []}

# ---------- escritorio ----------
MESA = mat_simple('Mesa', (4, 28, 21), 0.0, 0.29, 0.3)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.7, 0))
mesa = bpy.context.active_object
mesa.scale = (6, 2.6, 1)                     # termina justo detras del monitor
mesa.data.materials.append(MESA)
GRUPOS['placa'].append(mesa)

# ---------- monitor ----------
NEGRO = mat_simple('Negro', (10, 12, 11), 0.2, 0.32, 0.2)
METAL = mat_simple('Metal', (40, 44, 42), 0.9, 0.3)
PANT = bpy.data.materials.new('Pantalla')
PANT.use_nodes = True
nt = PANT.node_tree
for nd in list(nt.nodes):
    nt.nodes.remove(nd)
em = nt.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value = (0.42, 1.0, 0.74, 1)
em.inputs['Strength'].default_value = 2.1
out = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(em.outputs[0], out.inputs['Surface'])
ZC = 0.085 + 0.394 / 2                        # centro de la pantalla
GRUPOS['placa'].append(caja('Marco', (0.652, 0.022, 0.416), (0, 0.312, ZC), NEGRO, bisel=0.004))
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.3005, ZC))
p = bpy.context.active_object
p.scale = (0.630, 0.394, 1)
p.rotation_euler = (math.radians(90), 0, 0)
p.data.materials.append(PANT)
GRUPOS['placa'].append(p)
GRUPOS['placa'].append(caja('Cuello', (0.05, 0.016, 0.10), (0, 0.325, 0.045), METAL, bisel=0.003))
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.105, depth=0.008, location=(0, 0.30, 0.004))
b = bpy.context.active_object
b.scale = (1, 0.62, 1)
b.data.materials.append(METAL)
suave(b)
GRUPOS['placa'].append(b)

# ---------- libro (bajo la mascota) ----------
TAPA = mat_simple('Tapa', (3, 74, 52), 0.0, 0.42, 0.25)
HOJAS = mat_simple('Hojas', (232, 226, 208), 0.0, 0.8)
eje = bpy.data.objects.new('Libro', None)
scene.collection.objects.link(eje)
LX, LY = -0.058, -1.13
libro = [
    caja('Hojas', (0.094, 0.066, 0.0140), (0.002, 0, 0.0090), HOJAS, eje),
    caja('TapaA', (0.100, 0.070, 0.0022), (0, 0, 0.0171), TAPA, eje, 0.0006),
    caja('TapaB', (0.100, 0.070, 0.0022), (0, 0, 0.0011), TAPA, eje, 0.0006),
    caja('Lomo', (0.0022, 0.070, 0.0182), (-0.0495, 0, 0.0091), TAPA, eje, 0.0006),
    caja('Filete', (0.0050, 0.0702, 0.0005), (0.030, 0, 0.0184), ORO, eje),
]
eje.location = (LX, LY, 0)
eje.rotation_euler = (0, 0, math.radians(-13))
GRUPOS['fijos'] += libro

# ---------- taza ----------
CERAM = mat_simple('Ceramica', (3, 92, 64), 0.0, 0.14, 0.7)
CAFE = mat_simple('Cafe', (26, 14, 8), 0.0, 0.08, 0.5)
TX, TY = 0.066, -1.09
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.0205, depth=0.048, location=(TX, TY, 0.024))
t = bpy.context.active_object; t.data.materials.append(CERAM); suave(t)
mb = t.modifiers.new('B', 'BEVEL'); mb.width = 0.002; mb.segments = 4; mb.limit_method = 'ANGLE'
GRUPOS['fijos'].append(t)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0203, minor_radius=0.0011, major_segments=64, minor_segments=12, location=(TX, TY, 0.048))
a = bpy.context.active_object; a.data.materials.append(ORO); suave(a); GRUPOS['fijos'].append(a)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.0185, depth=0.001, location=(TX, TY, 0.0462))
c = bpy.context.active_object; c.data.materials.append(CAFE); suave(c); GRUPOS['fijos'].append(c)
bpy.ops.mesh.primitive_torus_add(major_radius=0.0125, minor_radius=0.0032, major_segments=48, minor_segments=14, location=(TX + 0.0225, TY, 0.025))
h = bpy.context.active_object; h.rotation_euler = (math.radians(90), 0, 0); h.data.materials.append(CERAM); suave(h); GRUPOS['fijos'].append(h)

# ---------- la mascota: una piedra de jade ----------
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(LX + 0.002, LY, 0.0182 + 0.0262 * 0.95))
s = bpy.context.active_object
s.scale = (0.037, 0.031, 0.0262)
s.rotation_euler = (math.radians(-4), 0, math.radians(6))
d = s.modifiers.new('Bultos', 'DISPLACE')
t2 = bpy.data.textures.new('Bultos2', 'CLOUDS'); t2.noise_scale = 1.6
d.texture = t2; d.strength = 0.16; d.texture_coords = 'LOCAL'
s.data.materials.append(JADE)
suave(s)
GRUPOS['piedra'].append(s)

# ---------- visibilidad por capa: lo que no es de la capa no se ve en camara, pero sigue dando sombra y reflejo ----------
for nombre, objs in GRUPOS.items():
    for o in objs:
        if nombre != CAPA:
            o.visible_camera = False

# ---------- luces ----------
mundo((0.0015, 0.006, 0.004), 1.0)
area('Lampara', (0.95, -1.25, 0.75), (-0.03, -1.1, 0.03), 0.45, 34, (1.0, 0.80, 0.50))
area('Frente', (-0.25, -1.9, 0.35), (-0.05, -1.1, 0.05), 0.6, 9, (1.0, 0.95, 0.88))
area('Contra', (-0.75, 0.0, 0.55), (-0.05, -1.1, 0.05), 0.5, 22, (0.45, 1.0, 0.72))
area('Cenital', (0, -0.8, 1.3), (0, -0.6, 0), 1.6, 10, (0.9, 1.0, 0.95))

camara((0.0, -1.75, 0.102), (0.0, 0.30, 0.102), 50)
C.render(W, H, SPP, True)
