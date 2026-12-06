# UI_Digits_Candy sheets: candy digits for every number in the UI (UI-STYLE decision 7).
# Needs gimp_ui_kit.py and candy_number (Mockups/scripts/candy_digits.py, function part) loaded first.
# Two sheets, same layout: UI_Digits_Candy (on light panels: thick licorice edge) and
# UI_Digits_Candy_Bordered (icing border + licorice line: over the 3D world / busy backgrounds).
# Layout: cells of CELL_W x CELL_H, GLYPHS left to right in COLS columns; each color takes
# ROWS_PER_COLOR rows, colors in COLORS order. The glyph's centre = the cell's centre.
# Prints each glyph's ink width (outer edge) for the code's spacing table (shared/Common/CandyDigits.luau).
GLYPHS = "0123456789,+x/"
COLORS = ["Pink", "Gold", "Red", "Mint"]
CELL_W, CELL_H, COLS = 96, 128, 7
ROWS_PER_COLOR = 2
SIZE = 96
OUT_DIR = r'C:/Users/Thursday/Documents/Projects/Candyland-Art/UI/Kit/'

def build_sheet(name, on_light):
    global img, parent
    img = start(CELL_W * COLS, CELL_H * ROWS_PER_COLOR * len(COLORS))
    widths = {}
    for ci, token in enumerate(COLORS):
        group("%s %s" % (name, token))
        for gi, ch in enumerate(GLYPHS):
            col, row = gi % COLS, ci * ROWS_PER_COLOR + gi // COLS
            cx, cy = col * CELL_W + CELL_W / 2, row * CELL_H + CELL_H / 2 - 4
            nm = "%s %s '%s'" % (token, "glyph", ch)
            candy_number(nm, ch, cx, cy, SIZE, token, on_light=on_light)
            if ci == 0:
                outer = [l for l in parent.get_children() if l.get_name() == nm + (" outline" if on_light else " border")][0]
                img.select_item(Gimp.ChannelOps.REPLACE, outer)
                ok, nonempty, x1, y1, x2, y2 = Gimp.Selection.bounds(img)
                widths[ch] = (x2 - x1, x1 - col * CELL_W, y1 - row * CELL_H, y2 - row * CELL_H)
                none()
        end_group()
    Gimp.Display.new(img)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, img, Gio.File.new_for_path(OUT_DIR + name + '.xcf'), None)
    dup = img.duplicate(); dup.merge_visible_layers(Gimp.MergeType.CLIP_TO_IMAGE)
    Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, dup, Gio.File.new_for_path(OUT_DIR + name + '.png'), None); dup.delete()
    print(name, {k: v for k, v in widths.items()})

build_sheet("UI_Digits_Candy", True)
build_sheet("UI_Digits_Candy_Bordered", False)
