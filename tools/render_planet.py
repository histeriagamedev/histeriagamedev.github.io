"""Renders the header's loop: a tiny planet with one landmark of each city of City Races, and the taxi driving around it.

    blender -b --factory-startup -P render_planet.py -- <Unity-CityRaces> <output folder> [first frame] [last frame] [step] [percentage]

The planet turns once in LOOP frames under a taxi that stays in the middle, so the last frame joins the first one.
"""
import glob
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
REPO, OUT = args[:2]
FIRST, LAST, STEP, PERCENT = [int(v) for v in args[2:] + ["0", "779", "1", "100"][len(args) - 2:]]
MODELS = os.path.join(REPO, "Assets/Common/Models")
PACKAGE = glob.glob(os.path.join(REPO, "Library/PackageCache/com.santiandrade.citygenerator*/DefaultAssets/Models"))[0]
LOOP, FPS, R = 780, 30, 95.0
ROAD = (4.5, 17.5)  # degrees of latitude, towards the camera
LANDMARKS = [
    ("Paris", "tour-eiffel", 46), ("Cairo", "great-pyramid", 25), ("New York", "statue-of-liberty", 40), ("Rome", "colosseo", 20),
    ("Barcelona", "sagrada-familia", 46), ("Beijing", "temple-of-heaven", 27), ("Tokyo", "tokyo-tower", 46), ("Istanbul", "ayasofya", 30),
    ("Rio de Janeiro", "cristo-redentor", 41), ("Mexico City", "angel-de-la-independencia", 38), ("London", "palace-of-westminster", 40),
    ("Marrakech", "koutoubia", 38), ("Buenos Aires", "obelisco", 40),
]
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
images = {}


def rgb(code):
    """Linear color of an sRGB hex code."""
    channels = [int(code[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels) + (1,)


def paint(name, color=None, image=None, emission=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.85
    shader.inputs["Specular IOR Level"].default_value = 0.2
    if image:
        node = m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = images.setdefault(image, bpy.data.images.load(image, check_existing=True))
        node.interpolation = "Closest"
        m.node_tree.links.new(node.outputs[0], shader.inputs["Base Color"])
    else:
        shader.inputs["Base Color"].default_value = rgb(color)
        shader.inputs["Emission Color"].default_value = rgb(color)
        shader.inputs["Emission Strength"].default_value = emission
    return m


def empty(name, parent=None):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.parent = parent
    return o


def on_planet(theta, phi, yaw=0.0, scale=1.0, height=0.0):
    """A place on the surface: theta along the road, phi towards the camera, both in degrees."""
    return (Matrix.Rotation(math.radians(theta), 4, "Y") @ Matrix.Rotation(math.radians(phi), 4, "X")
            @ Matrix.Translation((0, 0, R + height)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(scale, 4))


def load(path, material, tallest=None, scale=None):
    """Imports a model under an empty of its own. Returns the empty and the scale that gives it the asked height."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    root = empty(os.path.basename(path))
    top = 0
    for o in new:
        if o.type == "MESH":
            o.data.materials.clear()
            o.data.materials.append(material)
            top = max([top] + [(o.matrix_world @ Vector(c)).z for c in o.bound_box])
        if o.parent is None:
            world = o.matrix_world.copy()
            o.parent = root
            o.matrix_world = world
    return root, scale or tallest / top, new


def put(root, parent, matrix):
    root.parent = parent
    root.matrix_parent_inverse = Matrix()
    root.matrix_basis = matrix


def spin(o, turns):
    """Whole turns in the loop, at constant speed: the surface goes to the left."""
    o.rotation_euler = (0, 0, 0)
    o.keyframe_insert("rotation_euler", frame=0)
    o.rotation_euler = (0, -2 * math.pi * turns, 0)
    o.keyframe_insert("rotation_euler", frame=LOOP)
    for layer in o.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:
                        key.interpolation = "LINEAR"


planet = empty("Planet")
spin(planet, 1)

# The ground: a faceted ball with grass, a sea and beaches, in the flat colors of the game.
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=R)
ground = bpy.context.object
ground.parent = planet
for m in (paint("Grass", "#62b83f"), paint("Grass dark", "#4fa336"), paint("Sand", "#f2d58a"), paint("Sea", "#1fa9d8")):
    ground.data.materials.append(m)
waves = [(random.uniform(0, 6.28), Vector([random.gauss(0, 1) for _ in range(3)]).normalized() * random.uniform(1.6, 3.2)) for _ in range(7)]


def sea_level(n):
    return sum(math.sin(w.dot(n) + a) for a, w in waves) / 3


for face in ground.data.polygons:
    n = face.center.normalized()
    level = sea_level(n)
    phi = math.degrees(math.asin(-n.y))
    sea = level < -0.12 and not -32 < phi < 27
    beach = level < 0.02 and not -30 < phi < 25
    face.material_index = 3 if sea else 2 if beach else int(random.random() < 0.3)


def band(name, phi0, phi1, material, lift, theta0=0.0, theta1=360.0, steps=360):
    verts, faces, rows = [], [], max(1, math.ceil((phi1 - phi0) / 2))  # enough rows to follow the ball
    for i in range(steps + 1):
        for row in range(rows + 1):
            verts.append(on_planet(theta0 + (theta1 - theta0) * i / steps, phi0 + (phi1 - phi0) * row / rows, height=lift).translation)
    for i in range(steps):
        for row in range(rows):
            a, b = i * (rows + 1) + row, (i + 1) * (rows + 1) + row
            faces.append((a, b, b + 1, a + 1))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    o.parent = planet
    return o


pavement, asphalt, line = paint("Pavement", "#d9d2c3"), paint("Asphalt", "#34353f"), paint("Line", "#fff6e0")
band("Pavement", ROAD[0] - 2.2, ROAD[1] + 2.2, pavement, 0.45)
band("Road", *ROAD, asphalt, 0.6)
middle = sum(ROAD) / 2
for i in range(78):
    band("Dash", middle - 0.28, middle + 0.28, line, 0.7, i * 360 / 78, i * 360 / 78 + 2.3, 3)

trunk, leaves = paint("Trunk", "#7a4a2b"), [paint("Leaf", c) for c in ("#2f8f3a", "#3fa845", "#57b947")]


def tree(theta, phi, size):
    matrix = on_planet(theta, phi, random.uniform(0, 360), size)
    if phi > 26 and sea_level(matrix.translation.normalized()) < 0.05:
        return
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.35, depth=2.4)
    t = bpy.context.object
    t.data.materials.append(trunk)
    put(t, planet, matrix @ Matrix.Translation((0, 0, 1.0)))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.9)
    t = bpy.context.object
    t.data.materials.append(random.choice(leaves))
    put(t, planet, matrix @ Matrix.Translation((0, 0, 3.4)) @ Matrix.Diagonal((1, 1, 1.15, 1)))


# One landmark per city and, around it, buildings of its neighbourhoods.
for i, (city, landmark, height) in enumerate(LANDMARKS):
    theta = i * 360 / len(LANDMARKS)
    folder = os.path.join(MODELS, "Cities", city)
    palette = paint(city, image=glob.glob(os.path.join(folder, "Textures", "*Palette.png"))[0])
    root, scale, _ = load(os.path.join(folder, "Landmarks", f"landmark-{landmark}.fbx"), palette, tallest=height)
    scale = min(scale, 0.95)
    put(root, planet, on_planet(theta, 1.0 - math.degrees(18 * scale / R) - 1.6, 0, scale))
    houses = sorted(f for f in glob.glob(os.path.join(folder, "Neighbourhoods", "**", "*.fbx"), recursive=True) if "collision" not in f)
    places = [(-11.5, -10, 17), (11.5, -10, 18), (-5, -27, 26), (7, -28, 24), (-13.6, -27, 22), (-9, 26.5, 7), (8, 27.5, 8)]
    for (side, phi, tall), house in zip(places, random.sample(houses, min(len(houses), len(places)))):
        root, scale, _ = load(house, palette, tallest=tall)
        put(root, planet, on_planet(theta + side, phi, random.choice((0, 90, 180, 270)) if phi < 0 else 180, min(scale, 0.62)))
    for _ in range(13):
        tree(theta + random.uniform(-13, 13), random.uniform(33, 62), random.uniform(1.1, 1.9))
    for side in (-13.8, -4.4, 0.2, 4.6):
        tree(theta + side, 22.5 + random.uniform(0, 1.5), random.uniform(0.9, 1.3))

# The taxi in the middle, with company. What goes the same way stays put while the planet turns.
cars = paint("Cars", image=glob.glob(os.path.join(PACKAGE, "Cars", "**", "colormap.png"), recursive=True)[0])
lane, oncoming = middle + 3.1, middle - 3.1


def car(path, material, theta, phi, scale, parent=None, yaw=90):
    root, scale, parts = load(path, material, scale=scale)
    body = empty("Body", parent)
    body.matrix_basis = on_planet(theta, phi, yaw, height=0.7)
    put(root, body, Matrix.Scale(scale, 4))
    beat = random.randint(9, 13)  # frames of a bounce; the loop holds a whole number of them
    bounces = round(LOOP / beat)
    driver = root.driver_add("location", 2).driver
    driver.expression = f"{0.16 if parent is None else 0.1}*abs(sin(frame*{math.pi * bounces / LOOP}))"
    return root


taxi = car(os.path.join(PACKAGE, "Cars", "taxi.fbx"), cars, 0, lane, 5.2)
sign = paint("Sign", "#ffb000", emission=0.6)
bpy.ops.mesh.primitive_cube_add(size=1)
bpy.context.object.data.materials.append(sign)
put(bpy.context.object, taxi, Matrix.Translation((0, 0.2, 1.45)) @ Matrix.Diagonal((0.74, 0.3, 0.24, 1)))
for name, theta in (("CroissantCruiser", -15), ("HotDogCart", 16.5), ("RollingSphinx", 38), ("DancingDragon", -37)):
    folder = os.path.join(MODELS, "PlayerCars", name)
    model = [f for f in glob.glob(os.path.join(folder, "*.fbx")) if "collision" not in f][0]
    car(model, paint(name, image=glob.glob(os.path.join(folder, "Textures", "*.png"))[0]), theta, lane, 4.6)
traffic = empty("Traffic")
spin(traffic, 2)
for i, name in enumerate(("police", "van", "sedan", "garbage-truck", "hatchback-sports", "ambulance", "suv", "delivery", "firetruck")):
    car(os.path.join(PACKAGE, "Cars", name + ".fbx"), cars, i * 40 + random.uniform(-8, 8), oncoming, 4.2, traffic, -90)

cloud = paint("Cloud", "#ffffff", emission=0.25)
for i in range(11):
    base = on_planet(i * 360 / 11 + random.uniform(-9, 9), random.uniform(-26, -16), 0, random.uniform(0.8, 1.35), random.uniform(28, 48))
    for x, z, r in ((-6, 0, 3.4), (-1.5, 1.6, 4.8), (4, 0.6, 3.9), (8, -0.6, 2.6)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r)
        bpy.context.object.data.materials.append(cloud)
        put(bpy.context.object, planet, base @ Matrix.Translation((x, 0, z)) @ Matrix.Diagonal((1.15, 1, 0.78, 1)))

# Light: a warm sun from the left and a sky that is a flat gradient for the camera.
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
sun.data.energy, sun.data.angle, sun.data.color = 3.1, 0.03, (1, 0.93, 0.8)
sun.rotation_euler = (math.radians(42), math.radians(-28), 0)
scene.collection.objects.link(sun)
world = scene.world = bpy.data.worlds.new("Sky")
world.use_nodes = True
nodes, links = world.node_tree.nodes, world.node_tree.links
nodes.clear()
place, split, ramp = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeSeparateXYZ"), nodes.new("ShaderNodeValToRGB")
ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = rgb("#8fe0ff"), rgb("#1478e4")
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.1, 0.75
ramp.color_ramp.interpolation = "EASE"
seen, light, path, mix, out = (nodes.new(n) for n in ("ShaderNodeBackground", "ShaderNodeBackground", "ShaderNodeLightPath", "ShaderNodeMixShader", "ShaderNodeOutputWorld"))
light.inputs["Color"].default_value, light.inputs["Strength"].default_value = rgb("#b9dcff"), 0.75
links.new(place.outputs["Window"], split.inputs[0])
links.new(split.outputs["Y"], ramp.inputs[0])
links.new(ramp.outputs[0], seen.inputs["Color"])
links.new(path.outputs["Is Camera Ray"], mix.inputs[0])
links.new(light.outputs[0], mix.inputs[1])
links.new(seen.outputs[0], mix.inputs[2])
links.new(mix.outputs[0], out.inputs[0])

camera = scene.camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
camera.data.angle, camera.data.shift_y = math.radians(33), 0.04  # the planet low, under the logo and its subtitle
# Tight clip planes: with the default ones, the depth is too coarse at this distance and the windows flicker on the walls.
camera.data.clip_start, camera.data.clip_end = 400, 900
camera.location = (0, -640, 235)
camera.rotation_euler = (Vector((0, 0, 100)) - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(camera)

scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 32
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1920, 1080, PERCENT
scene.render.fps = FPS
scene.frame_start, scene.frame_end, scene.frame_step = FIRST, LAST, STEP
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.compression = 15
scene.render.filepath = os.path.join(OUT, "planet_")
bpy.ops.render.render(animation=True)
