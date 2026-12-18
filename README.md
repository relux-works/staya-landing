# Staya · public protocol portal

Read the [Staya technical preview](https://relux-works.github.io/staya-landing/) and its [English specification source](https://github.com/relux-works/staya-spec). The site serves a readable specification, linked requirements, the chapter dependency graph and a static machine interface. It has no application database or private build dependency.

## Architecture

The source of protocol text, schemas and vectors is `staya-spec`. This repository pins the exact specification commit and the public LoomPress focus helper from [relux-ui-webkit](https://github.com/relux-works/relux-ui-webkit). Its own content covers navigation and implementation guidance. All generated pages and protocol files live in the Pages artifact.

- `/` is the public introduction. The technical reader lives at `/spec/`.
- `/spec/index.json` is the entry point for agents. Resolve paths relative to the file that declares them. `stable` is null until a stable tagged release is explicitly published.
- `/previews/{commit}/` contains a commit preview. Each entry identifies its actual source revision and the digest of the generated manifest.
- `previous_previews` preserves earlier sources and their exact manifest digests, separately from tagged releases. The input resolver stores them under `build/inputs/previous-0` and subsequent numbered directories.
- `/releases/{tag}/` serves only reviewed, pinned release content. An empty release list is valid. A product redesign must retain these paths.
- `/llms.txt` helps discover the current index. Public specification paths and live operator API endpoints have separate owners.
- `/governance/` is a worked council vote with links to chapters 12–16 and the separate editorial process. The static example remains readable without scripts. Adjusting the local illustration sends no ballot and changes no community.

## Tools

Use Python 3.13, Git, Node.js 22 or later and a POSIX shell. From the repository root the following commands fetch only the public inputs pinned in [publisher.json](publisher.json), check their revisions and render an empty destination.

```sh
python3 -m venv .venv
.venv/bin/python tools/inputs.py build/inputs
.venv/bin/python -m pip install --require-hashes -r build/inputs/spec/tools/requirements.txt
.venv/bin/python tools/build.py build/inputs build/site
.venv/bin/python tools/check.py build/site
node tools/check_tally.mjs build/inputs/spec/vectors/governance.json
.venv/bin/python -m http.server --directory build/site 8080
```

The input directory is replaceable. Use a fresh build directory for each run. The builder also accepts pinned local checkouts at `spec` and `ui` inside the input directory. The checker validates local links including anchors, content digests, the rule/graph inventory and English-only publication. CI uses the same commands before deploying main through GitHub Pages.

The Node.js check uses only built-in modules. It checks the illustrative full-turnout calculation against the pinned Vake example, all 10,001 splits under nine weight combinations and invalid input controls. It prints its result to standard output. The protocol and the independent field exercises remain authoritative.

## Publishing a new version

Update the reviewed preview commit, version and `manifest_sha256` together. Hash `manifest.json` from the ordinary build of the clean signed revision without the optional PDF. Move the preceding preview record intact to `previous_previews`. To preserve a tagged publication, append a record to `releases` containing `tag`, `revision` and `manifest_sha256` from the independently verified specification release. Review its signed source and assets before approving the pin. The publisher checks each downloaded byte against that manifest. Keep every previous release record. The greatest stable semantic version is selected from final tags only. A preview never replaces the stable channel.

A change to the specification is first reviewed in the source repository. A publishing PR makes the chosen version visible on this site. Keep the site English-only and use only public synthetic examples.
