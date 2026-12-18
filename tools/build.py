"""Render the Staya technical portal from reviewed public inputs."""
from html import escape
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

from markdown_it import MarkdownIt

from publication import CONFIG, publish


REPO = "https://github.com/relux-works/staya-spec"
MD = MarkdownIt("commonmark", {"html": False}).enable("table")
NAV = [("Specification", "spec/"), ("Developers", "developers/"), ("Operators", "operators/"),
       ("Agents", "spec/agents/")]
BRAND = """<svg viewBox="0 0 40 40" width="36" height="36" aria-hidden="true">
<path d="M20 1C9 1 3 8 3 17c0 11 14 20 17 22 3-2 17-11 17-22C37 8 31 1 20 1" fill="#164637"/>
<g fill="#fbe39b"><ellipse cx="12" cy="16" rx="2.4" ry="3.2"/><ellipse cx="17" cy="11.5" rx="2.4" ry="3.2"/>
<ellipse cx="23" cy="11.5" rx="2.4" ry="3.2"/><ellipse cx="28" cy="16" rx="2.4" ry="3.2"/>
<path d="M13 22Q20 11 27 22C31 29 24 28 20 26 16 28 9 29 13 22"/></g></svg>"""


def page(out, path, title, content, *, script=None):
    prefix = "../" * path.count("/") or "./"
    target = out / path / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    links = "".join(f'<a href="{prefix}{url}"' + (' aria-current="page"' if url == path else '') +
                    f'>{label}</a>' for label, url in NAV)
    extra = f'<script type="module" src="{prefix}assets/{script}"></script>' if script else ""
    target.write_text(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Staya</title>
<meta name="description" content="An open, verifiable protocol for local pet communities. Read the current English draft and build an independent client.">
<link rel="stylesheet" href="{prefix}assets/site.css">
<link rel="alternate" type="application/json" href="{prefix}spec/index.json" title="Staya version index">
{extra}</head>
<body><a class="skip" href="#main">Skip to content</a>
<header><div class="frame top"><a class="wordmark" href="{prefix}">{BRAND}Staya</a>
<nav aria-label="Main">{links}</nav>
<a class="source" href="{REPO}">GitHub <span aria-hidden="true">↗</span></a></div></header>
<main class="frame" id="main">{content.replace('@ROOT@',prefix)}</main>
<footer><div class="frame foot"><span>Staya · Relux Works</span>
<a href="{prefix}spec/versions/">Versions</a><a href="{prefix}governance/">Governance</a>
<a href="{prefix}privacy/">Privacy</a><a href="{prefix}spec/index.json">JSON index</a></div></footer>
</body></html>""", encoding="utf-8")


def direct(path, name, summary=""):
    return (f'<a class="row" href="{escape(path)}"><span>{escape(name)}'
            f'<small>{escape(summary)}</small></span><b aria-hidden="true">↗</b></a>')


def intro(label, title, paragraph):
    return f'<p class="eyebrow">{label}</p><h1>{title}</h1><p class="lead">{paragraph}</p>'


def guide(out, path, label, title, paragraph, body, links):
    content = '<article class="guide">' + intro(label, title, paragraph) + MD.render(body)
    content += '<div class="resources">' + ''.join(direct(*item) for item in links) + '</div></article>'
    page(out, path, title, content)


def governance(out, pin):
    content = '<article class="guide">' + intro(
        "Community governance · Draft proposal", "Who holds the keys?",
        "Imagine Vake wants to replace one of five council members. What can 7,000 supporters decide, "
        "and what would it take to move the name?"
    )
    content += """<p>Before the dispute, Vake fixed a roll of 10,000 eligible people. Everyone votes.
    A protected motion needs two thirds of the whole roll in both counts. One gives everyone the same say.
    The other adds capped credit for tenure and independently verified contributions.</p>
    <section class="tally" id="vake" aria-labelledby="example-title">
      <p class="eyebrow" id="example-title">Vake · Illustrative first vote</p>
      <p class="total"><output id="in-favor" for="seats">7,000</output> <label for="seats">in favor</label></p>
      <div id="adjust" hidden>
        <input type="range" id="seats" min="0" max="10000" step="1" value="7000">
        <div class="scenarios"><button type="button" data-seats="5000">Even split</button>
        <button type="button" data-seats="7000">Vake example</button>
        <button type="button" data-seats="8000">8,000 in favor</button></div>
        <div class="weights">
          <label>Points per yes vote<select id="for-weight"><option selected>100</option><option>150</option><option>200</option></select></label>
          <label>Points per no vote<select id="against-weight"><option>100</option><option>150</option><option selected>200</option></select></label>
        </div>
      </div>
      <div class="proportion"><span>People</span><strong id="people-value">70%</strong></div>
      <div class="rail" aria-hidden="true"><i id="people-bar" style="width:70%"></i></div>
      <small id="people-counts">7,000 / 10,000</small>
      <div class="proportion"><span>Weighted points</span><strong id="weight-value">53.85%</strong></div>
      <div class="rail" aria-hidden="true"><i id="weight-bar" style="width:53.84615385%"></i></div>
      <small id="weight-counts">700,000 / 1,300,000</small>
      <p id="decision" role="status">A second vote is required. Support reaches two thirds by people only.
      The same electorate can confirm after 4,320 blocks.</p>
      <small>The line marks two thirds. The example starts with 100 points per yes and 200 per no.
      Ratios are rounded for display. No ballot is submitted.</small>
    </section>"""
    content += MD.render("""### Why a second vote?

The example charter allows reconfirmation. If only the equal count passes, the same people can vote again on the same proposal after a delay. At least two thirds of all eligible people must vote in favor again. Both turnout checks, independent review and any other required chambers still apply. A community without that rule must satisfy both approval thresholds.

### A vote still needs signatures

The outgoing council controls the name with three of five keys. Three remaining signers can authorize the exact new script without the departing officer. The new controller must also accept its role. Verify the recovery policy, membership seals and grant authority independently. If the required signers refuse, the name stays put.

### Can people leave together?

Anyone can start a separate community. Members can bring permitted public posts, replies and decisions with their original signatures and context. Each person chooses whether to join. An archive with 7,000 supporters starts with zero inherited members. The original name, private conversations and old permissions stay outside the transfer.

### Read the proposal""")
    for path, label, summary in [
        ("governance", "Charters and authority", "Ratification, control of the name and replacement of signers"),
        ("rolls", "Members and recovery", "Public consent, personal proof and encrypted registry backups"),
        ("elections", "Voting rules", "Eligibility, bounded weight, quorum and a second poll"),
        ("recourse", "Publication and appeals", "Reports, archive promises and alternative routes"),
        ("succession", "Independent exit", "New registration, history, gaps and explicit re-enrollment"),
    ]:
        content += direct("@ROOT@spec/" + path + "/", label, summary)
    content += direct(pin + "vectors/governance.json", "Reproduce the decisions", "Synthetic inputs and expected outcomes")
    content += direct(pin + "vectors/FIELD.md", "Field exercises", "Checks required before a deployment claim")
    content += MD.render("""## Review a change

The Staya specification and website are published independently. Propose protocol changes in the specification repository. Include the affected implementation classes, compatibility considerations and examples of acceptance and refusal.""")
    for path, label in [(REPO, "Specification repository"), (pin + "governance.md", "Editorial governance"),
                        (pin + "dependencies.md", "Dependency status"), (pin + "license.md", "Specification license")]:
        content += direct(path, label)
    page(out, "governance/", "Community governance", content + "</article>", script="tally.mjs")


def build(base, out):
    package, catalog = publish(base, out)
    preview = catalog["preview"]
    version = escape(preview["version"])
    rev = preview["revision"]
    pin = f"@ROOT@previews/{rev}/"
    graph = json.loads((package / "spec-graph.json").read_text())
    chapters = graph["chapters"]
    rules = [json.loads(r) for r in (package / "rules.ndjson").read_text().splitlines()]
    count = len(rules)
    title = {c["id"]: c["title"] for c in chapters}
    churl = lambda k: "@ROOT@spec/" + k + "/"
    nav = [
        ("01", "Start with a collar", "Resolve a pet's current managers from a tag, even when the original viewer is offline.", "pets"),
        ("02", "Follow several communities", "Combine feeds, return to one neighborhood and choose exactly where to post.", "clients"),
        ("03", "Share a private snapshot", "Send care notes or payment details directly. Delegate future reads only when needed.", "disclosure")
    ]
    journeys = "".join(f'<a class="journey" href="{churl(k)}"><span>{number} /</span>'
                       f'<h3>{heading} <b>↗</b></h3><p>{escape(text)}</p></a>' for number,heading,text,k in nav)
    hero = f"""<section class="hero"><div>
<p class="eyebrow"><span class="dot"></span>Protocol preview · {version}</p>
<h1>Local communities.<br><em>Portable profiles.</em></h1>
<p class="lead">Staya is an open protocol for pet communities. Carry a pet profile across cities, verify who manages it, and choose what to share.</p>
<div class="actions"><a class="primary" href="spec/">Explore the specification <b>→</b></a>
<a href="spec/agents/">For agents ↗</a></div></div>
<figure><img src="assets/terrain.svg" width="570" height="430" alt="An illustrated trail connects partner communities in Yerevan and Tbilisi.">
<figcaption>Armenia and Georgia <span>Illustrative network</span></figcaption></figure></section>
<section class="journeys">{journeys}</section>
<section class="split"><div><p class="eyebrow">Protocol library</p><h2>Read the draft.<br>Build a client.</h2>
<p>The English preview includes {len(chapters)} chapters and {count} requirements, with public examples for independent implementers.</p></div>
<div>{direct("spec/","Browse chapters and rules","Search by keyword or requirement ID")}
{direct("developers/","Get the schema and vectors","OpenAPI, JSON Schema, synthetic signed examples")}
{direct("operators/","Run a community","Relay admission, archives and accountability")}
{direct("governance/","Who holds the keys?","Try the Vake vote and trace a council change")}
{direct("communities/","Explore the pilot design","Georgia and Armenia")}
{direct("find/","How a rescue tag works","Read the public contact flow")}</div></section>"""
    page(out, "", "Open protocol for pet communities", hero)
    index_links = f"""<div class="actions"><a class="primary" href="{pin}spec.html">Read all chapters →</a>
<a href="{pin}spec.md">Markdown ↗</a><a href="@ROOT@spec/versions/">Version history</a></div>"""
    explorer = intro("Technical preview · " + version, "Protocol explorer",
                     f"{len(chapters)} chapters, {count} requirements. Select a chapter to trace its dependencies or search the full rule index.")
    explorer += index_links
    explorer += """<div class="filters" hidden><label>Search requirements
<input type="search" id="query" placeholder="Try disclosure or STY-VIEW-005"></label>
<label>Implementation class<select id="role"><option value="">All classes</option>"""
    explorer += "".join(f'<option value="{k}">{k.title()}</option>' for k in graph["classes"])
    explorer += """</select></label><button type="button" id="clear">Reset</button></div>
<p role="status" id="result"></p><div class="explorer"><div id="tree"><h2>Chapters</h2>"""
    for i,c in enumerate(chapters):
        key = c["id"]
        explorer += f'<a class="chapter" data-node="{key}" href="{churl(key)}"><span>{i:02}</span>{escape(c["title"])}</a>'
    explorer += '</div><div class="detail" id="detail"><h2>Requirements</h2><p>Open a chapter for definitions and the full text.</p>'
    explorer += direct(pin+"rules.ndjson","Download all rules") + direct(pin+"spec-graph.json","Download chapter graph") + '</div></div>'
    page(out, "spec/", "Protocol explorer", explorer, script="reader.js")
    for i,c in enumerate(chapters):
        key = c["id"]
        body = MD.render((package / c["file"]).read_text())
        body = re.sub(r'<p><strong>(STY-[A-Z]+-[0-9]{3})</strong>',
                      r'<p class="rule" id="\1"><a class="id" href="#\1">\1</a>', body)
        more = "".join(direct(churl(k),title[k]) for k in c["requires"])
        next_item = chapters[i+1] if i+1 < len(chapters) else chapters[0]
        tail = ('<h2>Requires</h2>'+more if more else '') + direct(churl(next_item["id"]),"Next · "+next_item["title"])
        contents = f"""<article class="guide"><p class="eyebrow"><a href="@ROOT@spec/">All chapters</a> / {i:02} · {version}</p>
{body}<div class="resources">{tail}{direct(pin+c["file"],"Chapter source · Markdown")}</div></article>"""
        page(out, f"spec/{key}/", c["title"], contents)
    versions = intro("Release catalog","Versions","Each preview identifies its source commit. Stable and draft releases are selected independently.")
    versions += direct(pin+"manifest.json",version+" · commit preview",rev)
    versions += '<h2>Earlier previews</h2>'
    for item in catalog["previous_previews"]:
        versions += direct("@ROOT@previews/"+item["revision"]+"/manifest.json",
                           item["version"]+" · archived preview", item["revision"])
    versions += '<h2>Tagged releases</h2>'
    if not catalog["releases"]:
        versions += '<p>No tagged releases have been published here yet.</p>'
    for release in catalog["releases"]:
        root = '@ROOT@releases/'+release['tag']+'/'
        versions += direct(root+'spec.html',release["tag"]) + direct(root+'spec.pdf','Specification PDF')
    page(out, "spec/versions/", "Version history", '<article class="guide">'+versions+'</article>')
    guide(out,"spec/agents/","Machine access","Start with the version index",
          "The public reading surface works without JavaScript or an account.",
          """1. Read the JSON index and select an explicit preview or stable release. A null stable channel means there is no stable publication.
2. Resolve the manifest URL relative to the index. Verify its SHA-256 and selected source revision against the trusted source.
3. Resolve file paths relative to that manifest. Check the size and SHA-256 of every file you consume.
4. Use the graph to find relevant chapters, then read definitions, requirements and evidence together. Pin the chosen revision for repeatable work.

Keep operator discovery separate. The API of a live community is advertised by that community. This site publishes protocol artifacts.""",
          [("@ROOT@spec/index.json","Version index · JSON"),(pin+"manifest.json","Preview manifest",preview["manifest_sha256"]),
           (pin+"spec.md","Complete Markdown"),(pin+"rules.ndjson","Requirement index · NDJSON"),
           (pin+"spec-graph.json","Dependency graph · JSON"),(pin+"vectors/streams.json","Public stream examples"),
           (pin+"SHA256SUMS","SHA-256 checksums")])
    guide(out,"developers/","Independent clients","Build from public contracts",
          "Choose a reader, client, relay, archive, operator, community or issuer profile. Check your supported behavior against pinned examples.",
          """## First integration

Follow two rooms called walks, one in Vake and one in Arabkir. Read a second page, keep the permitted copy of a mirrored note and retry one destination. Use the signed examples to check your own reader.

## Current scope

The API catalog includes closed bootstrap, page and error shapes. Operator appointments and chain observations in the examples are synthetic. Verify live authority independently.""",
          [("@ROOT@spec/streams/","Public streams across operators"),(pin+"vectors/streams.json","Vake and Arabkir · examples"),
           ("https://github.com/relux-works/staya","Reference architecture and development lab"),
           (pin+"openapi.json","OpenAPI 3.1"),(pin+"conformance.md","Conformance classes"),
           (pin+f"staya-spec-v{version}.zip","Download the source bundle"),(pin+"vectors/FIELD.md","Field qualification")]
          +[(pin+str(p.relative_to(package)),p.name,"JSON Schema") for p in sorted((package/"schemas").glob("*.json"))]
          +[(pin+str(p.relative_to(package)),p.name,"Interoperability example") for p in sorted((package/"vectors").glob("*.json"))])
    guide(out,"operators/","Independent operators","Serve a community",
          "Set up a verifiable service identity and publish the scopes for which your operator is responsible.",
          """## Establish your view

Use a full Namecoin observer with an independent comparison node for fresh Tier 1 decisions. Retain signed records and proofs with independent mirrors. A public page should show the operator and last observation.

## Choose your agreements

Mirroring a partner's history, accepting posts, hosting a room and applying moderation labels are four independent choices. Exercise recovery with the originating operator offline before announcing portability.""",
          [(churl("communities"),"Membership and federation"),(churl("network"),"Relay and archive profile"),
           (churl("moderation"),"Signed moderation"),(pin+"vectors/FIELD.md","Operator exercises")])
    guide(out,"communities/","Pilot design","Two countries, local decisions",
          "The reference topology illustrates how an independent community can join the network.",
          """## Georgia

Tbilisi and Batumi participate under a Georgian organization. Vake is a district of Tbilisi.

## Armenia

Yerevan and Gyumri participate under an Armenian organization. Arabkir is a district of Yerevan.

Each community can select operators, recognize partner memberships and issue its own local permissions. These are design examples, not a live directory.""",
          [(churl("clients"),"One client, multiple communities"),(churl("communities"),"Check the hierarchy"),
           ("@ROOT@governance/", "Try a council change in Vake")])
    guide(out,"find/","Public rescue flow","Reading a pet tag",
          "A compatible collar opens the viewer named on the physical tag. Its printed QR can use a different operator.",
          """The viewer checks the exact registered pet and its current public contact before sharing a private report. Scanning alone never publishes a sighting. A finder chooses whether to share a location.

This site documents the protocol. A live rescue contact is provided through the pet's selected viewer.""",
          [(churl("pets"),"Read the collar format"),(pin+"vectors/collars.json","Synthetic example")])
    guide(out,"privacy/","Visibility","Choose the audience",
          "Public archives, members-only rooms, direct messages and holder-only records have different audiences.",
          """A family can present one selected care sheet to a walker directly. The same mechanism supports private payee details. A service answering future requests needs separate authority. Ending that access stops future use and cannot erase a copy already delivered.""",
          [(churl("disclosure"),"Private disclosure"),(churl("messaging"),"Messaging")])
    governance(out, pin)
    (out / "llms.txt").write_text("# Staya Protocol\n\n- [Version index](spec/index.json)\n- [Agent instructions](spec/agents/)\n- [English preview](previews/"+rev+"/spec.md)\n")
    origin = "https://relux-works.github.io/staya-landing/"
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for index in sorted(out.rglob("index.html")):
        path = index.parent.relative_to(out).as_posix()
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = origin + ("" if path == "." else path + "/")
    ET.ElementTree(sitemap).write(out / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {origin}sitemap.xml\n")
    (out / "404.html").write_text('<!doctype html><html lang="en"><title>Not found</title><h1>Page not found</h1><p>Check the selected version and file path.</p></html>')
    print(f"Rendered {len(chapters)} chapters at {rev}")


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
