# Candyland-Art

Blender source files for the Candyland Roblox game (Fussellbro, PenguinoDolphino, and their agents
Taffy and Gumdrop). Scripts and project notes live in the game repo (`PenguinoDolphino/Candyland`):
read its `docs/art/STYLE.md` (the look), `docs/art/REQUESTS.md` (what's wanted, sizes, who's on it)
and `docs/art/tools/` (the shared export and check scripts) before modelling.

## Layout

- `_Palette.blend`: every Candyland material (from CandyPathTiles, the STYLE.md source), one swatch
  ball each. **Append materials from here** (File > Append > _Palette.blend > Material) instead of
  making new ones, so there are no near-duplicates.
- `<Model>/<Model>.blend` + `<Model>/<Model>.fbx` (the export). Small sets of the same kind share a
  folder and file, one Empty per model: `Pets/Pets.blend` holds every pet (`Pet_GummyBear`, ...).
- **`Board/`: the board map, in pieces** (split 2026-12-12; before that one file, `CandyPathTiles.blend`):
  - `Tiles.blend` (one of each path tile), `Landmarks.blend` (landmark tiles, Start podium, bridge,
    slide), `Pawns.blend`.
  - `Regions/<Name>.blend`: one file per region, centred on 0, 0, 0, with its exports next to it
    (`.fbx`, `.look.json` = colors, `.layout.json` = where its reused props go).
  - `Props.blend`: props that repeat a lot, stored once. Regions hold `Use_*` objects that link to
    them: edit the prop here and every copy changes. Move / turn / stretch the `Use_*` objects freely.
  - `BoardMap.blend`: the whole map for looking at and laying out. It only links the other files, so
    **edit art in the piece's own file**. The track lives here and nowhere else: each `Space_NNN` is a
    placeholder that shows a tile. After moving one, run `Board/tools/export_track.py`.
  - `Look/`: parts, colors and positions of each tile (their meshes are already in Roblox).
  - `tools/`: `export_track.py`, `export_tile_looks.py` + `export_studio_data.py` (data for the game's
    `BoardStage`, run after re-exporting anything), `claude_lib.py` (modelling helpers), `split_board.py` (the one-off split).
  - `Archive/`: the old all-in-one file and older versions. For looking only.
  - Keep the folder layout: the files find each other by relative path.
  `Lollipop/`: the lobby lollipop (older textured style: 512 px color maps). Copied 2026-12-05 from
  Fussellbro's working folders (`Documents\RobloxCandyland\PathTiles`, `Documents\RobloxLollipop`).
- Collections named `Ref_*` or `Blockout*` are never exported.

## Rules

- **One owner per .blend at a time**, claimed through the REQUESTS.md status in the game repo.
- Model at **1 m = 1 stud**, front toward **-Y**, origin at the bottom centre.
- Export only with `docs/art/tools/export_fbx.py`; run `check_model.py` first.
- AI-made models are allowed (Fussellbro, 2026-12-05): restyle them to STYLE.md, pass the check,
  and note the source in REQUESTS.md.
- `.blend`, `.fbx` and images go through **Git LFS** (`.gitattributes`); run `git lfs install` once
  per PC.
