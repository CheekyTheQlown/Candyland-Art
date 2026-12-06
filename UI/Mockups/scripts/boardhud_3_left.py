# Board HUD mockup: left edge player list.
def star_pts(cx, cy, r_out, r_in, n=5, rot=-math.pi / 2):
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / n
        pts += [cx + math.cos(a) * r, cy + math.sin(a) * r]
    return pts

group("Left: player list")
px, py, pw = 22, 236, 392
rows = [("PenguinoDolphino", "PieceRed", 0.62, True), ("Gumdrop", "PieceBlue", 0.48, False),
        ("Sprinkles", "PieceGreen", 0.35, False), ("Toffee", "PieceYellow", 0.20, False)]
rh, gap, pad = 86, 12, 18
ph = pad * 2 + len(rows) * rh + (len(rows) - 1) * gap
frosting_panel("Players panel", px, py, pw, ph, r=30)

for i, (name, pc, prog, current) in enumerate(rows):
    cx0 = px + pad
    cy0 = py + pad + i * (rh + gap)
    cw = pw - pad * 2
    shape_fill(name + " card", [("rr", cx0, cy0, cw, rh, 20)], "Cookie")
    ring = layer(name + " card rim")
    sel(("rr", cx0, cy0, cw, rh, 20))
    stroke(ring, "Pink" if current else "Icing", 6 if current else 3)
    none()
    mid = cy0 + rh / 2
    piece_sticker(name + " piece", cx0 + 46, mid, 26, pc, border=5, outline=3)
    text(name + " name", name, cx0 + 88, mid - 15, 26, "Ink", None)
    # progress tube toward the finish
    tx, ty, tw, th = cx0 + 88, mid + 12, cw - 88 - 46, 18
    shape_fill(name + " tube", [("rr", tx, ty, tw, th, 9)], "Wafer")
    fl = layer(name + " progress")
    sel(("rr", tx, ty, max(th, tw * prog), th, 9))
    grad(fl, _mix(pc, "Icing", 0.45), pc, tx, ty, tx, ty + th)
    none()
    shape_fill(name + " progress shine", [("rr", tx + 6, ty + 3, max(4, tw * prog - 12), 4, 2)], "White", 60)
    tr = layer(name + " tube rim")
    sel(("rr", tx, ty, tw, th, 9))
    stroke(tr, "Icing", 2)
    none()
    sticker(name + " finish star", [(("poly", star_pts(tx + tw + 22, ty + th / 2, 17, 8)), "Gold")], border=4, outline=3)

# "your turn" marker on the current player's card: a mint candy arrow pointing at the piece
ay = py + pad + rh / 2
sticker("Turn arrow", [(("poly", [px + pw - 4, ay - 24, px + pw + 34, ay, px + pw - 4, ay + 24]), "Mint")], border=6, outline=4)
end_group()
flush()
print("left done", ph)
