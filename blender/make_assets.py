"""Generate liam.org 3D assets with Blender (no external assets used).

Run headless from the repo root:

    blender --background --factory-startup --python blender/make_assets.py

Outputs:
    assets/hero.png  - transparent 1280x800 render of a gold "LIAM" logo with a crown
    assets/liam.glb  - the same scene as glTF binary
    assets/liam.blend - the editable source scene

Tested against the Blender 4.x Python API.
"""
import math
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, color, metallic=0.0, roughness=0.4, emission=None, strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        # Input was renamed "Emission Color" in Blender 4.0.
        key = "Emission Color" if "Emission Color" in bsdf.inputs else "Emission"
        bsdf.inputs[key].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = strength
    return mat


def make_text(gold):
    bpy.ops.object.text_add(location=(0, 0, 0))
    txt = bpy.context.object
    txt.name = "LIAM"
    txt.data.body = "LIAM"
    txt.data.align_x = "CENTER"
    txt.data.align_y = "CENTER"
    txt.data.size = 2.0
    txt.data.extrude = 0.25
    txt.data.bevel_depth = 0.04
    txt.data.bevel_resolution = 4
    txt.data.space_character = 1.15
    txt.rotation_euler = (math.radians(90), 0, 0)
    txt.data.materials.append(gold)
    # Convert to a mesh so the glTF exporter includes it and we can smooth it.
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.shade_smooth()
    return txt


def make_crown(gold, gem_pink, gem_cyan):
    """A crown built from a tapered cylinder band plus five cone spikes with gems."""
    z = 1.55
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.75, depth=0.35, location=(0, 0, z))
    band = bpy.context.object
    band.name = "CrownBand"
    band.data.materials.append(gold)
    bev = band.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.03
    bev.segments = 3

    for i in range(5):
        a = i / 5 * 2 * math.pi
        x, y = 0.68 * math.cos(a), 0.68 * math.sin(a)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.2, radius2=0.0, depth=0.55,
                                        location=(x, y, z + 0.44))
        spike = bpy.context.object
        spike.name = f"CrownSpike{i}"
        spike.data.materials.append(gold)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(x, y, z + 0.75))
        gem = bpy.context.object
        gem.name = f"CrownGem{i}"
        gem.data.materials.append(gem_pink if i % 2 else gem_cyan)
        bpy.ops.object.shade_smooth()

    # Parent everything to an empty so the crown can be tilted as one piece.
    bpy.ops.object.empty_add(location=(0, 0, z))
    pivot = bpy.context.object
    pivot.name = "Crown"
    for ob in bpy.data.objects:
        if ob.name.startswith("Crown") and ob is not pivot:
            ob.parent = pivot
            ob.matrix_parent_inverse = pivot.matrix_world.inverted()
    pivot.location = (-1.85, 0, 1.0)  # sit on top of the "L"
    pivot.rotation_euler = (math.radians(10), math.radians(-18), 0)
    pivot.scale = (0.75, 0.75, 0.75)
    return pivot


def make_sparkles(emit):
    import random
    random.seed(7)
    for i in range(40):
        loc = (random.uniform(-5, 5), random.uniform(-1.5, 1.5), random.uniform(-2.5, 3))
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.02, 0.07), location=loc)
        s = bpy.context.object
        s.name = f"Sparkle{i}"
        s.data.materials.append(emit)


def setup_camera_and_lights():
    bpy.ops.object.camera_add(location=(0, -13, 1.0), rotation=(math.radians(87), 0, 0))
    cam = bpy.context.object
    cam.data.lens = 50
    bpy.context.scene.camera = cam

    for name, loc, energy, color in [
        ("Key", (4, -6, 6), 1500, (1.0, 0.95, 0.85)),
        ("Rim", (-5, 4, 3), 1200, (1.0, 0.3, 0.65)),
        ("Fill", (-4, -6, -1), 600, (0.25, 0.9, 1.0)),
    ]:
        bpy.ops.object.light_add(type="AREA", location=loc)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.size = 4
        light.data.color = color
        direction = -light.location
        light.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.02, 0.015, 0.06, 1)
    bg.inputs["Strength"].default_value = 0.6


def configure_render():
    scene = bpy.context.scene
    engines = {item.identifier for item in
               bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
    for candidate in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE", "CYCLES"):
        if candidate in engines:
            scene.render.engine = candidate
            break
    if scene.render.engine == "CYCLES":
        scene.cycles.samples = 64
    scene.render.resolution_x = 1280
    scene.render.resolution_y = 800
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(ASSETS / "hero.png")


def main():
    reset_scene()
    gold = material("Gold", (1.0, 0.72, 0.2), metallic=1.0, roughness=0.22)
    pink = material("GemPink", (1.0, 0.2, 0.6), roughness=0.05, emission=(1.0, 0.2, 0.6), strength=2.0)
    cyan = material("GemCyan", (0.2, 0.9, 1.0), roughness=0.05, emission=(0.2, 0.9, 1.0), strength=2.0)
    spark = material("Sparkle", (1, 1, 1), emission=(1.0, 0.9, 0.6), strength=8.0)

    make_text(gold)
    make_crown(gold, pink, cyan)
    make_sparkles(spark)
    setup_camera_and_lights()
    configure_render()

    bpy.ops.render.render(write_still=True)
    bpy.ops.export_scene.gltf(filepath=str(ASSETS / "liam.glb"), export_format="GLB")
    bpy.ops.wm.save_as_mainfile(filepath=str(ASSETS / "liam.blend"))
    print(f"[liam] wrote assets to {ASSETS}")


if __name__ == "__main__":
    main()
