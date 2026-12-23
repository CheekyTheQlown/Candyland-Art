# The board game's ready check (PenguinoDolphino, 2026-12-23: "update the ready check with a GIMP created image. Simplify it so you
# only have to click the ticket. closing out of it still readys up. also add indicator of who is not ready and who ready up").
# No words (UI-STYLE). Run in GIMP after kit_howto_noob.py (it loads the kit helpers: sticker, star_pts, check_mark, shade...):
#   exec(open(r'<art>/UI/Kit/scripts/kit_howto_noob.py').read()); exec(open(r'<art>/UI/Kit/scripts/kit_ready.py').read()); ready_sheet()
# Icons/UI_Ready.png, 1024 x 1024 (cells in UIAssets.Ready):
#   Machine (0, 0, 512 x 512): the gumball machine without its knob (a silver plate where the knob goes, the ticket slot, the chute)
#   Ticket (512, 0, 512 x 256): a golden candy ticket (a star and a gumball on it, perforation)
#   Knob (512, 256, 256): the machine's knob (code turns it), Waiting (768, 256): a lavender badge with an hourglass,
#   Ready (512, 512): a green badge with a check, Gumball (768, 512): a white gumball (tinted by code: the seat's color),
#   Hand (0, 512): a white glove pointing up (code turns it to point at the ticket)

def ready_sheet(save_it=True):
    global img
    start(1024, 1024)
    # ---- the machine ----
    gum = [("Pink", 196, 150), ("Gold", 262, 112), ("Blue", 320, 168), ("Mint", 226, 226), ("Purple", 296, 248), ("Red", 160, 236),
           ("Gold", 350, 236), ("Mint", 140, 170), ("Pink", 262, 290), ("Blue", 190, 296), ("Red", 330, 300)]
    parts = [(("rr", 216, 22, 80, 34, 12), "#D8323F"), (("circ", 256, 22, 16), "Gold"),       # the cap and its ball
             (("circ", 256, 200, 158), "#E6F6FF")]                                              # the glass globe
    parts += [(("poly", [128, 352, 384, 352, 414, 500, 98, 500]), "Red"),                     # the body
              (("rr", 112, 330, 288, 38, 16), "#D8323F"),                                       # the collar
              (("circ", 196, 428, 52), "#EDE8F4"),                                              # the knob's plate
              (("rr", 296, 384, 90, 34, 14), "Gold"), (("rr", 306, 394, 70, 14, 7), "Outline"), # the ticket slot
              (("rr", 286, 438, 106, 50, 20), "Outline"), (("rr", 292, 442, 94, 18, 8), "#5A4650")]  # the chute and its flap
    sticker("Machine", parts, border=10, outline=6)
    for i, (c, x, y) in enumerate(gum):  # the gumballs in the globe, each outlined
        sticker("Machine gumball %d" % i, [(("circ", x, y, 28), c)], border=0, outline=4)
        shape_fill("Machine gumball %d shine" % i, [("ell", x - 16, y - 18, 12, 8)], "White", 70)
    shape_fill("Machine globe shine", [("ell", 140, 82, 74, 128)], "White", 55)
    shape_fill("Machine globe shine 2", [("ell", 330, 92, 26, 26)], "White", 70)
    shape_fill("Machine body shine", [("poly", [146, 372, 196, 372, 176, 486, 122, 486])], "White", 25)

    # ---- the ticket ----
    tx, ty = 512, 0
    parts = [(("rr", tx + 40, ty + 44, 432, 168, 30), "Gold"),
             (("rr", tx + 66, ty + 66, 380, 124, 20), "#FFE89A")]
    sticker("Ticket", parts, border=10, outline=6)
    for k in range(6):  # perforation
        shape_fill("Ticket perforation %d" % k, [("rr", tx + 178, ty + 74 + k * 20, 8, 12, 4)], "#E0A92E")
    sticker("Ticket star", [(("poly", star_pts(tx + 122, ty + 128, 40, 18)), "White")], border=0, outline=4)
    sticker("Ticket gumball", [(("circ", tx + 316, ty + 128, 46), "Pink")], border=0, outline=4)
    shape_fill("Ticket gumball shine", [("ell", tx + 290, ty + 100, 22, 16)], "White", 75)
    for sx, sy in [(tx + 386, ty + 98), (tx + 404, ty + 160), (tx + 236, ty + 150)]:
        sticker("Ticket sparkle %d" % sx, [(("poly", star_pts(sx, sy, 12, 4, n=4)), "White")], border=0, outline=3)
    shape_fill("Ticket shine", [("rr", tx + 70, ty + 56, 300, 10, 5)], "White", 50)

    # ---- the knob ----
    cx, cy = 640, 384
    sticker("Knob", [(("circ", cx, cy, 96), "#F2EEF8"), (("rr", cx - 24, cy - 88, 48, 176, 22), "Red"), (("circ", cx, cy, 24), "Gold")],
            border=8, outline=6)
    shape_fill("Knob shine", [("ell", cx - 70, cy - 66, 40, 26)], "White", 70)

    # ---- waiting: an hourglass ----
    cx, cy = 896, 384
    sticker("Waiting", [(("circ", cx, cy, 100), "#B9A8D0")], border=8, outline=6)
    sticker("Waiting glass", [(("rr", cx - 50, cy - 66, 100, 16, 6), "#8A5A44"), (("rr", cx - 50, cy + 50, 100, 16, 6), "#8A5A44"),
                              (("poly", [cx - 38, cy - 50, cx + 38, cy - 50, cx + 4, cy, cx + 38, cy + 50, cx - 38, cy + 50, cx - 4, cy]), "White")],
            border=0, outline=4)
    shape_fill("Waiting sand top", [("poly", [cx - 24, cy - 34, cx + 24, cy - 34, cx, cy - 6])], "Gold")
    shape_fill("Waiting sand bottom", [("poly", [cx - 30, cy + 48, cx + 30, cy + 48, cx, cy + 22])], "Gold")

    # ---- ready: a green check ----
    cx, cy = 640, 640
    sticker("Ready", [(("circ", cx, cy, 100), "#4CC46A")], border=8, outline=6)
    check_mark("Ready check", cx, cy + 4, 62, "White")
    shape_fill("Ready shine", [("ell", cx - 70, cy - 70, 40, 26)], "White", 50)

    # ---- a white gumball (tinted by code) ----
    cx, cy = 896, 640
    sticker("Gumball", [(("circ", cx, cy, 96), "White")], border=8, outline=6)
    shape_fill("Gumball shade", [("ell", cx - 66, cy + 14, 132, 62)], "#CFCFD8", 45, feather=12)
    shape_fill("Gumball shine", [("ell", cx - 56, cy - 62, 44, 30)], "White")

    # ---- a glove pointing up ----
    hx, hy = 128, 640
    sticker("Hand", [(("rr", hx - 22, hy - 104, 44, 120, 22), "White"),            # the finger
                     (("rr", hx - 58, hy - 20, 116, 104, 34), "White"),            # the palm
                     (("rr", hx + 8, hy - 30, 36, 56, 18), "White"), (("rr", hx + 30, hy - 20, 34, 52, 17), "White"),  # folded fingers
                     (("rr", hx - 84, hy - 4, 48, 34, 17), "White"),                                                  # the thumb
                     (("rr", hx - 62, hy + 74, 124, 36, 14), "#FFB0CF")],          # the cuff
            border=8, outline=6)
    shape_fill("Hand nail line", [("rr", hx - 10, hy - 94, 20, 6, 3)], "#E8DDEA")
    flush()
    if save_it:
        save("UI_Ready", "Icons")
    return img
