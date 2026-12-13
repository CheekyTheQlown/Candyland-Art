# The board map in Blender

Everything Gumdrop did in Blender on 2026-12-12 and 2026-12-13, how the files work now, and how to change or add a model.
Studio side of the same story: the game repo's `docs/systems/map-kit.md`. Pictures of all 286 models: [Catalog/](Catalog/README.md).

**The rule (PenguinoDolphino): shapes and colors are made in Blender, the arrangement is made in Roblox Studio.**
Nobody re-uploads the map for a small change: change one model here, upload that one model, and every copy of it on the
board gets the new shape where it stands.

## 1. The sizes, read this first

- Model at **kit size**: 1 Blender m = 1 stud, like before. A path tile is 4 x 4 m.
- The board shows everything **bigger** since 2026-12-13: buildings, tracks and hills **3.2x**, loose candy, plants and path
  tiles **2.5x**. Studio does that, per copy. So don't scale anything up in Blender.
- Want something 20 studs wide on the board? Make it 20 / 3.2 = 6.25 m wide here (a plant: 20 / 2.5 = 8 m).
- The game pieces (2.4 studs small, 5.2 big) and the players (about 5 studs) were **not** scaled.
- Front = **-Y**, up = +Z, origin at the foot. Blender +X arrives on Roblox **-X** (a turn, not a mirror).

## 2. The files

| File | What's in it |
|---|---|
| `Kit/Common.blend` | 43 models that several regions use (bushes, crystals, lollipops, gumdrops...) |
| `Kit/<Region>.blend` (12) | the models only that region uses |
| `Tiles.blend`, `Landmarks.blend` | one of each path tile; the landmark tiles, Start podium, Sprinkle Bridge |
| `BoardMap.blend` | the whole small map put together, **to look at** (it links the others) |
| `Pawns.blend`, `LollipopPull.blend`, `TaffyTower.blend` | game pieces and the start show. Not part of the kit: export with the game repo's `docs/art/tools/export_fbx.py` |
| `Archive/CandyPathTiles.blend` | the old all-in-one file. **Don't edit it**: nothing reads it any more |
| `kit.json` | every model with its version and what is live in Roblox. Written by `kit.py`, never by hand |
| `Upload/` | the packs `kit.py` writes for one upload. Not in git |

Collections inside a `Kit/` file:
- **`Models`**: every model once, side by side on a shelf. The object's name = the model's name. **This is what you edit.**
- **`Ground`**: the region's ground, paths, water, cliffs, and `Details` (tiny sprinkles and tufts merged together). See section 5.
- **`Ref_Layout`**: how the region looked at the start. Only to see a model in its surroundings. Moving things in it does
  nothing: the real arrangement is in Studio. It shares its meshes with `Models`, so it changes along when you edit a shape.
- `Ref_Preview`: a sun for rendering. Anything named `Ref_`, `Preview_`, `Blockout` is never exported.
- Region files **link** the shared models from `Common.blend`. Change a shared one in `Common.blend`, not in the region.

Keep the folder layout: the files find each other by relative path.

## 3. Change a model

1. Find it in the [catalog](Catalog/README.md), open its file, edit the mesh of the object in `Models` (Edit Mode). Keep its
   **name and origin**. Any number of materials is fine. Save.
2. Both repos next to each other in one folder (else set `CANDYLAND_GAME` to the game repo's folder). From the art repo:
   ```
   blender -b --factory-startup --python Board/tools/kit.py -- build
   ```
   It compares every model with the last upload and prints what changed ("286 models, 1 changed"). Only those go to
   `Board/Upload/<File>.fbx`. It also refreshes `kit.json` here and `KitData.json` in the game repo. Running it twice does no harm.
3. Then the Studio half. **Taffy: you can stop here.** Commit the `.blend` + `kit.json` (art repo) and `KitData.json` (game repo),
   push, and leave a note with the model's name: Gumdrop runs `build` again (same pack comes out) and does steps 4 and 5.
   Reason: Studio gets `KitData.json` through Rojo, and only one person may have Rojo connected.
4. Upload each pack once (permanent asset), then in the board place, Edit mode:
   `require(game.ServerStorage.MapKit:Clone()).pull({ assetId, ... })`. It checks the sizes before it changes anything.
5. "Everything up to date" -> `kit.py -- done`, commit `kit.json`. Never run `done` before the packs are in Studio:
   the exporter would think Roblox already has the new shape and leave it out next time.

## 4. Add, recolor, remove

- **First look in the catalog.** A resized or recolored copy of an existing model costs almost nothing; a new shape is one more
  mesh to store and draw.
- **New model:** a new object in a `Models` collection: origin at the foot, only letters, digits and `_` in the name, one or more
  materials from `_Palette.blend`. Used in several regions -> `Common.blend`. Then section 3. It lands in
  `ServerStorage.Kit.<File>` in Studio; somebody places copies from there.
- **A whole new zone** (the black licorice castle, later): a new file `Kit/<Name>.blend` with a `Models` collection; `kit.py` finds it
  by itself. No `Ground` needed: ground is made in Studio now.
- **One object = one part in Roblox**, however many colors: `kit.py` paints the colors into the mesh (vertex colors).
  A model with a **single** material stays plain, and Studio can give each copy another color. Want something recolorable in
  Studio? Make that bit its own one-color model.
- **See-through** costs phones most. Only `GummySlide` and `GummyBear` have it: custom property `see_through` = 1 on the object
  makes its `Gummy_` materials a second, see-through part. Everywhere else Gummy colors are solid.
- **Thin sheets** (sails, leaves): Roblox draws only the front. `kit.py` finds open sheets and marks them double-sided.
- **Limits:** 20,000 triangles per mesh (Roblox; `kit.py` stops if you go over). Budgets: STYLE.md section 6.
- **Renaming = a new model.** Placed copies keep the old one. Don't rename unless you mean that.
- **Removing:** delete it here, `kit.py` reports "GONE"; placed copies stay in Studio until someone deletes them.
- After adding, renaming or reshaping models: `blender -b --factory-startup --python Board/tools/catalog.py` renews the pictures and the list.

## 5. Ground: no longer made here

On the big board (2026-12-13) the ground is Roblox **terrain** and the path is laid by a script along the spaces. So:
- Editing hills, ground or paths in a `Ground` collection **changes nothing in the game** any more.
- Water, goo, piers, cliff edges and `Details` on the board are enlarged copies of these meshes, and they are not connected to the
  kit either: a change here doesn't reach them yet. To do (open, nobody has it): make them real kit models.
- The small board still uses the `Ground` models; it waits in `ServerStorage.Board_Small` as a backup.

## 6. What was done to the old file (2026-12-12 and 13)

`CandyPathTiles.blend` was one file with 905 objects, so only one of us could work at a time, and "export all" also exported
reference copies, slot markers and the preview ground. The art was merged by color across a whole region ("all white frosting"),
so changing one candle meant uploading Frosting Plains again. In steps:
1. **Split** into Tiles, Landmarks, Pawns, one file per region, and BoardMap. The result matched the original to about 1% of a tile.
2. **Cut into single objects**: about 900 placed objects turned out to be 256 different models. With tiles, landmarks and
   ground: **286 models, 347 meshes, about 311,000 triangles stored**. First version kept separate `Regions/` files and `Props.blend`;
   both are gone (git history has them).
3. **`kit.py`** written: one command, exports only what changed. Tested with the donut smokestack: one upload, and a copy that had been
   moved, stretched and tinted in Studio kept all that.
4. Draw calls on the board went from 669 to about 360 for the same picture.

What looks different from your original, on purpose:
- Start podium **pink** (was mint); space 60 (Lose a Turn) has an **orange** base. Both decided by PenguinoDolphino.
- Gummies are solid, except the slide and its bears.
- Gummy Slide 31,500 -> 16,300 triangles and donut smokestack 9,200 -> 4,600 (the first was over Roblox's limit).
- Similar bushes and crystals now share a few shapes (`Bush_A..D`, `Crystals_A..E`).
- The Taffy Tower tile is the new one (tower + slingshot); the old file still had the old tower.
- Seven empty meshes deleted. Nothing else was reshaped.

## 7. Tools in `tools/`

| Tool | What for |
|---|---|
| `kit.py` | the exporter (`build`, `done`) |
| `catalog.py` | pictures + list of every model in `Catalog/`. Reads `placed.json`: how many copies stand on the board and how big (a snapshot from Studio, 2026-12-13) |
| `claude_lib.py` | the modelling helpers the regions were built with (box, cyl, sph, torus, tube). Its `Acc.build()` shifts by (0, -360, 0): undo that, or use `mk()` |
| `export_track.py` | the 101 space positions from `BoardMap.blend` to the game repo's `TrackLayout.luau`. **Only for a fresh start**: it describes the small board |

Things that cost us time:
- `--factory-startup` in every background run: add-ons otherwise get in the way. Windows path:
  `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`.
- Scripts open and close the .blend files themselves: save and close yours first, or you'll overwrite each other.
- Material colors are read from the Principled BSDF's Base Color, not from the viewport color. Roughness, coat and emission don't
  travel to Roblox: material (SmoothPlastic, Glass, Neon) is set there.
- Uploads take a few seconds to be processed. "Pending" isn't an error: don't upload twice.
