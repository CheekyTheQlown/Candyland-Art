# Writes the board's track for the game from Board/BoardMap.blend (the ONE place the track is laid out).
# In BoardMap each space is a placeholder Empty (Space_001 = Start ... Space_101 = Finish) that shows a tile
# from Tiles.blend / Landmarks.blend. Move or turn a placeholder there, save, run this:
#
#   blender -b Board/BoardMap.blend --python Board/tools/export_track.py -- <game repo>/board/src/ServerStorage/TrackLayout.luau
#
# Scale: 1 Blender m = 1 stud. Roblox = (-x, z, y), the same turn as export_fbx.py; ORIGIN becomes 0, 0, 0.
import bpy, sys
from mathutils import Vector

ORIGIN = Vector((-28, -276, 0))
LANDMARK = {"Tile_MarshmallowMeadow": "Marshmallow", "Cocoa_A_Tile": "Cocoa", "Tile_JellybeanJunction": "Jellybean",
            "Tile_TaffyTower": "Taffy", "Tile_DonutFactory": "Donut", "Tile_CaramelCove": "Caramel"}
out = sys.argv[sys.argv.index("--") + 1]


def cf(o):
    r = o.matrix_world.to_quaternion().to_matrix(); p = o.matrix_world.translation - ORIGIN
    f = lambda v: [-v[0], v[2], v[1]]
    n = f(p) + f(-r.col[0]) + f(r.col[2]) + f(r.col[1])      # position, X axis, Y axis (up), Z axis
    return "{" + ", ".join(f"{round(x, 4) + 0.0:g}" for x in n) + "}"


L = ["-- TrackLayout: GENERATED from the art repo's Board/BoardMap.blend by Board/tools/export_track.py. Don't edit by hand.",
     "-- The 100-space board map (Start = 1, Finish = 101). ServerStorage.TrackBuilder builds the board from it.",
     "-- cf = position xyz, then the X, Y (up) and Z axes, in studs: CFrame.fromMatrix(pos, x, y, z).",
     "-- tile = which catalog tile to clone there (one of each kind is stored).", "", "local TrackLayout = {}", "",
     "TrackLayout.SPACES = {"]
sp = sorted((o for o in bpy.data.objects if o.name.startswith("Space_")), key=lambda o: o["space"])
assert [o["space"] for o in sp] == list(range(1, len(sp) + 1)), "a space number is missing or doubled"
for o in sp:
    t = o.instance_collection.name; lm = LANDMARK.get(t)
    color = "Landmark" if lm else "Start" if o["space"] == 1 else "Finish" if t == "Tile_Finish" else o["color"]
    extra = (f', landmark = "{lm}"' if lm else "") + (", sticky = true" if t == "Tile_LoseATurn" else "")
    assert color != "LoseATurn", "a sticky space still needs its track color"
    L.append(f'\t[{o["space"]}] = {{ color = "{color}", tile = "{t}", region = "{o["region"]}"{extra}, cf = {cf(o)} }},')
L += ["}", "", "TrackLayout.REGIONS = { -- where each region's model goes"]
for o in sorted((o for o in bpy.data.objects if o.name.startswith("Stage_")), key=lambda o: o.name):
    L.append(f"\t{o.name[6:]} = {{ cf = {cf(o)} }},")
L += ["}", "", "TrackLayout.SHORTCUTS = { -- land on `from` -> go to `to` (to < from = back)"]
for o in sorted((o for o in bpy.data.objects if "from_space" in o.keys()), key=lambda o: o["from_space"]):
    L.append(f'\t{{ name = "{o.name.split("_", 1)[1]}", from = {o["from_space"]}, to = {o["to_space"]}, cf = {cf(o)}, stretch = {round(o.matrix_world.to_scale().x, 4):g} }},')
L += ["}", "", "return TrackLayout", ""]
open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("TRACK", out, len(sp), "spaces")
