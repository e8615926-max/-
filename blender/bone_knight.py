# Bone Knight — procedural Blender model after the reference art.
# Run in Blender: open the Scripting tab, open this file, press Run Script (builds the scene).
# Or from a shell: python3 bone_knight.py [out.png] [out.glb]   (needs `pip install bpy`)
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
OUT = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith('.png') else os.path.join(os.getcwd(), 'bone_knight.png')
GLB = sys.argv[2] if len(sys.argv) > 2 else None

# ---------- materials ----------
def mat(name, col, rough=.5, metal=0., bump=0., bscale=40., sss=0., emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 4
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 8
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        # grime: darken crevices with noise
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (*col, 1); mix.inputs['B'].default_value = (col[0] * .55, col[1] * .5, col[2] * .42, 1)
        n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 6; cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .55; cr.color_ramp.elements[1].position = .8
        nt.links.new(n2.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m
def wood_mat():
    m = bpy.data.materials.new('planks'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8
    tc = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'X'; w.inputs['Scale'].default_value = 1.6; w.inputs['Distortion'].default_value = 1.5; w.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.012, .01, .009, 1); cr.color_ramp.elements[1].color = (.05, .045, .04, 1)
    nt.links.new(w.outputs['Fac'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; nt.links.new(w.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
BONE = mat('bone', (.6, .54, .42), .45, 0, .12, 30)
BONE2 = mat('bone2', (.44, .39, .3), .6, 0, .2, 50)
VOID = mat('void', (.005, .004, .004), 1)
CLOTH_D = mat('hood', (.06, .05, .05), .95, 0, .25, 120)
CRIMSON = mat('crimson', (.16, .012, .016), .85, 0, .3, 90)
CREAM = mat('tabard', (.5, .4, .26), .9, 0, .25, 110)
IRON = mat('iron', (.05, .05, .055), .4, .9, .08, 60)
LEATH = mat('leather', (.06, .04, .03), .65, 0, .2, 80)
FUR = mat('fur', (.03, .028, .026), 1, 0, 1.2, 300)
ORANGE = mat('band', (.8, .35, .05), .4, .6)
ROPE = mat('rope', (.08, .07, .06), .9, 0, .5, 200)
WOOD = wood_mat()

# ---------- helpers ----------
def smooth(o, sub=2, bevel=0):
    bpy.context.view_layer.objects.active = o
    for p in o.data.polygons: p.use_smooth = True
    if bevel: md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 2
    if sub: md = o.modifiers.new('sub', 'SUBSURF'); md.levels = sub; md.render_levels = sub
    return o
def put(o, m): o.data.materials.append(m); return o
def ell(loc, scl, m, seg=24, sub=1, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=loc, rotation=rot); o = bpy.context.object; o.scale = scl; put(o, m); return smooth(o, sub)
def cyl(a, b, r1, r2, m, v=24, sub=1, cap=True):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=d.length, location=(a + b) / 2, end_fill_type='NGON' if cap else 'NOTHING')
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); put(o, m); return smooth(o, sub)
def cone(base, tip, r, m, v=8): return cyl(base, tip, r, 0.0005, m, v, 0)
def torus(loc, R, r, m, rot=(0, 0, 0), scl=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=10); o = bpy.context.object; o.scale = scl; put(o, m); return smooth(o, 0)
def box(loc, size, m, rot=(0, 0, 0), bev=.004):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot); o = bpy.context.object; o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); put(o, m); bpy.ops.object.transform_apply(scale=True); return smooth(o, 0, bev)
def displace(o, strength, scale, kind='CLOUDS', axis=None):
    t = bpy.data.textures.new('t', kind); 
    if kind == 'CLOUDS': t.noise_scale = scale
    elif kind == 'WOOD': t.wood_type = 'BANDS'; t.noise_basis_2 = 'SIN'; t.noise_scale = scale
    md = o.modifiers.new('disp', 'DISPLACE'); md.texture = t; md.strength = strength
    if axis: md.direction = axis
    return o

# ---------- legs: greaves, knees with spikes, sabatons ----------
for sd in (-1, 1):
    x = sd * .13
    cyl((x, 0, .98), (x * 1.05, 0, .58), .085, .07, BONE)                      # cuisse
    ell((x * 1.05, -.03, .54), (.075, .075, .07), BONE)                         # knee cop
    ell((x * 1.15, -.05, .54), (.06, .03, .055), BONE2)                          # side wing
    cone((x * 1.05, -.08, .55), (x * 1.05, -.16, .58), .022, BONE2)
    g = cyl((x * 1.07, -.01, .5), (x * 1.08, 0, .1), .078, .062, BONE)          # greave
    for k in range(4): cone((x * 1.07 + sd * .065, .03, .45 - k * .08), (x * 1.07 + sd * .1, .05, .44 - k * .08), .012, IRON, 5)
    torus((x * 1.08, 0, .14), .07, .012, BONE2, scl=(1, 1.1, 1))
    ell((x * 1.08, -.07, .05), (.07, .14, .055), BONE)                            # sabaton
    for k in range(3): torus((x * 1.08, -.06 - k * .04, .06), .06 - k * .008, .006, BONE2, rot=(math.radians(70), 0, 0))

# ---------- torso: cuirass, faulds ----------
ell((0, 0, 1.36), (.215, .15, .25), BONE, 32, 2)
ell((0, -.03, 1.42), (.17, .12, .14), BONE2)                                    # breast ridge
for i in range(5): torus((0, 0, 1.13 - i * .035), .19 + i * .006, .012, BONE, scl=(1, .78, 1))
torus((0, 0, 1.06), .205, .028, LEATH, scl=(1, .78, 1))                         # belt
box((0, -.165, 1.06), (.07, .02, .05), IRON)
# cream tabard skirt with pleats
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.29, radius2=.2, depth=.62, location=(0, 0, .74), end_fill_type='NOTHING'); sk = bpy.context.object; put(sk, CREAM)
bm = bmesh.new(); bm.from_mesh(sk.data)
for v in bm.verts:
    a = math.atan2(v.co.y, v.co.x); k = (.31 - v.co.z) / .62  # deeper pleats toward hem
    r = 1 + .06 * math.sin(a * 18) * (.4 + k) + random.uniform(-.01, .01)
    v.co.x *= r; v.co.y *= r
    if v.co.z < 0: v.co.z += random.uniform(-.03, .03) + .03 * math.sin(a * 7)
bm.to_mesh(sk.data); bm.free(); smooth(sk, 1); sk.modifiers.new('sol', 'SOLIDIFY').thickness = .008
# red sash hanging at the front
for i, (x, ln) in enumerate([(-.04, .26), (.03, .2)]):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, -.2, 1.0 - ln / 2)); p = bpy.context.object; p.scale = (.045, 1, ln / 2); p.rotation_euler = (math.radians(90), 0, 0); put(p, CRIMSON)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    md = p.modifiers.new('s', 'SUBSURF'); md.levels = 3; md.subdivision_type = 'SIMPLE'; displace(p, .02, .08); p.modifiers.new('sol', 'SOLIDIFY').thickness = .004
# rope coils at the belt
for k in range(4): torus((.1 + k * .006, -.19, .92 - k * .01), .07 - k * .004, .006, ROPE, rot=(math.radians(80), math.radians(10 * k), 0), scl=(1, 1.5, 1))
for k in range(3): cyl((.07 + k * .02, -.2, .86), (.06 + k * .03, -.21, .62 - k * .05), .006, .006, ROPE, 6, 0)

# ---------- crimson tattered cape behind ----------
bpy.ops.mesh.primitive_grid_add(x_subdivisions=28, y_subdivisions=40, size=1, location=(0, 0, 0)); cp = bpy.context.object; put(cp, CRIMSON)
bm = bmesh.new(); bm.from_mesh(cp.data)
for v in bm.verts:
    u, w = v.co.x + .5, v.co.y + .5   # u across, w down(0 top)->1
    x = (u - .5) * (.5 + .35 * w); z = 1.6 - (1 - w) * 0 - w * 1.4; z = 1.58 - (1 - v.co.y - .5) * 1.4
    y = .19 + .05 * math.sin(u * 22) * (.3 + (1 - (v.co.y + .5))) + .12 * (1 - (v.co.y + .5))
    v.co = Vector((x, y, z))
rm = [v for v in bm.verts if v.co.z < .32 + .18 * abs(math.sin(v.co.x * 23)) + random.uniform(0, .12)]
bmesh.ops.delete(bm, geom=rm, context='VERTS'); bm.to_mesh(cp.data); bm.free()
smooth(cp, 1); cp.modifiers.new('sol', 'SOLIDIFY').thickness = .006

# ---------- shoulders: layered pauldrons; spiked on the right, fur on the left ----------
def pauldron(sd, spikes):
    x = sd * .27
    for i in range(4):
        o = ell((x + sd * i * .025, 0, 1.56 - i * .06), (.13 - i * .006, .13, .07), BONE, 24, 1, rot=(0, sd * math.radians(25 + i * 8), 0))
    if spikes:
        for k in range(5): cone((x + sd * (.06 + k * .01), .02, 1.6 - k * .05), (x + sd * (.22 + k * .02), .04, 1.66 - k * .05), .025, BONE2, 6)
pauldron(-1, True)   # character's right (viewer's left)
pauldron(1, False)
# black fur mantle over the left shoulder and around the neck
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(.2, .02, 1.6)); fr = bpy.context.object; fr.scale = (.2, .16, .1); put(fr, FUR); smooth(fr, 1); displace(fr, .06, .05)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(.05, .06, 1.63)); fr2 = bpy.context.object; fr2.scale = (.2, .14, .07); put(fr2, FUR); smooth(fr2, 1); displace(fr2, .05, .04)
for k in range(40):  # tufts
    a = random.uniform(-.2, 3.4); px, py = .2 + math.cos(a) * .17, .02 + math.sin(a) * .13
    cone((px, py, 1.62), (px * 1.15, py * 1.1, 1.62 + random.uniform(-.06, .03)), .018, FUR, 5)
# chest roundels and strap
for (x, z) in [(-.12, 1.5), (.12, 1.4)]: torus((x, -.155, z), .035, .01, IRON, rot=(math.radians(90), 0, 0)); ell((x, -.16, z), (.028, .01, .028), ORANGE if x < 0 else BONE2)
cyl((-.18, -.14, 1.56), (.18, -.14, 1.28), .01, .01, LEATH, 8, 0)

# ---------- arms ----------
def arm(sd, hand_to):
    sh = Vector((sd * .3, 0, 1.5)); el = Vector((sd * .34, -.02, 1.2)); hd = Vector(hand_to)
    cyl(sh, el, .065, .058, BONE); ell(el, (.06, .06, .06), BONE2)
    cone(el + Vector((0, .05, 0)), el + Vector((0, .12, -.02)), .02, IRON, 5)
    cyl(el, hd, .055, .048, BONE)
    for k in range(3): cone(el.lerp(hd, .3 + k * .2) + Vector((sd * .05, 0, 0)), el.lerp(hd, .3 + k * .2) + Vector((sd * .09, .01, .01)), .012, IRON, 5)
    ell(hd, (.055, .05, .06), IRON)                                    # gauntlet
    return hd
hr = arm(-1, (-.36, -.12, .96))
hl = arm(1, (.38, -.1, 1.04))
cyl((.38, -.1, 1.1), (.38, -.1, 1.0), .06, .06, CRIMSON, 16, 1)          # red wrist wrap

# ---------- head: hood, skull mask, spiked crown ----------
cyl((0, 0, 1.6), (0, .01, 1.75), .1, .08, CLOTH_D, 20)                   # cowl/neck
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, location=(0, -.01, 1.84)); sk_ = bpy.context.object; sk_.scale = (.1, .115, .125); put(sk_, BONE)
bpy.ops.object.transform_apply(scale=True)
for sd in (-1, 1):  # eye sockets
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=(sd * .043, -.11, 1.862)); c = bpy.context.object; c.scale = (.036, .06, .034)
    md = sk_.modifiers.new('b', 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; c.hide_render = True; c.hide_viewport = True
bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=.018, depth=.08, location=(0, -.115, 1.815), rotation=(math.radians(90), 0, math.radians(180))); nc = bpy.context.object
md = sk_.modifiers.new('b2', 'BOOLEAN'); md.object = nc; md.operation = 'DIFFERENCE'; nc.hide_render = True; nc.hide_viewport = True
smooth(sk_, 1)
ell((0, -.03, 1.86), (.085, .075, .085), VOID)                               # darkness inside the sockets
ell((0, -.05, 1.75), (.07, .07, .045), BONE)                              # jaw
for i in range(-4, 5):
    for z in (1.775, 1.752): box((i * .014, -.115 + abs(i) * .004, z), (.011, .012, .018), BONE2)
for sd in (-1, 1): ell((sd * .075, -.075, 1.81), (.03, .025, .02), BONE)  # cheekbones
torus((0, -.01, 1.91), .1, .012, BONE2, rot=(math.radians(8), 0, 0), scl=(1, 1.15, 1))
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(0, .01, 1.9)); dome = bpy.context.object; dome.scale = (.112, .125, .1); put(dome, BONE); smooth(dome, 1)
for k in range(11):  # crown of spikes fanning behind
    a = math.radians(-75 + k * 15); ln = .14 + (1 - abs(k - 5) / 5) * .1
    base = Vector((math.sin(a) * .1, .02 + .02 * math.cos(a), 1.9 + math.cos(a) * .08)); d = Vector((math.sin(a), .35, math.cos(a))).normalized()
    cone(base, base + d * ln, .016, BONE if k % 2 else IRON, 6)
for k in range(5): cone((-.04 + k * .02, -.11, 1.95), (-.05 + k * .025, -.13, 2.0 + (2 - abs(k - 2)) * .02), .008, BONE2, 5)
for k in range(3): cyl((-.03 + k * .03, -.12, 1.97), (-.03 + k * .03, -.12, 1.94), .004, .004, VOID, 6, 0)  # rivet holes look

# ---------- flail in the right hand ----------
fa = Vector(hr) + Vector((0, 0, .06)); fb = fa + Vector((.12, -.05, -.42))
cyl(fa + Vector((-.03, .01, .1)), fb, .018, .016, LEATH, 10)
for k in range(5): torus(fa.lerp(fb, .2 + k * .15), .021, .004, IRON, rot=(math.radians(20), math.radians(15), 0))
cyl(fb, fb + (fb - fa).normalized() * .05, .025, .02, IRON, 10)
p = fb + Vector((0, 0, -.06)); prev = p
for k in range(9):
    q = p + Vector((math.sin(k) * .004, 0, -k * .035)); torus(q, .015, .004, IRON, rot=(0, (k % 2) * math.pi / 2, 0), scl=(1, 1, 1.6))
ball = p + Vector((0, 0, -.36)); ell(ball, (.055, .055, .055), IRON, 24, 1)
for k in range(18):
    d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized(); cone(ball + d * .045, ball + d * .11, .013, IRON, 6)

# ---------- round spiked plank shield on the left arm ----------
sh = Vector((.5, -.12, 1.08)); rot = (math.radians(90), 0, math.radians(-25))
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.36, depth=.03, location=sh, rotation=rot); s = bpy.context.object; put(s, WOOD); smooth(s, 0, .005)
torus(sh, .36, .025, BONE, rot=rot)
M3 = Matrix.Rotation(math.radians(-25), 3, 'Z') @ Matrix.Rotation(math.radians(90), 3, 'X')
for k in range(12):
    a = k / 12 * math.tau; dv = M3 @ Vector((math.cos(a), math.sin(a), 0)); cone(sh + dv * .38, sh + dv * .47, .018, BONE if k % 2 else IRON, 6)
for k in range(10):
    a = k / 10 * math.tau + .3; dv = M3 @ Vector((math.cos(a), math.sin(a), 0)); nrm = M3 @ Vector((0, 0, -1)); ell(sh + dv * .32 + nrm * .02, (.012, .012, .012), IRON, 8, 0)

# ---------- sword in a black scabbard at the hip ----------
sa = Vector((.1, -.21, 1.08)); sb = Vector((.14, -.24, .3))
cyl(sa, sb, .03, .024, LEATH, 16)
cyl(sa.lerp(sb, .62), sa.lerp(sb, .64), .033, .033, ORANGE, 16, 0); cyl(sa.lerp(sb, .66), sa.lerp(sb, .665), .033, .033, ORANGE, 16, 0)
cyl(sa + Vector((0, 0, .02)), sa + Vector((-.005, .003, .18)), .016, .016, CLOTH_D, 10)
box(sa + Vector((0, 0, .015)), (.14, .03, .02), IRON); ell(sa + Vector((-.006, .004, .2)), (.025, .025, .03), BONE2)
torus(sa.lerp(sb, .2), .036, .006, ORANGE, rot=(math.radians(85), 0, 0))

# ---------- stage ----------
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True; world.node_tree.nodes['Background'].inputs['Color'].default_value = (.92, .9, .87, 1); world.node_tree.nodes['Background'].inputs['Strength'].default_value = .35
def light(loc, energy, size, col=(1, 1, 1)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = col
    d = Vector((0, 0, 1.1)) - Vector(loc); l.rotation_mode = 'QUATERNION'; l.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d.normalized())
light((-2.2, -2.6, 3), 260, 2.5, (1, .95, .88)); light((2.5, -1.5, 1.8), 90, 2, (.85, .9, 1)); light((0, 2.5, 2.8), 300, 1.5, (1, .85, .8))
bpy.ops.mesh.primitive_plane_add(size=20); fl = bpy.context.object; put(fl, mat('floor', (.8, .78, .74), .9)); fl.is_shadow_catcher = False
bpy.ops.object.camera_add(location=(.9, -4.6, 1.25)); cam = bpy.context.object; sc.camera = cam; cam.data.lens = 58
d = Vector((0.03, 0, 1.0)) - cam.location; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(d.normalized()) 
cam.rotation_mode = 'XYZ'; e = cam.rotation_euler; e.y = 0; cam.rotation_euler = e
r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SAMPLES', 64)); sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y = 720, 1100; r.filepath = OUT; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
if os.environ.get('BLEND'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['BLEND']); print('BLEND', os.environ['BLEND'])
if not os.environ.get('NORENDER'): bpy.ops.render.render(write_still=True); print('RENDERED', OUT)
if GLB:
    fl.select_set(False); bpy.ops.export_scene.gltf(filepath=GLB, export_format='GLB', export_apply=True, use_selection=False); print('GLB', GLB)
