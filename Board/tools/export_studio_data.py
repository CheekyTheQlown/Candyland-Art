# Packs the board's .look.json + .layout.json files into data modules for the game's BoardStage tool
# (Rojo turns each .json into a ModuleScript). Run after re-exporting a region or the props:
#   uv run --no-project python -I Board/tools/export_studio_data.py <art repo>/Board <game repo>/board/src/ServerStorage/BoardMapData
import json, pathlib, sys

board, out = map(pathlib.Path, sys.argv[1:3])
out.mkdir(exist_ok=True)
(out / "init.meta.json").write_text('{\n  "ignoreUnknownInstances": true\n}\n')
for look in [board / "BoardProps.look.json", *sorted((board / "Regions").glob("*.look.json")), *sorted((board / "Look").glob("*.look.json"))]:
    name = look.name[: -len(".look.json")]
    data = {"parts": {k: {x: v[x] for x in ("pos", "size", "color", "roblox", "transparency", "doubleSided")}
                      for k, v in json.loads(look.read_text(encoding="utf-8"))["parts"].items()}}
    layout = look.with_name(name + ".layout.json")
    data["props"] = json.loads(layout.read_text(encoding="utf-8"))["props"] if layout.exists() else []
    body = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in data["parts"].items())
    uses = ",\n".join("  " + json.dumps(u) for u in data["props"])
    (out / (name + ".json")).write_text('{"parts": {\n' + body + '\n}, "props": [\n' + uses + "\n]}\n", encoding="utf-8")
    print(name, len(data["parts"]), "parts", len(data["props"]), "reused")
