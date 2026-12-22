# The 26 island board pieces (Gumdrop, 2026-12-22, island cosmetics batch; names + ids: the game repo's shared/Common/IslandItems.luau).
# PenguinoDolphino: "also add new characters. Two characters per island theme. One is bought other is unlocked via achievement. Make
# sure the characters have a solid underside since some camera angles are under the characters."
# Run in Blender (MCP): exec(open(r"C:/Users/Thursday/Documents/Projects/Candyland-Art/Board/build_island_pieces.py").read())
# Uses the shapes and the smiley face of Pets/build_island_pets.py (loaded as a library). Rebuilds the top-level Empty "IslandPieces"
# with one child Empty per piece (Piece_<Key>), exports IslandPieces.fbx + .look.json (one upload; Studio splits them into the board
# place's ServerStorage.ArtCatalog.Piece_<Key>).
# SOLID UNDERSIDE: every piece stands on its own closed disc (base(): a capped cylinder, flat bottom at z = 0) and every shape is a
# closed mesh (spheres, capped cones, boxes, tori, tubes with round ends), so a camera under the board sees a solid bottom, never
# the inside of a shape. Drawn about 2.8 m tall and scaled by SCALE (the ArtCatalog pieces are 1-1.5 studs; the game sizes them).
import bpy, math
PETS_LIBRARY_ONLY = True
exec(open(r"C:/Users/Thursday/Documents/Projects/Candyland-Art/Pets/build_island_pets.py", encoding="utf-8").read())
PETS_LIBRARY_ONLY = False
SCALE = 0.5


def base(p, col, r=0.78):
    p.cone(col, r, r, 0.14, (0, 0, 0.07))
    p.torus(col, r, 0.07, (0, 0, 0.1))


def piece_party_cake(p):
    base(p, "#FFF1DC")
    p.cone("#FFF1DC", 0.72, 0.72, 0.8, (0, 0, 0.55))
    p.torus("#FF82BE", 0.72, 0.09, (0, 0, 0.95))
    p.cone("#FF82BE", 0.5, 0.5, 0.65, (0, 0, 1.3))
    p.torus("#FFFFFF", 0.5, 0.07, (0, 0, 1.62))
    for k in range(8):
        a = 2 * math.pi * k / 8
        p.ball("#E8213B", 0.14, (math.cos(a) * 0.62, math.sin(a) * 0.62, 1.0))
    p.cone("#6FC7FF", 0.07, 0.07, 0.5, (0, 0, 1.88))
    p.ball("#FFD24A", (0.16, 0.16, 0.28), (0, 0, 2.25), rob="Neon")
    p.face((0, 0, 0.55), 0.72, up=0.05)


def piece_cake_digger(p):
    base(p, "#F7DDB0")
    p.ball("#F7DDB0", (1.2, 1.1, 1.3), (0, 0, 0.8))
    p.ball("#F7DDB0", 1.15, (0, 0, 1.7))
    p.ball("#FFC82D", (1.2, 1.2, 0.8), (0, 0, 2.12))
    p.cone("#FFC82D", 0.75, 0.75, 0.06, (0, -0.05, 2.0))
    p.ball("#FFFFFF", 0.22, (0, -0.55, 2.2), rob="Neon")
    for s in (-1, 1):
        p.ball("#F7DDB0", (0.34, 0.34, 0.5), (0.62 * s, -0.1, 0.9))
    p.tube("#8C5A32", [(0.7, -0.35, 0.65), (0.8, -0.4, 1.5)], 0.05)
    p.tube("#B9C3D2", [(0.55, -0.4, 1.5), (0.8, -0.4, 1.6), (1.05, -0.4, 1.45)], 0.06)
    p.face((0, 0, 1.7), 0.57, up=0.0)


def piece_mallow_stack(p):
    base(p, "#FFFCF5")
    for i, col in enumerate(["#FFFCF5", "#FFB0CF", "#FFFCF5"]):
        p.cone(col, 0.6 - i * 0.04, 0.6 - i * 0.04, 0.62, (0, 0, 0.45 + i * 0.66))
        p.torus(col, 0.6 - i * 0.04 - 0.08, 0.08, (0, 0, 0.76 + i * 0.66))
    p.face((0, 0, 1.11), 0.56, up=0.1)


def piece_farmer_mallow(p):
    base(p, "#8CC85A")
    p.cone("#FFFCF5", 0.6, 0.6, 1.6, (0, 0, 0.95))
    p.torus("#FFFCF5", 0.52, 0.08, (0, 0, 1.75))
    p.cone("#5A8CDC", 0.62, 0.62, 0.7, (0, 0, 0.5))
    for s in (-1, 1):
        p.box("#5A8CDC", (0.14, 0.06, 0.6), (0.3 * s, -0.6, 1.05))
        p.ball("#FFD24A", 0.1, (0.3 * s, -0.63, 1.3))
    p.cone("#F5D27A", 1.05, 1.05, 0.06, (0, 0, 1.85))
    p.cone("#F5D27A", 0.5, 0.42, 0.42, (0, 0, 2.08))
    p.torus("#E8213B", 0.48, 0.05, (0, 0, 1.92))
    p.face((0, 0, 1.4), 0.6, up=0.05)


def piece_truffle(p):
    base(p, "#FFD24A")
    p.cone("#FFD24A", 0.55, 0.85, 0.5, (0, 0, 0.35))
    for k in range(12):
        a = 2 * math.pi * k / 12
        p.box("#E7A92E", (0.06, 0.25, 0.46), (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.37), rot=(0, 0, math.degrees(a)))
    p.ball("#6E3C1E", (1.5, 1.5, 1.4), (0, 0, 1.2))
    for x, y, z in [(0.3, -0.5, 1.75), (-0.4, -0.3, 1.8), (0.1, 0.4, 1.85), (-0.2, 0.6, 1.5), (0.6, 0.2, 1.6)]:
        p.ball("#C8966E", 0.12, (x, y, z))
    p.face((0, 0, 1.2), 0.75, up=0.05)


def piece_nugget_miner(p):
    base(p, "#7D4B2D")
    p.ball("#C8824A", (1.1, 1.0, 1.2), (0, 0, 0.8))
    p.ball("#C8824A", 1.1, (0, 0, 1.68))
    p.ball("#5A3320", (1.18, 1.18, 0.8), (0, 0, 2.08))
    p.cone("#5A3320", 0.72, 0.72, 0.06, (0, -0.04, 1.98))
    p.cone("#B9C3D2", 0.14, 0.14, 0.1, (0, -0.56, 2.15), rot=(90, 0, 0))
    p.ball("#FFF5A0", (0.22, 0.08, 0.22), (0, -0.62, 2.15), rob="Neon")
    p.ball("#FFC846", (0.5, 0.42, 0.46), (0.68, -0.25, 0.95))
    p.ball("#C8824A", (0.3, 0.3, 0.42), (-0.6, -0.1, 0.9))
    p.face((0, 0, 1.68), 0.55, up=0.0)


def piece_bean_conductor(p):
    base(p, "#FF6E96")
    p.ball("#FF6E96", (1.2, 1.1, 2.0), (0, 0, 1.1), rob="Glass", tr=0.15)
    p.ball("#FFFFFF", (0.3, 0.1, 0.5), (-0.3, -0.5, 1.45), rot=(0, 20, 0))
    p.cone("#285AB4", 0.5, 0.46, 0.34, (0, 0, 2.15))
    p.cone("#FFD24A", 0.51, 0.51, 0.08, (0, 0, 2.02))
    p.ball("#285AB4", (0.8, 0.5, 0.1), (0, -0.35, 2.0), rot=(-10, 0, 0))
    p.face((0, 0, 1.35), 0.56, up=0.05)


def piece_jelly_engine(p):
    base(p, "#3C3C46", r=0.85)
    p.box("#E8213B", (1.0, 1.4, 0.5), (0, 0.05, 0.45))
    p.cone("#E8213B", 0.42, 0.42, 1.0, (0, -0.2, 0.95), rot=(90, 0, 0))
    p.box("#6FC7FF", (0.9, 0.6, 0.9), (0, 0.45, 1.15))
    p.box("#FFD24A", (1.0, 0.7, 0.1), (0, 0.45, 1.65))
    p.cone("#3C3C46", 0.12, 0.2, 0.5, (0, -0.4, 1.55))
    for s in (-1, 1):
        for y in (-0.4, 0.4):
            p.torus("#FFD24A", 0.18, 0.07, (0.52 * s, y, 0.38), rot=(0, 90, 0))
    p.face((0, -0.68, 0.95), 0.42, up=0.05, look=(0, -1, 0))


def piece_soda_bottle(p):
    base(p, "#64C878")
    p.cone("#78DC96", 0.55, 0.55, 1.4, (0, 0, 0.84), rob="Glass", tr=0.3)
    p.cone("#78DC96", 0.55, 0.2, 0.6, (0, 0, 1.84), rob="Glass", tr=0.3)
    p.cone("#78DC96", 0.2, 0.2, 0.3, (0, 0, 2.28), rob="Glass", tr=0.3)
    p.cone("#E8213B", 0.24, 0.24, 0.12, (0, 0, 2.48))
    p.cone("#FFFFFF", 0.56, 0.56, 0.5, (0, 0, 0.9))
    p.face((0, 0, 0.9), 0.56, up=0.0)


def piece_geyser(p):
    base(p, "#5AC8E6", r=0.85)
    p.cone("#BEF0FF", 0.75, 0.75, 0.16, (0, 0, 0.22), rob="Glass", tr=0.3)
    p.cone("#8CDCFF", 0.4, 0.5, 1.6, (0, 0, 1.0))
    for x, y, z, s in [(0, 0, 1.95, 0.8), (-0.3, 0, 1.85, 0.5), (0.3, 0.05, 1.85, 0.5), (0, -0.25, 2.2, 0.45), (0.15, 0.2, 2.25, 0.4)]:
        p.ball("#FFFFFF", s, (x, y, z))
    p.face((0, 0, 1.05), 0.47, up=0.05)


def piece_pudding_cup(p):
    base(p, "#D2E6FF")
    p.cone("#D2E6FF", 0.55, 0.8, 1.4, (0, 0, 0.84), rob="Glass", tr=0.3)
    p.cone("#7D4B2D", 0.52, 0.72, 1.2, (0, 0, 0.78))
    p.ball("#5A3320", (1.5, 1.5, 0.5), (0, 0, 1.52))
    p.tube("#FF8A3D", [(0.2, -0.1, 1.6), (0.3, -0.2, 2.0), (0.15, -0.35, 2.3)], 0.13)
    p.tube("#78E66E", [(0.15, -0.35, 2.3), (0.0, -0.4, 2.45)], 0.13)
    p.ball(DARK, 0.06, (-0.05, -0.52, 2.5))
    p.ball(DARK, 0.06, (0.08, -0.52, 2.5))
    p.face((0, 0, 0.85), 0.66, up=0.05)


def piece_ginger_soldier(p):
    base(p, "#5A8A2E")
    p.ball("#C8824A", (1.0, 0.9, 1.4), (0, 0, 0.85))
    p.ball("#E8213B", (1.04, 0.94, 0.9), (0, 0, 1.0))
    p.torus("#FFFFFF", 0.42, 0.06, (0, 0, 0.75))
    for z in (0.95, 1.2):
        p.ball("#FFD24A", 0.1, (0, -0.47, z))
    p.ball("#C8824A", 1.0, (0, 0, 1.85))
    p.cone("#28282F", 0.42, 0.46, 0.9, (0, 0, 2.6))
    p.cone("#FFD24A", 0.47, 0.47, 0.08, (0, 0, 2.2))
    p.ball("#E8213B", 0.18, (0, 0, 3.1))
    for s in (-1, 1):
        p.ball("#C8824A", (0.3, 0.3, 0.5), (0.58 * s, 0, 0.95))
    p.face((0, 0, 1.85), 0.5, up=0.0)


def piece_cone(p):
    base(p, "#E7B46A")
    p.cone("#E7B46A", 0.15, 0.62, 1.5, (0, 0, 0.85))
    for k in range(6):
        p.torus("#C8964E", 0.2 + 0.07 * k, 0.025, (0, 0, 0.35 + 0.22 * k))
    p.ball("#96EBBE", (1.3, 1.3, 1.05), (0, 0, 1.75))
    p.ball("#FF96B4", 1.05, (0, 0, 2.45))
    p.ball("#E8213B", 0.28, (0, 0, 3.02))
    p.face((0, 0, 1.75), 0.66, up=0.05)


def piece_astronaut(p):
    base(p, "#B9C3D2")
    p.ball("#FFE65A", (0.95, 0.95, 2.2), (0, 0, 1.25))
    p.ball("#FFFFFF", (1.0, 1.0, 0.7), (0, 0, 0.6))
    p.ball("#BDF0FF", 1.25, (0, 0, 1.95), rob="Glass", tr=0.6)
    p.torus("#B9C3D2", 0.52, 0.08, (0, 0, 1.45))
    p.ball("#E8213B", (0.2, 0.1, 0.2), (0.25, -0.5, 0.75))
    p.face((0, 0, 1.95), 0.47, up=0.0)


def piece_candy_apple(p):
    base(p, "#FFDC6E")
    p.ball("#EB2D3C", (1.5, 1.5, 1.35), (0, 0, 0.92))
    p.ball("#EB2D3C", (0.5, 0.5, 0.3), (0, 0, 1.55))
    p.cone("#E7C48F", 0.07, 0.07, 1.0, (0, 0, 1.95))
    p.ball("#5AB43C", (0.5, 0.2, 0.25), (0.25, 0, 1.68), rot=(0, -20, 0))
    p.ball("#FFFFFF", (0.36, 0.1, 0.22), (-0.42, -0.58, 1.25), rot=(0, 30, 0))
    p.face((0, 0, 0.92), 0.76, up=0.05)


def piece_apple_tower(p):
    base(p, "#B9C3D2", r=0.8)
    for i, (w, col) in enumerate([(1.1, "#FF8CAA"), (0.9, "#FFB4C8"), (0.7, "#FF8CAA")]):
        z = 0.15 + i * 0.75
        p.box(col, (w, w, 0.75), (0, 0, z + 0.375))
        for x in (-0.25, 0.0, 0.25):
            p.box("#BEF0FF", (0.12 * w, 0.02, 0.22), (x * w, -w / 2 - 0.005, z + 0.5))
    p.ball("#EB2D3C", 0.6, (0, 0, 2.62))
    p.cone("#E7C48F", 0.04, 0.04, 0.3, (0, 0, 2.98))
    p.face((0, -0.55, 0.5), 0.55, up=0.0, smile=0.9)


def piece_pilot_taffy(p):
    base(p, "#FFAAC8")
    p.cone("#FFAAC8", 0.55, 0.55, 2.0, (0, 0, 1.12))
    for k in range(5):
        p.torus("#FFFFFF", 0.55, 0.05, (0, 0, 0.4 + 0.3 * k), rot=(12, 0, 0))
    p.ball("#FFAAC8", (1.1, 1.1, 0.5), (0, 0, 2.12))
    p.ball("#8C5A32", (1.0, 1.0, 0.6), (0, 0, 2.35))
    for s in (-1, 1):
        p.torus("#5A3320", 0.13, 0.04, (0.22 * s, -0.48, 2.3), rot=(80, 0, 0))
        p.ball("#BDF0FF", (0.22, 0.05, 0.22), (0.22 * s, -0.5, 2.3), rob="Glass", tr=0.3)
    p.face((0, 0, 1.45), 0.56, up=0.05)


def piece_taffy_jet(p):
    base(p, "#82BEFF", r=0.7)
    p.cone("#B9C3D2", 0.08, 0.08, 0.6, (0, 0, 0.45))
    p.ball("#FFFFFF", (0.7, 2.0, 0.7), (0, 0, 1.0))
    p.box("#82BEFF", (2.2, 0.5, 0.08), (0, -0.05, 1.0))
    p.box("#FF96B4", (0.08, 0.4, 0.6), (0, 0.85, 1.3))
    p.box("#FF96B4", (0.8, 0.3, 0.06), (0, 0.85, 1.05))
    p.ball("#82BEFF", (0.4, 0.5, 0.3), (0, -0.4, 1.3), rob="Glass", tr=0.2)
    p.face((0, -0.65, 1.0), 0.33, up=0.05)


def piece_pumpkin(p):
    base(p, "#5A3C28")
    for k in range(6):
        a = 2 * math.pi * k / 6
        p.ball("#FF8C28", (0.85, 0.85, 1.2), (math.cos(a) * 0.38, math.sin(a) * 0.38, 0.78))
    p.ball("#FF8C28", (1.3, 1.3, 1.25), (0, 0, 0.8))
    p.cone("#5A8A2E", 0.1, 0.07, 0.4, (0, 0, 1.55))
    p.tube("#5A8A2E", [(0, 0, 1.6), (0.25, 0, 1.7), (0.35, -0.15, 1.6)], 0.03)
    p.face((0, 0, 0.8), 0.83, up=0.05)


def piece_ghost_gumdrop(p):
    base(p, "#9A5ADC")
    p.cone("#B482FF", 0.8, 0.45, 1.3, (0, 0, 0.8), rob="Glass", tr=0.35)
    p.ball("#B482FF", (0.9, 0.9, 0.7), (0, 0, 1.45), rob="Glass", tr=0.35)
    p.ball("#DCC8FF", 0.6, (0, 0, 0.9), rob="Neon")
    for x, y, z in [(0.4, -0.4, 1.2), (-0.35, -0.45, 0.7), (0.2, 0.3, 1.6), (-0.3, 0.2, 1.5), (0.55, 0.3, 0.6)]:
        p.box("#FFFFFF", (0.08, 0.08, 0.08), (x, y, z), rot=(30, 45, 0))
    p.face((0, 0, 1.05), 0.66, up=0.0)


def piece_donut_stack(p):
    base(p, "#DCA064")
    for i, col in enumerate(["#784628", "#FF8CC3", "#FFF1DC"]):
        z = 0.35 + i * 0.5
        p.torus("#DCA064", 0.48, 0.26, (0, 0, z))
        p.torus(col, 0.48, 0.2, (0, 0, z + 0.08))
        p.cone("#DCA064", 0.26, 0.26, 0.4, (0, 0, z))
    for k in range(10):
        a = 2 * math.pi * k / 10
        p.box(["#FFD24A", "#6FC7FF", "#E8213B", "#7BE07B"][k % 4], (0.04, 0.12, 0.04),
              (math.cos(a) * 0.5, math.sin(a) * 0.5, 1.58), rot=(0, 0, math.degrees(a) + 60))
    p.face((0, 0, 0.85), 0.72, up=0.0)


def piece_glaze_bot(p):
    base(p, "#8C9BB4")
    p.box("#BECDE1", (1.0, 0.9, 1.0), (0, 0, 0.7))
    p.box("#FF5A9A", (0.5, 0.06, 0.3), (0, -0.46, 0.7))
    p.ball("#BECDE1", (1.0, 0.9, 0.9), (0, 0, 1.55))
    p.box("#28282F", (0.7, 0.08, 0.45), (0, -0.4, 1.6))
    for s in (-1, 1):
        p.tube("#8C9BB4", [(0.55 * s, 0, 0.95), (0.8 * s, -0.2, 0.7)], 0.07)
        p.cone("#8C9BB4", 0.12, 0.04, 0.25, (0.85 * s, -0.25, 0.55))
    p.ball("#FF8CC3", (0.2, 0.2, 0.3), (0.85, -0.25, 0.32))
    p.cone("#8C9BB4", 0.03, 0.03, 0.4, (0, 0, 2.15))
    p.ball("#FFD24A", 0.16, (0, 0, 2.38), rob="Neon")
    p.face((0, -0.02, 1.6), 0.47, up=0.05, cheeks=False)


def piece_sandcastle(p):
    base(p, "#F5D28C", r=0.85)
    p.box("#F5D28C", (1.4, 1.2, 0.7), (0, 0.05, 0.5))
    for s in (-1, 1):
        p.cone("#F5D28C", 0.24, 0.24, 1.0, (0.62 * s, 0.05, 0.65))
        p.cone("#E7B46A", 0.28, 0.0, 0.3, (0.62 * s, 0.05, 1.3))
    p.cone("#F5D28C", 0.42, 0.42, 1.2, (0, 0.05, 1.3))
    p.cone("#E7B46A", 0.46, 0.0, 0.4, (0, 0.05, 2.08))
    p.cone("#8C5A32", 0.02, 0.02, 0.6, (0, 0.05, 2.5))
    p.box("#6FC7FF", (0.36, 0.02, 0.22), (0.18, 0.05, 2.68))
    p.ball("#FFB0C8", 0.16, (-0.45, -0.58, 0.4))
    p.face((0, 0.05, 1.3), 0.42, up=0.05)


def piece_beach_ball(p):
    base(p, "#5AC8E6")
    p.ball("#FFFFFF", 1.7, (0, 0, 1.0))
    for i, col in enumerate(["#E8213B", "#FFD24A", "#3C8CFF"]):
        a = 60 * i
        p.torus(col, 0.83, 0.07, (0, 0, 1.0), rot=(90, 0, a))
    p.ball("#E8213B", 0.24, (0, 0, 1.85))
    for s in (-1, 1):
        p.ball("#28282F", (0.34, 0.08, 0.24), (0.22 * s, -0.8, 1.2), rob="Glass", tr=0.05)
    p.box("#28282F", (0.2, 0.05, 0.05), (0, -0.84, 1.24))
    pts = [(0.25 * t, -0.84 + 0.04 * abs(t), 0.82 + 0.1 * t * t) for t in [i / 5 - 1 for i in range(11)]]
    p.tube(DARK, pts, 0.03)


def piece_cupcake_knight(p):
    base(p, "#B9C3D2")
    p.cone("#6FC7FF", 0.55, 0.72, 0.9, (0, 0, 0.6))
    for k in range(12):
        a = 2 * math.pi * k / 12
        p.box("#4FA8E0", (0.05, 0.05, 0.85), (math.cos(a) * 0.64, math.sin(a) * 0.64, 0.6), rot=(0, 0, math.degrees(a)))
    for i, r in enumerate([0.72, 0.58, 0.42, 0.24]):
        p.torus("#FFF1DC", r - 0.1, 0.17, (0, 0, 1.15 + i * 0.26))
    p.ball("#E8213B", 0.26, (0, 0, 2.18))
    p.box("#B9C3D2", (0.08, 0.06, 1.1), (0.85, -0.2, 1.2))
    p.box("#FFD24A", (0.3, 0.08, 0.08), (0.85, -0.2, 0.75))
    p.cone("#FF96B4", 0.4, 0.4, 0.08, (-0.78, -0.15, 0.85), rot=(90, 0, 70))
    p.face((0, 0, 0.62), 0.66, up=0.05)


def piece_sugar_king(p):
    base(p, "#C882FF")
    p.cone("#B464E6", 0.9, 0.45, 1.6, (0, 0.1, 0.95))
    p.ball("#FFF1DC", (1.0, 0.95, 1.2), (0, 0, 0.95))
    p.torus("#FFFFFF", 0.45, 0.1, (0, 0, 1.55))
    p.ball("#FFDDB4", 1.0, (0, 0, 2.05))
    p.cone("#FFD24A", 0.4, 0.44, 0.3, (0, 0, 2.62))
    for k in range(6):
        a = 2 * math.pi * k / 6
        p.cone("#FFD24A", 0.09, 0.0, 0.25, (math.cos(a) * 0.38, math.sin(a) * 0.38, 2.88))
    p.ball("#E8213B", 0.12, (0, -0.42, 2.64))
    p.tube("#FFD24A", [(0.65, -0.2, 0.5), (0.7, -0.25, 1.9)], 0.05)
    p.ball("#FF96B4", 0.26, (0.7, -0.25, 2.0))
    p.face((0, 0, 2.05), 0.5, up=0.0)


PIECES = [("PartyCake", piece_party_cake), ("CakeDigger", piece_cake_digger), ("MallowStack", piece_mallow_stack),
          ("FarmerMallow", piece_farmer_mallow), ("Truffle", piece_truffle), ("NuggetMiner", piece_nugget_miner),
          ("BeanConductor", piece_bean_conductor), ("JellyEngine", piece_jelly_engine), ("SodaBottle", piece_soda_bottle),
          ("Geyser", piece_geyser), ("PuddingCup", piece_pudding_cup), ("GingerSoldier", piece_ginger_soldier), ("Cone", piece_cone),
          ("Astronaut", piece_astronaut), ("CandyApple", piece_candy_apple), ("AppleTower", piece_apple_tower),
          ("PilotTaffy", piece_pilot_taffy), ("TaffyJet", piece_taffy_jet), ("Pumpkin", piece_pumpkin),
          ("GhostGumdrop", piece_ghost_gumdrop), ("DonutStack", piece_donut_stack), ("GlazeBot", piece_glaze_bot),
          ("Sandcastle", piece_sandcastle), ("BeachBall", piece_beach_ball), ("CupcakeKnight", piece_cupcake_knight),
          ("SugarKing", piece_sugar_king)]


def build_pieces():
    old = bpy.data.objects.get("IslandPieces")
    if old:
        for o in [old] + list(old.children_recursive):
            bpy.data.objects.remove(o, do_unlink=True)
    root = bpy.data.objects.new("IslandPieces", None)
    bpy.context.scene.collection.objects.link(root)
    for i, (key, fn) in enumerate(PIECES):
        p = Pet(key)
        fn(p)
        p.build(root, ((i % 13) * 2.4, 0, -(i // 13) * 2.4), prefix="Piece_", scale=SCALE)
    print("built", len(root.children), "pieces")
    return root


build_pieces()
