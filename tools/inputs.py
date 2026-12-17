"""Resolve public inputs to immutable revisions, without a login or local state."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "publisher.json").read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify(folder, info):
    revision = subprocess.check_output(["git", "-C", folder, "rev-parse", "HEAD"], text=True).strip()
    if revision != info["commit"]:
        raise ValueError(f"wrong revision for {folder.name}")
    if subprocess.check_output(["git", "-C", folder, "status", "--porcelain"]):
        raise ValueError(f"expected a clean input at {folder.name}")


def prepare(folder, info):
    if not re.fullmatch(r"relux-works/[a-z-]+", info["repository"]) or not re.fullmatch("[0-9a-f]{40}", info["commit"]):
        raise ValueError("invalid input pin")
    if not folder.exists():
        subprocess.run(["git", "init", "-q", str(folder)], check=True)
    if not (folder / ".git").is_dir():
        raise ValueError(f"not an input checkout: {folder}")
    if not subprocess.check_output(["git", "-C", folder, "rev-list", "--all"]):
        url = "https://github.com/" + info["repository"] + ".git"
        subprocess.run(["git", "-C", folder, "fetch", "--no-tags", "--depth=1", url, info["commit"]], check=True)
        subprocess.run(["git", "-C", folder, "checkout", "--detach", info["commit"]], check=True)
    verify(folder, info)


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve()
    base.mkdir(parents=True, exist_ok=True)
    prepare(base / "spec", CONFIG["spec"])
    prepare(base / "ui", CONFIG["focus"])
    for index, prior in enumerate(CONFIG["previous_previews"]):
        if prior["repository"] != CONFIG["spec"]["repository"]:
            raise ValueError("preview repository mismatch")
        prepare(base / f"previous-{index}", prior)
