"""Import 3D files into Blender by format and place them as instances that share one mesh.

In a scene script:  sys.path.insert(0, '<this folder>'); from blender_assets import load, place
Check files alone:  blender -b --factory-startup --python-exit-code 1 -P blender_assets.py -- a.usd b.glb
"""
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def _usd(p):
    # Scene instancing off: SimReady marks every mesh instanceable, which would nest collections.
    bpy.ops.wm.usd_import(filepath=p, support_scene_instancing=False, import_guide=False, import_proxy=False,
                          import_cameras=False, import_lights=False, set_frame_range=False)


def _blend(p):
    with bpy.data.libraries.load(p) as (src, dst):
        dst.objects = src.objects
    for o in dst.objects:
        bpy.context.scene.collection.objects.link(o)


IMPORTERS = {
    **dict.fromkeys(('.usd', '.usda', '.usdc', '.usdz'), _usd),
    **dict.fromkeys(('.glb', '.gltf'), lambda p: bpy.ops.import_scene.gltf(filepath=p)),
    '.fbx': lambda p: bpy.ops.wm.fbx_import(filepath=p),
    '.obj': lambda p: bpy.ops.wm.obj_import(filepath=p),
    '.stl': lambda p: bpy.ops.wm.stl_import(filepath=p),
    '.ply': lambda p: bpy.ops.wm.ply_import(filepath=p),
    '.blend': _blend,
}


def load(path):
    """Import a file once per .blend; return its collection with size_m, min_m, triangles stored on it."""
    path = Path(path).resolve()
    for c in bpy.data.collections:
        if c.get('asset_source') == path.as_posix():
            return c
    if path.suffix.lower() not in IMPORTERS:
        raise ValueError(f'unsupported format {path.suffix}: {path}')
    before, before_cols = set(bpy.data.objects), set(bpy.data.collections)
    IMPORTERS[path.suffix.lower()](str(path))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH' and not o.hide_render]
    if not meshes:
        raise RuntimeError(f'no visible mesh imported: {path}')
    col = bpy.data.collections.new(path.stem)
    for o in new:
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
    for c in set(bpy.data.collections) - before_cols - {col}:
        if not c.all_objects:
            bpy.data.collections.remove(c)
    # Matrices are only evaluated while the objects are in the scene.
    bpy.context.scene.collection.children.link(col)
    bpy.context.view_layer.update()
    deps, pts, tris = bpy.context.evaluated_depsgraph_get(), [], 0
    for o in meshes:
        me = o.evaluated_get(deps).to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        pts += [o.matrix_world @ v.co for v in me.vertices]
        o.evaluated_get(deps).to_mesh_clear()
    bpy.context.scene.collection.children.unlink(col)
    lo = Vector(map(min, zip(*pts)))
    hi = Vector(map(max, zip(*pts)))
    col['asset_source'], col['size_m'], col['min_m'], col['triangles'] = path.as_posix(), hi - lo, lo, tris
    col['missing_images'] = [i.filepath for o in meshes for s in o.material_slots if s.material and s.material.node_tree
                             for n in s.material.node_tree.nodes if n.type == 'TEX_IMAGE' and (i := n.image)
                             and not i.packed_file and not Path(bpy.path.abspath(i.filepath)).exists()]
    return col


def place(col, location, rotation_z=0.0, scale=1.0, name=None):
    """Add one instance. location = where the centre of the asset's footprint (x, y) and its lowest point (z) go."""
    e = bpy.data.objects.new(name or col.name, None)
    e.instance_type, e.instance_collection, e.empty_display_size = 'COLLECTION', col, .1
    e.rotation_euler.z, e.scale = rotation_z, (scale,) * 3
    lo, size = Vector(col['min_m']), Vector(col['size_m'])
    pivot = lo + Vector((size.x / 2, size.y / 2, 0))
    e.location = Vector(location) - e.rotation_euler.to_matrix() @ (pivot * scale)
    bpy.context.scene.collection.objects.link(e)
    return e


if __name__ == '__main__':
    for f in sys.argv[sys.argv.index('--') + 1:]:
        c = load(f)
        assert load(f) is c, 'second load must reuse the first'
        mats = {s.material.name for o in c.objects if o.type == 'MESH' for s in o.material_slots if s.material}
        print(f"ASSET {c.name}  size_m={[round(v, 3) for v in c['size_m']]}  min_m={[round(v, 3) for v in c['min_m']]}  "
              f"tris={c['triangles']}  materials={len(mats)}  missing_images={list(c['missing_images'])}")
