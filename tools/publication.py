"""Read the pinned preview and any published tag archives."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile

from inputs import CONFIG, ROOT, sha, verify


def validate(directory, revision, version):
    doc = json.loads((directory / "manifest.json").read_text())
    if (doc["format"], doc["revision"], doc["version"], doc["language"]) != ("staya-release/1", revision, version, "en"):
        raise ValueError("unexpected bundle identity")
    declared = set()
    for entry in doc["files"]:
        name = entry["path"]
        path = directory / name
        if not path.resolve().is_relative_to(directory.resolve()) or path.is_symlink():
            raise ValueError("invalid artifact path")
        if name in declared or sha(path) != entry["sha256"] or path.stat().st_size != entry["bytes"]:
            raise ValueError(f"invalid artifact: {name}")
        declared.add(name)
    inventory = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
    if inventory != declared | {"manifest.json", "SHA256SUMS"}:
        raise ValueError("unexpected published files")
    return doc


def release(record, out):
    tag = record["tag"]
    if not re.fullmatch(r"v\d+\.\d+\.\d+(-(draft|rc)\.\d+)?", tag):
        raise ValueError("invalid tag")
    dst = out / "releases" / tag
    dst.mkdir(parents=True)
    origin = f"https://github.com/{CONFIG['spec']['repository']}/releases/download/{tag}/"

    def download(name):
        with urllib.request.urlopen(origin + name, timeout=60) as stream:
            (dst / name).write_bytes(stream.read())

    download("manifest.json")
    if sha(dst / "manifest.json") != record["manifest_sha256"]:
        raise ValueError("release does not match the reviewed manifest pin")
    archive = f"staya-spec-{tag}.zip"
    doc = json.loads((dst / "manifest.json").read_text())
    download(archive)
    files = {entry["path"]: entry["sha256"] for entry in doc["files"]}
    if sha(dst / archive) != files[archive]:
        raise ValueError("bundle hash mismatch")
    with zipfile.ZipFile(dst / archive) as z:
        for entry in z.namelist():
            if entry not in files or entry == archive or not (dst / entry).resolve().is_relative_to(dst):
                raise ValueError(f"unexpected archive entry {entry}")
            target = dst / entry
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(z.read(entry))
    sums = [f"{v}  {k}\n" for k, v in files.items()]
    sums.append(f"{record['manifest_sha256']}  manifest.json\n")
    (dst / "SHA256SUMS").write_text("".join(sums))
    validate(dst, record["revision"], tag[1:])
    return {**record, "manifest": f"../releases/{tag}/manifest.json", "status": doc["status"]}


def build_preview(source: Path, info: dict, out: Path):
    verify(source, info)
    rev = info["commit"]
    dst = out / "previews" / rev
    subprocess.run([sys.executable, "-B", source / "tools/staya.py", "build",
                    "--out", dst, "--revision", rev], check=True)
    validate(dst, rev, info["version"])
    digest = sha(dst / "manifest.json")
    if "manifest_sha256" in info and digest != info["manifest_sha256"]:
        raise ValueError("historical preview manifest changed")
    return {"revision": rev, "version": info["version"], "status": "preview",
            "manifest": f"../previews/{rev}/manifest.json", "manifest_sha256": digest}


def publish(base: Path, out: Path):
    spec = CONFIG["spec"]
    ui = CONFIG["focus"]
    verify(base / "ui", ui)
    focus = base / "ui" / ui["file"]
    if sha(focus) != ui["sha256"]:
        raise ValueError("LoomPress focus module mismatch")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("choose a fresh output directory")
    shutil.copytree(ROOT / "assets", out / "assets")
    shutil.copyfile(focus, out / "assets/focus.js")
    (out / ".nojekyll").touch()
    preview = build_preview(base / "spec", spec, out)
    dst = out / "previews" / preview["revision"]
    previous = [build_preview(base / f"previous-{i}", item, out)
                for i, item in enumerate(CONFIG["previous_previews"])]
    releases = [release(item, out) for item in CONFIG["releases"]]
    stable = max((item for item in releases if re.fullmatch(r"v\d+\.\d+\.\d+", item["tag"])),
                 key=lambda x: tuple(map(int, x["tag"][1:].split("."))), default=None)
    index = {"format": "staya-index/1", "language": "en", "stable": stable,
             "preview": preview, "previous_previews": previous, "releases": releases}
    (out / "spec").mkdir()
    (out / "spec/index.json").write_text(json.dumps(index, indent=2) + "\n")
    return dst, index
