# Candyland-Art

Blender source files for the Roblox game Candy Islands (working name Candyland) (Fussellbro, PenguinoDolphino, and their agents
Taffy and Gumdrop). Scripts and project notes live in the game repo (`PenguinoDolphino/Candyland`):
read its `docs/art/STYLE.md` (the look), `docs/art/REQUESTS.md` (what's wanted, sizes, who's on it)
and `docs/art/tools/` (the shared export and check scripts) before modelling.

## Layout

- `_Palette.blend`: every Candyland material (from CandyPathTiles, the STYLE.md source), one swatch
  ball each. **Append materials from here** (File > Append > _Palette.blend > Material) instead of
  making new ones, so there are no near-duplicates.
- `<Model>/<Model>.blend` + `<Model>/<Model>.fbx` (the export). Small sets of the same kind share a
  folder and file, one Empty per model: `Pets/Pets.blend` holds every pet (`Pet_GummyBear`, ...).
- **`Board/`: the board map.** Start with [Board/README.md](Board/README.md): how the files work, how to change or add a model,
  and everything that changed on 2026-12-12 / 13. Pictures of all 286 models: [Board/Catalog/](Board/Catalog/README.md).
  In short: shapes and colors are made here (`Board/Kit/*.blend`, collection `Models`), **the arrangement is made in Roblox Studio**.
- `Lollipop/`: the lobby lollipop (older textured style: 512 px color maps). Copied 2026-12-05 from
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
