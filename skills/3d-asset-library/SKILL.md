---
name: 3d-asset-library
description: "Use when a scene needs 3D assets. Pick, reuse, import them."
version: 1.0.0
author: kuonharuka0810
license: MIT
platforms: [windows, macos, linux]
metadata:
  hermes:
    tags: [3d, blender, usd, assets, simready]
---

# 3D Asset Library

Find props for a scene in NVIDIA SimReady Assets (about 3,300 realistic props, CC BY 4.0), keep one local copy of each, and import them into Blender. The importer also takes files from anywhere else: USD, GLB/glTF, FBX, OBJ, STL, PLY, BLEND. It does not make characters or edit meshes.

## When to Use

- A scene, render or game level needs props, furniture, tools, food, signs or building parts.
- The user gives a 3D file in any listed format to bring into Blender.
- Not for characters or changing a mesh.

## Setup

- Library: `3D-assets` in the home folder (set `ASSET3D_LIB` to move it). The disk must support hard links, such as NTFS; duplicates are hard links.
- Manager, needs Pillow for `preview`: `python -E SKILL_DIR/scripts/assets.py`. `-E` ignores a `PYTHONPATH` set by the agent host, which can break Pillow.
- Blender: tested with 5.2; use the full path to `blender` if it is not on PATH.

## Commands

| Command | Use |
|---|---|
| `search WORD...` | Regex on asset names, local copies first. `--refresh` re-reads the online catalog |
| `preview ASSET... --out sheet.png` | Size, description and thumbnail sheet, before any download |
| `get ASSET...` | Fetch only what is missing, check hashes, print the file to import |
| `list` | Local assets, sizes, damaged copies |
| `credits ASSET... --out CREDITS.md` | Attribution file that CC BY requires |

## Procedure

1. **Write the need list**: object, count, real size, style, where it is seen from. Mark hero props and background props.
2. **Search** with several English synonyms per object. Names are like `furniture_chair_wooden_old_a01`; there is no tag search. Done when every object has candidates or is marked "not in library".
   When the exact object is missing, look for a stand-in by how it will be used (seat, work surface, backdrop), and offer a simple custom model as the alternative.
3. **Preview and look** at the sheet . Reject on style, printed text (many props carry hospital, workshop or French text) and size. Names mislead: `labware_table_seattle_a01` is a cart.
4. **Get** the chosen assets. Prefer `LOCAL` ones when they fit equally well.
5. **Check the import alone** and read size, triangles and missing images:
   `blender -b --factory-startup --python-exit-code 1 -P SKILL_DIR/scripts/blender_assets.py -- FILE...`
   Swap assets whose real size is wrong for the job; do not scale furniture far from 1. `list` prints local paths. Measure before recommending: thumbnails have no scale, and coffee tables look like desks. When the user asks to see an asset, render it beside a known object such as a chair and give the size in centimetres.
6. **Build the scene by script** with `load(path)` and `place(collection, (x, y, z), rotation_z)`. `load` imports each file once, `place` adds instances sharing that mesh. `z` is where the lowest point goes. Objects the library lacks: simple geometry, and tell the user which.
7. **Check the layout in code** (inside the room, resting on its support, no overlaps), then render at least two views and look at them.
8. **Write credits** next to the scene. List mesh or material edits under "Changes".

## Facts about SimReady files

- Metres, Z up. The front usually faces **+X**: rotate 90° to face +Y, -90° to face -Y. Some tables run lengthwise along X instead (`table_metal_stainless_a03`), so compare `size_m` x and y first. Origins vary (a locker's is at its corner), which `place` corrects.
- Each package is USD only, with a UsdPreviewSurface material that Blender reads. The MDL materials and physics are for Omniverse/Isaac; Blender ignores them.
- Triangle counts are high and unrelated to object size: ceiling fan 0.8 M, locker 1.9 M, desk 0.28 M. Instances cost little in Blender; for a game engine, GLB or VRM they need decimating first.
- Textures are 4K. Set `scene.render.use_simplify` and `scene.cycles.texture_limit_render = '2048'`, or VRAM runs short beside a loaded LLM.
- The dataset API's `siblings` list stops at 100,000 files and hides almost half of the assets. The script uses the tree API.

## Pitfalls

- Never edit files inside the library: hard links mean one edit changes every asset sharing that texture. Copy the file to the project first.
- A `.blend` links textures by absolute path into the library. To move it to another machine, pack it (`bpy.ops.file.pack_all()`) and expect a large file.
- Store scenes and renders outside the library.
- An asset already local stays at the revision it was fetched at. There is no update command.

## Verification

- `get` a second time prints `REUSED` and `0.0 MB downloaded`.
- `list` shows no `DAMAGED`.
- Self-test after changing a script: `python -E SKILL_DIR/scripts/test_assets.py` (offline).
