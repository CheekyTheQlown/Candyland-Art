# GIMP mockup scripts (Gumdrop, 2026-12-06)

Python run inside GIMP 3.2 through gimp-mcp (`call_api` exec, pyGObject console):
`exec(open(r'<path>/gimp_ui_kit.py').read())` first, then the others in order.

- `gimp_ui_kit.py`: the candy kit as code: palette tokens + shades (same as UITheme), `candy()`
  hard-candy plate, `frosting_panel()`, `sticker()` (die-cut icon: icing border + licorice outline),
  `text()` (Fredoka One with outline), layer / selection helpers.
- `candy_digits.py`: `candy_number()` = candy digits (UI_Digits_Candy look); `on_light=True` on
  cream panels. (Its bottom half swapped the board HUD's numbers: run only the function part.)
- `boardhud_*` / `unlocks_*`: how Mockup_BoardHUD / Mockup_Unlocks were drawn, in order. They
  were run step by step and patched between steps, so treat them as a record and a parts bin; the
  `.xcf` files are the real source.
- `unlocks_2_real_renders.py` pastes real in-game renders (ViewportFrame captures of the pets) into
  the cards (UI-STYLE 6.1: cosmetics show the real thing).

Paths inside point at a session scratchpad; change them before running again.
- `phone_common.py` + `phone_hud.py` / `phone_unlocks.py` / `phone_howto.py` (2026-12-06): the phone
  mockups (`Mockup_Phone_*`, 800 x 360 points drawn at 2x, real backgrounds from the game, kit PNGs
  from `UI/Kit` and `UI/Icons`). These run start to finish; `Mockup_Phone.xcf` is the sheet of all three.
