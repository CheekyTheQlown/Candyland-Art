# Writes Board/Look/<Tile>.look.json (parts, colors, positions) for the tiles in the open file. Their meshes are
# already in Roblox, so the game only needs the data. Run for Tiles.blend and Landmarks.blend after changing a
# tile, then run export_studio_data.py:
#   blender -b Board/Tiles.blend --python Board/tools/export_tile_looks.py -- <game repo>/docs/art/tools/export_fbx.py
import bpy, os, sys
ns = {"__name__": "lib"}
exec(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8").read(), ns)
for m in ns["models"]():
    print("LOOK", ns["_write_look"](m, os.path.join(os.path.dirname(bpy.data.filepath), "Look", m.name + ".look.json")))
