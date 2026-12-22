"""Modelling helpers and the shared light, camera and materials, so every character looks like one family."""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix, Euler

GOLD, STEEL, LEATHER, INK, WOOD, SKIN = '#ffb71e', '#c4cfe2', '#5a3018', '#1c1016', '#a8672f', '#ffc99a'
FUR_TUFT = 0.5  # width of a tuft against its length


def srgb(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in v) + (1,)


def mat(name, color, rough=0.6, metal=0.0, glow=0.0, mottle=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, links = m.node_tree.nodes, m.node_tree.links
    b = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value = rough, metal
    # painted-on shading: deeper towards the feet, brighter towards the top
    geo, sep, ramp, mix = (nodes.new(t) for t in ('ShaderNodeNewGeometry', 'ShaderNodeSeparateXYZ', 'ShaderNodeMapRange', 'ShaderNodeMix'))
    ramp.inputs['From Min'].default_value, ramp.inputs['From Max'].default_value = 0.0, 1.5
    c = srgb(color)
    mix.data_type = 'RGBA'
    low = [v for v in mix.inputs if v.name == 'A' and v.type == 'RGBA'][0]
    high = [v for v in mix.inputs if v.name == 'B' and v.type == 'RGBA'][0]
    low.default_value, high.default_value = (c[0] * 0.5, c[1] * 0.45, c[2] * 0.55, 1), c
    links.new(geo.outputs['Position'], sep.inputs[0])
    links.new(sep.outputs['Z'], ramp.inputs['Value'])
    links.new(ramp.outputs[0], mix.inputs['Factor'])
    out = [o for o in mix.outputs if o.type == 'RGBA'][0]
    if mottle: # soft streaks of lighter and darker fur
        noise, tint = nodes.new('ShaderNodeTexNoise'), nodes.new('ShaderNodeHueSaturation')
        co, stretch, span = nodes.new('ShaderNodeTexCoord'), nodes.new('ShaderNodeMapping'), nodes.new('ShaderNodeMapRange')
        stretch.inputs['Scale'].default_value, noise.inputs['Scale'].default_value = (1, 1, 0.35), 9
        span.inputs['From Min'].default_value, span.inputs['From Max'].default_value = 0.35, 0.65
        span.inputs['To Min'].default_value, span.inputs['To Max'].default_value = 1 - mottle, 1 + mottle
        links.new(co.outputs['Object'], stretch.inputs[0])
        links.new(stretch.outputs[0], noise.inputs['Vector'])
        links.new(noise.outputs[0], span.inputs['Value'])
        links.new(span.outputs[0], tint.inputs['Value'])
        links.new(out, tint.inputs['Color'])
        out = tint.outputs[0]
    links.new(out, b.inputs['Base Color'])
    if glow:
        b.inputs['Emission Color'].default_value, b.inputs['Emission Strength'].default_value = c, glow
    return m


def pivot(name, at, parent=None, rest=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.parent, o.location, o['home'], o['rest'] = parent, at, at, rest
    return o


def common(team):
    """The materials nearly everyone wears."""
    return {
        'team': mat('team', team['main'], 0.38, 0.15), 'deep': mat('deep', team['dark'], 0.7), 'cloth': mat('cloth', team['main'], 0.75), 'light': mat('light', team['light'], 0.5),
        'gold': mat('gold', GOLD, 0.28, 0.55), 'steel': mat('steel', STEEL, 0.3, 0.5), 'leather': mat('leather', LEATHER, 0.6), 'wood': mat('wood', WOOD, 0.7), 'skin': mat('skin', SKIN, 0.6),
        'ink': mat('ink', INK, 0.15), 'white': mat('white', '#ffffff', 0.2, glow=1.0), 'cream': mat('cream', '#fff0d2', 0.6),
    }


def eyes(M, parent, y, z, apart, size=0.06, brow=None, whites=True):
    for s in (-1, 1):
        if whites:
            ball('eye white', (s * apart, y, z), (size * 1.35, size * 0.7, size * 1.4), M['white'], parent)
        ball('eye', (s * apart * 0.94, y - size * 0.5, z - size * 0.1), (size * 0.85, size * 0.55, size), M['ink'], parent)
        ball('glint', (s * apart * 0.94 - size * 0.3, y - size * 1.0, z + size * 0.35), (size * 0.3,) * 3, M['white'], parent)
        if brow:
            ball('brow', (s * apart * 1.05, y - size * 0.25, z + size * 1.75), (size * 1.9, size * 0.7, size * 0.55), brow, parent, rot=(0.2, s * -0.38, s * 0.25))


def _object(name, bm, material, parent, at=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler = parent, at, rot
    return o


def _sphere(bm, at, size, seg=32):
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1, matrix=Matrix.Translation(at) @ Matrix.Diagonal((*size, 1)))


def ball(name, at, size, material, parent, rot=(0, 0, 0)):
    bm = bmesh.new()
    _sphere(bm, (0, 0, 0), size, 24)
    return _object(name, bm, material, parent, at, rot)


def rod(name, a, b, radius, material, parent, end=None):
    """A round bar from a to b, tapering to radius `end`."""
    a, b = Vector(a), Vector(b)
    bm = bmesh.new()
    turn = (b - a).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=radius, radius2=radius if end is None else end, depth=(b - a).length, matrix=Matrix.Translation((a + b) / 2) @ turn)
    return _object(name, bm, material, parent)


def tube(name, points, radius, material, parent):
    """A bent bar through the points, thinner at both ends."""
    for i in range(len(points) - 1):
        thin = [0.55 + 0.45 * math.sin(math.pi * (i + k) / (len(points) - 1)) for k in (0, 1)]
        rod(name, points[i], points[i + 1], radius * thin[0], material, parent, radius * thin[1])
        if i:
            ball(name, points[i], (radius * thin[0],) * 3, material, parent)


def slab(name, outline, thick, material, parent, at=(0, 0, 0), rot=(0, 0, 0), bevel=0.015):
    """A flat shape in the XZ plane, given thickness along Y."""
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, 0, z)) for x, z in outline])
    o = _object(name, bm, material, parent, at, rot)
    for p in o.data.polygons:
        p.use_smooth = False
    s = o.modifiers.new('thick', 'SOLIDIFY')
    s.thickness, s.offset = thick, 0
    b = o.modifiers.new('bevel', 'BEVEL')
    b.width, b.segments = bevel, 2
    return o


def spike(name, at, way, radius, length, material, parent):
    bm = bmesh.new()
    turn = Vector(way).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=radius, radius2=0.012, depth=length, matrix=turn @ Matrix.Translation((0, 0, length / 2)))
    return _object(name, bm, material, parent, at)


def blob(name, parts, material, parent, tufts=()):
    """Ellipsoids and fur tufts melted into one smooth, sculpted shape. A tuft is (root, direction, length)."""
    bm = bmesh.new()
    for at, size in parts:
        _sphere(bm, at, size)
    for at, way, length in tufts:
        d = Vector(way).normalized()
        turn = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=length * FUR_TUFT, radius2=0.004, depth=length * 1.6, matrix=Matrix.Translation(Vector(at) + d * length * 0.35) @ turn)
    o = _object(name, bm, material, parent)
    r = o.modifiers.new('melt', 'REMESH')
    r.mode, r.voxel_size, r.use_smooth_shade = 'VOXEL', 0.022, True
    s = o.modifiers.new('soften', 'SMOOTH')
    s.factor, s.iterations = 0.5, 5
    return o


def box(name, at, size, material, parent, bevel=0.03, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2, matrix=Matrix.Diagonal((size[0], size[1], size[2], 1)))
    o = _object(name, bm, material, parent, at, rot)
    b = o.modifiers.new('bevel', 'BEVEL')
    b.width, b.segments = min(bevel, min(size) * 0.9), 3
    return o


def ring(name, at, radius, thick, material, parent, squash=1.0, height=1.0, tilt=0.0):
    bm = bmesh.new()
    N, K = 48, 12
    v = [[bm.verts.new(((radius + math.cos(b) * thick) * math.cos(a), (radius + math.cos(b) * thick) * math.sin(a) * squash, math.sin(b) * thick * height))
          for b in (k / K * math.tau for k in range(K))] for a in (n / N * math.tau for n in range(N))]
    for n in range(N):
        for k in range(K):
            bm.faces.new((v[n][k], v[(n + 1) % N][k], v[(n + 1) % N][(k + 1) % K], v[n][(k + 1) % K]))
    return _object(name, bm, material, parent, at, (tilt, 0, 0))


def plate(name, at, size, material, parent, low=None):
    """A shell of armour: an ellipsoid cut flat below `low` (or top and bottom when it wraps a chest)."""
    bm = bmesh.new()
    _sphere(bm, (0, 0, 0), size, 48)
    cuts = [(-0.24, -1), (0.23, 1)] if low is None else [(low, -1)]
    for z, way in cuts:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, way), clear_outer=True)
    o = _object(name, bm, material, parent, at)
    s = o.modifiers.new('thick', 'SOLIDIFY')
    s.thickness, s.offset = 0.05, 0
    return o


def cloth(name, at, width, drop, material, trim, parent, lean=0.0):
    """A hanging panel with a pointed hem and a trimmed edge."""
    for part, grow, push, m in (('', 0, 0, material), (' trim', 0.045, 0.02, trim)):
        w, d = width / 2 + grow, drop + grow
        back = 1 if at[1] > 0 else -1
        bm = bmesh.new()
        f = [bm.verts.new((x, y * 0.0, z)) for x, y, z in ((-w, 0, 0.03), (w, 0, 0.03), (w * 0.86, 0, -d * 0.72), (0, 0, -d), (-w * 0.86, 0, -d * 0.72))]
        bm.faces.new(f)
        o = _object(name + part, bm, m, parent, (at[0], at[1] - back * push, at[2]), (lean, 0, 0))
        s = o.modifiers.new('thick', 'SOLIDIFY')
        s.thickness, s.offset = 0.035, 0


def stage(size, span, lift, elevation=38):
    """Empty scene with the shared camera and light. `span` tiles fit in `size` pixels; `lift` is the height at the centre."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 24, True, 3
    s.render.film_transparent = True
    s.render.resolution_x = s.render.resolution_y = size
    s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
    s.view_settings.view_transform = 'Standard'
    s.render.use_persistent_data = True
    e = math.radians(elevation)
    cam = bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    s.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', span
    cam.location = Vector((0, -10 * math.cos(e), lift + 10 * math.sin(e)))
    cam.rotation_euler = (math.pi / 2 - e, 0, 0)
    s.camera = cam
    w = s.world = bpy.data.worlds.new('sky')
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.62, 0.74, 1, 1), 0.6
    for name, rot, power, color, soft in (('key', (0.7, -0.4, 0), 4.0, (1, 0.93, 0.8), 0.25), ('rim', (-1.1, 0.3, 0), 5.0, (0.8, 0.9, 1), 0.2)):
        l = bpy.data.lights.new(name, 'SUN')
        l.energy, l.color, l.angle = power, color, soft
        o = bpy.data.objects.new(name, l)
        s.collection.objects.link(o)
        o.rotation_euler = rot
    return s
