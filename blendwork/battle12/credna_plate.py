"""Refit Credna’s left pauldron, balance the rear embroidery and restore class studs."""
from pathlib import Path
import sys
import numpy as np


def studs(src):
    return ((12245 <= src) & (src <= 12307)) | ((12705 <= src) & (src <= 12767))


def fitted_mask(mesh, shape):
    src = mesh["src"]
    if shape == 3:
        # The isolated rear shell includes the facing, hem and lining. Collapse
        # interpolates a few source IDs, so include any connected triangles.
        mask = np.zeros(len(src), dtype=bool)
        for start, end in ((0, 14), (532, 745), (1913, 1965), (2494, 3039),
                           (6525, 6856), (7731, 7832), (8289, 8321)):
            mask |= (start <= src) & (src <= end)
        f = mesh["f"]
        while True:
            flags = mask[f]
            mixed = flags.any(1) & ~flags.all(1)
            if not mixed.any():
                return mask
            mask[f[mixed]] = True
    assert shape == 2
    # CD_414a Dress vertex IDs. Both plates include the rim and its UV duplicates.
    return (((14457 <= src) & (src <= 14643)) |
            ((15473 <= src) & (src <= 15626)) |
            ((16188 <= src) & (src <= 16417)) | studs(src))


def keep_fitted(full, reduced, shape):
    result = {}
    triangles = []
    offset = 0
    for mesh, retain in ((reduced, False), (full, True)):
        keep = fitted_mask(mesh, shape) == retain
        selected = keep[mesh["f"]]
        assert (selected.any(1) == selected.all(1)).all(), "Plate merged with another mesh"
        faces = mesh["f"][selected.all(1)]
        if retain:
            assert (len(faces), keep.sum()) == {2: (806, 697), 3: (1976, 1295)}[shape]
        assert len(np.unique(faces)) == keep.sum()
        triangles.append((np.cumsum(keep) - 1 + offset)[faces])
        for key, data in mesh.items():
            if key != "f":
                result.setdefault(key, []).append(data[keep])
        offset += keep.sum()
    result = {k: np.concatenate(v) for k, v in result.items()}
    result["f"] = np.vstack(triangles).astype("i4")
    return result


def embroidery(obj):
    # CD_414a Keep. Match outer vertices and their lining partners so that
    # the material stays thin as the cloth chains fan out. Rows run from
    # the lower edge of the diamonds to the transition above each tip.
    rows = [
        (("30", "31", "40", "41"), [
            (2732, 6567, .067935, .071168, .420366, .440531),
            (2734, 6574, .069694, .072546, .420306, .437454),
            (2737, 6580, .092369, .095506, .398242, .413882)]),
        (("30", "SkirtF0", "40", "41"), [
            (2755, 6582, .170643, .221075, .497256, .111026),
            (2757, 6577, .140058, .214991, .525022, .119930),
            (2758, 6573, .139620, .215090, .525320, .119970),
            (2760, 6564, .093173, .240705, .543897, .122225)]),
        (("10", "11", "20", "21"), [
            (2881, 6727, .411456, .427768, .078941, .081836),
            (2883, 6720, .421196, .438314, .068844, .071646),
            (2886, 6715, .421716, .438794, .068354, .071136)]),
        (("SkirtC0", "10", "11", "20"), [
            (2882, 6726, .214603, .523255, .118969, .143172),
            (2885, 6717, .215080, .525270, .119960, .139690),
            (2892, 6713, .241455, .542362, .123149, .093035)])]
    mesh = obj.data
    pts = {ref.value: v for ref, v in zip(mesh.attributes["fw_vertex"].data, mesh.vertices)}
    for names, pairs in rows:
        groups = [obj.vertex_groups["Jnt_C_" + (s if s.startswith("Skirt") else "ClothCD1__Sk_" + s)]
                  for s in names]
        for outside, inside, *weights in pairs:
            assert (pts[outside].co - pts[inside].co).length < .008
            for v in (pts[outside], pts[inside]):
                for g in [link.group for link in v.groups]:
                    obj.vertex_groups[g].remove([v.index])
                for g, w in zip(groups, weights):
                    g.add([v.index], w / sum(weights), "REPLACE")
    # The two gold surrounds span unequal distances on the texture. Correct
    # along the trim tangent with a smooth falloff into the adjacent cloth.
    uv = mesh.uv_layers.active.data
    for loop in mesh.loops:
        x, y = uv[loop.index].uv
        x, y = 2048*x, 2048*(1-y)
        co = mesh.vertices[loop.vertex_index].co
        if not (290 < y < 470 and abs(co.x) > .18 and co.y > .04):
            continue
        left = x < 385
        d = x - (230 + (y-376)*.065 if left else 550 - (y-384)*.066)
        falloff = max(0, min(1, (72-abs(d))/39)) * max(0, min(1, (85-abs(y-380))/38))
        delta = d * falloff * (-.09 if left else .128)
        if delta:
            uv[loop.index].uv = ((x+delta)/2048, 1-(y+delta*(.14 if left else -.14))/2048)
    mesh.update()


def class_studs(obj, source):
    import bpy
    # The original class BC map is bound only to six separate stud islands.
    image = bpy.data.images.load(str(source))
    image.pack()
    image.filepath_raw = "//textures/" + image.name
    for file in image.packed_files:
        file.filepath = image.filepath_raw
    mat = obj.active_material.copy()
    mat.name = "Credna • Eternal forearm studs"
    tex, = [n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image.name == "Credna_BC.png"]
    tex.image = image
    obj.data.materials.append(mat)
    src = np.array([ref.value for ref in obj.data.attributes["fw_vertex"].data])
    count = 0
    for poly in obj.data.polygons:
        selected = studs(src[poly.vertices[:][0]])
        if selected:
            assert all(studs(src[k]) for k in poly.vertices)
            poly.material_index = len(obj.data.materials) - 1
            count += 1
    assert count == 120


def fit():
    import bpy
    from collections import Counter
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    from prepare import verify
    src = root / "Credna.blend"
    verify("Credna", src)
    obj, = [o for o in bpy.data.collections["Battle"].objects
            if o.type == 'MESH' and o["source_asset"] == "CD_414a" and o["source_shape"] == 2]
    mesh = obj.data
    points = {ref.value: v for ref, v in zip(mesh.attributes["fw_vertex"].data, mesh.vertices)}
    # The inner surface has two extra vertices between widely spaced exterior ribs.
    # Seat them half a shell thickness deeper and blend the same four bone weights
    # as the spanning outer edge. No edits to the front, rim, UVs or skeleton.
    for index, t, a, b, g, h in [(14619, .417, 14575, 14574, 14621, 14620),
                                 (14623, .388, 14576, 14577, 14624, 14622)]:
        v = points[index]
        inner = points[g].co.lerp(points[h].co, t)
        outer = points[a].co.lerp(points[b].co, t)
        target = inner + (inner - outer) * .5
        assert (v.co - target).length < .012
        weights = Counter()
        for k, fac in [(a, 1-t), (b, t)]:
            for link in points[k].groups:
                weights[link.group] += link.weight * fac
        assert len(weights) == 4
        if (v.co - target).length < 1e-7:
            assert all(abs(weights[link.group] - link.weight) < 1e-6 for link in v.groups)
            continue
        print("Lining vertex", index, "shift mm", round((v.co - target).length * 1000, 3))
        v.co = target
        for group in [link.group for link in v.groups]:
            obj.vertex_groups[group].remove([v.index])
        for group, weight in weights.items():
            obj.vertex_groups[group].add([v.index], weight, "REPLACE")
    mesh.update()
    skirt, = [o for o in bpy.data.collections["Battle"].objects
              if o.type == 'MESH' and o["source_asset"] == "CD_414a" and o["source_shape"] == 3]
    if len(obj.data.materials) == 1:
        embroidery(skirt)
        class_studs(obj, Path(sys.argv[sys.argv.index("--") + 2]).resolve())
    assert len(obj.data.materials) == 2
    bpy.context.view_layer.update()
    target = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    assert not target.exists() and src != target
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, relative_remap=False)
    verify("Credna", target)


if __name__ == "__main__":
    fit()
