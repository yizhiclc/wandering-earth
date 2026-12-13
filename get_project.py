"""Download a scene, an edit or the full project. Python 3.10+, no external packages."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile
from urllib.parse import unquote
from urllib.request import urlopen
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
METADATA = json.loads((ROOT / "files.json").read_text(encoding="utf-8"))
URL = "https://github.com/yizhiclc/wandering-earth/releases/download/v1.0.0/"
PRESETS = {
    "engine": [1],
    "flight": [2],
    "assembly": [3],
    "edit113": [4, 5, 6, 7, 8],
    "edit76": [4, 5, 6, 9],
    "classic": [4, 5, 6, 9, 10],
    "stills": [11],
    "tests": [12],
    "previous": [13],
    "videos": [],
    "all": list(range(1, 14)),
}
BLOCK = 1024 * 1024


def digest(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(BLOCK), b""):
            sha.update(chunk)
    return sha.hexdigest()


def matches(path: Path, spec: dict) -> bool:
    if not path.exists():
        return False
    if path.is_file() and path.stat().st_size == spec["bytes"] and digest(path) == spec["sha256"]:
        return True
    raise ValueError(f"已有文件与发布版不同，保留原件。请选择新目录或检查文件 {path}")


def target(folder: Path, name: str) -> Path:
    parts = PurePosixPath(name).parts
    dest = folder.joinpath(*parts)
    if not parts or ":" in name or "\\" in name or ".." in parts or not dest.resolve().is_relative_to(folder.resolve()):
        raise ValueError(f"路径超出目标目录 {name}")
    return dest


def write_verified(src, dest: Path, spec: dict) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        part = Path(tmp) / "new"
        with part.open("xb") as out:
            shutil.copyfileobj(src, out, BLOCK)
        if part.stat().st_size != spec["bytes"] or digest(part) != spec["sha256"]:
            raise ValueError(f"校验没有通过 {dest.name}")
        if not matches(dest, spec):
            part.rename(dest)


@contextmanager
def archive(spec: dict, local: Path | None):
    name = spec["name"]
    if not re.fullmatch(r"[A-Za-z0-9.-]+", name):
        raise ValueError(name)
    if local is not None:
        path = target(local, name)
        if not matches(path, spec):
            raise FileNotFoundError(path)
        yield path
        return
    with tempfile.TemporaryDirectory() as tmp:
        local_file = Path(tmp) / name
        print(f"下载 {name}   {spec['bytes']/1e6:.1f} MB", flush=True)
        with urlopen(URL + name, timeout=120) as src:
            write_verified(src, local_file, spec)
        yield local_file


def local_xml(folder: Path) -> None:
    # FCP 7 XML uses absolute URLs. Keep the portable templates and create local copies.
    for f in sorted((folder / "云端之上_剪辑工程").glob("*.xml")):
        if re.search(r"\.local(-\d+)?\.xml$", f.name):
            continue
        template = f.read_text(encoding="utf-8")
        refs = re.findall(r"<pathurl>(Media/[^<>]+)</pathurl>", template)
        paths = {s: target(f.parent, unquote(s)) for s in refs}
        if not paths or not all(p.is_file() for p in paths.values()):
            continue
        for label, path in paths.items():
            uri = path.resolve().as_uri().replace("file:///", "file://localhost/", 1)
            template = template.replace(f"<pathurl>{label}</pathurl>", f"<pathurl>{uri}</pathurl>")
        candidate = f.with_suffix(".local.xml")
        i = 1
        while candidate.exists() and candidate.read_text(encoding="utf-8") != template:
            i += 1
            candidate = f.with_suffix(f".local-{i}.xml")
        if not candidate.exists():
            with candidate.open("x", encoding="utf-8", newline="\n") as output:
                output.write(template)
        print(f"Premiere · {candidate.name} · {len(refs)} 个素材引用")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("sets", choices=sorted(PRESETS), nargs="+")
    p.add_argument("--dest", type=Path, default=ROOT / "project", help="解压目录")
    p.add_argument("--local", type=Path, help="读取已下载的发布附件，不访问网络")
    p.add_argument("--check", action="store_true", help="只校验已解压的文件")
    args = p.parse_args()
    selected = {n for group in args.sets for n in PRESETS[group]}
    for spec in METADATA["assets"]:
        name = spec["name"]
        movie = name.endswith(".mp4")
        if movie:
            if not {"videos", "all"}.intersection(args.sets):
                continue
        elif int(name[:2]) not in selected:
            continue
        pending = {}
        for entry in spec["files"]:
            path = target(args.dest, entry["path"])
            if not matches(path, entry):
                pending[entry["path"]] = (path, entry)
        if pending and args.check:
            raise FileNotFoundError(next(iter(pending)))
        if pending:
            with archive(spec, args.local) as package:
                if movie:
                    with package.open("rb") as src:
                        write_verified(src, *next(iter(pending.values())))
                else:
                    with ZipFile(package) as content:
                        for key, (path, entry) in pending.items():
                            with content.open(key) as src:
                                write_verified(src, path, entry)
        print(f"已校验 {name} · {len(spec['files'])} 个文件", flush=True)
    if 4 in selected and not args.check:
        local_xml(args.dest)


if __name__ == "__main__":
    main()
