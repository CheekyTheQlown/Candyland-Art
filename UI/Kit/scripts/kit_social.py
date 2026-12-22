# The thank-you stand's pictures (2026-12-22, PenguinoDolphino: "add a little display of the circus clown character in the hub to
# notify the player what they need to do to unlock all thank-you gifts"). Hub: ClownStand (the sign) + SocialPrompts.
# Needs gimp_ui_kit.py, howto_1.py's helpers and kit_howto.py's part above "build everything" (save, asset), like kit_hud.py.
#   UI_Icons_Social (Icons/): 512 x 256, two 256 stickers (names in UIAssets.SocialIcon):
#     ThumbUp   a pink candy thumbs-up (rate the game; the favorite uses the HUD's gold Star)
#     Community a gumball buddy in a clown hat with a red nose (join the Qlown Studio community)

def thumb_up(x, y):
    # the fist (a rounded block), the thumb up on top, three finger lines, a cuff
    return [(("rr", x + 40, y + 120, 52, 100, 14), "Red"),
            (("rr", x + 30, y + 112, 72, 18, 8), "Icing"),
            (("rr", x + 92, y + 110, 120, 112, 40), "Pink"),
            (("rr", x + 108, y + 30, 56, 120, 28), "Pink"),
            (("ell", x + 118, y + 40, 22, 40), "White", 55.0),
            (("rr", x + 150, y + 140, 54, 10, 5), "#D9507F"),
            (("rr", x + 150, y + 166, 54, 10, 5), "#D9507F"),
            (("rr", x + 150, y + 192, 50, 10, 5), "#D9507F")]

def community(x, y):
    s = buddy(x + 128, y + 150, 70, "Blue")
    hat = [(("poly", [x + 88, y + 96, x + 168, y + 96, x + 128, y + 30]), "Red"),
           (("poly", [x + 102, y + 74, x + 154, y + 74, x + 145, y + 58, x + 111, y + 58]), "Icing"),
           (("circ", x + 128, y + 32, 13), "Gold")]
    puffs = [(("circ", x + 58, y + 128, 22), "#FF8CC3"), (("circ", x + 198, y + 128, 22), "#FF8CC3"),
             (("circ", x + 62, y + 164, 18), "#B784FF"), (("circ", x + 194, y + 164, 18), "#B784FF")]
    nose = [(("circ", x + 128, y + 142, 15), "Red"), (("circ", x + 123, y + 137, 5), "White")]
    return puffs + s + hat + nose

def social_sheet():
    sticker("ThumbUp", thumb_up(0, 0), border=12, outline=8)
    sticker("Community", community(256, 0), border=12, outline=8)

exec(open(r"C:/Users/Thursday/Documents/Projects/Candyland-Art/UI/Kit/scripts/kit_play.py", encoding="utf-8").read().split("def play_sheet")[0])  # buddy()
asset("UI_Icons_Social", 512, 256, "Icons", social_sheet)
print("saved UI_Icons_Social")
