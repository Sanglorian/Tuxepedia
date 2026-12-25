#!/usr/bin/env python3
"""Bring the game's environments, battle backgrounds and island sheets into the wiki.

    python3 tools/import_environments.py PATH/TO/tuxemon        (a checkout of the game)
    python3 tools/import_environments.py PATH/TO/tuxemon --dry-run

Safe to run again whenever the game changes. What it does:

- Environments (src/content/environments/): one per mods/tuxemon/db/environment/<slug>.yaml.
  It sets the game's fields (game_slug, background, island_sheet, menu, and unused when no
  map in mods/tuxemon/maps sets it) and keeps what the wiki wrote (title, description,
  needs_fixing). A new environment is named after its slug, or <slug>_environment when
  another page has that name. Environments the game no longer has are reported, not deleted.
- Backgrounds: each of the game's gfx/ui/combat backgrounds becomes a file
  "<Name> background (256px).png", kind Background, size <width>px, illustrating every
  environment that uses it. Its credit and license come from the game's ATTRIBUTIONS.md;
  for a background not listed there, from the wiki's older picture of it.
- Island sheets: each of the game's gfx/ui/island_sheet files becomes a file
  "<Name> island sheet.png", kind Island Sheet, illustrating the island sheets whose
  wiki islands are the same art (compared pixel by pixel, ignoring padding). Its credit and
  license come from those wiki islands. A sheet that matches none is reported and skipped.

A file the wiki already has is refreshed (picture, size, what it illustrates); its credit,
license, description and status are left as they are, since people may have corrected them.
"""
import argparse
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

import yaml
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "src/content"
FILES_META = CONTENT / "files"
FILES = ROOT / "public/files"
ENVS = CONTENT / "environments"
MARK = "From the game: "   # how a file this tool made says where it came from

LICENSES = {"CC-0 1.0": "CC0-1.0", "CC0 1.0": "CC0-1.0", "CC-BY-SA 4.0": "CC-BY-SA-4.0",
            "CC BY-SA 4.0": "CC-BY-SA-4.0", "CC-BY-SA 3.0": "CC-BY-SA-3.0", "CC-BY 4.0": "CC-BY-4.0",
            "CC BY 4.0": "CC-BY-4.0", "CC-BY 3.0": "CC-BY-3.0", "CC BY 3.0": "CC-BY-3.0"}


def slugify(s: str) -> str:
    return re.sub(r"[\s_-]+", "_", re.sub(r"[^\w\s-]", "", s.strip().lower())).strip("_")


def load(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def dump(data: dict) -> str:
    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000)


def meta_path(name: str) -> Path:
    return FILES_META / (name.replace(" ", "_") + ".yaml")


# ------------------------------------------------------------------ pictures
def art(im: Image.Image):
    """The visible part of a picture, so two copies padded differently still match."""
    im = im.convert("RGBA")
    box = im.getchannel("A").getbbox()
    if not box:
        return None
    c = im.crop(box)
    pixels = c.get_flattened_data() if hasattr(c, "get_flattened_data") else c.getdata()
    return c.size, tuple(p if p[3] else (0, 0, 0, 0) for p in pixels)


def same_art(a: Image.Image, b: Image.Image) -> bool:
    """The same picture, allowing for padding and for a row or column cropped off an edge."""
    x, y = art(a), art(b)
    if x is None or y is None:
        return False
    if x == y:
        return True
    (w1, h1), (w2, h2) = x[0], y[0]
    if abs(w1 - w2) > 1 or abs(h1 - h2) > 1:
        return False
    a, b = a.convert("RGBA"), b.convert("RGBA")
    a, b = a.crop(a.getchannel("A").getbbox()), b.crop(b.getchannel("A").getbbox())
    w, h = min(w1, w2), min(h1, h2)
    for ax in range(w1 - w + 1):
        for ay in range(h1 - h + 1):
            for bx in range(w2 - w + 1):
                for by in range(h2 - h + 1):
                    if art(a.crop((ax, ay, ax + w, ay + h))) == art(b.crop((bx, by, bx + w, by + h))):
                        return True
    return False


# ------------------------------------------------------------- the wiki side
def taken_ids() -> set[str]:
    """Ids of every page except environments (a new environment must not clash with them)."""
    ids = set()
    for d in CONTENT.iterdir():
        if d.is_dir() and d.name not in ("files", "environments"):
            ids |= {p.stem for p in d.glob("*.md")} | {p.stem for p in d.glob("*.yaml")}
    return ids


def wiki_files() -> dict[str, dict]:
    """File name (as in public/files) -> its details."""
    out = {}
    for p in FILES_META.glob("*.yaml"):
        d = load(p)
        if d.get("file"):
            out[d["file"].removeprefix("/files/")] = d
    return out


def ills(d: dict, key: str) -> list[str]:
    il = d.get("illustrates") or {}
    return [str(x) for x in (il.get(key) or [])] if isinstance(il, dict) else []


# ------------------------------------------------------------- the game side
def used_environments(game: Path) -> set[str]:
    used = set()
    for p in (game / "mods/tuxemon/maps").glob("*"):
        if p.suffix in (".tmx", ".yaml", ".yml"):
            used |= set(re.findall(r"set_environment[ ,]+([a-z0-9_]+)", p.read_text(encoding="utf-8", errors="ignore")))
    return used


def _contributors() -> dict[str, str]:
    out = {}
    for p in (CONTENT / "contributors").glob("*.md"):
        m = re.search(r"^title:\s*(.+?)\s*$", p.read_text(encoding="utf-8"), re.M)
        if m:
            t = str(yaml.safe_load(m.group(1)))
            out[slugify(t)] = t
    return out


def attributions(game: Path) -> dict[str, dict]:
    """ATTRIBUTIONS.md's Battle Backgrounds: file name -> {credits, license, text}."""
    text = (game / "ATTRIBUTIONS.md").read_text(encoding="utf-8")
    m = re.search(r"^### Battle Backgrounds\n(.*?)(?=^##)", text, re.M | re.S)
    people = _contributors()
    out = {}
    for entry in re.split(r"\n(?=\* \[)", m.group(1).strip()) if m else []:
        name = re.match(r'\* \["([^"]+)"\]', entry)
        if not name:
            continue
        flat = " ".join(entry.split())
        names = re.findall(r"[Aa]dapted by \[?([\w .-]+?)\]?(?= from|,| licensed| which)", flat)
        # "is by [Leo](…)"; a site's user number ("[user: 22171](https://www.peakpx.com/…)") gets the site's name.
        for who, link in re.findall(r"is by \[([^\]]+)\]\(([^)]*)\)", flat):
            site = re.match(r"https?://(?:www\.)?([^/]+)", link)
            names.append(f"{who} ({site.group(1)})" if ":" in who and site else who)
        names += re.findall(r'sprite by \["?([^\]"]+?)"?\]', flat)
        names += re.findall(r'from the \["([^"]+)"\]', flat)
        credits = list(dict.fromkeys(people.get(slugify(n), n.strip()) for n in names))
        lic = [LICENSES[t] for t in re.findall(r"\[([^\]]+)\]\(https://creativecommons", flat) if t in LICENSES]
        out[name.group(1)] = {"credits": credits, "license": lic[-1] if lic else None,
                              "text": re.sub(r"^\* ", "", flat)}
    return out


# ------------------------------------------------------------------- import
class Importer:
    def __init__(self, game: Path, dry: bool):
        self.game, self.dry = game, dry
        self.db = game / "mods/tuxemon"
        self.files = wiki_files()
        self.report: list[str] = []

    def write(self, path: Path, text: str):
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != text:
            self.report.append(f"{'new' if old is None else 'updated'}: {path.relative_to(ROOT)}")
            if not self.dry:
                path.write_text(text, encoding="utf-8")

    def copy(self, src: Path, name: str):
        dst = FILES / name
        if not dst.exists() or dst.read_bytes() != src.read_bytes():
            self.report.append(f"{'new' if not dst.exists() else 'updated'}: public/files/{name}")
            if not self.dry:
                shutil.copyfile(src, dst)

    def file_entry(self, src: Path, name: str, illustrates: dict, kinds: list, sizes: list,
                   credits: list, license, description: str) -> bool:
        """Create or refresh one file's details. False if the name belongs to someone else's file."""
        meta = meta_path(name)
        old = load(meta) if meta.exists() else None
        if old is not None and MARK not in str(old.get("description", "")):
            self.report.append(f"skipped {name}: the wiki already has a file of that name")
            return False
        im = Image.open(src)
        d = dict(old or {})
        d["file"] = f"/files/{name}"
        il = dict(d.get("illustrates") or {})
        for k, v in illustrates.items():
            il[k] = sorted(set(map(str, il.get(k) or [])) | set(v))
        d["illustrates"] = il
        if old is None:
            d.update({"kinds": kinds, "sizes": sizes, "status": "main", "credits": credits,
                      "license": license, "description": description})
        d.update({"mime": "image/png", "bytes": src.stat().st_size, "width": im.width, "height": im.height})
        order = ["file", "illustrates", "kinds", "sizes", "status", "credits", "license", "description"]
        d = {**{k: d[k] for k in order if k in d}, **{k: v for k, v in d.items() if k not in order}}
        self.copy(src, name)
        self.write(meta, dump(d))
        return True

    # -- environments
    def environments(self):
        used = used_environments(self.game)
        existing = {str(load(p).get("game_slug")): p for p in ENVS.glob("*.yaml")}
        taken = taken_ids()
        self.envs = {}       # game slug -> wiki id
        self.env_data = {}   # game slug -> its battle_graphics
        seen = set()
        for f in sorted((self.db / "db/environment").glob("*.yaml")):
            g = load(f)
            slug = str(g["slug"])
            bg = g["battle_graphics"]
            path = existing.get(slug) or ENVS / f"{slug if slug not in taken else slug + '_environment'}.yaml"
            d = load(path) if path.exists() else {"title": slug.replace("_", " ").title()}
            new = {"title": d.get("title"), "game_slug": slug, "background": bg.get("background"),
                   "island_sheet": bg.get("island_sheet")}
            if bg.get("menu") and bg["menu"] != "MainCombatMenuState":
                new["menu"] = bg["menu"]
            if slug not in used:
                new["unused"] = True
            for k in ("description", "needs_fixing"):
                if d.get(k):
                    new[k] = d[k]
            self.write(path, dump(new))
            self.envs[slug] = path.stem
            seen.add(slug)
            self.env_data[slug] = bg
        for slug, path in existing.items():
            if slug not in seen:
                self.report.append(f"check: {path.relative_to(ROOT)} is not in the game any more")
        for s in sorted(used - seen):
            self.report.append(f"check: a map sets environment '{s}', which the game doesn't have")

    # -- backgrounds
    def backgrounds(self):
        notes = attributions(self.game)
        by_bg: dict[str, list[str]] = {}
        for slug, bg in self.env_data.items():
            by_bg.setdefault(bg["background"], []).append(self.envs[slug])
        for rel, ids in sorted(by_bg.items()):
            src = self.db / rel
            w = Image.open(src).width
            name = f"{src.stem.replace('_', ' ').capitalize()} ({w}px).png"
            if not src.stem.endswith("background"):
                name = f"{src.stem.replace('_', ' ').capitalize()} background ({w}px).png"
            a = notes.get(src.name)
            if a and a["license"]:
                credits, lic = a["credits"], a["license"]
                desc = f"{MARK}`mods/tuxemon/{rel}`.\n\nThe game's ATTRIBUTIONS.md: {a['text']}"
            else:
                # Not in ATTRIBUTIONS.md: the credit of the wiki's older picture of it.
                older = next((d for d in self.files.values() if "Background" in (d.get("kinds") or [])
                              and set(ids) & set(ills(d, "environments")) and d.get("license")), None)
                if not older:
                    self.report.append(f"skipped {src.name}: no credit in ATTRIBUTIONS.md or on the wiki")
                    continue
                credits, lic = older.get("credits") or [], older["license"]
                desc = (f"{MARK}`mods/tuxemon/{rel}`.\n\nNot in the game's ATTRIBUTIONS.md: credit and license "
                        f"as for the older version, [{older['file'].removeprefix('/files/')}]({quote(older['file'])}).")
            self.file_entry(src, name, {"environments": ids}, ["Background"], [f"{w}px"], credits, lic, desc)

    # -- island sheets
    def island_sheets(self):
        islands = [(n, d) for n, d in self.files.items()
                   if {"Front Island", "Back Island"} & set(d.get("kinds") or []) and (FILES / n).exists()]
        pics = {n: Image.open(FILES / n) for n, _ in islands}
        for src in sorted((self.db / "gfx/ui/island_sheet").glob("*.png")):
            im = Image.open(src)
            hw = im.width // 2
            halves = [im.crop((0, 0, hw, im.height)), im.crop((hw, 0, im.width, im.height))]
            match = [[(n, d) for n, d in islands if same_art(h, pics[n])] for h in halves]
            sheets = sorted({s for m in match for _, d in m for s in ills(d, "island_sheets")})
            name = f"{src.stem.replace('_', ' ').capitalize()}.png"
            if not all(match) or not sheets:
                if meta_path(name).exists():   # credited by hand on the wiki: just keep it up to date
                    self.file_entry(src, name, {}, [], [], [], None, "")
                else:
                    self.report.append(f"skipped {src.name}: no wiki island has the same art, so no credit to give it; "
                                       f"add it to the wiki by hand as files/{name} and it will be kept up to date")
                continue
            # The wiki island most like this one: one tagged with the sheet's own name, if any.
            pick = lambda m: sorted(m, key=lambda x: (not x[0].lower().startswith(src.stem.split("_island")[0].replace("_", " ")), x[0]))[0]
            back, front = pick(match[0]), pick(match[1])
            credits = list(dict.fromkeys((back[1].get("credits") or []) + (front[1].get("credits") or [])))
            lic = back[1].get("license") or front[1].get("license")
            if back[1].get("license") != front[1].get("license"):
                self.report.append(f"check {src.name}: its islands have different licenses; used {lic}")
            desc = (f"{MARK}`mods/tuxemon/gfx/ui/island_sheet/{src.name}`. The back island (left) is the same art as "
                    f"[{back[0]}](/files/{quote(back[0])}), the front island (right) as [{front[0]}](/files/{quote(front[0])}); "
                    "credit and license as for those.")
            self.file_entry(src, name, {"island_sheets": sheets}, ["Island Sheet"], [], credits, lic, desc)

    def run(self):
        self.environments()
        self.backgrounds()
        self.island_sheets()
        print("\n".join(self.report) or "Nothing to change.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("game", type=Path, help="a checkout of the game (the folder holding mods/tuxemon)")
    ap.add_argument("--dry-run", action="store_true", help="only say what would change")
    a = ap.parse_args()
    if not (a.game / "mods/tuxemon/db/environment").is_dir():
        sys.exit(f"{a.game} has no mods/tuxemon/db/environment: is it a checkout of the game?")
    Importer(a.game, a.dry_run).run()


if __name__ == "__main__":
    main()
