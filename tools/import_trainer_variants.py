#!/usr/bin/env python3
"""Bring the game's trainer colour variants into the wiki.

    python3 tools/import_trainer_variants.py PATH/TO/tuxemon        (a checkout of the game)
    python3 tools/import_trainer_variants.py PATH/TO/tuxemon --dry-run

Safe to run again whenever the game changes. What it does:

- Each of the game's trainer sprites whose name is a trainer page's plus a suffix
  (gfx/sprites/player/adventurer_blue.png, sprites/adventurer_beige.png) is a variant of that
  trainer, named from the suffix ("Blue", "Alt 2 Green"). It is added to the page's `variants`;
  variants already listed keep what people wrote about them. Sprites matching no trainer page
  are reported.
- Battle sprites (the front sprite is the top right 64x64 of the sheet) become
  "<Trainer> <Variant> front.png", kind Front Sprite, 64px. A 128x128 sheet (a trainer the
  player can be) also has a 64x128 back sprite on the left: "... back.png", Back Sprite, 128px.
  Overland sprites (48x128 sheets) become "<Trainer> <Variant> overland.png", the whole sheet,
  kind Overland Sprite, 16px, with its animation: a grid of 3 x 4 frames of 16x32 (rows facing
  front, left, right and back; columns step, stand, step), played 0, 1, 2, 1. Each illustrates the variant
  (trainer_variants: adventurer_blue) with status main. Credit and license are those of the
  trainer's own sprite of that kind on the wiki; for an overland sprite, else a wiki overland
  sprite with the same pixels as a frame of the game's sheet, else the trainer's entry under
  Character Sprites in the game's ATTRIBUTIONS.md.
- The trainer's own sprites: a back sprite from a 128x128 sheet, and an overland sprite when
  the wiki has none for the trainer, are added the same way (illustrating the trainer). A wiki
  overland sprite with the same pixels, made for another trainer, is used instead (Knight.gif).
- A wiki file that already shows the variant is used instead of a new one: a battle sprite with
  the same pixels, or an overland sprite of the trainer whose name has the variant's colour
  (Adventurer beige.gif). It is moved from the trainer to the variant and made main.

A variant sprite first added to the game by a recolourist (RECOLOURISTS; the game's git history,
so the checkout needs its full history) also credits them: "Recolored by Jaskrendix."

A file the wiki already has under the same name is left alone unless this tool made it.
"""
import argparse
import io
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image, ImageFile, ImageSequence

ImageFile.LOAD_TRUNCATED_IMAGES = True   # some of the wiki's GIFs end early

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_environments import (LICENSES, ROOT, CONTENT, FILES, MARK, _contributors, art, dump,  # noqa: E402
                                 ills, load, meta_path, slugify, wiki_files)
from import_effects import page_text, put, read_page  # noqa: E402

TRAINERS = CONTENT / "trainers"
BATTLE = "gfx/sprites/player"
OVERLAND = "sprites"
# Game sprite names that don't follow <trainer>_<variant>.
EXCEPTIONS = {"adventurerblack": ("adventurer", "black"), "heroineblack": ("heroine", "black")}
# The game's name for a trainer -> the wiki page, where they differ.
ALIASES: dict[str, str] = {}
# Who made the game's colour variants of trainer sprites: credited alongside the art they recolour
# when the game's history shows them first adding the sprite (checked 2026-12: all but
# heroineblack and goth_rose). The key is the commit author's name, lowercased.
RECOLOURISTS = {"jaskrendix": "Jaskrendix"}
# The grid of the game's overland sheets, as a file's animation.
OVERLAND_ANIMATION = {"animation": {"columns": 3, "rows": 4, "sequence": [0, 1, 2, 1]}}


def character_sprites(game: Path) -> dict[str, dict]:
    """ATTRIBUTIONS.md's Character Sprites (overland): slug of the name without "Sprite" ->
    {credits, license, text}."""
    text = (game / "ATTRIBUTIONS.md").read_text(encoding="utf-8")
    m = re.search(r"^### Character Sprites\n(.*?)(?=^##)", text, re.M | re.S)
    people = _contributors()
    out = {}
    for entry in re.split(r"\n(?=\* \[)", m.group(1).strip()) if m else []:
        flat = " ".join(entry.split())
        name = re.match(r'\* \["([^"]+)"\]\([^)]*\) by \[([^\]]+)\]', flat)
        lic = [LICENSES[t] for t in re.findall(r"\[([^\]]+)\]\(https://creativecommons", flat) if t in LICENSES]
        if name and lic:
            who = name.group(2).strip()
            out[slugify(re.sub(r"\s+sprite$", "", name.group(1), flags=re.I))] = {
                "credits": [people.get(slugify(who), who)], "license": lic[-1], "text": re.sub(r"^\* ", "", flat)}
    return out


def variant_name(suffix: str) -> str:
    """"alt2_green" -> "Alt 2 Green"."""
    words = []
    for w in suffix.split("_"):
        m = re.fullmatch(r"alt(\d+)", w)
        words.append(f"Alt {m.group(1)}" if m else w.capitalize())
    return " ".join(words)


class Importer:
    def __init__(self, game: Path, dry: bool):
        self.game, self.dry = game, dry
        self.db = game / "mods/tuxemon"
        self.files = wiki_files()          # name in public/files -> details
        self.report: list[str] = []
        self.pages = {p.stem: p for p in TRAINERS.glob("*.md")}
        self.compact = {k.replace("_", ""): k for k in self.pages}
        self.compact.update({k: v for k, v in ALIASES.items() if v in self.pages})
        self.attributions = character_sprites(game)
        self.history = subprocess.run(["git", "-C", str(game), "rev-parse", "--is-shallow-repository"],
                                      capture_output=True, text=True).stdout.strip() == "false"
        if not self.history:
            self.report.append("note: the game checkout has no full git history, so recolourists aren't credited")
        self.titles = {k: str(read_page(p)[0].get("title") or k) for k, p in self.pages.items()}
        # Pixels -> wiki files, for 64px battle sprites already on the wiki.
        self.by_art: dict = {}
        for n, d in self.files.items():
            if {"Front Sprite", "Back Sprite"} & set(d.get("kinds") or []) and (FILES / n).is_file():
                try:
                    a = art(Image.open(FILES / n))
                except Exception:
                    continue
                if a:
                    self.by_art.setdefault(a, []).append(n)

    # ---------------------------------------------------------------- helpers
    def write(self, path: Path, text: str):
        old = path.read_text(encoding="utf-8") if path.exists() else None
        if old != text:
            self.report.append(f"{'new' if old is None else 'updated'}: {path.relative_to(ROOT)}")
            if not self.dry:
                path.write_text(text, encoding="utf-8")

    def split(self, stem: str):
        """Game sprite name -> (trainer id, suffix), or None."""
        if stem in EXCEPTIONS:
            return EXCEPTIONS[stem]
        # The longest start of the name that is a trainer page's id, with or without its
        # underscores (the game's tennisplayer is the wiki's tennis_player).
        parts = stem.split("_")
        for i in range(len(parts) - 1, 0, -1):
            head = "_".join(parts[:i])
            page = head if head in self.pages else self.compact.get(head.replace("_", ""))
            if page:
                return page, "_".join(parts[i:])
        return None

    def is_page(self, stem: str) -> bool:
        return stem in self.pages or stem.replace("_", "") in self.compact

    def own_file(self, trainer: str, kind: str, size: str):
        """The trainer's own sprite of this kind, for its credit: of the same size if it has one, main first."""
        cands = [(n, d) for n, d in self.files.items() if trainer in ills(d, "trainers")
                 and kind in (d.get("kinds") or []) and d.get("license")]
        cands.sort(key=lambda x: (size not in (x[1].get("sizes") or []), d_status(x[1]) != "main", x[0]))
        return cands[0] if cands else None

    def overland_index(self) -> list:
        """(frame, file name) for each frame of the wiki's 16x32 overland files (GIF frames, or
        the cells of a sheet with an animation grid)."""
        if hasattr(self, "_overland"):
            return self._overland
        self._overland: list = []
        for n, d in self.files.items():
            if "Overland Sprite" not in (d.get("kinds") or []) or not (FILES / n).is_file():
                continue
            try:
                im = Image.open(FILES / n)
                frames = [f.convert("RGBA") for f in ImageSequence.Iterator(im)]
            except Exception:
                continue
            grid = d.get("animation") or {}
            if grid.get("columns") and len(frames) == 1:
                cols, rows = grid["columns"], grid.get("rows") or 1
                w, h = frames[0].width // cols, frames[0].height // rows
                frames = [frames[0].crop((c * w, r * h, c * w + w, r * h + h)) for r in range(rows) for c in range(cols)]
            self._overland += [(f, n) for f in frames if f.size == (16, 32)]
        return self._overland

    def same_overland(self, path: Path) -> list[str]:
        """Wiki overland files with a frame the same as one of this game sheet's."""
        im = Image.open(path).convert("RGBA")
        if im.size != (48, 128):
            return []
        cells = [im.crop((c * 16, r * 32, c * 16 + 16, r * 32 + 32)) for r in range(4) for c in range(3)]
        return sorted({n for f, n in self.overland_index() if any(close(f, c) for c in cells)})

    def credit_for(self, trainer: str, kind: str, size: str, game_name: str, sheet: Path | None = None):
        """(how to say where the credit is from, {credits, license}), or None. For an overland
        sprite: the trainer's own on the wiki, else a wiki overland sprite with the same pixels as
        the game's sheet `sheet`, else the game's ATTRIBUTIONS.md."""
        own = self.own_file(trainer, kind, size)
        if not own and sheet is not None:
            same = [n for n in self.same_overland(sheet) if self.files[n].get("license")]
            own = (same[0], self.files[same[0]]) if same else None
        if own:
            n, d = own
            return f"Credit and license as for [{n}](/files/{quote(n)}).", d
        a = self.attributions.get(slugify(game_name)) if kind == "Overland Sprite" else None
        if a:
            return f"The game's ATTRIBUTIONS.md: {a['text']}", a
        return None

    def promote(self, name: str, trainer: str, size: str, why: str) -> bool:
        """Make an existing wiki file of the trainer its main sprite of this size."""
        d = dict(self.files[name])
        if trainer not in ills(d, "trainers"):
            return False
        sizes = list(d.get("sizes") or [])
        if d_status(d) == "main" and size in sizes:
            return True
        il = d.get("illustrates") or {}
        if len([x for v in il.values() for x in (v or [])]) > 1:
            self.report.append(f"check {name}: looks like {trainer}'s own sprite, but it also shows other pages; left alone")
            return False
        d["sizes"] = sorted(set(sizes) | {size})
        d["status"] = "main"
        self.files[name] = d
        self.report.append(f"made main: {name} for {trainer} ({why})")
        self.write(meta_path(name), dump(d))
        return True

    def retag(self, name: str, trainer: str, anchor: str, why: str) -> bool:
        """Move an existing wiki file from the trainer to its variant, as the variant's main sprite.
        False if it can't be moved (it is a page's main sprite, or shows other pages too)."""
        d = dict(self.files[name])
        il = dict(d.get("illustrates") or {})
        if anchor in ills(d, "trainer_variants"):
            return True
        if d_status(d) == "main":
            self.report.append(f"check {name}: same as variant {anchor}, but it is a main sprite; left alone")
            return False
        others = [x for k, v in il.items() for x in (v or []) if not (k == "trainers" and x == trainer)]
        if others:
            self.report.append(f"check {name}: looks like variant {anchor}, but it also shows {', '.join(map(str, others))}; left alone")
            return False
        del il["trainers"]
        il["trainer_variants"] = sorted(set(ills(d, "trainer_variants")) | {anchor})
        d["illustrates"] = il
        d["status"] = "main"
        self.files[name] = d
        self.report.append(f"retagged {name} -> {anchor} ({why})")
        self.write(meta_path(name), dump(d))
        return True

    def recolourist(self, src: str) -> str | None:
        """The recolourist who first added this game file, if any (src: below mods/tuxemon)."""
        if not self.history:
            return None
        out = subprocess.run(["git", "-C", str(self.game), "log", "--follow", "-M", "--format=%an", "--",
                              f"mods/tuxemon/{src}"], capture_output=True, text=True).stdout.split("\n")
        first = [x for x in out if x.strip()][-1:] or [""]
        return RECOLOURISTS.get(first[0].strip().lower())

    def new_file(self, im: Image.Image, name: str, anchor: str, kind: str, size: str, credit, src: str,
                 key: str = "trainer_variants", extra: dict | None = None):
        meta = meta_path(name)
        old = load(meta) if meta.exists() else None
        if old is not None and MARK not in str(old.get("description", "")):
            self.report.append(f"skipped {name}: the wiki already has a file of that name")
            return
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        data = buf.getvalue()
        d = dict(old or {})
        d["file"] = f"/files/{name}"
        d["illustrates"] = {key: sorted(set(ills(d, key)) | {anchor})}
        if old is None:
            how, cd = credit
            d.update({"kinds": [kind], "sizes": [size], "status": "main", "credits": cd.get("credits") or [],
                      "license": cd["license"], "description": f"{MARK}`mods/tuxemon/{src}`.\n\n{how}"})
        d.update(extra or {})
        who = self.recolourist(src) if key == "trainer_variants" else None
        if who and who not in (d.get("credits") or []):
            d["credits"] = list(d.get("credits") or []) + [who]
            desc = str(d.get("description") or "")
            d["description"] = desc.replace("\n\n", f"\n\nRecolored by {who}. ", 1) if "\n\n" in desc else f"{desc}\n\nRecolored by {who}."
        d.update({"mime": "image/png", "bytes": len(data), "width": im.width, "height": im.height})
        order = ["file", "illustrates", "kinds", "sizes", "status", "animation", "credits", "license", "description"]
        d = {**{k: d[k] for k in order if k in d}, **{k: v for k, v in d.items() if k not in order}}
        dst = FILES / name
        if not dst.exists() or dst.read_bytes() != data:
            self.report.append(f"{'new' if not dst.exists() else 'updated'}: public/files/{name}")
            if not self.dry:
                dst.write_bytes(data)
        self.write(meta, dump(d))
        self.files[name] = d

    # ----------------------------------------------------------------- sprites
    def battle(self, trainer: str, anchor: str | None, label: str, path: Path):
        """A variant's battle sprites, or with no anchor, the trainer's own back sprite."""
        im = Image.open(path).convert("RGBA")
        if im.size not in ((128, 64), (128, 128)):
            self.report.append(f"skipped {path.name}: {im.width}x{im.height}, not a battle sprite sheet")
            return
        # The front sprite is the top right 64x64; a 128x128 sheet (a trainer the player can be)
        # also has a 64x128 back sprite on the left.
        parts = [("Front Sprite", "front", (64, 0, 128, 64), "64px")] if anchor else []
        if im.height == 128:
            parts.append(("Back Sprite", "back", (0, 0, 64, 128), "128px"))
        for kind, word, box, size in parts:
            half = im.crop(box)
            # (Not files this tool made: those are refreshed below.)
            same = [n for n in self.by_art.get(art(half), []) if MARK not in str(self.files[n].get("description", ""))
                    and (trainer in ills(self.files[n], "trainers") or (anchor and anchor in ills(self.files[n], "trainer_variants")))]
            if anchor and any(self.retag(n, trainer, anchor, "same pixels") for n in same[:1]):
                continue
            if not anchor and any(self.promote(n, trainer, size, "same pixels") for n in same[:1]):
                continue
            credit = self.credit_for(trainer, kind, size, path.stem)
            if not credit:
                self.report.append(f"skipped {path.name} ({word}): {trainer} has no {kind} on the wiki to take a credit from")
                continue
            self.new_file(half, f"{label} {word}.png", anchor or trainer, kind, size, credit, f"{BATTLE}/{path.name}",
                          "trainer_variants" if anchor else "trainers")

    def overland(self, trainer: str, anchor: str, label: str, suffix: str, path: Path):
        im = Image.open(path).convert("RGBA")
        if im.size != (48, 128):
            self.report.append(f"skipped {path.name}: {im.width}x{im.height}, not a 48x128 overland sheet")
            return
        # The trainer's alternative overland sprites with the variant's colour in their name.
        words = suffix.replace("_", " ").lower()
        named = sorted(n for n, d in self.files.items() if "Overland Sprite" in (d.get("kinds") or [])
                       and (trainer in ills(d, "trainers") or anchor in ills(d, "trainer_variants"))
                       and re.sub(r"[_-]", " ", Path(n).stem.lower()).endswith(" " + words))
        if any(self.retag(n, trainer, anchor, "name") for n in named[:1]):
            return
        credit = self.credit_for(trainer, "Overland Sprite", "16px", trainer, path)
        if not credit:
            self.report.append(f"skipped {path.name} (overland): no credit for {trainer}'s overland sprite on the wiki or in ATTRIBUTIONS.md")
            return
        self.new_file(im, f"{label} overland.png", anchor, "Overland Sprite", "16px", credit, f"{OVERLAND}/{path.name}",
                      extra=OVERLAND_ANIMATION)

    def own(self, trainer: str, path: Path, key: str):
        """The trainer's own sprites from its own game sheet: a back sprite, and an overland
        sprite if the wiki has none for it."""
        label = self.titles[trainer]
        if key == "battle":
            self.battle(trainer, None, label, path)
            return
        if any("Overland Sprite" in (d.get("kinds") or []) for d in self.files.values() if trainer in ills(d, "trainers")):
            return
        # The same art may be on the wiki already, for other trainers (Knight.gif, for the Enforcers).
        for n in self.same_overland(path)[:1]:
            d = dict(self.files[n])
            il = dict(d.get("illustrates") or {})
            il["trainers"] = sorted(set(ills(d, "trainers")) | {trainer})
            d["illustrates"] = il
            self.files[n] = d
            self.report.append(f"tagged {n} as {trainer}'s overland sprite (same art as {path.name})")
            self.write(meta_path(n), dump(d))
            return
        im = Image.open(path).convert("RGBA")
        credit = self.credit_for(trainer, "Overland Sprite", "16px", path.stem)
        if im.size != (48, 128) or not credit:
            self.report.append(f"skipped {path.name} (overland): no credit in ATTRIBUTIONS.md or on the wiki")
            return
        self.new_file(im, f"{label} overland.png", trainer, "Overland Sprite", "16px",
                      credit, f"{OVERLAND}/{path.name}", "trainers", extra=OVERLAND_ANIMATION)

    def run(self):
        found: dict[str, dict[str, dict]] = {}   # trainer -> suffix -> {battle, overland}
        for folder, key in ((BATTLE, "battle"), (OVERLAND, "overland")):
            for p in sorted((self.db / folder).glob("*.png")):
                if self.is_page(p.stem):
                    page = p.stem if p.stem in self.pages else self.compact[p.stem.replace("_", "")]
                    self.own(page, p, key)
                    continue
                s = self.split(p.stem)
                if not s:
                    self.report.append(f"no trainer page: {folder}/{p.name}")
                    continue
                found.setdefault(s[0], {}).setdefault(s[1], {})[key] = p
        for trainer, variants in sorted(found.items()):
            fm, body = read_page(self.pages[trainer])
            listed = list(fm.get("variants") or [])
            names = {str(v.get("name", "")).lower() for v in listed}
            for suffix, paths in sorted(variants.items()):
                name = variant_name(suffix)
                if name.lower() not in names:
                    listed.append({"name": name})
                    names.add(name.lower())
                label = f"{self.titles[trainer]} {name}"
                anchor = slugify(f"{self.titles[trainer]} ({name})")
                if "battle" in paths:
                    self.battle(trainer, anchor, label, paths["battle"])
                if "overland" in paths:
                    self.overland(trainer, anchor, label, suffix, paths["overland"])
            self.write(self.pages[trainer], page_text(put(fm, "variants", listed), body))
        print("\n".join(self.report) or "Nothing to change.")


def close(a: Image.Image, b: Image.Image) -> bool:
    """The same 16x32 frame, allowing for a GIF's rounded colours ((2, 2, 2) saved as black)."""
    if a.getchannel("A").getbbox() != b.getchannel("A").getbbox():
        return False
    pa, pb = a.tobytes(), b.tobytes()
    off = 0
    for i in range(0, len(pa), 4):
        if (pa[i + 3] > 0) != (pb[i + 3] > 0):
            off += 1
        elif pa[i + 3] and max(abs(pa[i + k] - pb[i + k]) for k in range(3)) > 16:
            off += 1
        if off > 2:
            return False
    return True


def d_status(d: dict):
    return d.get("status")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("game", type=Path, help="a checkout of the game (the folder holding mods/tuxemon)")
    ap.add_argument("--dry-run", action="store_true", help="only say what would change")
    a = ap.parse_args()
    if not (a.game / "mods/tuxemon" / BATTLE).is_dir():
        sys.exit(f"{a.game} has no mods/tuxemon/{BATTLE}: is it a checkout of the game?")
    Importer(a.game, a.dry_run).run()


if __name__ == "__main__":
    main()
