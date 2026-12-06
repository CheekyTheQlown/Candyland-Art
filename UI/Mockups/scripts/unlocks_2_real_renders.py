# Swap the drawn pet stickers for real in-game renders (ViewportFrame captures).
RENDER = r'C:/Users/Thursday/AppData/Local/Temp/claude/s/512996862322/scratchpad/pets_render.jpg'
K0 = 1920 / 2111.0                      # Studio viewport px -> screenshot px
CELL = 340 * K0
cells = [((20 + (i % 3) * 350) * K0, (40 + (i // 3) * 350) * K0) for i in range(6)]
BIG = (1120 * K0, 60 * K0, 640 * K0)

cards = [l for l in img.get_layers() if l.get_name() == "Cards"][0]
prev = [l for l in img.get_layers() if l.get_name() == "Preview"][0]
names = [p[0] for p in PETS]

def drop(group_, prefix):
    pos = None
    for c in list(group_.get_children()):
        if c.get_name().startswith(prefix):
            p = img.get_item_position(c)
            pos = p if pos is None else min(pos, p)
            img.remove_layer(c)
    return pos

def place(group_, pos, name, cx_src, cy_src, src_size, tx, ty, tsize):
    l = Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(RENDER))
    img.insert_layer(l, group_, pos)
    l.set_name(name)
    l.add_alpha()
    # background is exactly Cookie: make it see-through
    Gimp.context_set_sample_threshold(0.09)
    img.select_color(Gimp.ChannelOps.REPLACE, l, color("Cookie"))
    l.edit_clear()
    none()
    k = tsize / src_size
    l.scale(int(1920 * k), int(1048 * k), False)
    l.set_offsets(int(tx - cx_src * k), int(ty - cy_src * k))
    # keep only this pet's cell
    img.select_rectangle(Gimp.ChannelOps.REPLACE, tx, ty, tsize, tsize)
    Gimp.Selection.invert(img)
    l.edit_clear()
    none()
    l.resize_to_image_size()

for i, nm in enumerate(names):
    x = GX + (i % 3) * (CW + CG)
    y = GY + (i // 3) * (CH + CG)
    pos = drop(cards, nm + " picture")
    place(cards, pos, nm + " (live 3D model, in-game render)", cells[i][0], cells[i][1], CELL, x + CW / 2 - 105, y + 2, 210)

pos = drop(prev, "Preview picture")
place(prev, pos, "Preview (live 3D model, in-game render, spins)", BIG[0], BIG[1], BIG[2], pcx - 220, PY + 600 - 0.87 * 440, 440)
flush()
print("real pets in")
