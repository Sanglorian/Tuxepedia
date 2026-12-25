#!/usr/bin/env python3
"""Draft the game's ATTRIBUTIONS.md from the wiki's file pages.

    python3 tools/build_attributions.py path/to/tuxemon [-o draft.md] [--site https://…]

One entry per subject: a monster, item or character for sprites; the animation or the sound
itself for animations and sounds; the file for everything else. An entry has a line for each
different credit or license. A monster's entry opens with the credit wording on its own page
(source_explanation), copied word for word: it is written by hand and names people, such as the
designer, whom the file pages may not. Below it, a file's credits are given only if they name
someone the wording doesn't. It lists what still needs work at the end:
files with no author named, and files with no wiki page.
"""
import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

from check_game_files import ASSETS, FOLDERS, ROOT, Loader

NAMES = {
    "CC-BY-SA": "CC BY-SA (version not stated)", "CC-BY": "CC BY (version not stated)",
    "Public-Domain": "public domain", "GPL": "GNU GPL", "FAL-1.3": "Free Art License 1.3",
    "XYG-1.1": "XYG Open Source License 1.1", "CC0-1.0": "CC0", "Fair-use": "fair use",
}
SECTIONS = [
    ("gfx/sprites/battle/", "Monsters"), ("gfx/items/", "Items"), ("gfx/sprites/player/", "Character front sprites"),
    ("sprites/", "Character overland sprites"), ("sprites_obj/", "Map objects"),
    ("animations/technique/", "Technique animations"), ("animations/", "Other animations"),
    ("sounds/", "Sounds"), ("music/", "Music"), ("gfx/tilesets/", "Tilesets"), ("gfx/", "Interface and backgrounds"),
]
PARTS = {"front": "front", "back": "back", "menu01": "face 1", "menu02": "face 2"}


def squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def license(page: dict) -> str:
    key = page.get("license") or "no license"
    name = NAMES.get(key) or re.sub(r"^CC-(BY(?:-SA)?)-", r"CC \1 ", key)
    return f"{name} (wiki-wide license)" if page.get("license") == "CC-BY-SA-3.0" and not page.get("license_stated") else name


def sources(page: dict) -> list[str]:
    found = re.findall(r"https?://[^\s\])<>\"]+(?:\([^\s)]*\))?", page.get("description") or "")
    return [u.rstrip(".,") for u in dict.fromkeys(found)
            if not re.search(r"creativecommons\.org|artlibre\.org|wiki\.tuxemon\.org", u)]


def cite(links: tuple) -> str:
    return "".join(f" [source{'' if len(links) == 1 else ' ' + str(i)}]({u})" for i, u in enumerate(links, 1))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("game", type=Path, help="a clone of the game")
    ap.add_argument("-o", "--output", type=Path, help="write here instead of the terminal")
    ap.add_argument("--site", help="the wiki's address, to link each entry to its file page")
    args = ap.parse_args()
    mod = args.game / "mods/tuxemon"
    if not mod.is_dir():
        ap.error(f"{mod} not found")

    pages, keys = {}, {}
    for f in sorted((ROOT / "src/content/files").glob("*.yaml")):
        d = yaml.load(f.read_text(encoding="utf-8"), Loader=Loader)
        pages[d["file"]] = d
        keys[d["file"]] = f.stem
    preferred, aliases = {}, {}
    for f in (ROOT / "src/content/contributors").glob("*.md"):
        head = yaml.load(f.read_text(encoding="utf-8").split("---")[1], Loader=Loader)
        if head.get("preferred_attribution"):
            preferred[head["title"]] = head["preferred_attribution"]
        aliases[squash(head["title"])] = [n for n in (head.get("preferred_attribution"), *(head.get("other_names") or [])) if n]

    monsters = {}
    for f in (ROOT / "src/content/monsters").glob("*.md"):
        head = yaml.load(f.read_text(encoding="utf-8").split("\n---")[0].removeprefix("---"), Loader=Loader)
        monsters[f.stem] = head

    def monster_note(slug: str, lines: dict) -> str:
        """The monster page's own wording, or failing that any name it lists that the files don't."""
        page = monsters.get(slug, {})
        if wording := " ".join((page.get("source_explanation") or "").split()):
            return wording if wording[-1] in ".>" else wording + "."
        shown = " ".join(who for who, _, _ in lines).lower()
        extra = [n for n in page.get("sources") or [] if n.lower() not in shown]
        return f"Also credited on the wiki: {', '.join(extra)}." if extra else ""

    def named_in(wording: str, path: str) -> bool:
        """Whether the wording already names everyone credited for this file."""
        page, flat = pages[path], squash(wording)
        names = page.get("credits") or []
        def found(n: str) -> bool:
            return squash(n) in flat if len(n) > 4 else bool(re.search(rf"\b{re.escape(n)}\b", wording, re.I))

        return bool(names) and not page.get("based_on") and all(
            any(found(x) for x in (n, *aliases.get(squash(n), []))) for n in names)

    def link_to(name: str, path: str) -> str:
        return f"[{name}]({args.site.rstrip('/')}/file/{keys[path]}/)" if args.site else name

    def credit(path: str, seen: tuple = ()) -> str:
        page = pages[path]
        text = ", ".join(page.get("credits") or []) or "**no author named**"
        bases = [b for b in page.get("based_on") or [] if b in pages and b not in seen]
        for b in bases:
            text += f"; based on {link_to(Path(b).stem, b)} by {credit(b, (*seen, path))}, {license(pages[b])}"
        return text

    entries = {title: defaultdict(lambda: defaultdict(list)) for _, title in SECTIONS}
    linked, unnamed, used = set(), set(), set()
    for path, page in pages.items():
        for link in page.get("game_files") or []:
            asset, _, part = link.partition("#")
            linked.add(asset)
            title = next(t for prefix, t in SECTIONS if asset.startswith(prefix))
            stem = Path(asset).stem
            subject = re.sub(r"-sheet$", "", stem)
            what = PARTS.get(part, "")
            origin = page.get("reverse_of")
            if title == "Sounds" and origin in pages:
                subject, what = re.sub(r"^reverse[_ ]", "", stem), "and reversed"
            if not page.get("credits"):
                unnamed.add(link)
            used.update(page.get("credits") or [])
            shown = page
            if title == "Sounds" and origin in pages and pages[origin].get("credits") == page.get("credits"):
                shown = pages[origin]   # one line for a sound and its reverse
            line = (credit(shown["file"]), license(shown), tuple(sources(shown)))
            entries[title][subject.replace("_", " ")][line].append((what, path))

    out = ["# Attributions", ""]
    for _, title in SECTIONS:
        if not entries[title]:
            continue
        out += [f"## {title}", ""]
        for subject, lines in sorted(entries[title].items(), key=lambda x: x[0].lower()):
            note = monster_note(subject.replace(" ", "_"), lines) if title == "Monsters" else ""
            if note:
                merged = defaultdict(list)   # files the wording covers differ only by license and source
                for (who, lic, links), items in lines.items():
                    merged[("" if all(named_in(note, p) for _, p in items) else who, lic, links)] += items
                lines = merged
                if len(lines) == 1 and not next(iter(lines))[0]:
                    (_, lic, links), items = next(iter(lines.items()))
                    out.append(f"* {link_to(subject, items[0][1])}: {note} {lic}.{cite(links)}")
                    continue
                out.append(f"* {subject}: {note}")
            for (who, lic, links), items in lines.items():
                what = ", ".join(dict.fromkeys(w for w, _ in items if w))
                src = cite(links)
                if note:
                    out.append(f"  * {link_to(what or subject, items[0][1])}: {who + '. ' if who else ''}{lic}.{src}")
                else:
                    out.append(f"* {link_to(subject, items[0][1])}{f' ({what})' if what else ''}: {who}. {lic}.{src}")
        out.append("")
    wording = sorted((k, v) for k, v in preferred.items() if k in used)
    if wording:
        out += ["## Wording asked for by authors", ""] + [f"* {k}: {v}" for k, v in wording] + [""]
    assets = sorted(p.relative_to(mod).as_posix() for folder in FOLDERS for p in (mod / folder).rglob("*")
                    if p.is_file() and p.suffix.lower() in ASSETS)
    missing = [a for a in assets if a not in linked]
    out += [f"## No author named ({len(unnamed)})", ""] + [f"* `{a}`" for a in sorted(unnamed)] + [""]
    out += [f"## Not yet on the wiki ({len(missing)})", ""] + [f"* `{a}`" for a in missing] + [""]
    text = "\n".join(out)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        print(f"{len(linked)} files credited, {len(unnamed)} with no author, {len(missing)} not on the wiki")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
