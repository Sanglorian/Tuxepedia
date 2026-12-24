#!/usr/bin/env python3
"""Build a printable A3 poster (PDF and PNG) of each set, after "Set 1, A3.pdf".

    pip install pyyaml pillow reportlab
    apt install fonts-crosextra-carlito fonts-dejavu-core   # or --fonts DIR
    python3 tools/build_set_posters.py                      # all sets, into public/files
    python3 tools/build_set_posters.py --sets 2 --out /tmp

Each completed tuxemon's 64px front sprite, in ID order, over its name in the colour of its
types (two types: a blend). Contributors are everyone in the monsters' sources and the
sprites' credits, those with most tuxemon in the set first. Also makes the homepage's
thumbnail of Set 1's poster, and writes the files' details to src/content/files, unless
--out is given. Run again when a set, sprite or credit changes.
"""
import argparse
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.colors import Color
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "src/content"
FILES = ROOT / "public/files"
SITE = "https://sanglorian.github.io/Tuxepedia"
Loader = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

# The old poster's colours.
COLOURS = {"Earth": (255, 192, 0), "Fire": (192, 0, 0), "Water": (46, 116, 181),
           "Wood": (112, 173, 71), "Metal": (127, 127, 127)}
# Contributors whose preferred attribution is a sentence, not a name to put in a list.
ATTRIBUTIONS = {
    "fauxlens": "Fauxlens (deviantart.com/fauxlens)",
    "georg_eckert": "Georg Eckert / limbusdev (Guardian Monsters Artwork)",
    "hugop": "Hugop",
}
BLACK, GREY = (0, 0, 0), (89, 89, 89)

# Layout in sprite pixels, 96 to the inch: every sprite pixel is a whole number of PNG pixels.
WIDTH, HEIGHT = 1123, 1587
SPRITE = 64
COLUMNS, COLUMN = 12, 87
TOP, GRID_BOTTOM = 56, 1360          # the rows are spread between these
NAME_SIZE, NAME_GAP = 12, 15         # NAME_GAP: sprite's foot to the name's baseline
MARGIN = 56
PNG_SCALE = 3                        # 288 dpi
THUMBNAIL = 512                      # width; the homepage shows Set 1's at about half this

FONT_DIRS = ["/usr/share/fonts/truetype/crosextra", "/usr/share/fonts/truetype/dejavu"]
FONTS = {"regular": "Carlito-Regular.ttf", "bold": "Carlito-Bold.ttf", "symbol": "DejaVuSans-Bold.ttf"}


# ------------------------------------------------------------------ the wiki
def front_matter(path):
    return yaml.load(path.read_text(encoding="utf-8").split("---\n", 2)[1], Loader)


def key(name):
    """'moritz_gunz', 'Moritz gunz' -> 'moritz_gunz', the contributor page's file name."""
    plain = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", plain).strip("_")


def set_of(monster):
    """As setOf in src/lib/wiki.ts."""
    number = monster.get("txmn_id")
    if "Complete" not in (monster.get("completed") or []) or number is None:
        return None
    return 1 if number <= 155 else 2 if number <= 305 else 3


def load():
    sets = defaultdict(list)
    for path in sorted((CONTENT / "monsters").glob("*.md")):
        monster = front_matter(path)
        monster["slug"] = path.stem
        if set_of(monster):
            sets[set_of(monster)].append(monster)
        elif "Complete" in (monster.get("completed") or []):
            print(f"{monster['title']}: complete but has no ID, so in no set", file=sys.stderr)
    for monsters in sets.values():
        monsters.sort(key=lambda m: (m["txmn_id"], m["title"]))

    # The first file for the slot, as src/lib/slots.ts picks it.
    sprites = {}
    for path in sorted((CONTENT / "files").glob("*.yaml"), key=lambda p: p.name.lower()):
        d = yaml.load(path.read_text(encoding="utf-8"), Loader)
        if d.get("status") == "main" and "Front Sprite" in (d.get("kinds") or []) and "64px" in (d.get("sizes") or []):
            for slug in (d.get("illustrates") or {}).get("monsters") or []:
                sprites.setdefault(slug, d)

    names = {}
    for path in (CONTENT / "contributors").glob("*.md"):
        d = front_matter(path)
        shown = ATTRIBUTIONS.get(path.stem) or d.get("preferred_attribution") or d["title"]
        for name in [d["title"], *(d.get("other_names") or [])]:
            names[key(name)] = shown
    return sets, sprites, names


def contributors(monsters, sprites, names):
    counts = Counter()
    for m in monsters:
        credited = [*(m.get("sources") or []), *(sprites[m["slug"]].get("credits") or [])]
        counts.update({names.get(key(n), n) for n in credited})
    return sorted(counts, key=lambda n: (-counts[n], n.lower()))


# --------------------------------------------------------------- drawing
class Fonts:
    def __init__(self, dirs):
        self.paths = {}
        for role, name in FONTS.items():
            found = next((Path(d) / name for d in dirs if (Path(d) / name).exists()), None)
            if not found:
                sys.exit(f"{name} not found: install fonts-crosextra-carlito and fonts-dejavu-core, or give --fonts DIR")
            self.paths[role] = str(found)
            pdfmetrics.registerFont(TTFont(role, str(found)))
        self.glyphs = {r: pdfmetrics.getFont(r).face.charToGlyph for r in FONTS}

    def runs(self, text, role):
        """Split text where the symbol font has to stand in (♂ and ♀)."""
        out = []
        for ch in text:
            r = role if ord(ch) in self.glyphs[role] else "symbol"
            if out and out[-1][0] == r:
                out[-1][1] += ch
            else:
                out.append([r, ch])
        return out

    def width(self, text, role, size):
        return sum(pdfmetrics.stringWidth(t, r, size) for r, t in self.runs(text, role))


class Pdf:
    def __init__(self, path, title, fonts):
        self.fonts, self.path = fonts, path
        # invariant: the same input gives the same file
        self.c = Canvas(str(path), pagesize=(WIDTH * .75, HEIGHT * .75), invariant=1)
        self.c.setTitle(title)
        self.c.setAuthor("Tuxemon contributors")
        self.c.scale(.75, .75)

    def sprite(self, image, x, y):
        # Enlarged first: many viewers blur small images.
        big = image.resize((image.width * 4, image.height * 4), Image.NEAREST)
        self.c.drawImage(ImageReader(big), x, HEIGHT - y - image.height, image.width, image.height, mask="auto")

    def text(self, text, x, y, role, size, colours):
        c, y = self.c, HEIGHT - y
        c.saveState()
        t = c.beginText(x, y)
        t.setFillColorRGB(*(v / 255 for v in colours[0]))
        if len(colours) > 1:
            t.setTextRenderMode(7)       # the letters become the clipping path
        for r, part in self.fonts.runs(text, role):
            t.setFont(r, size)
            t.textOut(part)
        c.drawText(t)
        if len(colours) > 1:
            c.linearGradient(x, y, x + self.fonts.width(text, role, size), y,
                             [Color(*(v / 255 for v in col)) for col in colours])
        c.restoreState()

    def link(self, url, x, y, width, size):
        self.c.linkURL(url, (x, HEIGHT - y - 3, x + width, HEIGHT - y + size), relative=1)
        self.c.line(x, HEIGHT - y - 1.5, x + width, HEIGHT - y - 1.5)

    def save(self):
        self.c.save()


class Png:
    def __init__(self, path, fonts):
        self.fonts, self.path = fonts, path
        self.image = Image.new("RGB", (WIDTH * PNG_SCALE, HEIGHT * PNG_SCALE), "white")
        self.d = ImageDraw.Draw(self.image)

    def sprite(self, image, x, y):
        big = image.resize((image.width * PNG_SCALE, image.height * PNG_SCALE), Image.NEAREST)
        self.image.paste(big, (x * PNG_SCALE, y * PNG_SCALE), big)

    def text(self, text, x, y, role, size, colours):
        s = PNG_SCALE
        width = self.fonts.width(text, role, size) * s
        left, top = int(x * s) - s, int((y - 1.2 * size) * s)
        mask = Image.new("L", (int(width) + 3 * s, int(1.7 * size * s)))
        draw, at = ImageDraw.Draw(mask), x * s - left
        for r, part in self.fonts.runs(text, role):
            font = ImageFont.truetype(self.fonts.paths[r], size * s, layout_engine=ImageFont.Layout.BASIC)
            draw.text((at, y * s - top), part, fill=255, font=font, anchor="ls")
            at += self.fonts.width(part, r, size) * s
        ink = Image.new("RGB", mask.size, colours[0])
        if len(colours) > 1:
            a, b = colours
            for i in range(mask.width):
                f = min(1, max(0, (i + left - x * s) / width))
                ink.paste(tuple(round(p + (q - p) * f) for p, q in zip(a, b)), (i, 0, i + 1, mask.height))
        self.image.paste(ink, (left, top), mask)

    def link(self, url, x, y, width, size):
        s = PNG_SCALE
        self.d.line((x * s, (y + 1.5) * s, (x + width) * s, (y + 1.5) * s), fill=BLACK, width=s)

    def save(self):
        self.image.save(self.path, optimize=True, dpi=(96 * PNG_SCALE,) * 2)


def wrap(words, fonts, size, width, indent):
    """Lines of words; the first has room taken by the bold "Contributions by "."""
    lines, line, room = [], "", width - indent
    for word in words:
        longer = f"{line} {word}".strip()
        if line and fonts.width(longer, "regular", size) > room:
            lines.append(line)
            line, room = word, width
        else:
            line = longer
    return [*lines, line]


def draw(number, monsters, sprites, names, fonts, outputs):
    def centred(text, middle, y, role, size, colours):
        x = middle - fonts.width(text, role, size) / 2
        for o in outputs:
            o.text(text, x, y, role, size, colours)

    rows = [monsters[i:i + COLUMNS] for i in range(0, len(monsters), COLUMNS)]
    pitch = (GRID_BOTTOM - TOP) // len(rows)
    for r, row in enumerate(rows):
        first = (WIDTH - (len(row) - 1) * COLUMN) / 2      # a short last row is centred
        for c, m in enumerate(row):
            middle, foot = first + c * COLUMN, TOP + r * pitch + SPRITE
            sprite = Image.open(FILES / sprites[m["slug"]]["file"].removeprefix("/files/")).convert("RGBA")
            for o in outputs:
                o.sprite(sprite, round(middle - sprite.width / 2), foot - sprite.height)
            size = NAME_SIZE
            while fonts.width(m["title"], "bold", size) > COLUMN - 4:
                size -= .5
            centred(m["title"], middle, foot + NAME_GAP, "bold", size, [COLOURS[t] for t in m["types"]])

    middle, y, size = WIDTH / 2, GRID_BOTTOM + 28, 11
    centred(f"Tuxemon Set {number}", middle, y, "bold", 15, [GREY])

    y += 26
    lead, url = "For full details, see ", f"{SITE}/sets/{number}/"
    w1, w2 = fonts.width(lead, "bold", size), fonts.width(url, "bold", size)
    x = middle - (w1 + w2) / 2
    for o in outputs:
        o.text(lead, x, y, "bold", size, [BLACK])
        o.text(url, x + w1, y, "bold", size, [BLACK])
        o.link(url, x + w1, y, w2, size)

    y += 23
    people = contributors(monsters, sprites, names)
    # A name is never split between lines.
    words = [p + "," for p in people[:-2]] + [people[-2], "and " + people[-1]]
    lead = "Contributions by "
    w1 = fonts.width(lead, "bold", size)
    for i, line in enumerate(wrap(words, fonts, size, WIDTH - 2 * MARGIN, w1)):
        indent = 0 if i else w1
        x = middle - (indent + fonts.width(line, "regular", size)) / 2
        for o in outputs:
            if not i:
                o.text(lead, x, y, "bold", size, [BLACK])
            o.text(line, x + indent, y, "regular", size, [BLACK])
        y += 15

    centred("Creative Commons Attribution-ShareAlike 4.0 licensed", middle, y + 8, "bold", size, [BLACK])


def write_thumbnail(poster, path):
    image = Image.open(poster).convert("RGB")
    image = image.resize((THUMBNAIL, round(image.height * THUMBNAIL / image.width)), Image.LANCZOS)
    image.quantize(128, dither=Image.Dither.NONE).save(path, optimize=True)


def write_details(path, number, what="Printable A3 poster"):
    details = {"file": f"/files/{path.name}", "credits_in_description": True, "license": "CC-BY-SA-4.0", "license_stated": True,
               "description": f"{what} of Set {number}, made by `tools/build_set_posters.py` from the "
                              "tuxemon's front sprites. The contributors are listed on the poster.",
               "mime": "application/pdf" if path.suffix == ".pdf" else "image/png", "bytes": path.stat().st_size}
    if path.suffix == ".png":
        details["width"], details["height"] = Image.open(path).size
    (CONTENT / "files" / f"{path.name.replace(' ', '_')}.yaml").write_text(
        yaml.safe_dump(details, sort_keys=False, allow_unicode=True, width=1000), encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--sets", type=int, nargs="+", choices=[1, 2, 3], default=[1, 2, 3])
    p.add_argument("--out", type=Path, help="write the posters here, and no details")
    p.add_argument("--fonts", action="append", default=[], help="a folder to look for the fonts in")
    args = p.parse_args()

    fonts = Fonts(args.fonts + FONT_DIRS)
    sets, sprites, names = load()
    out = args.out or FILES
    out.mkdir(parents=True, exist_ok=True)
    for number in args.sets:
        missing = [m["title"] for m in sets[number] if m["slug"] not in sprites]
        if missing:
            sys.exit(f"Set {number}: no 64px front sprite for {', '.join(missing)}")
        base = f"Set {number} poster"
        outputs = [Pdf(out / f"{base}.pdf", f"Tuxemon Set {number}", fonts), Png(out / f"{base}.png", fonts)]
        draw(number, sets[number], sprites, names, fonts, outputs)
        for o in outputs:
            o.save()
            if not args.out:
                write_details(o.path, number)
            print(f"{o.path}: {len(sets[number])} tuxemon, {o.path.stat().st_size // 1024} KB")
        if number == 1:
            thumbnail = out / f"{base} thumbnail.png"
            write_thumbnail(out / f"{base}.png", thumbnail)
            if not args.out:
                write_details(thumbnail, number, "Homepage thumbnail of the poster")
            print(f"{thumbnail}: {thumbnail.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
