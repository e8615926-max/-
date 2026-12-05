# Bone Knight v2 — dark-fantasy concept rebuild: layered bone plates with crisp bevelled edges, sculpted skull,
# fan crest, fur via hair particles, planked shield, flail with real links, PBR shader materials.
# Blender 5.x.  Run inside Blender (Scripting tab > Run Script) or headless:
#   python3 bone_knight_v2.py [out.png] [--views] [--blend out.blend] [--samples N]
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, Quaternion
random.seed(11)
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = next((a for a in A if a.endswith('.png')), os.path.join(os.getcwd(), 'bone_knight_v2.png'))
VIEWS = '--views' in A
BLEND = A[A.index('--blend') + 1] if '--blend' in A else None
SAMPLES = int(A[A.index('--samples') + 1]) if '--samples' in A else 64
GAME = A[A.index('--game-glb') + 1] if '--game-glb' in A else None   # export a rig-ready, decimated glb for the browser game
PART = ['torso']   # body segment each new object is attached to in the game
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
TAU, PI = math.tau, math.pi

# ======================= materials =======================
def sock(node, ident, out=False):
    for s in (node.outputs if out else node.inputs):
        if s.identifier == ident: return s
    raise KeyError(ident)
def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, nt.nodes['Principled BSDF']
def mix_rgb(nt, a, b, fac):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MIX'
    for s, v in (('A_Color', a), ('B_Color', b)):
        if isinstance(v, tuple): sock(n, s).default_value = (*v, 1)
        else: nt.links.new(v, sock(n, s))
    if isinstance(fac, float): sock(n, 'Factor_Float').default_value = fac
    else: nt.links.new(fac, sock(n, 'Factor_Float'))
    return sock(n, 'Result_Color', True)
def ramp(nt, src, p0, p1):
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = p0; r.color_ramp.elements[1].position = p1; nt.links.new(src, r.inputs['Fac']); return r.outputs['Color']
def noise(nt, scale, detail=6, rough=.55, coord=None):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    if coord is not None: nt.links.new(coord, n.inputs['Vector'])
    return n.outputs['Fac']
def bump(nt, height, strength, dist=.01, normal=None):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist; nt.links.new(height, b.inputs['Height'])
    if normal is not None: nt.links.new(normal, b.inputs['Normal'])
    return b.outputs['Normal']
def ao(nt, dist=.06):
    n = nt.nodes.new('ShaderNodeAmbientOcclusion'); n.inputs['Distance'].default_value = dist; n.samples = 8; return sock(n, 'AO', True)
def pointy(nt): return nt.nodes.new('ShaderNodeNewGeometry').outputs['Pointiness']

GRIME = (.0137, .0103, .0070)   # #1f1a14 in linear
def bone_mat(name, base, dark=GRIME, stain=.25):
    """aged ivory: multi-scale stains, AO + pointiness cavity grime (#1f1a14), hairline cracks, pale worn edges, layered bump"""
    m, nt, b = new_mat(name)
    st1 = (base[0] * .62, base[1] * .52, base[2] * .38); st2 = (base[0] * .45, base[1] * .36, base[2] * .25)
    col = mix_rgb(nt, base, st1, ramp(nt, noise(nt, 2.2, 6, .5), .42, .78))                 # broad discolouration
    col = mix_rgb(nt, col, st2, ramp(nt, noise(nt, 7, 8, .6), .55, .82))                    # medium blotches
    col = mix_rgb(nt, col, st1, ramp(nt, noise(nt, 28, 10, .7), .58, .75))                  # fine speckle / pitting
    col = mix_rgb(nt, col, (min(1, base[0] * 1.15), min(1, base[1] * 1.14), min(1, base[2] * 1.1)), ramp(nt, pointy(nt), .53, .6))  # worn edges
    col = mix_rgb(nt, dark, col, ramp(nt, pointy(nt), .43, .5))                              # concave cavities
    col = mix_rgb(nt, dark, col, ramp(nt, ao(nt, .08), .35, 1.))                             # AO crevice grime
    v1 = nt.nodes.new('ShaderNodeTexVoronoi'); v1.feature = 'DISTANCE_TO_EDGE'; v1.inputs['Scale'].default_value = 7
    v2 = nt.nodes.new('ShaderNodeTexVoronoi'); v2.feature = 'DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value = 23
    c1 = ramp(nt, v1.outputs['Distance'], 0, .006); c2 = ramp(nt, v2.outputs['Distance'], 0, .01)
    col = mix_rgb(nt, mix_rgb(nt, dark, col, .3), col, c1)                                   # hairline cracks
    col = mix_rgb(nt, mix_rgb(nt, dark, col, .75), col, c2)
    nt.links.new(col, b.inputs['Base Color'])
    nb = bump(nt, noise(nt, 25, 8), .18, .008)
    nb = bump(nt, noise(nt, 110, 12), .16, .003, nb)
    nb = bump(nt, c1, .35, .003, nb); nb = bump(nt, c2, .15, .002, nb)
    nt.links.new(nb, b.inputs['Normal'])
    r = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(noise(nt, 12), r.inputs['Value']); r.inputs['To Min'].default_value = .45; r.inputs['To Max'].default_value = .85
    nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    return m
def metal_mat(name, base, edge, rough=.42, metal=1.):
    m, nt, b = new_mat(name); b.inputs['Metallic'].default_value = metal
    e = ramp(nt, pointy(nt), .51, .57)
    col = mix_rgb(nt, base, edge, e); col = mix_rgb(nt, (base[0] * .3, base[1] * .3, base[2] * .3), col, ramp(nt, ao(nt, .04), .2, 1))
    nt.links.new(col, b.inputs['Base Color'])
    r = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(noise(nt, 30, 8), r.inputs['Value']); r.inputs['To Min'].default_value = rough - .15; r.inputs['To Max'].default_value = rough + .2
    nt.links.new(r.outputs['Result'], b.inputs['Roughness'])
    nt.links.new(bump(nt, noise(nt, 140, 10), .18, .003), b.inputs['Normal'])
    return m
def cloth_mat(name, base, scale=160, sheen=.08):
    m, nt, b = new_mat(name); b.inputs['Roughness'].default_value = .92
    try: b.inputs['Sheen Weight'].default_value = sheen
    except KeyError: pass
    col = mix_rgb(nt, base, (base[0] * .55, base[1] * .5, base[2] * .45), ramp(nt, noise(nt, 5, 6), .45, .85))
    col = mix_rgb(nt, (base[0] * .25, base[1] * .2, base[2] * .2), col, ramp(nt, ao(nt, .08), .1, .9))
    nt.links.new(col, b.inputs['Base Color'])
    w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = scale; w.inputs['Distortion'].default_value = 2
    nt.links.new(bump(nt, w.outputs['Fac'], .08, .002, bump(nt, noise(nt, 40), .15, .006)), b.inputs['Normal'])
    return m
def wood_mat():
    m, nt, b = new_mat('planks'); b.inputs['Roughness'].default_value = .78
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 14)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    grain = noise(nt, 6, 12, .6, mp.outputs['Vector'])
    col = mix_rgb(nt, (.035, .028, .022), (.11, .085, .06), ramp(nt, grain, .35, .7))
    col = mix_rgb(nt, (.008, .006, .005), col, ramp(nt, ao(nt, .03), .1, 1))
    nt.links.new(col, b.inputs['Base Color'])
    nt.links.new(bump(nt, grain, .45, .01), b.inputs['Normal'])
    return m

BONE = bone_mat('bone', (.52, .47, .36))
BONE_D = bone_mat('bone_dark', (.37, .32, .23))
VOID = new_mat('void')[0]; VOID.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.004, .003, .003, 1); VOID.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
IRON = metal_mat('iron', (.035, .034, .036), (.32, .3, .28))
STEEL_L = metal_mat('rim_steel', (.42, .41, .39), (.75, .73, .7), .35)
GOLD = metal_mat('gold', (.55, .36, .1), (.95, .78, .42), .3)
BRONZE = metal_mat('bronze', (.36, .2, .08), (.8, .55, .3), .38)
CRIMSON = cloth_mat('crimson', (.12, .008, .012))
CRIMSON_D = cloth_mat('crimson_dark', (.11, .012, .016))
BEIGE = cloth_mat('beige', (.55, .45, .3), 220)
DARKCLOTH = cloth_mat('dark_cloth', (.03, .026, .025), 260)
LEATHER = metal_mat('leather', (.045, .03, .022), (.16, .1, .06), .6, 0.)
WOOD = wood_mat()
FUR = new_mat('fur')[0]; _b = FUR.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (.022, .016, .012, 1); _b.inputs['Roughness'].default_value = .7

# ======================= mesh helpers =======================
def link(o): sc.collection.objects.link(o); o['part'] = PART[0]; return o
def mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate(); me.update()
    o = link(bpy.data.objects.new(name, me))
    if mat: o.data.materials.append(mat)
    return o
def finish(o, thick=0., bevel=0., seg=2, sub=0, angle=32, offset=-1., smooth=True):
    if sub: m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = sub
    if thick: m = o.modifiers.new('sol', 'SOLIDIFY'); m.thickness = thick; m.offset = offset; m.use_even_offset = True
    if bevel: m = o.modifiers.new('bev', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(30)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    return o
def place(o, loc=(0, 0, 0), rot=None, align=None):
    """rot: euler degrees; align: direction the local +Z should point"""
    o.location = loc
    if align is not None:
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(align).normalized())
    elif rot: o.rotation_euler = [math.radians(a) for a in rot]
    return o

def shell(name, c, R, u0, u1, v0, v1, mat, nu=28, nv=14, edge=None, top=None, rfun=None, thick=.012, bevel=.0025, xf=None, sub=0):
    """patch of an ellipsoid. u = azimuth (0 = front -Y, +u toward +X), v = polar angle from top.
    edge(s)/top(s): bottom/top polar angle as a function of s in [0,1] across u (gives pointed/jagged edges).
    rfun(u, v) -> radius multiplier (ridges, keels)."""
    V, F = [], []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu + 1):
            s = i / nu; u = u0 + (u1 - u0) * s
            a = top(s) if top else v0; b = edge(s) if edge else v1; v = a + (b - a) * t
            k = rfun(u, v) if rfun else 1
            p = Vector((R[0] * math.sin(v) * math.sin(u) * k, -R[1] * math.sin(v) * math.cos(u) * k, R[2] * math.cos(v) * k))
            if xf: p = xf @ p
            V.append(p + Vector(c))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; F.append((a, a + 1, a + nu + 2, a + nu + 1))
    return finish(mesh(name, V, F, mat), thick, bevel, sub=sub)

def lathe(name, prof, mat, n=36, keel=0., keel_p=8, ridges=0, ridge_amp=0., ridge_p=20, th0=0., th1=TAU, thick=.01, bevel=.002, closed=True, squash=(1, 1)):
    """ring surface around local Z. prof: [(z, r)]. theta 0 = front (-Y). keel: pointed front ridge, ridges: longitudinal ribs"""
    V, F = [], []; cols = n if closed else n + 1
    for z, r in prof:
        for i in range(cols):
            th = th0 + (th1 - th0) * i / n
            rr = r * (1 + ridge_amp * (max(0, math.cos(ridges * th)) ** ridge_p if ridges else 0)) + keel * max(0, math.cos(th)) ** keel_p
            V.append(Vector((rr * math.sin(th) * squash[0], -rr * math.cos(th) * squash[1], z)))
    for j in range(len(prof) - 1):
        for i in range(n):
            i2 = (i + 1) % cols if closed else i + 1; a = j * cols
            F.append((a + i, a + i2, a + cols + i2, a + cols + i))
    return finish(mesh(name, V, F, mat), thick, bevel)

def polyplate(name, pts2, mat, thick=.01, bevel=.002, curve=0.):
    """flat plate from a 2D outline (x, z) in the XZ plane, optionally bent around Z (curve = 1/radius)"""
    bm = bmesh.new(); vs = [bm.verts.new((x, curve * x * x * .5, z)) for x, z in pts2]; f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.data.materials.append(mat); return finish(o, thick, bevel, offset=0)

def prim(kind, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=None, align=None, bevel=0., sub=0, **kw):
    getattr(bpy.ops.mesh, 'primitive_' + kind + '_add')(**kw); o = bpy.context.object; o['part'] = PART[0]; o.scale = scale; o.data.materials.append(mat)
    bpy.ops.object.transform_apply(scale=True); place(o, loc, rot, align); return finish(o, 0, bevel, sub=sub)

def tube(name, pts, r, mat, res=6, taper=None, flat=1.):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 1 if GAME else 3; cu.resolution_u = min(res, 3) if GAME else res
    sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = min(4, len(pts))
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = link(bpy.data.objects.new(name, cu)); o.data.materials.append(mat)
    if flat != 1: o.data.bevel_mode = 'ROUND'
    return o

def cone_spike(base, tip, r, mat, n=6, curve=None):
    """sharp spike, optionally curving: curve = vector added to the midpoint"""
    base, tip = Vector(base), Vector(tip)
    if curve is None:
        o = prim('cone', mat, (base + tip) / 2, align=tip - base, vertices=n, radius1=r, radius2=0, depth=(tip - base).length); return finish(o, 0, .0015)
    mid = (base + tip) / 2 + Vector(curve); V, F, rings = [], [], 6
    for k in range(rings + 1):
        t = k / rings; p = (1 - t) ** 2 * base + 2 * (1 - t) * t * mid + t * t * tip
        d = (2 * (1 - t) * (mid - base) + 2 * t * (tip - mid)).normalized(); q = Vector((0, 0, 1)).rotation_difference(d)
        rr = r * (1 - t) ** 1.2
        for i in range(n): V.append(p + q @ Vector((math.cos(i / n * TAU) * rr, math.sin(i / n * TAU) * rr, 0)))
    for k in range(rings):
        for i in range(n): a = k * n; F.append((a + i, a + (i + 1) % n, a + n + (i + 1) % n, a + n + i))
    F.append(tuple(range(n))[::-1])
    return finish(mesh('spike', V, F, mat), 0, 0)

def orient_between(o, a, b):
    a, b = Vector(a), Vector(b); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(b - a); return o

# ======================= body under-layer (fills gaps between plates) =======================
prim('uv_sphere', DARKCLOTH, (0, 0, 1.34), (.19, .14, .26), segments=24, ring_count=12, sub=1)
PART[0] = 'hips'; prim('uv_sphere', DARKCLOTH, (0, 0, 1.05), (.17, .13, .14), segments=24, ring_count=12, sub=1)
for sd in (-1, 1):
    PART[0] = 'thigh' + ('R' if sd < 0 else 'L'); o = lathe('thigh', [(0, .085), (.22, .08), (.45, .068)], DARKCLOTH, 16, thick=0, bevel=0); orient_between(o, (sd * .12, 0, .55), (sd * .1, 0, 1.0))

PART[0] = 'head'
# ======================= HEAD: sculpted skull, jaw, fan crest, cowl =======================
HC = Vector((0, -.015, 1.77))
def skull_r(u, v):
    k = 1.0
    k *= 1 - .1 * max(0, math.cos(u)) ** 2 * max(0, math.sin(v - .9))                      # flatter face
    k *= 1 - .08 * max(0, math.sin(u) ** 2) * math.exp(-((v - 1.35) / .35) ** 2)            # temple hollows
    for sd in (-1, 1):
        k += .035 * math.exp(-((u - sd * .66) / .14) ** 2 - ((v - 1.72) / .1) ** 2)         # narrow cheekbones
        k += .05 * math.exp(-((u - sd * .36) / .3) ** 2 - ((v - 1.2) / .08) ** 2)           # brow ridge
        k -= .5 * math.exp(-((u - sd * .38) / .25) ** 2 - ((v - 1.47) / .2) ** 2)         # deep eye sockets
        k -= .05 * math.exp(-((u - sd * .12) / .05) ** 2 - ((v - .95) / .25) ** 2)          # brow creases
        k -= .07 * math.exp(-((u - sd * .85) / .2) ** 2 - ((v - 1.95) / .18) ** 2)          # gaunt hollow cheeks
    k -= .26 * math.exp(-(u / .1) ** 2 - ((v - 1.8) / .13) ** 2)                           # nasal cavity
    k -= .06 * math.exp(-(u / .5) ** 2 - ((v - 2.08) / .05) ** 2)                           # mouth line
    return k
sk = shell('skull', HC, (.097, .118, .122), -PI, PI, .02, 2.18, BONE, nu=72, nv=48, rfun=skull_r, thick=.006, bevel=0)
def narrow_x(z, strong=False):
    """width factor: the lower face tapers into a gaunt V"""
    t = max(0., min(1., (HC.z - .03 - z) / .12)); return 1 - (.55 if strong else .3) * t ** 1.2
def taper_obj(o, strong=False):
    for v in o.data.vertices: v.co.x = HC.x + (v.co.x - HC.x) * narrow_x(v.co.z, strong)
taper_obj(sk)
# paint the deep dents black (eye sockets / nose) by material index
sk.data.materials.append(VOID)
for p in sk.data.polygons:
    c = p.center - HC; u = math.atan2(c.x, -c.y); v = math.acos(max(-1, min(1, c.z / max(1e-6, c.length * 1.0)))) * 1.0
    v = math.acos(max(-1, min(1, (c.z / .122) / max(1e-6, Vector((c.x / .097, c.y / .118, c.z / .122)).length))))
    if skull_r(u, v) < .7: p.material_index = 1
def skull_pt(u, v, k):
    return HC + Vector((.097 * math.sin(v) * math.sin(u) * k, -.118 * math.sin(v) * math.cos(u) * k, .122 * math.cos(v) * k))
for sd in (-1, 1):
    c = skull_pt(sd * .37, 1.47, .7)
    bm = bmesh.new()   # angular socket: flat brow on top, slanted cheek edge below, pointed toward the nose
    out2 = [(-.034, -.004), (.018, .022), (.036, .008), (.024, -.018), (-.004, -.026), (-.03, -.016)]
    vs = [bm.verts.new((sd * x, 0, z)) for x, z in out2]; bm.faces.new(vs if sd > 0 else vs[::-1])
    me = bpy.data.meshes.new('socket'); bm.to_mesh(me); bm.free(); so = link(bpy.data.objects.new('socket', me)); so.data.materials.append(VOID)
    sol = so.modifiers.new('s', 'SOLIDIFY'); sol.thickness = .05; sol.offset = 0
    so.location = c; so.rotation_euler = (0, 0, math.radians(sd * 22))
    rot = Matrix.Rotation(math.radians(sd * 22), 3, 'Z'); fwd = rot @ Vector((0, -1, 0))
    rim = [c + rot @ Vector((sd * x * 1.12, 0, z * 1.12)) + fwd * .024 for x, z in out2 + out2[:1]]
    tube('socket_rim', rim, .0022, BONE_D, res=2)                                          # thin dark bone rim
    tube('brow_rim', [c + rot @ Vector((sd * .046, 0, .03)) + fwd * .028, c + rot @ Vector((sd * .012, 0, .024)) + fwd * .03,
                      c + rot @ Vector((-sd * .03, 0, .002)) + fwd * .03, skull_pt(0, 1.62, 1.0)], .0055, BONE)  # brow angled down to nasal bridge
prim('cone', VOID, skull_pt(0, 1.8, .84), (.016, .012, .03), rot=(-10, 0, 0), vertices=3, radius1=1, radius2=0, depth=1)
# uneven tapered teeth with dark root crevices, gaunt V jaw
def teeth(z, ry, rx, n, down, s0):
    rnd = random.Random(s0); roots = []
    for i in range(-n, n + 1):
        a = i * .1 + rnd.uniform(-.015, .015); p = HC + Vector((math.sin(a) * rx * narrow_x(HC.z + z, True), -math.cos(a) * ry, z))
        ln = rnd.uniform(.012, .024) * (1 - abs(i) / (n + 3)); w = rnd.uniform(.0055, .008)
        tip = p + Vector((rnd.uniform(-.002, .002), -.002, -ln if down else ln))
        cone_spike(p, tip, w, BONE_D, 4); roots.append(p + Vector((0, .002, .002 if down else -.002)))
    tube('tooth_roots', roots, .0035, VOID, res=2)
teeth(-.088, .104, .086, 5, True, 3)
jaw = shell('jaw', HC + Vector((0, -.008, -.032)), (.088, .104, .1), -1.6, 1.6, 1.75, 2.75, BONE, nu=30, nv=12,
            rfun=lambda u, v: 1 + .16 * math.exp(-(u / .2) ** 2 - ((v - 2.7) / .1) ** 2) - .06 * math.exp(-((abs(u) - 1.1) / .2) ** 2), thick=.012, bevel=.002)
taper_obj(jaw, True)
teeth(-.118, .096, .078, 4, False, 5)
# hairline cracks and notches across skull and helm bowl
rc = random.Random(9)
for _ in range(9):
    u, v = rc.uniform(-2.2, 2.2), rc.uniform(.5, 1.3); pts = []
    for k in range(5):
        pts.append(skull_pt(u, v, skull_r(u, v) + .045 if v < 1.05 else skull_r(u, v) + .004)); u += rc.uniform(-.12, .12); v += rc.uniform(.05, .12)
    tube('crack', pts, .0011, VOID, res=2)
for k in range(6):   # notches chipped into the brow edge
    a = -1.1 + k * .44 + rc.uniform(-.1, .1); p = HC + Vector((math.sin(a) * .107, -math.cos(a) * .127 + .012, .075))
    prim('cube', VOID, p, (.004, .006, .008), rot=(0, 0, math.degrees(a)))
# helmet bowl over the cranium with a brow band
shell('helm_bowl', HC + Vector((0, .012, .012)), (.104, .124, .128), -PI, PI, 0, 1.02, BONE, nu=48, nv=10, rfun=lambda u, v: 1 + .04 * math.exp(-(u / .12) ** 2), thick=.008, bevel=.002)
tube('brow_band', [HC + Vector((math.sin(a) * .103, -math.cos(a) * .122, .07 + .012 * math.cos(a))) for a in [x * .25 - 1.5 for x in range(13)]], .007, BONE_D)
# fan crest: semicircular bone plate behind the crown with radial ribs, scalloped points and cutouts
def crest():
    bm = bmesh.new(); N, rings = 15, 4; r0, r1 = .085, .24
    grid = []
    for j in range(rings + 1):
        row = []
        for i in range(N * 2 + 1):
            a = -1.75 + 3.5 * i / (N * 2); r = r0 + (r1 - r0) * j / rings
            if j == rings: r += (.05 if i % 2 == 0 else -.005) * (1 - .3 * abs(a) / 1.75)
            row.append(bm.verts.new((math.sin(a) * r, 0, math.cos(a) * r)))
        grid.append(row)
    for j in range(rings):
        for i in range(N * 2):
            if j in (1, 2) and i % 2 == 1 and 2 < i < N * 2 - 3: continue      # cutouts between ribs
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    me = bpy.data.meshes.new('crest'); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new('crest', me)); o.data.materials.append(BONE)
    finish(o, .012, .0025, offset=0)
    o.location = HC + Vector((0, .055, .05)); o.rotation_euler = (math.radians(-14), 0, 0); o.scale = (.68, .68, .68)
    for i in range(0, N * 2 + 1, 2):  # raised ribs on the front face
        a = -1.75 + 3.5 * i / (N * 2); d = Vector((math.sin(a), 0, math.cos(a)))
        rb = tube('rib', [Vector((0, -.008, 0)) + d * .09, Vector((0, -.012, 0)) + d * .17, Vector((0, -.01, 0)) + d * (.25 if abs(a) < 1.6 else .22)], .006, BONE_D)
        rb.parent = o
crest()
# dark bunched cowl / mail around the neck
cw = lathe('cowl', [(1.52, .14), (1.57, .11), (1.61, .086), (1.645, .074), (1.665, .078)], DARKCLOTH, 48, thick=.012, bevel=0)
bm = bmesh.new(); bm.from_mesh(cw.data)
for v in bm.verts:
    a = math.atan2(v.co.x, -v.co.y); f = 1 + .07 * math.sin(a * 9 + v.co.z * 40) + .03 * math.sin(a * 23)
    v.co.x *= f; v.co.y *= f
bm.to_mesh(cw.data); bm.free(); cw.modifiers.new('sub', 'SUBSURF').levels = 1

PART[0] = 'torso'
# ======================= TORSO: layered pointed bone cuirass =======================
TC = Vector((0, 0, 1.36))
keel = lambda w, amt: (lambda u, v: 1 + amt * math.exp(-(u / w) ** 2))
# breastplate: pointed lower edge, medial ridge
shell('breast', TC, (.215, .165, .27), -1.55, 1.55, .55, 2.0, BONE, nu=40, nv=16, edge=lambda s: 1.95 + .3 * (1 - abs(s - .5) * 2) ** 1.5,
      rfun=keel(.12, .07), thick=.014, bevel=.003)
# secondary chest plates (pectoral layers) with pointed tips
for sd in (-1, 1):
    shell('pec', TC + Vector((sd * .07, -.012, .06)), (.15, .165, .17), sd * .25 - .55, sd * .25 + .55, .7, 1.7, BONE, nu=18, nv=8,
          edge=lambda s, sd=sd: 1.55 + .22 * (1 - abs(s - (.25 if sd < 0 else .75)) * 2.2), rfun=keel(.15, .03), thick=.01, bevel=.0025)
# gorget lames
for i in range(3):
    lathe('gorget', [(1.56 + i * .03, .15 - i * .018), (1.6 + i * .03, .13 - i * .018)], BONE_D if i % 2 else BONE, 40, keel=.012, thick=.008, bevel=.0015, squash=(1, .85))
# back plate
shell('back', TC, (.21, .16, .27), PI - 1.6, PI + 1.6, .55, 2.0, BONE_D, nu=30, nv=12, thick=.012, bevel=.003)
# fauld lames: overlapping bands pointed at the centre front
for i in range(4):
    z = 1.225 - i * .047; r = .19 + i * .006
    shell('fauld', (0, 0, z), (r, r * .78, .12), -1.9, 1.9, 1.35, 1.75, BONE if i % 2 == 0 else BONE_D, nu=36, nv=4,
          edge=lambda s: 1.75 + .25 * max(0, 1 - abs(s - .5) * 3.2), rfun=keel(.1, .05), thick=.009, bevel=.002)

# ======================= RIGHT SHOULDER: tiered jagged pauldron with spikes and gold trim =======================
PR = Vector((-.27, 0, 1.53))
rotR = Matrix.Rotation(math.radians(22), 3, 'Y')
for i in range(4):
    jag = lambda s, i=i: 1.45 + .32 * (1 - ((s * (4 + i) + i * .37) % 1)) ** 1.6 + i * .07
    shell('pauldronR', PR + Vector((-i * .028, 0, -i * .055)), (.15 - i * .004, .15, .1), -2.3 - PI / 2 + PI, 2.3 - PI / 2 + PI, .15, 1.6, BONE if i % 2 == 0 else BONE_D,
          nu=36, nv=10, edge=jag, rfun=lambda u, v: 1 + .05 * math.exp(-((u - PI * 1.5) / .3) ** 2), thick=.012, bevel=.0025, xf=rotR)
tube('goldtrim', [PR + rotR @ Vector((math.sin(a) * .15 * math.sin(.5), -math.cos(a) * .15 * math.sin(.5), .1 * math.cos(.5) + .005)) for a in [PI * .25 + PI * 1.5 * k / 10 for k in range(11)]], .008, GOLD)
# spikes: varied tier, length, thickness and angle (no even fork)
for tier, a, L, r, up, sweep in [(0, 3.55, .2, .03, .85, -.15), (0, 4.35, .12, .019, .55, .25), (1, 3.9, .16, .025, .7, .1), (1, 4.85, .085, .015, .35, .4),
                                 (2, 3.3, .1, .02, .5, -.3), (2, 4.55, .14, .017, .45, .2), (3, 4.1, .075, .013, .25, .05)]:
    off = Vector((-tier * .028, 0, -tier * .055)); rr = .13 - tier * .004
    base = PR + off + rotR @ Vector((math.sin(a) * rr, -math.cos(a) * rr, .03))
    radial = rotR @ Vector((math.sin(a), -math.cos(a), 0)); tang = Vector((0, 0, 1)).cross(radial).normalized()
    dirv = (radial * (1 - up) + Vector((0, 0, up)) + tang * sweep).normalized()
    cone_spike(base, base + dirv * L, r, BONE_D if tier % 2 == 0 else BONE, 7, curve=tuple(radial * L * .12 - Vector((0, 0, L * .18))))
# bronze medallion on the chest
MED = Vector((-.11, -.168, 1.47))
o = prim('cylinder', BRONZE, MED, (.042, .042, .008), align=(0, -1, 0), vertices=32, bevel=.002)
prim('torus', GOLD, MED + Vector((0, -.006, 0)), align=(0, -1, 0), major_radius=.04, minor_radius=.005, major_segments=40, minor_segments=8)
for k in range(8): cone_spike(MED + Vector((0, -.007, 0)), MED + Vector((math.cos(k * TAU / 8) * .026, -.016, math.sin(k * TAU / 8) * .026)), .006, GOLD, 4)
prim('uv_sphere', BRONZE, MED + Vector((0, -.012, 0)), (.011, .007, .011), segments=16, ring_count=8)
# cross strap with a second clasp and red tassel
strap = [Vector((-.2, -.12, 1.6)), Vector((-.1, -.2, 1.48)), Vector((.02, -.205, 1.33)), Vector((.12, -.19, 1.2)), Vector((.18, -.15, 1.1))]
st = tube('strap', strap, .012, LEATHER); st.scale = (1, 1, 1)
CL = Vector((.04, -.19, 1.31))
prim('cylinder', IRON, CL, (.03, .03, .007), align=(0, -1, 0), vertices=28, bevel=.002)
prim('torus', BONE, CL + Vector((0, -.006, 0)), align=(0, -1, 0), major_radius=.026, minor_radius=.005, major_segments=32, minor_segments=8)
for k in range(9):
    a = (k - 4) * .07; tube('tassel', [CL + Vector((0, -.008, -.02)), CL + Vector((a * .06, -.014, -.08)), CL + Vector((a * .14, -.016, -.18 - .012 * (k % 3)))], .0035, CRIMSON)
tube('tassel_knot', [CL + Vector((-.006, -.01, -.018)), CL + Vector((.006, -.01, -.03))], .009, CRIMSON)

# ======================= LEFT SHOULDER: fur mantle + beige wrap =======================
PL = Vector((.25, .01, 1.56))
shell('pauldronL', PL, (.14, .14, .1), PI / 2 - 1.9, PI / 2 + 1.9, .2, 1.6, BONE_D, nu=24, nv=8, thick=.01, bevel=.002, xf=Matrix.Rotation(math.radians(-22), 3, 'Y'))
# fur mantle as real geometry: lumpy base + ~1400 tapered drooping strand clumps (no particle system -> exports to games)
em = prim('uv_sphere', FUR, PL + Vector((-.03, .02, .03)), (.2, .19, .1), segments=32, ring_count=16)
def fur_strands(base, n=1400, ln=(.05, .11)):
    dg = bpy.context.evaluated_depsgraph_get(); me = base.data; mw = base.matrix_world
    tris = [(mw @ me.vertices[p.vertices[0]].co, mw @ me.vertices[p.vertices[1]].co, mw @ me.vertices[p.vertices[2]].co, (mw.to_3x3() @ p.normal).normalized()) for p in me.polygons]
    V, F = [], []
    for _ in range(n):
        a, b, c, nrm = random.choice(tris)
        if nrm.z < -.5: continue
        r1, r2 = random.random(), random.random()
        if r1 + r2 > 1: r1, r2 = 1 - r1, 1 - r2
        root = a + (b - a) * r1 + (c - a) * r2
        L = random.uniform(*ln); w = random.uniform(.003, .008)
        d = (nrm * .8 + Vector((random.uniform(-.6, .6), random.uniform(-.6, .6), -.9))).normalized()
        side = d.cross(Vector((0, 0, 1))); side = side.normalized() if side.length > 1e-4 else Vector((1, 0, 0))
        k = len(V); segs = 3
        for s in range(segs + 1):
            t = s / segs; p = root + d * L * t + Vector((0, 0, -1.1 * L * t * t)) + Vector((random.uniform(-.004, .004), random.uniform(-.004, .004), 0)) * s
            ww = w * (1 - t) + .0005
            V += [p - side * ww, p + side * ww]
        for s in range(segs): F.append((k + 2 * s, k + 2 * s + 1, k + 2 * s + 3, k + 2 * s + 2))
    o = mesh('fur_strands', V, F, FUR); finish(o, 0, 0, angle=80); return o
fur_strands(em, 1500 if GAME else 4200, (.035, .085))
# beige shoulder wrap draped down the left side and crimson cloak edge
def drape(name, x0, x1, z0, z1, y0, depth, mat, folds=7, amp=.03, tatter=.12, nu=36, nv=40, side_curl=0., front=False, taper=1., flare=False):
    V, F = [], []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu + 1):
            s = i / nu; xc = (x0 + x1) / 2; x = xc + (x0 + (x1 - x0) * s - xc) * (taper + (1 - taper) * t ** .5)
            z = z0 + (z1 - z0) * t
            y = y0 + depth * ((t ** 1.3) if flare else (1 - t) ** 2) + amp * (.3 + t) * math.sin(s * folds * TAU + t * 1.3) + .012 * math.sin(s * 37 + t * 9)
            if side_curl: y += side_curl * (abs(s - .5) * 2) ** 3
            V.append(Vector((x, -y if front else y, z)))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i; F.append((a, a + 1, a + nu + 2, a + nu + 1))
    o = mesh(name, V, F, mat)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    kill = [v for v in bm.verts if (v.co.z - z1) < tatter * (abs(math.sin(v.co.x * 41)) * .7 + .3 * random.random())]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
    return finish(o, .008, 0, sub=1, angle=60)
drape('wrap', .1, .38, 1.6, 1.05, -.04, .06, BEIGE, folds=4, amp=.025, tatter=.1, front=True, side_curl=.05)

# ======================= ARMS: angular couters with fins, ribbed vambraces, gauntlets =======================
def arm(sd, sh, el, wr, fist_axis):
    sh, el, wr = Vector(sh), Vector(el), Vector(wr)
    L = (el - sh).length
    S = 'R' if sd < 0 else 'L'; PART[0] = 'uarm' + S
    # dark ribbed undersleeves (circumferential ribs)
    o = lathe('sleeve', [(t / 14, .052 + (.006 if t % 2 else 0)) for t in range(15)], DARKCLOTH, 18, thick=0, bevel=0); orient_between(o, sh, el); o.scale = (1, 1, L)
    o = lathe('sleeve2', [(t / 10, .047 + (.005 if t % 2 else 0)) for t in range(11)], DARKCLOTH, 18, thick=0, bevel=0); o['part'] = 'farm' + S; orient_between(o, el, wr); o.scale = (1, 1, (wr - el).length)
    # 3 overlapping angled rerebrace plates (upper plate overlaps the one below), open toward the body
    ctr = sd * PI / 2
    for i in range(3):
        z0 = .03 + i * L * .27; h = L * .36
        pl = lathe('rerebrace', [(0, .066 + i * .002), (h * .5, .07 + i * .002), (h, .074 + i * .002)], BONE if i % 2 == 0 else BONE_D, 28,
                   keel=.012, keel_p=6, thick=.009, bevel=.0025, th0=ctr - 2.3, th1=ctr + 2.3, closed=False)
        pl.data.transform(Matrix.Translation((0, 0, z0)))
        for vv in pl.data.vertices:   # angled lower edge: longer at the outside, pointed at the front
            th = math.atan2(vv.co.x, -vv.co.y); dz = .018 * math.cos(th - ctr) + .012 * max(0, math.cos(th)) ** 4
            if vv.co.z > z0 + h * .7: vv.co.z += dz
        orient_between(pl, sh, el); pl.rotation_quaternion = pl.rotation_quaternion @ Quaternion((0, 1, 0), math.radians(-sd * 6))
    # couter: cup + sharp fin pointing back
    PART[0] = 'farm' + S
    d = (wr - el).normalized(); out = Vector((sd, .25, 0)).normalized()
    cup = shell('couter', el, (.07, .07, .07), -PI, PI, 0, 1.3, BONE, nu=20, nv=6, thick=.01, bevel=.002)
    cup.rotation_mode = 'QUATERNION'; cup.rotation_quaternion = Vector((0, 0, 1)).rotation_difference((out * .6 + Vector((0, .8, 0))).normalized()); cup.location = el; cup.data.transform(Matrix.Translation(-el)); cup.location = el
    fin = polyplate('fin', [(0, 0), (.07, .02), (.16, .1), (.06, -.03), (0, -.05)], BONE_D, .008, .002)
    fin.location = el + Vector((0, .05, 0)); fin.rotation_mode = 'QUATERNION'; fin.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(Vector((sd * .3, 1, .25)).normalized()) @ Quaternion((1, 0, 0), PI / 2)
    # vambrace with longitudinal ribs and flared cuff
    vb = lathe('vambrace', [(.03, .052), ((wr - el).length * .5, .056), ((wr - el).length - .02, .05), ((wr - el).length + .02, .062)], BONE, 36, ridges=5, ridge_amp=.12, ridge_p=16, keel=.01, thick=.009, bevel=.002)
    orient_between(vb, el, wr)
    for k in range(3): cone_spike(el.lerp(wr, .3 + k * .2) + out * .05, el.lerp(wr, .3 + k * .2) + out * .1 + Vector((0, .02, .015)), .011, IRON, 5)
    PART[0] = 'hand' + S
    # gauntlet: tapered cuff flaring at the wrist, back-of-hand plate, knuckle ridge, dorsal spine plates, claw fingers
    ax = Vector(fist_axis).normalized(); hand = wr + d * .07
    side = ax.cross(d).normalized(); back = side * sd
    cf = lathe('gauntlet_cuff', [(-.045, .068), (-.03, .062), (0, .05), (.03, .044)], IRON, 24, ridges=6, ridge_amp=.08, thick=.006, bevel=.002); orient_between(cf, wr - d * .02, wr + d)
    hb = lathe('hand_plate', [(0, .042), (.035, .047), (.07, .044), (.085, .036)], IRON, 20, thick=.006, bevel=.002, squash=(1, .7)); orient_between(hb, wr + d * .02, wr + d)
    hb.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    kn = [hand + d * .035 + back * .03 + ax * t for t in (-.04, -.02, 0, .02, .04)]
    tube('knuckle_ridge', kn, .008, IRON, res=3)
    for t in (-.03, -.01, .01, .03): cone_spike(hand + d * .035 + back * .03 + ax * t, hand + d * .045 + back * .05 + ax * t, .007, BONE_D, 4)
    for k in range(3):   # dorsal spine plates, graduated
        b0 = wr + d * (.02 + k * .03) + back * .035; cone_spike(b0, b0 + back * (.03 - k * .006) - d * .02, .012 - k * .002, BONE_D, 4)
    for f in range(4):
        c = hand + d * .03 + ax * (-.03 + f * .02); pts = []
        for s_ in range(4):
            ang = .5 + s_ * .75; pts.append(c + d * (.038 * math.cos(ang - .5)) + side * (.038 * math.sin(ang - .5) * -sd))
        for s_ in range(3): cone_spike(pts[s_], pts[s_ + 1] + (pts[s_ + 1] - pts[s_]) * .25, .0105 - s_ * .0015, IRON, 5)
        cone_spike(pts[3], pts[3] + (pts[3] - pts[2]).normalized() * .022 - back * .006, .0075, IRON, 4)   # claw tip
    tb = hand + side * .03 * -sd + ax * .035
    cone_spike(tb, tb + d * .03 + ax * .012, .011, IRON, 5); cone_spike(tb + d * .028, tb + d * .05 + ax * .02 - back * .01, .008, IRON, 4)
    PART[0] = 'torso'
    return hand + d * .04
hr = arm(-1, (-.28, 0, 1.5), (-.34, .0, 1.22), (-.36, -.06, .99), (0, -.3, -1))
hl = arm(1, (.28, 0, 1.5), (.37, -.04, 1.25), (.33, -.2, 1.13), (0, 0, 1))
PART[0] = 'farmL'; prim('torus', CRIMSON, (.335, -.205, 1.12), align=(-.04, -.16, -.12), major_radius=.06, minor_radius=.014, major_segments=24, minor_segments=8)

PART[0] = 'drop'   # the game keeps its own physics flail
# ======================= FLAIL: shaft, chain of links, spiked morningstar =======================
sa = hr + Vector((-.01, .04, .12)); sb = hr + Vector((.05, -.16, -.34))
o = lathe('shaft', [(0, .016), (.98, .017), (1, .024)], IRON, 12, thick=0, bevel=0); orient_between(o, sa, sb); o.scale = (1, 1, (sb - sa).length)
for k in range(6): prim('torus', IRON, sa.lerp(sb, .15 + k * .09), align=sb - sa, major_radius=.019, minor_radius=.0035, major_segments=16, minor_segments=6)
prim('cylinder', IRON, sb + (sb - sa).normalized() * .02, align=sb - sa, vertices=8, radius=.026, depth=.05, bevel=.004)
link_p = sb + (sb - sa).normalized() * .05; BALL = Vector((link_p.x + .02, link_p.y - .02, .43))
n_links = 9
for k in range(n_links):
    p = link_p.lerp(BALL + Vector((0, 0, .07)), (k + .5) / n_links)
    lk = prim('torus', IRON, p, (1, 1, 1.7), major_radius=.012, minor_radius=.0035, major_segments=16, minor_segments=6)
    lk.rotation_euler = (0, math.radians(90), math.radians(90 * (k % 2)))
ball = prim('ico_sphere', IRON, BALL, subdivisions=3, radius=.06, bevel=0)
pts = [Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b))) for b in (.5, 1.2, 1.94, 2.64) for a in [x * TAU / (6 if b in (.5, 2.64) else 8) + b for x in range(6 if b in (.5, 2.64) else 8)]] + [Vector((0, 0, -1))]
for d in pts: cone_spike(BALL + d * .05, BALL + d * .12, .016, IRON, 6)
prim('torus', IRON, BALL, major_radius=.061, minor_radius=.008, major_segments=32, minor_segments=6)

PART[0] = 'shield'
# ======================= SHIELD: vertical planks with seams, rivetted rim, inner-rim teeth =======================
SHC = Vector((.47, -.3, 1.02)); SHN = Vector((.38, -.92, 0)).normalized()
_sx = Vector((0, 0, 1)).cross(SHN).normalized(); _sy = SHN.cross(_sx)
q = Matrix((_sx, _sy, SHN)).transposed().to_quaternion(); Rs = .37
pl_w = .072
for k in range(-5, 6):
    x = k * pl_w; h = math.sqrt(max(0, Rs ** 2 - (abs(x) + (pl_w / 2 if abs(x) > 0 else 0)) ** 2)) if abs(x) < Rs else 0
    h = math.sqrt(max(0, Rs ** 2 - min(Rs, abs(x) + pl_w * .5) ** 2)) * 2 if abs(k) < 5 else .2
    if h < .05: continue
    bulge = .025 * (1 - (x / Rs) ** 2)
    pl = prim('cube', WOOD, (0, 0, 0), (pl_w / 2 - .0025, h / 2, .016), bevel=.004)
    pl.data.transform(Matrix.Translation((x, 0, bulge)))
    pl.rotation_mode = 'QUATERNION'; pl.rotation_quaternion = q; pl.location = SHC
    # trim plank ends to the circle
    bm = bmesh.new(); bm.from_mesh(pl.data)
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.y)
        if r > Rs - .01: v.co.x, v.co.y = v.co.x * (Rs - .01) / r, v.co.y * (Rs - .01) / r
    bm.to_mesh(pl.data); bm.free()
rim = prim('torus', STEEL_L, SHC, major_radius=Rs, minor_radius=.024, major_segments=64, minor_segments=12); rim.rotation_mode = 'QUATERNION'; rim.rotation_quaternion = q; rim.scale = (1, 1, .7)
for k in range(24):
    a = k / 24 * TAU; p = SHC + q @ Vector((math.cos(a) * (Rs - .002), math.sin(a) * (Rs - .002), .022)); prim('uv_sphere', STEEL_L, p, (.007, .007, .007), segments=10, ring_count=5)
for k in range(14):  # short triangular teeth along the inner rim edge, pointing inward/forward
    a = k / 14 * TAU + .1; dv = q @ Vector((math.cos(a), math.sin(a), 0)); nrm = q @ Vector((0, 0, 1))
    base = SHC + dv * (Rs - .03) + nrm * .02; cone_spike(base, base - dv * .05 + nrm * .025, .014, STEEL_L, 4)
for y in ():  # (no bands: concept has plain vertical planks)
    w = math.sqrt(Rs ** 2 - y ** 2) * 2 - .04; bd = prim('cube', IRON, (0, 0, 0), (w / 2, .016, .004), bevel=.002); bd.data.transform(Matrix.Translation((0, y, .045 * (1 - 0))))
    bd.rotation_mode = 'QUATERNION'; bd.rotation_quaternion = q @ Quaternion((0, 0, 1), 0); bd.location = SHC
prim('uv_sphere', IRON, SHC + SHN * .045, (.07, .07, .035), segments=24, ring_count=12, align=SHN)  # boss
# strap from the forearm to the shield back
tube('shield_strap', [hl + Vector((0, .02, 0)), SHC - SHN * .03 + Vector((-.05, 0, .05))], .01, LEATHER)

PART[0] = 'hips'
# ======================= WAIST: belt, pleated beige skirt, tassets, whip, scabbard =======================
lathe('belt', [(1.04, .2), (1.09, .2)], LEATHER, 48, thick=.01, bevel=.002, squash=(1, .8))
prim('cube', IRON, (0, -.168, 1.065), (.03, .008, .028), bevel=.004)
# skirt: crisp pleats (triangle wave), longer at the back
SK = []
nu, nv = 96, 20
for j in range(nv + 1):
    t = j / nv
    for i in range(nu):
        a = i / nu * TAU; tri = abs(((i % 4) / 2) - 1)            # 0..1 zigzag every 4 columns -> pleats
        r = .2 + t * .11 + .018 * tri * (.5 + t)
        z = 1.02 - t * (.4 + .06 * (1 - math.cos(a)) + .03 * math.sin(a * 5))
        SK.append(Vector((r * math.sin(a), -r * math.cos(a) * .82, z)))
F = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for j in range(nv) for i in range(nu)]
sko = mesh('skirt', SK, F, BEIGE)
bm = bmesh.new(); bm.from_mesh(sko.data); bm.verts.ensure_lookup_table()
kill = [v for v in bm.verts if v.co.z < .5 and random.random() < .25]; bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(sko.data); bm.free()
finish(sko, .006, 0, angle=50)
for sd in (-1, 1):  # bone tassets over the hips
    for i in range(3):
        shell('tasset', (sd * .1, 0, 1.0 - i * .07), (.13, .13, .12), sd * .55 - .42, sd * .55 + .42, 1.4, 1.75, BONE if i % 2 == 0 else BONE_D, nu=14, nv=4,
              edge=lambda s: 1.75 + .2 * max(0, 1 - abs(s - .5) * 2.5), thick=.008, bevel=.002, rfun=lambda u, v: 1.55 + .0 * u)
# coiled leather whip with bone handle (viewer's left)
WC = Vector((-.13, -.235, .9))
for k in range(5):
    lp = [WC + Vector((math.cos(a) * (.075 - k * .005), -.004 * k, math.sin(a) * (.1 - k * .006) + k * .006)) for a in [x / 20 * TAU for x in range(21)]]
    tube('whip', lp, .0055, LEATHER)
for k in range(3): tube('whip_end', [WC + Vector((-.02 + k * .03, -.01, -.09)), WC + Vector((-.03 + k * .05, -.02, -.2)), WC + Vector((-.05 + k * .06, -.015, -.32 - k * .04))], .004, LEATHER)
hdl = lathe('whip_handle', [(0, .013), (.02, .016), (.12, .014), (.14, .017)], BONE, 16, ridges=6, ridge_amp=.15, thick=0, bevel=.001); orient_between(hdl, WC + Vector((.03, -.02, .02)), WC + Vector((.08, -.03, .17)))
# long dark scabbard with gold bands, bone hilt and pommel (viewer's right)
s0, s1 = Vector((.13, -.235, 1.07)), Vector((.19, -.28, .33))
sc_ = lathe('scabbard', [(0, .03), (.9, .028), (.98, .022), (1, .014)], LEATHER, 20, keel=.004, thick=0, bevel=.001, squash=(1, .55)); orient_between(sc_, s0, s1); sc_.scale = (1, 1, (s1 - s0).length)
for t in (.04, .3, .62, .66, .93):
    b = lathe('band', [(0, .033), (.02, .033)], GOLD, 20, thick=.003, bevel=.001, squash=(1, .58)); orient_between(b, s0.lerp(s1, t), s1)
gd = prim('cube', IRON, s0 + Vector((0, 0, .01)), (.075, .014, .01), bevel=.004); gd.rotation_mode = 'QUATERNION'; gd.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(s0 - s1)
grip = lathe('grip', [(0, .015), (.1, .014), (.15, .016)], DARKCLOTH, 12, ridges=8, ridge_amp=.2, thick=0); orient_between(grip, s0, s0 + (s0 - s1).normalized() * .15)
pm = s0 + (s0 - s1).normalized() * .17; prim('uv_sphere', BONE, pm, (.024, .02, .028), segments=16, ring_count=8)
for k in range(4): cone_spike(pm, pm + Vector((math.cos(k * TAU / 4) * .035, -.01, math.sin(k * TAU / 4) * .03 + .01)), .008, BONE_D, 5)

# ======================= LEGS: ridged greaves, tall sharp knee guards, segmented sabatons =======================
for sd in (-1, 1):
    x = sd * .12; S = 'R' if sd < 0 else 'L'; PART[0] = 'thigh' + S
    shell('cuisse', (x, -.005, .82), (.1, .095, .2), -1.3, 1.3, .6, 2.3, BONE, nu=20, nv=10, rfun=keel(.15, .06), thick=.01, bevel=.002)
    # knee guard: tall pointed cop with a side wing
    PART[0] = 'shin' + S
    shell('knee', (x, -.035, .55), (.088, .085, .16), -1.45, 1.45, .2, 2.3, BONE, nu=26, nv=14, top=lambda s: .05 + 1.6 * abs(s - .5) ** 1.1, rfun=keel(.22, .16), thick=.012, bevel=.0025)
    cone_spike((x, -.1, .62), (x, -.16, .74), .02, BONE_D, 5, curve=(0, -.02, 0))
    wing = polyplate('kneewing', [(0, 0), (.06, .04), (.05, -.05), (0, -.07)], BONE_D, .007, .002); wing.location = (x + sd * .07, -.04, .56); wing.rotation_euler = (0, 0, math.radians(sd * 70)); wing.scale = (sd, 1, 1)
    # greave: front keel + longitudinal ridges, flared top
    g = lathe('greave', [(.13, .062), (.25, .07), (.36, .076), (.46, .07), (.5, .074)], BONE, 40, keel=.024, keel_p=10, ridges=6, ridge_amp=.11, ridge_p=24, thick=.01, bevel=.002)
    g.location = (x, -.005, 0)
    for k in range(4): cone_spike((x + sd * .068, .02, .42 - k * .075), (x + sd * .1, .045, .41 - k * .075), .01, IRON, 5)
    lathe('greave_rim', [(.47, .078), (.5, .078)], BONE_D, 40, keel=.024, keel_p=10, thick=.006, bevel=.0015).location = (x, -.005, 0)
    PART[0] = 'foot' + S
    # angular sabaton: dark armoured sole, 4 V-shaped lames, hooked toe claw + side toes
    prim('cube', IRON, (x, -.065, .012), (.052, .13, .012), bevel=.006)
    prim('cube', LEATHER, (x, -.04, .035), (.048, .09, .022), bevel=.01)
    for i in range(4):
        y0 = -.035 - i * .038; h = .085 - i * .012; w = .056 - i * .004; V, F = [], []
        for j in range(13):
            xx = -w + 2 * w * j / 12; vdip = abs(xx) / w
            for e in (0, 1):
                yy = y0 - .045 * e + .03 * vdip; zz = h - .016 * vdip ** 2 - .022 * e - .03 * vdip ** 3
                V.append(Vector((x + xx, yy, zz)))
        for j in range(12): a = 2 * j; F.append((a, a + 2, a + 3, a + 1))
        lo = mesh('sabaton_lame', V, F, BONE if i % 2 == 0 else BONE_D); finish(lo, .007, .002, offset=1)
    tc = Vector((x, -.19, .04))
    cone_spike(tc, Vector((x, -.29, .006)), .022, BONE, 6, curve=(0, -.01, .035))           # hooked central toe claw
    for s2 in (-1, 1): cone_spike(tc + Vector((s2 * .03, .01, -.012)), Vector((x + s2 * .05, -.25, .006)), .013, BONE_D, 5, curve=(0, 0, .015))
    # ridged instep guard
    lathe('instep', [(0, .05), (.03, .056), (.06, .05)], BONE_D, 28, ridges=7, ridge_amp=.12, keel=.02, thick=.007, bevel=.002, th0=-1.5, th1=1.5, closed=False).location = (x, -.03, .07)
    lathe('ankle', [(.1, .066), (.14, .074)], BONE_D, 36, keel=.015, thick=.008, bevel=.0015).location = (x, -.01, 0)

PART[0] = 'torso'
# ======================= BACK: long layered tattered cloak =======================
drape('cloak', -.4, .4, 1.6, .12, .2, .16, CRIMSON, folds=6, amp=.035, tatter=.25, nu=48, nv=60, side_curl=-.1, taper=.62, flare=True)
drape('cloak_under', -.3, .3, 1.5, .3, .14, .06, BEIGE, folds=5, amp=.015, tatter=.2, nu=36, nv=44, side_curl=-.06, taper=.7, flare=True)
# drape('cloak_inner', -.34, .34, 1.58, .22, .155, .13, CRIMSON_D, folds=8, amp=.04, tatter=.22, nu=40, nv=50, side_curl=-.08, taper=.65, flare=True)

# ======================= game export: per-bone parts, decimated, crevice grime baked into vertex colours =======================
def export_game(path):
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); groups = {}
    for ob in list(sc.objects):
        pt = ob.get('part')
        if ob.type not in ('MESH', 'CURVE') or pt in (None, 'drop', 'stage'): continue
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me.transform(ob.matrix_world)
        if len(me.vertices) > 1800:   # decimate dense pieces
            tmp = bpy.data.objects.new('tmp', me); sc.collection.objects.link(tmp); dm = tmp.modifiers.new('d', 'DECIMATE'); dm.ratio = max(.18, 1800 / len(me.vertices) * 1.6)
            dg2 = bpy.context.evaluated_depsgraph_get(); me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg2)); bpy.data.objects.remove(tmp); me = me2
        groups.setdefault(pt, []).append(me)
    # merge per part
    merged = {}
    for pt, mes in groups.items():
        mats = []; bm = bmesh.new()
        for me in mes:
            remap = []
            for m in me.materials:
                if m not in mats: mats.append(m)
                remap.append(mats.index(m))
            for p in me.polygons: p.material_index = remap[p.material_index] if remap else 0
            bm.from_mesh(me)
        out = bpy.data.meshes.new('BK_' + pt); bm.to_mesh(out); bm.free()
        for m in mats: out.materials.append(m)
        merged[pt] = out
    # ambient occlusion + concavity over the whole assembled body (world space)
    allbm = bmesh.new()
    for me in merged.values(): allbm.from_mesh(me)
    tree = BVHTree.FromBMesh(allbm); allbm.free()
    rnd = random.Random(4); dirs = []
    while len(dirs) < 10:
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if .2 < v.length <= 1: dirs.append(v.normalized())
    for pt, me in merged.items():
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.normal_update(); col = []
        for v in bm.verts:
            n = v.normal; hit = 0; cnt = 0
            for d in dirs:
                if d.dot(n) < .05: d = -d
                cnt += 1
                if tree.ray_cast(v.co + n * .003, d, .07)[0] is not None: hit += 1
            conc = 0.
            if v.link_edges: conc = sum((e.other_vert(v).co - v.co).normalized().dot(n) for e in v.link_edges) / len(v.link_edges)
            k = (1 - .78 * hit / cnt) * (1 - max(0., min(.6, conc * 1.4))) * (1 + max(0., min(.12, -conc * .5)))
            col.append(max(.12, min(1.1, k)))
        bm.free()
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        for i, k in enumerate(col): ca.data[i].color = (k, k, k, 1)
        me.color_attributes.active_color = ca
    # retarget each part into its game joint frame: joint at origin, bone axis -> -Z (glTF -Y), stretched to the game bone length
    J = {'head': (Vector((0, -.015, 1.6)), None, 0), 'torso': (Vector((0, 0, 1.025)), None, 0), 'hips': (Vector((0, 0, .925)), None, 0)}
    for S, sh, el, wr in (('R', (-.28, 0, 1.5), (-.34, 0, 1.22), (-.36, -.06, .99)), ('L', (.28, 0, 1.5), (.37, -.04, 1.25), (.33, -.2, 1.13))):
        sh, el, wr = Vector(sh), Vector(el), Vector(wr); d = (wr - el).normalized(); w2 = wr + d * .05
        J['uarm' + S] = (sh, el, .32); J['farm' + S] = (el, w2, .33); J['hand' + S] = (w2, w2 + d, 0)
        if S == 'L': J['shield'] = (el, w2, 0)
    for S, x in (('R', -.12), ('L', .12)):
        J['thigh' + S] = (Vector((x, 0, .98)), Vector((x, -.03, .52)), .43); J['shin' + S] = (Vector((x, -.03, .52)), Vector((x, -.01, .025)), .4); J['foot' + S] = (Vector((x, -.01, .025)), None, 0)
    bpy.ops.object.select_all(action='DESELECT'); objs = []
    for pt, me in merged.items():
        j0, j1, glen = J[pt]; M = Matrix.Translation(-j0)
        if j1 is not None:
            d = (j1 - j0); R = d.normalized().rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4(); M = R @ M
            if glen: Sz = Matrix.Identity(4); Sz[2][2] = glen / d.length; M = Sz @ M
        me.transform(M); o = bpy.data.objects.new('BK_' + pt, me); sc.collection.objects.link(o); o.select_set(True); objs.append(o)
    nv = sum(len(o.data.vertices) for o in objs); print('GAME parts', len(objs), 'verts', nv)
    kw = dict(filepath=os.path.abspath(path), use_selection=True, export_apply=False, export_lights=False, export_cameras=False, export_materials='EXPORT')
    try: bpy.ops.export_scene.gltf(**kw, export_vertex_color='ACTIVE')
    except TypeError: bpy.ops.export_scene.gltf(**kw, export_colors=True)
    print('GAME GLB', path, os.path.getsize(path))
if GAME:
    export_game(GAME); sys.exit(0)
PART[0] = 'stage'
# ======================= stage, lights, camera =======================
world = bpy.data.worlds.new('w'); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (.62, .6, .57, 1); bg.inputs['Strength'].default_value = .22
def area(loc, energy, size, col=(1, 1, 1), target=(0, 0, 1.1)):
    bpy.ops.object.light_add(type='AREA', location=loc); l = bpy.context.object; l.data.energy = energy; l.data.size = size; l.data.color = col
    l.rotation_mode = 'QUATERNION'; l.rotation_quaternion = Vector((0, 0, -1)).rotation_difference(Vector(target) - Vector(loc)); return l
area((-2.4, -2.8, 3.2), 330, 2.0, (1, .93, .84)); area((2.8, -1.2, 1.6), 90, 2.5, (.78, .85, 1)); area((.6, 2.6, 2.9), 420, 1.2, (1, .82, .72)); area((0, -1.5, -.4), 15, 3, (1, .95, .9))
floor = prim('plane', new_mat('floor')[0], (0, 0, 0), (12, 12, 1)); floor.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.5, .48, .45, 1)
floor.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .85
cam_d = bpy.data.cameras.new('cam'); cam = link(bpy.data.objects.new('cam', cam_d)); sc.camera = cam; cam_d.lens = 62
def shoot(loc, target, path, samples, res=(840, 1200)):
    cam.location = loc; d = Vector(target) - Vector(loc); cam.rotation_mode = 'XYZ'; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = res; sc.cycles.samples = samples; sc.render.filepath = path
    bpy.ops.render.render(write_still=True); print('RENDERED', path)
r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True; sc.cycles.use_adaptive_sampling = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
r.film_transparent = False
if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND)); print('BLEND', BLEND)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in sc.objects:
        if ob.type in ('MESH', 'CURVE') and ob.name != floor.name: ob.select_set(True)
    try: bpy.ops.export_scene.gltf(filepath=os.path.abspath(BLEND)[:-6] + '.glb', export_apply=True, use_selection=True, export_lights=False, export_cameras=False); print('GLB ok')
    except Exception as ex: print('GLB failed', ex)
shoot((-1.75, -4.3, 1.45), (.02, 0, 1.02), OUT, SAMPLES)
if VIEWS:
    base = OUT[:-4]
    shoot((3.9, -2.0, 1.4), (0, 0, 1.0), base + '_side.png', max(16, SAMPLES // 3), (600, 860))
    shoot((1.6, 4.2, 1.5), (0, 0, 1.0), base + '_back.png', max(16, SAMPLES // 3), (600, 860))
    shoot((-.5, -1.4, 1.9), (0, 0, 1.78), base + '_head.png', max(16, SAMPLES // 3), (700, 700))
