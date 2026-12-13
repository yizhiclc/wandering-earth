"""Rebuild the flight or the three assembly scenes from local release assets in Blender 5.3."""
from pathlib import Path
import argparse
import hashlib
import json
import runpy
import shutil
import sys
import tempfile
import time
import bpy

ROOT = Path(__file__).resolve().parent
ENGINE = "苏拉威西三号_行星发动机.blend"
FLIGHT = "云端之上_一镜到底.blend"
FX = Path("云端之上_剪辑工程", "独立版声音", "环境与机械.wav")


def unpack_maps(movie, destination):
    """Use the original packed rasters without downloading third party maps."""
    maps = json.loads((ROOT / "flight" / "sources.json").read_text(encoding="utf-8"))
    pending = {q["file"]: q for q in maps.values()}
    bpy.ops.wm.open_mainfile(filepath=str(movie), use_scripts=False)
    destination.mkdir()
    for image in bpy.data.images:
        name = image.filepath.replace(chr(92), "/").rsplit("/", 1)[-1]
        if name not in pending:
            continue
        source = pending.pop(name)
        data = image.packed_file.data
        if hashlib.sha256(data).hexdigest() != source["sha256"]:
            raise ValueError(f"地图与当前版本不匹配 {name}")
        (destination / name).write_bytes(data)
    if pending:
        raise FileNotFoundError(", ".join(pending))


def make_flight(project, scratch, output):
    folder = scratch / "flight"
    unpack_maps(project / FLIGHT, folder / "source")
    (folder / "audio").mkdir()
    shutil.copyfile(project / FX, folder / "audio" / "Diegetic.wav")
    import setupshot
    import finish
    modules = "convoy strata breach squall guideway vapor sleet globe horizon radiance"
    setupshot.build("layout", modules.split())
    finish.build("layout")
    finish.audit(finish.temp)
    (output / FX).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(project / FX, output / FX)
    finish.temp.replace(output / FLIGHT)


def make_assembly(scratch, output):
    folder = scratch / "assembly"
    runpy.run_path(str(folder / "build.py"), run_name="__main__")
    import atelier
    atelier.run(["rig", "blur", "2304", "32", "save"])
    for script in ("states.py", "fx_project.py"):
        runpy.run_path(str(folder / script), run_name="__main__")
    files = {"studio": "装配动画_40秒", "passes": "材质地形与灯光", "vfx": "云雾喷流与合成"}
    for name, title in files.items():
        source = folder / "rig" / (name + ".blend")
        bpy.ops.wm.open_mainfile(filepath=str(source), use_scripts=False)
        missing = [p for p in bpy.utils.blend_paths(absolute=True, packed=False) if not Path(p).exists()]
        if missing:
            raise FileNotFoundError(missing)
        source.replace(output / (title + ".blend"))


def main():
    if not bpy.app.background or bpy.app.version[:2] < (5, 3):
        raise RuntimeError("请使用 Blender 5.3 的独立后台进程。")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene", choices=["flight", "assembly"])
    p.add_argument("--project", type=Path, default=ROOT / "project")
    p.add_argument("--dest", type=Path, default=ROOT / "rebuild")
    args = p.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    project = args.project.resolve()
    for name in ([ENGINE, FLIGHT, FX] if args.scene == "flight" else [ENGINE]):
        if not (project / name).is_file():
            raise FileNotFoundError(project / name)
    output = args.dest.resolve() / (args.scene + "_" + time.strftime("%Y%m%d_%H%M%S"))
    output.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory(prefix="build_", dir=output) as tmp:
        scratch = Path(tmp)
        folder = scratch / args.scene
        folder.mkdir()
        for f in (ROOT / args.scene).iterdir():
            if f.suffix in {".py", ".json"}:
                shutil.copyfile(f, folder / f.name)
        shutil.copyfile(project / ENGINE, scratch / "master.blend")
        sys.path[:0] = [str(folder), str(ROOT / "engine" / "src")]
        if args.scene == "flight":
            make_flight(project, scratch, output)
        else:
            make_assembly(scratch, output)
    print("生成完成", output, flush=True)


if __name__ == "__main__":
    main()
