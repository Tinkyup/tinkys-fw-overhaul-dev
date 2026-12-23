"""Isolate the three battle fits for FW 1.2 and check them in Blender 5.0.

Default: inspect the adjacent .blend files, read-only. To extract a fresh set
use --source <directory of fitted comparison scenes> --output <new directory>.
"""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
# Authoring IDs only. Registering runtime entries belongs to the 1.2 packer.
FITS = {
    "Kalla": ("CD_x07", "CD_419a", "CD_007", "W4_017_Bw", 29923, 44241, 173),
    "Mars": ("CD_x04", "CD_420a", "CD_004", "W1_020", 26612, 35323, 184),
    "Credna": ("CD_x06", "CD_414a", "CD_006", "W3_020", 25559, 29432, 160),
}
# Vertices and triangles once kalla_waist.py has removed the middle skirt.
HUNG = (26596, 39378)
# The same once kalla_tier.py has hung the second string of leaves.
TIERED = (29336, 44754)
# The same once kalla_hemtrim.py has added the gold cord on the ruffle hem.
TRIMMED = (29792, 45654)
# The same once kalla_openback.py has removed the jade plate and the back laces.
OPENED = (29391, 45139)
# The same once kalla_fans.py has restored the CD_007 leaves and dropped the two stems.
FANNED = (29259, 44883)
# The same once kalla_vinetops.py has grown the arm vines into the leaves.
GROWN = (29675, 45707)
WEAPON = "Equipment • fitted preview"
COLORS = {
    "Kalla": (.0724, .4107, .179),
    "Mars": (.539, .062191609, 0),
    "Credna": (.019382171, .046664689, .982253253),
}


def load(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    return bpy.context.scene


def frame(camera, objects):
    bounds = [o.matrix_world @ Vector(v) for o in objects if o.type == "MESH" for v in o.bound_box]
    lo, hi = (Vector(map(f, zip(*bounds))) for f in (min, max))
    center = (hi + lo) / 2
    camera.location = center + Vector((0, -9, 0))
    camera.data.ortho_scale = max((hi - lo).x, (hi - lo).z) * 1.12
    return center, camera.data.ortho_scale


def extract(name, source, output):
    target, template, _, weapon, *_ = FITS[name]
    scene = load(source)
    assert scene["unit"] == name and scene["battle_template"] == template
    battle = bpy.data.collections["03  Battle"]
    stage = bpy.data.collections["04  Studio"]
    preview = battle.children[WEAPON]
    keep = set(battle.objects) | set(stage.objects)
    keep.update(obj for obj in preview.objects if obj.get("fw_asset") == weapon)
    for obj in list(bpy.data.objects):
        if obj not in keep:
            bpy.data.objects.remove(obj, do_unlink=True)
    for coll in list(bpy.data.collections):
        if coll not in (battle, stage, preview):
            bpy.data.collections.remove(coll)
    bpy.data.orphans_purge(do_recursive=True)

    # Shift the assembly and its rig together. Never rescale garment vertices.
    for obj in battle.all_objects:
        obj.location.x = 0
    for image in bpy.data.images:
        if image.source == "FILE":
            assert image.packed_file
            # Blender can leave the tail of the old path in the saved buffer.
            image.filepath_raw = " " * 1023
            image.filepath_raw = "//textures/" + image.name
            for packed in image.packed_files:
                packed.filepath = " " * 1023
                packed.filepath = image.filepath_raw

    scene.name = name + " • Battle"
    scene["battle_id"] = target
    del scene["layout"]
    battle.name, stage.name = "Battle", "Studio"
    scene.camera.name = scene.camera.data.name = "Battle front"
    bpy.context.view_layer.update()
    center, scope = frame(scene.camera, battle.objects)
    # The hammer extends well past Credna's hand in the bind pose.
    if name == "Credna":
        wide = scene.camera.copy()
        wide.data = scene.camera.data.copy()
        wide.name = wide.data.name = "Battle with hammer"
        stage.objects.link(wide)
        frame(wide, battle.all_objects)
    scene.render.resolution_x = scene.render.resolution_y = 2400
    scene.render.filepath = "//" + name + ".png"
    for area in bpy.data.screens["Layout"].areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.overlay.show_overlays = False
            space.shading.type = "SOLID"
            space.shading.color_type = "TEXTURE"
            space.shading.light = "FLAT"
            view = space.region_3d
            view.view_location = center
            view.view_distance = scope * 1.28
            view.view_perspective = "ORTHO"
            view.view_rotation = scene.camera.rotation_euler.to_quaternion()
    bpy.context.view_layer.objects.active = None
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(output), compress=True, relative_remap=False)


def check_glow(name, weapon, target):
    group = bpy.data.node_groups[name + " • Weapon glow"]
    assert group["weapon"] == weapon and group["outfit_source"] == target
    assert group.nodes["Master brightness"].outputs[0].default_value == 1
    color = group.nodes["Shared color"].outputs[0].default_value[:3]
    assert (Vector(color) - Vector(COLORS[name])).length < 1e-6
    materials = [(name + " • Battle", name, "Outfit"), (weapon + "_BC", weapon, "Weapon")]
    if name != "Kalla":
        materials.append((name + " • Personal details", name + "_Base", "Outfit"))
    for material, stem, role in materials:
        tree = bpy.data.materials[material].node_tree
        control = tree.nodes["Weapon glow"]
        assert control.node_tree == group
        mask = control.inputs["Mask"].links[0].from_node.image
        assert mask.name == stem + "_EM.png" and mask.colorspace_settings.name == "Non-Color"
        assert tuple(mask.size) == tuple(tree.nodes.active.image.size)
        bsdf = tree.nodes["Principled BSDF"]
        for socket, channel in [("Emission Color", "Color"), ("Emission Strength", role)]:
            link, = bsdf.inputs[socket].links
            assert link.from_node == control and link.from_socket.name == channel
        expected = (5 if name == "Mars" else 7) if role == "Weapon" else 5.5
        assert group.nodes[role + " strength"].inputs[1].default_value == expected


def check_hood(meshes):
    """Check the folded CD_006 hood in Credna's combined personal mesh."""
    obj, = [o for o in meshes if o["fw_shape"] == 11]
    assert obj["source_asset"] == "CD_006" and obj["source_shape"] == 1
    # Source vertex IDs survive compaction and include the UV splits.
    spans = [(98, 101), (398, 505), (3281, 3440), (5758, 6102), (6978, 6998)]
    ids = {i for lo, hi in spans for i in range(lo, hi + 1)}
    # Corners of the original hood triangles seated against the chain and stole.
    anchors = {
        450, 451, 504, 505, 3342, 3345, 3353, 3354, 3356, 3430, 3431, 3432,
        3433, 3436, 5758, 5759, 5760, 5761, 5762, 5767, 5770, 5772, 5774,
        5775, 5779, 5920, 5921, 5922, 5923, 5924, 5929, 5932, 5934, 5936,
        5937, 5941,
    }
    index = obj.data.attributes["fw_vertex"].data
    hood = {s.value: v for s, v in zip(index, obj.data.vertices) if s.value in ids}
    assert hood.keys() == ids
    seams = {}
    for source, v in hood.items():
        weights = {obj.vertex_groups[g.group].name: g.weight for g in v.groups}
        assert 1 <= len(weights) <= 4 and min(weights.values()) > 0
        point = tuple(v.co)
        assert seams.setdefault(point, weights) == weights, ("Split hood seam", source)
        if source in anchors:
            assert weights == {"Jnt_C_Spine2": 1.0}, ("Loose chain or stole", source)
    assert len(seams) == 452
    for side, sign in (("L", 1), ("R", -1)):
        clavicle = f"Jnt_{side}_Clavicle"
        fold = [w.get(clavicle, 0) for p, w in seams.items() if sign * p[0] > .15]
        assert fold and sum(fold) / len(fold) > .25, ("Rigid hood fold", side)
    # Keep the concealed top of the stole below the lining during recovery.
    top = {545, 546, 586, 587, 3441, 3442, 3445, 3447, 3516, 3517, 3520, 3522}
    edge = {s.value: v for s, v in zip(index, obj.data.vertices) if s.value in top}
    assert edge.keys() == top
    for source, v in edge.items():
        # Hood D (apply_hood.py, 2026-12-22) folds lower: its stole top sits at 1.456-1.463.
        lo, hi = (1.45, 1.47) if obj.get("fw_hood") == "D" else (1.48, 1.49)
        assert lo < v.co.z < hi, ("Stole edge outside the fold", source)
        weights = {obj.vertex_groups[g.group].name: g.weight for g in v.groups}
        assert weights == {"Jnt_C_Spine2": 1.0}, ("Loose stole edge", source)


def verify(name, path):
    target, template, base, weapon, vertices, triangles, bones = FITS[name]
    scene = load(path)
    assert scene["unit"] == name and scene["battle_id"] == target
    assert scene["battle_template"] == template
    assert not bpy.data.libraries and not bpy.data.texts and not bpy.data.actions
    assert len(bpy.data.scenes) == 1 and len(bpy.data.armatures) == 1
    assert set(bpy.data.collections.keys()) == {"Battle", WEAPON, "Studio"}
    for image in bpy.data.images:
        if image.source == "FILE":
            assert image.packed_file and image.filepath == "//textures/" + image.name
            assert all(p.filepath == image.filepath for p in image.packed_files)
    coll = bpy.data.collections["Battle"]
    preview = coll.children[WEAPON]
    item, = preview.objects
    assert item["fw_asset"] == weapon and preview.hide_render and preview.hide_viewport
    assert item.active_material.name == weapon + "_BC"
    rig, = [o for o in coll.objects if o.type == "ARMATURE"]
    assert len(rig.data.bones) == bones
    meshes = [o for o in coll.objects if o.type == "MESH"]
    hung = any(o.get("fw_waist_garlands") for o in meshes)
    assert len(meshes) == {"Kalla": 7 if hung else 8, "Mars": 6, "Credna": 5}[name]
    assert len(bpy.data.meshes) == len(meshes) + 1
    if hung:
        vertices, triangles = HUNG
    tiered = any(o.get("fw_second_string") for o in meshes)
    if tiered:
        vertices, triangles = TIERED
    if any(o.get("fw_hem_trim") for o in meshes):
        vertices, triangles = TRIMMED
    if any(o.get("fw_open_back") for o in meshes):
        vertices, triangles = OPENED
    if any(o.get("fw_original_fans") for o in meshes):
        vertices, triangles = FANNED
    if any(o.get("fw_vine_tops") for o in meshes):
        vertices, triangles = GROWN
    assert {o["source_asset"] for o in meshes} == {base, template}
    assert sum(len(o.data.vertices) for o in meshes) == vertices
    assert sum(len(o.data.polygons) for o in meshes) == triangles
    for obj in meshes:
        assert obj["fw_asset"] == template + "_" + name
        assert not obj.hide_viewport and not obj.hide_render
        assert obj.location.length == rig.location.length == 0
        modifier, = obj.modifiers
        assert modifier.type == "ARMATURE" and modifier.object == rig
        assert set(obj.vertex_groups.keys()) <= set(rig.data.bones.keys())
        mesh = obj.data
        assert mesh.uv_layers.active and mesh.attributes["fw_vertex"].domain == "POINT"
        assert all(len(face.vertices) == 3 for face in mesh.polygons)
        for v in mesh.vertices:
            assert abs(sum(g.weight for g in v.groups) - 1) < 1e-5, (obj.name, v.index)
    if name == "Kalla":
        assert len(coll.objects["Kalla • Rear ribbon and gold drops"].data.polygons) == 1512
        # kalla_waist.py removes the middle skirt and hangs the garlands
        # from the waistband. Earlier scenes keep the layer and 32 leaves.
        dress = coll.objects["Kalla • CD_419a_Dress"]
        hung = bool(dress.get("fw_waist_garlands"))
        assert hung != ("Kalla • Apsaras middle skirt" in coll.objects)
        if not hung:
            assert len(coll.objects["Kalla • Apsaras middle skirt"].data.polygons) == 926
        leaves = coll.objects["Kalla • Leaf garlands"]
        assert leaves["leaf_count"] == (44 if leaves.get("fw_second_string") else 22 if hung else 32)
        assert hung or len(leaves.data.polygons) == 7746
        assert leaves["fitted_to"] == ("Kalla • CD_419a_Dress" if hung else "Kalla • Apsaras middle skirt")
        assert leaves["source_asset"] == "CD_007" and leaves["source_shape"] == 1
        assert leaves.active_material == coll.objects["Kalla • Original • CD_007_Dress"].active_material
        hip = coll.objects["Kalla • Apsaras hip jewels"]
        assert hip["source_asset"] == "CD_419a" and hip["source_shape"] == 1
        assert hip.active_material.name == "Kalla • Battle"
        assert (len(hip.data.vertices), len(hip.data.polygons)) == (853,1092)
    if name == "Mars":
        assert len(coll.objects["Mars • Holster and sheath"].data.polygons) == 2432
        coat = coll.objects["Mars • Full-length coat"]
        assert len(coat.data.vertices) == 3132 and len(coat.data.polygons) == 5636
        assert (coat.dimensions - Vector((1.401701, .578974, 1.345246))).length < 1e-5
    if name == "Credna":
        check_hood(meshes)
    check_glow(name, weapon, target)
    print(f"{name} {target}: {vertices} vertices, {triangles} triangles, {bones} bones, {weapon} linked")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if bool(args.source) != bool(args.output):
        parser.error("supply both --source and --output to extract")
    directory = (args.output or ROOT).resolve()
    if args.source:
        directory.mkdir(parents=True, exist_ok=False)
    for name in FITS:
        path = directory / (name + ".blend")
        if args.source:
            extract(name, args.source.resolve() / path.name, path)
        verify(name, path)


if __name__ == "__main__":
    main()
