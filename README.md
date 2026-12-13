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
- **`Board/`: the board map.** Shapes and colors are made here, **the arrangement is made in Roblox Studio**. How to
  change something, step by step: the game repo's `docs/systems/map-kit.md`.
  - `Kit/<Region>.blend`, `Kit/Common.blend`: every model once, in the collection `Models` (Common = used in several
    regions). Region files also have `Ground`, and `Ref_Layout`: how the region looked at the start, for looking only.
  - `Tiles.blend` (one of each path tile), `Landmarks.blend` (landmark tiles, Start podium, bridge), `Pawns.blend`.
  - `BoardMap.blend`: the whole map at the start, for looking at. Moving things in it changes nothing in the game.
  - `tools/kit.py`: the exporter: only what changed goes to `Upload/` (not in git). `kit.json`: every model and its version.
  - `tools/claude_lib.py` (modelling helpers), `tools/export_track.py` (track positions, only for a fresh start).
  - `Archive/`: the old all-in-one file and older versions. For looking only.
  - Keep the folder layout: the files find each other by relative path.
  `Lollipop/`: the lobby lollipop (older textured style: 512 px color maps). Copied 2026-12-05 from
  Fussellbro's working folders (`Documents\RobloxCandyland\PathTiles`, `Documents\RobloxLollipop`).
- Collections named `Ref_*` or `Blockout*` are never exported.

## Rules

- **One owner per .blend at a time**, claimed through the REQUESTS.md status in the game repo.
- Model at **1 m = 1 stud**, front toward **-Y**, origin at the bottom centre.
- Export only with `docs/art/tools/export_fbx.py` (board map: `Board/tools/kit.py`); run `check_model.py` first.
- AI-made models are allowed (Fussellbro, 2026-12-05): restyle them to STYLE.md, pass the check,
  and note the source in REQUESTS.md.
- `.blend`, `.fbx` and images go through **Git LFS** (`.gitattributes`); run `git lfs install` once
  per PC.
