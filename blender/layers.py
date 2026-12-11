"""Photoreal but abstract 3D still or video: an image split into layers (separate from the news clip).

Three glass panes stand one behind another. Each holds one part of a picture (backdrop, object,
detail), which is what "an image split into editable layers with transparency" means. It shows
no product, place, person or logo, so nobody can take it for a photo of the launch.

Run headless (no Blender window needed):
    blender -b -P blender/layers.py -- <out.png> [scale_percent] [samples] [camera_shift] [frames] [engine]

With frames > 1 it renders a short video instead: the three layers slide apart while the camera
drifts round them. <out> is then a frame pattern such as frames/f_####.png. engine is CYCLES
(default, best light) or EEVEE (fast enough for video).

The realism levers from the reference reel, in order of effect: two-colour lighting (warm key,
cool rim), volumetric fog, roughness varied by noise, then filmic tone and grain.
"""
import math
import sys

import bpy

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = args[0] if args else "//layers.png"
SCALE = int(args[1]) if len(args) > 1 else 100
SAMPLES = int(args[2]) if len(args) > 2 else 64
SHIFT = float(args[3]) if len(args) > 3 else 0.0
FRAMES = int(args[4]) if len(args) > 4 else 1
ENGINE = args[5] if len(args) > 5 else "CYCLES"
ONLY = int(args[6]) if len(args) > 6 else 0   # render just this frame of the video, to check it

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color, rough=0.5, metal=0.0, transmission=0.0, noisy=False, emit=None, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Transmission Weight"].default_value = transmission
    p.inputs["Alpha"].default_value = alpha
    if emit:
        p.inputs["Emission Color"].default_value = (*emit[0], 1)
        p.inputs["Emission Strength"].default_value = emit[1]
    if noisy:   # roughness that changes across the surface reads as a real, used material
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 6
        n.inputs["Detail"].default_value = 8
        r = nt.nodes.new("ShaderNodeMapRange")
        r.inputs["To Min"].default_value = rough * 0.3
        r.inputs["To Max"].default_value = min(1, rough * 1.6)
        nt.links.new(n.outputs["Fac"], r.inputs["Value"])
        nt.links.new(r.outputs["Result"], p.inputs["Roughness"])
    return m


def box(name, loc, size, mat, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 4
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


# Model: a dark wet table, three glass panes, one part of the picture on each.
glass = material("glass", (0.92, 0.96, 1.0), rough=0.04, transmission=1.0)
frost = material("frost", (0.85, 0.92, 1.0), rough=0.35, transmission=1.0)
box("table", (0, 0, -0.05), (12, 12, 0.1), material("table", (0.03, 0.03, 0.035), rough=0.25, noisy=True))
for i, y in enumerate((-0.9, 0.0, 0.9)):
    box(f"pane{i}", (0.12 * (1 - i), y, 1.25), (1.7, 0.03, 2.4), frost if i == 2 else glass, bevel=0.012)
    box(f"stand{i}", (0.12 * (1 - i), y, 0.04), (1.8, 0.16, 0.08), material(f"m{i}", (0.6, 0.6, 0.62), 0.3, 1.0), 0.01)
# back pane: the backdrop (a lime panel), middle: the object (orange ball), front: a detail (blue tile)
box("backdrop", (0.12 * -1, 0.95, 1.25), (1.4, 0.02, 2.0), material("lime", (0.55, 0.85, 0.18), rough=0.6, noisy=True))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.42, location=(0.0, 0.06, 1.15), segments=64, ring_count=32)
ball = bpy.context.object
ball.data.materials.append(material("orange", (0.95, 0.36, 0.12), rough=0.3, noisy=True))
bpy.ops.object.shade_smooth()
tile = box("tile", (0.42, -0.86, 1.65), (0.42, 0.02, 0.42), material("blue", (0.15, 0.4, 0.95), rough=0.2), 0.01)
tile.rotation_euler = (0, math.radians(12), 0)


def light(name, kind, loc, energy, color, size=1.0, aim=(0, 0, 1.2)):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, color
    if kind == "AREA":
        d.size = size
    if kind == "SPOT":
        d.spot_size, d.spot_blend = math.radians(45), 0.4
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    scene.collection.objects.link(o)
    o.location = loc
    o.visible_camera = False   # a light is never in the shot
    c = o.constraints.new("TRACK_TO")
    t = bpy.data.objects.new(name + "_aim", None)
    scene.collection.objects.link(t)
    t.location = aim
    c.target = t
    return o


# Lighting: one warm key, one cool rim from behind, a faint fill. Never flat light.
light("key", "SPOT", (-3.2, -3.5, 4.2), 7000, (1.0, 0.78, 0.5), size=0.3)
light("rim", "AREA", (2.6, 3.4, 2.6), 900, (0.45, 0.65, 1.0), size=2.0)
light("fill", "AREA", (3.5, -3.0, 1.0), 20, (0.8, 0.85, 1.0), size=3.0)

# Fog: a world volume so the light beams show.
world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes["Background"].inputs["Color"].default_value = (0.004, 0.005, 0.008, 1)
vol = wn.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.035
wn.links.new(vol.outputs["Volume"], wn.nodes["World Output"].inputs["Volume"])

# Camera: vertical 9:16 with a shallow focus on the middle layer.
cam_data = bpy.data.cameras.new("cam")
cam_data.lens = 50
cam_data.dof.use_dof = True
cam_data.dof.focus_object = ball
cam_data.dof.aperture_fstop = 2.2
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (3.6 + SHIFT, -6.2, 2.3)
tc = cam.constraints.new("TRACK_TO")
tc.target = ball
scene.camera = cam

# Motion: the layers slide apart (the news in one move) while the camera drifts.
if FRAMES > 1:
    scene.frame_start, scene.frame_end = 1, FRAMES
    scene.render.fps = 24
    groups = {-1.0: ("pane0", "stand0", "tile"), 0.0: (), 1.0: ("pane2", "stand2", "backdrop")}
    for way, names in groups.items():
        for n in names:
            o = bpy.data.objects[n]
            o.keyframe_insert("location", frame=1)
            o.location.y += 0.6 * way
            o.keyframe_insert("location", frame=int(FRAMES * 0.75))
    cam.keyframe_insert("location", frame=1)
    cam.location.x -= 1.6
    cam.location.y -= 1.4
    cam.location.z += 0.5
    cam.keyframe_insert("location", frame=FRAMES)
    for o in bpy.data.objects:   # ease in and out, like a real camera move
        if o.animation_data and o.animation_data.action:
            for fc in getattr(o.animation_data.action, "fcurves", []):
                for k in fc.keyframe_points:
                    k.interpolation = "BEZIER"

r = scene.render
if ENGINE == "EEVEE":
    r.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in type(r).bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = SAMPLES
    scene.eevee.use_shadows = True
    scene.eevee.volumetric_tile_size = "4"
    scene.eevee.use_raytracing = True   # glass needs it, or it renders opaque
    for m in bpy.data.materials:
        if hasattr(m, "use_raytrace_refraction"):
            m.use_raytrace_refraction = m.name in ("glass", "frost")
        if m.name in ("glass", "frost"):
            m.surface_render_method = "DITHERED"
else:
    r.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, SCALE
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"
r.film_transparent = False
r.filepath = OUT
r.image_settings.file_format = "PNG"
if ONLY:
    scene.frame_set(ONLY)
    r.filepath = OUT.replace("####", f"{ONLY:04d}")
bpy.ops.render.render(write_still=FRAMES == 1 or bool(ONLY), animation=FRAMES > 1 and not ONLY)
print("WROTE", OUT)
