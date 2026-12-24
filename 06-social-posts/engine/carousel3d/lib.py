"""Shared Blender helpers for the 3D carousels (materials, meshes, lights, camera)."""
import bpy, math, os
from mathutils import Vector

WORK = os.path.abspath(os.environ.get("WORK", ".work"))
G, K, W = "#00bf63", "#0a0a0a", "#ffffff"
sc = C = None


def reset(w, h, scale, samples, world=.6, wcol=(1, 1, 1)):
    global sc, C
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    C = sc.collection
    sc.render.engine = "CYCLES"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, scale
    sc.view_settings.view_transform = "Standard"
    wd = bpy.data.worlds.new("w")
    sc.world = wd
    wd.use_nodes = True
    bg = wd.node_tree.nodes.get("Background") or wd.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = (*wcol, 1)
    bg.inputs[1].default_value = world


def render(path):
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def lin(h):
    h = h.lstrip("#")
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)


def mat(col=None, rough=.5, img=None, alpha=False, metal=0, coat=0, emit=0):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if col:
        b.inputs["Base Color"].default_value = (*lin(col), 1)
    if img:
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(img)
        t.interpolation = "Cubic"
        if emit:
            b.inputs["Base Color"].default_value = (0, 0, 0, 1)
            nt.links.new(t.outputs[0], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = emit
        else:
            nt.links.new(t.outputs[0], b.inputs["Base Color"])
        if alpha:
            nt.links.new(t.outputs[1], b.inputs["Alpha"])
    return m


def add(me, m=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new("o", me)
    C.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if m:
        me.materials.append(m)
    if parent:
        o.parent = parent
    return o


def empty(loc=(0, 0, 0), rot=(0, 0, 0)):
    return add(None, None, loc, rot)


def mesh(v, f, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, smooth=False):
    me = bpy.data.meshes.new("m")
    me.from_pydata(v, [], f)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return add(me, m, loc, rot, parent)


def box(sx, sy, sz, m, loc=(0, 0, 0), rot=(0, 0, 0), bev=.05, seg=4, parent=None):
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(v, f, m, loc, rot, parent, bool(bev))
    if bev:
        d = o.modifiers.new("b", "BEVEL")
        d.width, d.segments = bev, seg
    return o


def quad(pts, m, uv=((0, 0), (1, 0), (1, 1), (0, 1)), parent=None):
    me = bpy.data.meshes.new("q")
    me.from_pydata(pts, [], [(0, 1, 2, 3)])
    l = me.uv_layers.new()
    for i, u in enumerate(uv):
        l.data[i].uv = u
    me.update()
    return add(me, m, parent=parent)


def decal(w, h, m, loc, parent=None):
    """Upright picture facing -Y (towards the camera), centred on loc."""
    x, y, z = loc
    return quad([(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], m, parent=parent)


def shape(polys, ext, bev, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    cu = bpy.data.curves.new("c", "CURVE")
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = "2D", "BOTH", ext, bev, 4
    for p in polys:
        s = cu.splines.new("POLY")
        s.points.add(len(p) - 1)
        for i, (x, y) in enumerate(p):
            s.points[i].co = (x, y, 0, 1)
        s.use_cyclic_u = True
    return add(cu, m, loc, rot, parent)


def wire(pts, r, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, cyclic=False):
    cu = bpy.data.curves.new("w", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps, cu.resolution_u = "3D", r, 6, True, 16
    s = cu.splines.new("NURBS")
    s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co = (*p, 1)
    s.use_cyclic_u, s.use_endpoint_u, s.order_u = cyclic, True, 4
    return add(cu, m, loc, rot, parent)


def rr(w, h, r, n=10, tail=None):
    p = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            t = math.radians(a + 90 * i / n)
            p.append((cx + r * math.cos(t), cy + r * math.sin(t)))
        if a == 180 and tail:
            p += tail
    return p


def circ(r, cx=0, cy=0, n=64):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def lathe(prof, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, n=96):
    """Spin a (radius, z) profile around Z."""
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    f = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(len(prof) - 1) for i in range(n)]
    return mesh(v, f, m, loc, rot, parent, True)


def sphere(r, m, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), parent=None):
    prof = [(max(r * math.sin(math.pi * i / 32), 1e-4), -r * math.cos(math.pi * i / 32)) for i in range(33)]
    o = lathe(prof, m, loc, rot, parent, 64)
    o.scale = scale
    return o


def area(loc, tgt, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA")
    l.size, l.energy, l.color = size, power, col
    return add(l, None, loc, (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler())


def sun(d, power, ang, col=(1, 1, 1)):
    l = bpy.data.lights.new("s", "SUN")
    l.energy, l.angle, l.color = power, math.radians(ang), col
    return add(l, None, (0, 0, 0), Vector(d).to_track_quat("-Z", "Y").to_euler())


def cam(loc, tgt, lens=50, ortho=None, sy=0):
    c = bpy.data.cameras.new("c")
    c.lens, c.sensor_fit, c.sensor_height, c.shift_y, c.clip_end = lens, "VERTICAL", 30, sy, 500
    if ortho:
        c.type, c.ortho_scale = "ORTHO", ortho
    o = add(c, None, loc, (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler())
    sc.camera = o
