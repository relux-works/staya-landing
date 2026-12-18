"""Verify reader links, source provenance and discovery without a live backend."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

from inputs import CONFIG, sha
from publication import validate


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.refs = []
        self.ids = set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if "id" in props:
            if props["id"] in self.ids:
                raise ValueError(f"duplicate anchor {props['id']}")
            self.ids.add(props["id"])
        for key in ("src", "href"):
            if props.get(key):
                self.refs.append(props[key])


def check(out):
    docs = {}
    for file in out.rglob("*"):
        if file.is_symlink():
            raise ValueError(f"unexpected link {file}")
        if not file.is_file():
            continue
        if file.suffix in {".md", ".ndjson", ".json", ".html", ".txt"}:
            text = file.read_text(encoding="utf-8")
            if re.search(r"[\u0400-\u04ff]|/Users/|file:/{2}|@ROOT@", text):
                raise ValueError(f"unexpected source content in {file}")
            if file.suffix == ".html":
                docs[file] = Document(text)
    count = 0
    for file, doc in docs.items():
        for ref in doc.refs:
            target = urlsplit(ref)
            if target.scheme == "https":
                continue
            if target.scheme or target.netloc or target.path.startswith("/"):
                raise ValueError(f"non-portable link {ref} in {file}")
            dest = (file.parent / unquote(target.path)).resolve() if target.path else file
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.is_relative_to(out) or not dest.is_file():
                raise ValueError(f"unresolved link {ref} in {file.name}")
            if target.fragment and unquote(target.fragment) not in docs[dest].ids:
                raise ValueError(f"missing anchor {ref} in {file}")
            count += 1
    index = json.loads((out / "spec/index.json").read_bytes())
    preview = index["preview"]
    if (index["language"] != "en" or preview["revision"] != CONFIG["spec"]["commit"]
            or preview["manifest_sha256"] != CONFIG["spec"]["manifest_sha256"]
            or preview["version"] != CONFIG["spec"]["version"]):
        raise ValueError("preview does not match pin")
    history = [(p["revision"], p["version"], p["manifest_sha256"]) for p in index["previous_previews"]]
    if history != [(p["commit"], p["version"], p["manifest_sha256"]) for p in CONFIG["previous_previews"]]:
        raise ValueError("historical pin mismatch")
    for channel in [preview, *index["previous_previews"], *index["releases"]]:
        path = (out / "spec" / channel["manifest"]).resolve()
        if not path.is_relative_to(out) or sha(path) != channel["manifest_sha256"]:
            raise ValueError("manifest pin mismatch")
        version = channel["tag"][1:] if "tag" in channel else channel["version"]
        validate(path.parent, channel["revision"], version)
    if not index["releases"] and index["stable"] is not None:
        raise ValueError("only tagged releases can be stable")
    if index["stable"] and (index["stable"] not in index["releases"] or index["stable"]["status"] != "stable"):
        raise ValueError("invalid stable channel")
    bundle = out / "previews" / preview["revision"]
    graph = json.loads((bundle / "spec-graph.json").read_bytes())
    by_id = {c["id"] for c in graph["chapters"]}
    rule_ids = set()
    for line in (bundle / "rules.ndjson").read_text().splitlines():
        item = json.loads(line)
        source = out / "spec" / item["chapter"] / "index.html"
        if item["chapter"] not in by_id or item["id"] not in docs[source].ids or item["id"] in rule_ids:
            raise ValueError(f"invalid rule link: {item}")
        rule_ids.add(item["id"])
    if not {"STY-VIEW-001", "STY-VIEW-005", "STY-SHARE-001", "STY-SHARE-005",
            "STY-STREAM-001", "STY-STREAM-013", "STY-GOV-014", "STY-ROLL-010", "STY-VOTE-015",
            "STY-VOICE-008", "STY-EXIT-010"} <= rule_ids:
        raise ValueError("missing reader contract")
    # The worked example needs its static explanation, controls and all five normative chapters.
    example = docs[out / "governance/index.html"]
    if not {"vake", "adjust", "seats", "in-favor", "for-weight", "against-weight", "people-bar",
            "people-counts", "people-value", "weight-bar", "weight-counts", "weight-value", "decision"} <= example.ids:
        raise ValueError("incomplete governance example")
    if not {"../spec/" + name + "/" for name in graph["classes"]["community"]} <= set(example.refs):
        raise ValueError("missing governance chapter")
    if "../assets/tally.mjs" not in example.refs:
        raise ValueError("missing election illustration")
    print(f"Verified {len(docs)} HTML files, {count} local links, {len(rule_ids)} rule anchors and all declared digests.")


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
