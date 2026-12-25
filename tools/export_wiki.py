#!/usr/bin/env python3
"""
Export Tuxepedia (Semantic MediaWiki) into the static-site content format.

What it does
  1. Monsters: every page in Category:Monster -> src/content/monsters/<slug>.md
     The {{Monster}} template call becomes YAML frontmatter (the old SMW
     properties); {{Evolutions}} and {{Technique Allocation}} repeats become lists.
  2. Files: every file categorised with a monster's name -> downloaded to
     public/files/<File name>, plus src/content/files/<slug>.yaml holding the
     file page's description (license/credit), uploader and categories.
     The category combination (e.g. "Front Sprite" + "64px") becomes a sprite
     role on the monster, replacing the #ask lookups in Template:Monster.
  3. Attribution: per-page contributor list (CC BY-SA), written to frontmatter.
  4. Archive (--archive): raw wikitext of every page in every namespace,
     written to archive/wikitext/ for the read-only record.
  5. Other pages (--types pages): every remaining article (Game Bible, guides,
     lore…) -> src/content/pages/<slug>.md as Markdown, with its categories;
     the text of category pages -> src/content/category_pages/<slug>.md; and
     every redirect -> src/content/redirects/<slug>.yaml.
     Afterwards, links to the old wiki anywhere in src/content are pointed at
     the migrated copies (so earlier exports don't need redoing).

Only needs normal read access to the wiki API -- no admin, shell or DB access.

Usage
  pip install mwparserfromhell pyyaml
  python tools/export_wiki.py                       # monsters + their files
  python tools/export_wiki.py --archive             # also archive all wikitext
  python tools/export_wiki.py --no-download         # metadata only, skip binaries
  python tools/export_wiki.py --limit 10            # quick trial run
  python tools/export_wiki.py --fixtures tools/fixtures   # offline test data
  python tools/export_wiki.py --types files --file "A.png" --file "B.png"   # just these files

Requires pandoc on PATH to turn prose fields into Markdown (falls back to
leaving the wikitext as-is if pandoc is missing).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.parse
import unicodedata
import urllib.request
from collections import defaultdict
from pathlib import Path

import mwparserfromhell
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evolutions import merge_items, parse_condition  # noqa: E402
from techniques import from_phrases  # noqa: E402

API = "https://wiki.tuxemon.org/api.php"
USER_AGENT = "TuxepediaExporter/0.1 (migration to GitHub Pages)"
ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Sources: live wiki API, or offline fixtures with the same interface
# ---------------------------------------------------------------------------


class WikiSource:
    def __init__(self, api: str = API, delay: float = 0.3):
        self.api = api
        self.delay = delay
        self.failed: list[str] = []
        self._file_cache: dict[str, dict] = {}

    def _get(self, params: dict) -> dict:
        params = {**params, "format": "json", "formatversion": "2"}
        url = self.api + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    data = json.load(r)
                time.sleep(self.delay)
                if "error" in data:
                    raise RuntimeError(data["error"])
                return data
            except (OSError, json.JSONDecodeError) as e:
                if attempt == 3:
                    print(f"  request kept failing: {url}", file=sys.stderr)
                    raise
                print(f"  retry after error: {e}", file=sys.stderr)
                time.sleep(2 * (attempt + 1))
        raise AssertionError

    def _query_all(self, params: dict):
        """Yield each page dict, following API continuation and merging
        partial results for the same page (prop continuation)."""
        cont: dict = {}
        while True:
            data = self._get({"action": "query", **params, **cont})
            for page in data.get("query", {}).get("pages", []):
                yield page
            for item in data.get("query", {}).get("categorymembers", []):
                yield item
            for item in data.get("query", {}).get("allpages", []):
                yield item
            for item in data.get("query", {}).get("allimages", []):
                yield item
            if "continue" not in data:
                break
            cont = data["continue"]

    @staticmethod
    def _merge(pages) -> dict:
        merged: dict[str, dict] = {}
        for p in pages:
            m = merged.setdefault(p["title"], {})
            for k, v in p.items():
                if isinstance(v, list) and isinstance(m.get(k), list):
                    m[k].extend(v)
                elif k not in m:
                    m[k] = v
        return merged

    def category_titles(self, category: str, namespace: int = 0) -> list[str]:
        items = self._query_all({
            "list": "categorymembers", "cmtitle": f"Category:{category}",
            "cmnamespace": namespace, "cmlimit": "max",
        })
        return sorted(i["title"] for i in items)

    def wikitext(self, titles: list[str]) -> dict[str, str]:
        out = {}
        for batch in chunks(titles, 50):
            try:
                pages = self._fetch_text(batch)
            except OSError:
                # One bad page can make the server fail the whole batch: go one by one.
                pages = {}
                for t in batch:
                    try:
                        pages.update(self._fetch_text([t]))
                    except OSError:
                        print(f"  skipped (server error): {t}", file=sys.stderr)
                        self.failed.append(t)
            for t, p in pages.items():
                revs = p.get("revisions") or []
                if revs:
                    out[t] = revs[0]["slots"]["main"]["content"]
        return out

    def _fetch_text(self, titles: list[str]) -> dict:
        return self._merge(self._query_all({
            "prop": "revisions", "rvprop": "content", "rvslots": "main",
            "titles": "|".join(titles),
        }))

    def contributors(self, titles: list[str]) -> dict[str, dict]:
        out = {}
        for batch in chunks(titles, 50):
            pages = self._merge(self._query_all({
                "prop": "contributors", "pclimit": "max",
                "titles": "|".join(batch),
            }))
            for t, p in pages.items():
                out[t] = {
                    "users": sorted({c["name"] for c in p.get("contributors", [])}),
                    "anonymous_edits": p.get("anoncontributors", 0),
                }
        return out

    def files_in_category(self, category: str) -> list[dict]:
        pages = self._merge(self._query_all({
            "generator": "categorymembers", "gcmtitle": f"Category:{category}",
            "gcmtype": "file", "gcmlimit": "50",
            "prop": "imageinfo|categories",
            "iiprop": "url|size|mime|user|timestamp",
            "cllimit": "max", "clshow": "!hidden",
        }))
        new = [t for t in pages if t not in self._file_cache]
        texts = self.wikitext(new) if new else {}
        for t in new:
            self._file_cache[t] = normalise_file(pages[t], texts.get(t, ""))
        return [self._file_cache[t] for t in pages]

    def all_files(self) -> list[dict]:
        pages = self._merge(self._query_all({
            "generator": "allimages", "gailimit": "50",
            "prop": "imageinfo|categories",
            "iiprop": "url|size|mime|user|timestamp",
            "cllimit": "max", "clshow": "!hidden",
        }))
        texts = self.wikitext(list(pages))
        return [normalise_file(p, texts.get(t, "")) for t, p in sorted(pages.items())]

    def files_named(self, names: list[str]) -> list[dict]:
        """Just these files (as all_files gives them)."""
        pages = {}
        for batch in chunks([f"File:{n}" for n in names], 50):
            pages.update(self._merge(self._query_all({
                "titles": "|".join(batch), "prop": "imageinfo|categories",
                "iiprop": "url|size|mime|user|timestamp", "cllimit": "max", "clshow": "!hidden",
            })))
        pages = {t: p for t, p in pages.items() if not p.get("missing")}
        texts = self.wikitext(list(pages))
        return [normalise_file(p, texts.get(t, "")) for t, p in sorted(pages.items())]

    def all_titles(self) -> list[str]:
        """Every page to archive. User and User talk pages are left out: mostly spam
        (contributors' own pages are articles, using {{Contributor}})."""
        ns = self._get({"action": "query", "meta": "siteinfo", "siprop": "namespaces"})
        titles = []
        for n in ns["query"]["namespaces"].values():
            if n["id"] < 0 or n["id"] in SKIPPED_NAMESPACES:
                continue
            titles += [i["title"] for i in self._query_all({
                "list": "allpages", "apnamespace": n["id"], "aplimit": "max"})]
        return titles

    def namespaces(self) -> set[str]:
        """Namespace prefixes ("Category", "Property"…), to tell them from titles like "TM: Acid"."""
        ns = self._get({"action": "query", "meta": "siteinfo", "siprop": "namespaces"})
        return {n["name"] for n in ns["query"]["namespaces"].values() if n["id"] > 0 and n.get("name")}

    def article_titles(self) -> list[str]:
        """Every non-redirect page in the main (article) namespace."""
        return sorted(i["title"] for i in self._query_all({
            "list": "allpages", "apnamespace": 0, "aplimit": "max", "apfilterredir": "nonredirects"}))

    def file_names(self) -> list[str]:
        """Every file name on the wiki (no details; cheap)."""
        return [i["name"].replace("_", " ") for i in self._query_all({"list": "allimages", "ailimit": "max", "aiprop": ""})]

    def category_pages(self) -> list[str]:
        """Every category page (with or without text), as "Category:Name"."""
        return sorted(i["title"] for i in self._query_all({
            "list": "allpages", "apnamespace": 14, "aplimit": "max", "apfilterredir": "nonredirects"}))

    def redirects(self) -> dict[str, str]:
        """Redirect title -> target title (with any #section), main namespace."""
        titles = [i["title"] for i in self._query_all({
            "list": "allpages", "apnamespace": 0, "aplimit": "max", "apfilterredir": "redirects"})]
        return {t: tgt for t, text in self.wikitext(titles).items() if (tgt := redirect_target(text))}

    def download(self, url: str, dest: Path) -> None:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
            shutil.copyfileobj(r, f)
        time.sleep(self.delay)


class FixtureSource:
    """Reads tools/fixtures/pages/*.wiki and tools/fixtures/files.json."""

    def __init__(self, folder: Path):
        self.folder = folder
        # File names: spaces as _, "/" (subpages) as %2F, ":" (namespaces) as %3A.
        self.pages = {urllib.parse.unquote(p.stem).replace("_", " "): p.read_text(encoding="utf-8")
                      for p in (folder / "pages").glob("*.wiki")}
        self.files = json.loads((folder / "files.json").read_text(encoding="utf-8"))

    def category_titles(self, category, namespace=0):
        tag = f"[[Category:{category}]]"
        tpl = re.compile(r"\{\{\s*" + re.escape(category) + r"\s*[|}\n]")
        return sorted(t for t, txt in self.pages.items() if tag in txt or tpl.search(txt))

    def wikitext(self, titles):
        return {t: self.pages[t] for t in titles if t in self.pages}

    def contributors(self, titles):
        return {t: {"users": ["FixtureUser"], "anonymous_edits": 0} for t in titles}

    failed: list = []

    def files_in_category(self, category):
        return [normalise_file(f, f["revisions"][0]["slots"]["main"]["content"]) for f in self.files
                if any(c["title"] == f"Category:{category}" for c in f.get("categories", []))]

    def all_files(self):
        return [normalise_file(f, f["revisions"][0]["slots"]["main"]["content"]) for f in self.files]

    def files_named(self, names):
        return [f for f in self.all_files() if f["name"] in set(names)]

    def all_titles(self):
        return [t for t in self.pages if not re.match(r"User( talk)?:", t)]

    def namespaces(self):
        return {"Category", "File", "Template", "User", "Property", "Form", "Talk"}

    def article_titles(self):
        return sorted(t for t, txt in self.pages.items() if ":" not in t and not redirect_target(txt))

    def file_names(self):
        return [f["title"].split(":", 1)[1] for f in self.files]

    def category_pages(self):
        return sorted(t for t, txt in self.pages.items() if t.startswith("Category:") and not redirect_target(txt))

    def redirects(self):
        return {t: tgt for t, txt in self.pages.items() if ":" not in t and (tgt := redirect_target(txt))}

    def download(self, url, dest):
        src = self.folder / url
        if src.exists():
            shutil.copyfile(src, dest)


def redirect_target(text: str) -> str | None:
    m = re.match(r"\s*#REDIRECT\s*:?\s*\[\[([^\]|]+)", text or "", re.I)
    return m.group(1).strip().replace("_", " ") if m else None


def normalise_file(p: dict, text: str = "") -> dict:
    info = (p.get("imageinfo") or [{}])[0]
    return {
        "title": p["title"],
        "name": p["title"].split(":", 1)[1],
        "url": info.get("url"),
        "mime": info.get("mime"),
        "size": info.get("size"),
        "width": info.get("width"),
        "height": info.get("height"),
        "uploader": info.get("user"),
        "uploaded": info.get("timestamp"),
        "categories": sorted(c["title"].split(":", 1)[1] for c in p.get("categories", [])),
        "description": text,
    }


# ---------------------------------------------------------------------------
# Conversion helpers
# ---------------------------------------------------------------------------

# Not archived: User (2) and User talk (3), mostly spam on the wiki.
SKIPPED_NAMESPACES = {2, 3}

WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def safe_filename(name: str) -> str:
    """A name every OS accepts: no \\ / : * ? " < > |, no trailing dot or space,
    no Windows device name (CON, NUL…)."""
    s = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", name).rstrip(". ") or "_"
    return "_" + s if s.split(".")[0].upper() in WINDOWS_RESERVED else s


def chunks(seq, n):
    for i in range(0, len(seq), n):
        yield seq[i:i + n]


def slugify(title: str) -> str:
    """Game-compatible slug: lowercase, words joined by underscores
    (matches mods/tuxemon/db in the game repo, e.g. dune_pincher, lick_lash)."""
    # Gendered forms, as the game names them: "Nudiflot ♀" -> nudiflot_female
    s = title.strip().lower().replace("♀", " female").replace("♂", " male").replace("/", " ")
    # Accents off (é -> e), then plain ASCII letters/digits only, matching the site.
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^\w\s-]", "", s)
    return re.sub(r"[\s_-]+", "_", s).strip("_")


def split_list(value: str) -> list[str]:
    return [v.strip() for v in re.split(r"[,;]", value or "") if v.strip()]


HAVE_PANDOC = shutil.which("pandoc") is not None


def parser_functions(wikitext: str) -> tuple[str, list[str]]:
    """Cut out {{#ask:…}}, {{#if:…}} and other parser functions (balanced braces;
    the parser library can't read them when they hold [[…]] queries).
    Returns the remaining text and the function names found."""
    out, names, i = [], [], 0
    while True:
        j = wikitext.find("{{#", i)
        if j < 0:
            out.append(wikitext[i:])
            break
        out.append(wikitext[i:j])
        depth, k = 0, j
        while k < len(wikitext):
            if wikitext.startswith("{{", k):
                depth += 1
                k += 2
            elif wikitext.startswith("}}", k):
                depth -= 1
                k += 2
                if depth == 0:
                    break
            else:
                k += 1
        m = re.match(r"\{\{(#[\w-]+)", wikitext[j:])
        if m and m.group(1).lower() not in names:
            names.append(m.group(1).lower())
        i = k
    return "".join(out), names


def to_markdown(wikitext: str) -> str:
    wikitext = (wikitext or "").strip()
    if not wikitext:
        return ""
    if not HAVE_PANDOC:
        return wikitext
    # Pandoc doesn't expand templates; strip any left so they don't leak as text.
    code = mwparserfromhell.parse(parser_functions(wikitext)[0])
    for t in code.filter_templates(recursive=False):
        try:
            code.remove(t)
        except ValueError:
            pass
    r = subprocess.run(["pandoc", "-f", "mediawiki", "-t", "gfm", "--wrap=none"],
                       input=str(code), capture_output=True, text=True, encoding="utf-8")
    return fix_images(fix_links(r.stdout.strip())) if r.returncode == 0 else wikitext


# slug -> collection ("monsters", "techniques", ...) for every page of a migrated
# type; links to anything else point back at the old wiki until it's migrated too.
KNOWN_PAGES: dict[str, str] = {}
WIKI_BASE = "https://wiki.tuxemon.org/"


def file_url(name: str) -> str:
    """Wiki file name as pandoc writes it (Foo_bar.png) -> /files/Foo%20bar.png"""
    return "/files/" + urllib.parse.quote(urllib.parse.unquote(name).replace("_", " "))


def fix_images(md: str) -> str:
    """Point embedded [[File:...]] images at /files/. The site serves the local copy,
    or falls back to the wiki's copy if that file hasn't been exported yet."""
    local = r"(?![a-z]+:|/|#)([^\s\"')]+)"
    md = re.sub(r'(!\[[^\]]*\]\()' + local, lambda m: m.group(1) + file_url(m.group(2)), md)
    md = re.sub(r'(<img[^>]*?\ssrc=")' + local, lambda m: m.group(1) + file_url(m.group(2)), md)
    return md


# Old wiki pages whose job is now done by a page the site generates.
GENERATED_PAGES = {
    "main_page": "",
    "completed_tuxemon": "completed/",
    "creature_progress_tracker": "progress/",
    "set_1": "sets/1/",
    "set_2": "sets/2/",
    "set_3": "sets/3/",
    "threats": "threats/",
}
# Redirect slug -> target page slug, following chains (filled in main()).
REDIRECTS: dict[str, str] = {}
# Redirect slug -> site path, for redirects to categories (filled in main()).
REDIRECT_PATHS: dict[str, str] = {}
# Redirect slug -> the name at the end of the chain ("Condition" for Conditions list).
REDIRECT_NAMES: dict[str, str] = {}


def category_path(name: str) -> str:
    """Site path for a wiki category: the full list for a type's category
    (Category:Monster -> monsters/), otherwise its category page."""
    for kind, (category, _, _) in TYPES.items():
        if slugify(category) == slugify(name):
            return kind.replace("_", "-") + "/"
    return f"category/{slugify(name)}/"


def resolve_redirects(redirects: dict[str, str]) -> None:
    """Fill REDIRECTS / REDIRECT_PATHS, following chains like
    Condition -> Conditions -> Category:Condition."""
    by_slug = {slugify(a): b for a, b in redirects.items()}
    for a in redirects:
        slug, target = slugify(a), redirects[a]
        for _ in range(6):
            page = target.split("#", 1)[0].strip().lstrip(":").strip()
            if page.lower().startswith("category:"):
                REDIRECT_PATHS[slug] = category_path(page.split(":", 1)[1])
                REDIRECT_NAMES[slug] = page.split(":", 1)[1].strip()
                break
            nxt = by_slug.get(slugify(page))
            if nxt is None or slugify(page) == slug:
                REDIRECTS[slug] = slugify(page)
                REDIRECT_NAMES[slug] = page
                break
            target = nxt


def local_link(target: str) -> str | None:
    """Relative link to the migrated copy of a wiki page, if there is one."""
    target = urllib.parse.unquote(target).replace("_", " ").split("#", 1)[0]
    slug = slugify(target)
    if slug in REDIRECT_PATHS:
        return f"../../{REDIRECT_PATHS[slug]}"
    slug = REDIRECTS.get(slug, slug)
    if slug in GENERATED_PAGES:
        return f"../../{GENERATED_PAGES[slug]}"
    if slug in KNOWN_PAGES:
        return f"../../{KNOWN_PAGES[slug]}/{slug}/"
    return None


def fix_links(md: str) -> str:
    def repl(m):
        text, target = m.group(1), m.group(2)
        local = local_link(target)
        if local is not None:
            return f"[{text}]({local})"
        return f"[{text}]({WIKI_BASE}{urllib.parse.quote(target.replace(' ', '_'), safe='#/:')})"
    return re.sub(r'\[([^\]]*)\]\(([^)\s]+) "wikilink"\)', repl, md)


def relink_content(out: Path) -> int:
    """Point links to the old wiki at migrated copies, in every exported page."""
    pat = re.compile(r"\]\(" + re.escape(WIKI_BASE) + r"([^)\s]+)\)")
    changed = 0
    for path in (out / "src/content").glob("*/*.md"):
        text = path.read_text(encoding="utf-8")
        new = pat.sub(lambda m: f"]({loc})" if (loc := local_link(m.group(1))) is not None
                      and not m.group(1).lower().startswith(("file:", "category:", "special:")) else m.group(0), text)
        if new != text:
            path.write_text(new, encoding="utf-8", newline="\n")
            changed += 1
    return changed


def plain_text(wikitext: str) -> str:
    return mwparserfromhell.parse(wikitext or "").strip_code().strip()


def tname(t) -> str:
    return str(t.name).strip().replace("_", " ").lower()


def params(t) -> dict[str, str]:
    return {str(p.name).strip(): str(p.value).strip() for p in t.params}


def num(v: str):
    v = (v or "").strip()
    if not v:
        return None
    try:
        f = float(re.sub(r"[^\d.\-]", "", v))
        return int(f) if f.is_integer() else f
    except ValueError:
        return None


# Map file categories (as used by the #ask queries in Template:Monster) to roles.
SPRITE_KINDS = ["Technique Animation", "Main Sprite", "Front Island", "Back Island", "Tilesheet", "Art", "Call", "Face Sprite 1", "Face Sprite 2", "Front Sprite",
                "Back Sprite", "Overland Sprite", "Menu Sprite 1", "Menu Sprite 2",
                "Fusion Blank", "Menu Sprite", "Face Sprite", "Other Sprite"]
SPRITE_QUALIFIERS = ["Main", "Alternative", "16px", "24px", "32px", "48px",
                     "56px", "64px", "80px"]


# The templates ignore size when looking up these kinds: the main art is just
# [[Category:Art]] [[Category:Main]], whatever size the file is tagged.
SIZELESS_KINDS = {"Art", "Call", "Technique Animation"}


def roles_for(kinds: list[str], sizes: list[str], status: str | None) -> list[str]:
    """Every slot a file fills, using the same rules as the wiki's templates.
    A slot needs status "main" (the Main category). A file tagged with several
    kinds (e.g. Art and Front Sprite) fills a slot for each, just as it matches
    each template query. "alternative" files go to the gallery; files with
    neither aren't placed on the page (they're still listed under Files and
    found by category-based galleries)."""
    if status == "main":
        if not kinds:
            # Condition/type icons carry only a size + Main (e.g. "16px", "Main").
            return [f"icon-{size}" for size in sizes]
        roles = []
        for kind in kinds:
            k = kind.lower().replace(" ", "-")  # role keys stay hyphenated: front-sprite-64px
            for role in ([f"{k}-main"] if (kind in SIZELESS_KINDS or not sizes) else [f"{k}-{size}" for size in sizes]):
                if role not in roles:
                    roles.append(role)
        return roles
    if status == "alternative" and kinds:
        return ["gallery"]
    return []


# Single-file slots the wiki templates query, as category combinations. Two files
# in one slot is a clash; other combinations and galleries can hold any number.
def _sized(kinds, sizes, main=True):
    return [(k, s, "Main") if main else (k, s) for s in sizes for k in kinds]


SLOT_QUERIES: dict[str, list[tuple[str, ...]]] = {
    "monsters": [("Art", "Main"), ("Call", "Main"),
                 *_sized(["Front Sprite", "Back Sprite"], ["64px", "48px", "56px", "80px"]),
                 *_sized(["Face Sprite 1", "Face Sprite 2"], ["24px"]),
                 *_sized(["Overland Sprite"], ["16px", "32px"]),
                 *_sized(["Menu Sprite 1", "Menu Sprite 2"], ["32px", "24px", "16px"]),
                 ("Fusion Blank", "64px", "Main")],
    "techniques": [("Technique Animation", "Main"), ("Call", "Main")],
    "items": [("Main Sprite", "Main"), ("Art", "Main")],
    "conditions": [("16px", "Main"), ("9px", "Main")],
    "trainers": [("Art", "Main"),
                 *_sized(["Front Sprite", "Back Sprite"], ["48px", "56px", "64px", "80px"]),
                 ("Overland Sprite", "16px", "Main"), ("Face Sprite", "Main")],
    "types": _sized(["Main Sprite"], ["12px", "24px", "32px", "64px"]),
    "body_shapes": [("Overland Sprite", "16px")],  # the template doesn't ask for Main
    "island_sheets": _sized(["Front Island", "Back Island"], ["96px"]),
    "characters": [],
}


def slot_conflicts(page_type: str, files: list[tuple[str, set[str]]]) -> list[dict]:
    """needs_fixing entries for files competing for one slot, as the wiki's
    template would see them. `files` is (public path, categories) in the order
    the slots are filled, so the first match is the one shown."""
    out = []
    for query in SLOT_QUERIES.get(page_type, []):
        matches = [path for path, cats in files if set(query) <= cats]
        for path in matches[1:]:
            out.append({"issue": f"Two files tagged as {' + '.join(query)}; this one isn't shown in the slot",
                        "file": path, "conflicts_with": matches[0]})
    return out


def kinds_in(categories) -> list[str]:
    return [k for k in SPRITE_KINDS if k in set(categories)]


def sizes_in(categories) -> list[str]:
    return list(dict.fromkeys(c for c in categories if re.fullmatch(r"\d+px", c)))


# Page types a file can illustrate, in the order the editor shows them.
ILLUSTRATES_GROUPS = ["monsters", "items", "techniques", "trainers", "characters",
                      "conditions", "types", "body_shapes", "island_sheets"]


def group_illustrates(slugs) -> dict:
    """{"monsters": [...], "items": [...], ...}: the pages a file shows, by type."""
    groups: dict[str, list[str]] = {}
    for s in sorted(set(slugs)):
        groups.setdefault(KNOWN_PAGES.get(s, "pages"), []).append(s)
    order = {g: i for i, g in enumerate(ILLUSTRATES_GROUPS)}
    return dict(sorted(groups.items(), key=lambda kv: (order.get(kv[0], len(order)), kv[0])))


def flat_illustrates(value) -> list[str]:
    if isinstance(value, dict):
        return [s for v in value.values() for s in (v or [])]
    return list(value or [])


# Descriptions that say the file was made with AI ("AI art, prompted by…", "generated by AI",
# "enhanced … using a large language model (LLM)").
AI_TEXT = re.compile(r"\bAI art\b|\bgenerated (?:by|with|using) (?:an? )?AI\b|\bAI[- ](?:generated|assisted)\b"
                     r"|\blarge language model\b|\bLLM\b|midjourney|stable diffusion|dall[-·]e\b", re.I)

CATEGORY_LINK = re.compile(r'<a href=":?Category:[^"]*" class="wikilink" title=":?Category:([^"]*)">[^<]*</a>')


def drop_known_categories(description: str, meta: dict) -> str:
    """Remove category links the file's fields already say (kind, size, status,
    variant, credits, illustrated pages, other categories). Others stay."""
    known = {*meta.get("kinds", []), *meta.get("sizes", []), *meta.get("credits", []),
             *meta.get("other_categories", []), *meta.get("categories", []),
             "Used Technique Animation"}
    if meta.get("status") == "main":
        known.add("Main")
    if meta.get("status") == "alternative":
        known.add("Alternative")
    if meta.get("variant"):
        known.add("Variant")
    if meta.get("ai_assisted"):
        known.add("AI assisted or generated")
    known = {k.replace("_", " ").strip().lower() for k in known}
    pages = set(flat_illustrates(meta.get("illustrates")))

    def drop(m):
        name = html.unescape(m.group(1)).replace("_", " ").strip()
        return "" if name.lower() in known or slugify(name) in pages else m.group(0)
    if not description:
        return description
    out = CATEGORY_LINK.sub(drop, description)
    if out == description:
        return description
    out = re.sub(r"[ \t]+", " ", out)
    out = re.sub(r" *\n *", "\n", out)
    out = re.sub(r"\n{3,}", "\n\n", out).strip()
    # Nothing left but headings such as "## Summary": drop them too.
    return "" if all(l.startswith("#") for l in out.splitlines() if l.strip()) else out


def sprite_roles(categories: list[str]) -> list[str]:
    cats = set(categories)
    sizes = sizes_in(categories)
    status = "main" if "Main" in cats else ("alternative" if "Alternative" in cats else None)
    return roles_for(kinds_in(cats), sizes, status)


# ---------------------------------------------------------------------------
# Structured file details
# ---------------------------------------------------------------------------

LICENSES = [  # first match wins; checked against the file page's description
    (r"creativecommons\.org/publicdomain/zero", "CC0-1.0"),
    (r"creativecommons\.org/licenses/by-sa/4\.0", "CC-BY-SA-4.0"),
    (r"creativecommons\.org/licenses/by-sa/3\.0", "CC-BY-SA-3.0"),
    (r"creativecommons\.org/licenses/by/4\.0", "CC-BY-4.0"),
    (r"creativecommons\.org/licenses/by/3\.0", "CC-BY-3.0"),
    (r"\bcc0\b|public domain dedication|creative commons zero", "CC0-1.0"),
    (r"public domain", "Public-Domain"),
    (r"(cc[ -]?by[ -]?sa|attribution[- ]share ?alike)[^0-9]{0,12}4\.0", "CC-BY-SA-4.0"),
    (r"(cc[ -]?by[ -]?sa|attribution[- ]share ?alike)[^0-9]{0,12}3\.0", "CC-BY-SA-3.0"),
    (r"(cc[ -]?by[ -]?sa|attribution[- ]share ?alike)[^0-9]{0,12}2\.0", "CC-BY-SA-2.0"),
    (r"(cc[ -]?by|attribution)(?![ -]?(sa|share))[^0-9]{0,12}4\.0", "CC-BY-4.0"),
    (r"(cc[ -]?by|attribution)(?![ -]?(sa|share))[^0-9]{0,12}3\.0", "CC-BY-3.0"),
    (r"\boga[- ]by\b", "OGA-BY-3.0"),
    (r"\bgpl\b|gnu general public licen[cs]e", "GPL"),
    (r"fair use", "Fair-use"),
]
DEFAULT_LICENSE = "CC-BY-SA-3.0"  # the wiki's default ("unless otherwise noted")


def detect_license(description: str) -> str:
    text = (description or "").lower()
    for pattern, lic in LICENSES:
        if re.search(pattern, text):
            return lic
    return DEFAULT_LICENSE


def file_key(name: str) -> str:
    """Name used for a file's details and its page: the real file name, with
    spaces as underscores and only characters that are safe in a URL and a
    file name on any system. Clashes are resolved by FileStore."""
    return re.sub(r"[^\w.\-()]", "_", name.replace(" ", "_"))


# Names differing only in capitals clash on Windows and macOS; later ones get "~2".
CASE_RENAMES: dict[str, str] = {}


def plan_case_renames(names) -> None:
    groups: dict[str, list[str]] = {}
    for n in set(names):
        groups.setdefault(n.lower(), []).append(n)
    for group in groups.values():
        for i, n in enumerate(sorted(group)[1:], 2):
            stem, dot, ext = n.rpartition(".")
            CASE_RENAMES[n] = f"{stem} ~{i}.{ext}" if dot else f"{n} ~{i}"


def binary_name(name: str) -> str:
    """Name the file is saved under in public/files/."""
    return CASE_RENAMES.get(name, name)


def structure_file(f: dict, illustrates: set[str]) -> dict:
    """Turn a file's wiki categories into fields. Categories naming a migrated
    page become 'illustrates', contributor names become 'credits', and anything
    not understood is kept in other_categories."""
    cats = list(dict.fromkeys(f.get("categories") or []))
    kinds = kinds_in(cats)
    sizes = sizes_in(cats)
    status = "main" if "Main" in cats else ("alternative" if "Alternative" in cats else None)
    # "Used Technique Animation" is worked out from the techniques a file illustrates, so it's dropped.
    used = {*kinds, *sizes, "Main" if status == "main" else None, "Alternative" if status else None, "Variant",
            "Used Technique Animation"}
    credits, other, pages = [], [], set(illustrates)
    for c in cats:
        if c in used:
            continue
        s = slugify(c)
        if KNOWN_PAGES.get(s) == "contributors":
            credits.append(c)
        elif s in KNOWN_PAGES:
            pages.add(s)
        else:
            other.append(c)
    description = to_markdown(f.get("description") or "")
    meta = {
        "file": f"/files/{binary_name(f['name'])}",
        "wiki_name": f["name"] if binary_name(f["name"]) != f["name"] else None,
        "illustrates": group_illustrates(pages),
        "kinds": kinds,
        "sizes": sizes,
        "status": status,
        "variant": True if "Variant" in cats else None,
        "ai_assisted": True if "AI assisted or generated" in cats or AI_TEXT.search(description) else None,
        "credits": credits,
        "license": detect_license(description),
        "description": description,
        "other_categories": other,
        "mime": f.get("mime"),
        "bytes": f.get("size"),
        "width": f.get("width"),
        "height": f.get("height"),
        "uploader": f.get("uploader"),
        "uploaded": f.get("uploaded"),
    }
    meta["description"] = drop_known_categories(description, meta)
    return {k: v for k, v in meta.items() if v not in (None, [], "", {})}


class FileStore:
    """Writes src/content/files/<key>.yaml, one per file, keeping names unique
    (also on case-insensitive disks) and merging 'illustrates' across pages."""

    def __init__(self, folder: Path):
        self.folder = folder
        self.by_lower: dict[str, list[tuple[str, str]]] = {}   # lower(key) -> [(key, file)]
        for p in folder.glob("*.yaml"):
            m = re.search(r"^file:\s*(.+)$", p.read_text(encoding="utf-8"), re.M)
            if m:
                self.by_lower.setdefault(p.stem.lower(), []).append((p.stem, yaml.safe_load(m.group(1))))

    def path_for(self, file: str) -> Path:
        base = file_key(file.split("/", 2)[-1])
        n = 1
        while True:
            key = base if n == 1 else f"{base}~{n}"
            taken = self.by_lower.get(key.lower(), [])
            same = [k for k, f in taken if f == file]
            if same:
                return self.folder / f"{same[0]}.yaml"
            if not taken:
                self.by_lower.setdefault(key.lower(), []).append((key, file))
                return self.folder / f"{key}.yaml"
            n += 1

    def write(self, meta: dict) -> Path:
        path = self.path_for(meta["file"])
        if path.exists():
            prev = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            pages = set(flat_illustrates(prev.get("illustrates"))) | set(flat_illustrates(meta.get("illustrates")))
            if pages:
                meta["illustrates"] = group_illustrates(pages)
        path.write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000), encoding="utf-8", newline="\n")
        return path


TRANSLATION_PARAM = re.compile(r"^TXMN_([A-Za-z]{2,3}(?:-[A-Za-z]{2})?) (.+)$")


def convert_monster(title: str, wikitext: str) -> tuple[dict, str, list[str]]:
    """Return (frontmatter, markdown body, warnings)."""
    warnings = []
    code = mwparserfromhell.parse(wikitext)
    templates = code.filter_templates()
    main = next((t for t in templates if tname(t) == "monster"), None)
    if main is None:
        return {"title": title}, to_markdown(wikitext), ["no {{Monster}} template"]
    p = params(main)

    fm: dict = {"title": title}
    fm["txmn_id"] = num(p.get("TXMN ID"))
    fm["species"] = plain_text(p.get("Species", "")) or None
    fm["alternative_names"] = split_list(p.get("Alternative Names", ""))
    fm["types"] = split_list(p.get("TXMN Types", ""))
    fm["sub_elements"] = split_list(p.get("TXMN Sub-Elements", ""))
    fm["completed"] = split_list(p.get("TXMN Completed", ""))
    fm["body_shape"] = split_list(p.get("TXMN Body Shape", ""))
    fm["sexes"] = split_list(p.get("TXMN Sexes", ""))
    fm["stages"] = split_list(p.get("TXMN Stages", ""))
    fm["terrains"] = split_list(p.get("TXMN Terrains", ""))
    fm["blurb"] = plain_text(p.get("TXMN Blurb", "")) or None
    fm["height_cm"] = num(p.get("TXMN Height"))
    fm["weight_kg"] = num(p.get("TXMN Weight"))
    fm["catch_rate"] = num(p.get("TXMN Catch Resistance"))
    fm["tags"] = split_list(p.get("Tags", ""))
    fm["fusion_first"] = p.get("Fusion First") or None
    fm["fusion_second"] = p.get("Fusion Second") or None
    fm["sources"] = split_list(p.get("Sources", ""))
    fm["source_explanation"] = to_markdown(p.get("Source Explanation", "")) or None
    fm["first_url"] = p.get("First URL") or None
    ev = plain_text(p.get("Evolves", ""))
    fm["evolves_from"] = slugify(ev) if ev else None
    fm["name_origin"] = to_markdown(p.get("Name Origin", "")) or None
    fm["design_origin"] = to_markdown(p.get("Design Origin", "")) or None
    fm["spyder_campaign"] = to_markdown(p.get("SpyderCampaign", "")) or None

    fm["evolutions"] = []
    fm["techniques"] = []
    for t in templates:
        n = tname(t)
        tp = params(t)
        if n == "evolutions" and tp.get("Has Evolution"):
            fm["evolutions"].append({
                "to": slugify(plain_text(tp["Has Evolution"])),
                **parse_condition(tp.get("Evolution Level")),
            })
        elif n in ("technique allocation", "technique_allocation") and tp.get("Has_Technique", tp.get("Has Technique")):
            tech = tp.get("Has_Technique") or tp.get("Has Technique")
            fm["techniques"].append(technique_entry(plain_text(tech), tp.get("Technique_Level", tp.get("Technique Level"))))
    fm["evolutions"] = merge_items(fm["evolutions"])

    # Any "TXMN_<LANG> <Field>" parameter, whatever languages/fields have been contributed.
    translations: dict[str, dict[str, str]] = {}
    for key, val in p.items():
        m = TRANSLATION_PARAM.match(key)
        if m and val:
            translations.setdefault(m.group(1).lower(), {})[slugify(m.group(2))] = plain_text(val)
    fm["translations"] = translations

    known = {"Alternative Names", "Types", "Sources", "Source Explanation", "First URL",
             "Species", "Evolves", "Main Details", "Name Origin", "Design Origin",
             "SpyderCampaign", "TXMN Completed", "TXMN Completed Exists", "TXMN Types",
             "TXMN Sub-Elements", "TXMN Body Shape", "TXMN Sexes", "TXMN Stages",
             "TXMN ID", "TXMN Terrains", "TXMN Blurb", "TXMN Catch Resistance",
             "TXMN Height", "TXMN Weight", "Tags", "Fusion First", "Fusion Second"}
    extra = sorted(k for k in p if k not in known and p[k] and not TRANSLATION_PARAM.match(k))
    if extra:
        warnings.append(f"unmapped params kept under other_fields: {', '.join(extra)}")
        fm["other_fields"] = {k: plain_text(p[k]) for k in extra}

    body = to_markdown(p.get("Main Details", ""))
    # Anything on the page outside the templates (free text) is kept too.
    rest = code
    for t in code.filter_templates(recursive=False):
        try:
            rest.remove(t)
        except ValueError:
            pass
    rest_text = re.sub(r"\[\[Category:[^\]]*\]\]", "", str(rest)).strip()
    if rest_text:
        body = (body + "\n\n" + to_markdown(rest_text)).strip()
    return fm, body, warnings


def fraction(v: str):
    """'80%' -> 0.8, '0.8' -> 0.8, '80' -> 0.8 (the game stores fractions)."""
    n = num(v)
    if n is None:
        return None
    if "%" in (v or "") or n > 1:
        n = round(n / 100, 4)
    return n


ANIMATION_TARGETS = {"0": "User", "1": "Target", "2": "Both", "3": "Middle of the screen"}


def strip_templates_body(code, main_details: str) -> str:
    body = to_markdown(main_details)
    rest = code
    for t in code.filter_templates(recursive=False):
        try:
            rest.remove(t)
        except ValueError:
            pass
    rest_text = re.sub(r"\[\[Category:[^\]]*\]\]", "", str(rest)).strip()
    if rest_text:
        body = (body + "\n\n" + to_markdown(rest_text)).strip()
    return body


def translations_from(p: dict) -> dict:
    out: dict[str, dict[str, str]] = {}
    for key, val in p.items():
        m = TRANSLATION_PARAM.match(key.strip())
        if m and val.strip():
            out.setdefault(m.group(1).lower(), {})[slugify(m.group(2))] = plain_text(val)
    return out


def convert_technique(title: str, wikitext: str) -> tuple[dict, str, list[str]]:
    warnings = []
    code = mwparserfromhell.parse(wikitext)
    main = next((t for t in code.filter_templates() if tname(t) == "technique"), None)
    if main is None:
        return {"title": title}, to_markdown(wikitext), ["no {{Technique}} template"]
    p = {k.strip(): v for k, v in params(main).items()}
    fm: dict = {"title": title}
    fm["txmn_id"] = num(p.get("TXMN ID"))
    fm["blurb"] = plain_text(p.get("TXMN Blurb", "")) or None
    fm["completed"] = split_list(p.get("TXMN Completed", ""))
    fm["category"] = split_list(p.get("TXMN Category", ""))
    fm["type_1"] = split_list(p.get("TXMN Type 1", ""))
    fm["type_2"] = split_list(p.get("TXMN Type 2", ""))
    fm["sub_elements"] = split_list(p.get("TXMN Sub-Elements", ""))
    fm["family"] = split_list(p.get("TXMN Family", ""))
    fm["speed"] = p.get("TXMN Is fast") or None
    fm["accuracy"] = fraction(p.get("TXMN Accuracy"))
    fm["power"] = num(p.get("TXMN Power"))
    # The wiki's effect phrases and condition lists, as the game's effect rules (a best
    # guess: compare them with the game with `python3 tools/techniques.py report`).
    fm["effects"] = from_phrases(split_list(p.get("TXMN Effects", "")),
                                 split_list(p.get("TXMN User Condition", "")),
                                 split_list(p.get("TXMN Target Condition", "")), fm["power"])
    fm["healing_power"] = num(p.get("TXMN Healing Power"))
    fm["potency"] = fraction(p.get("TXMN Potency"))
    fm["recharge"] = num(p.get("TXMN Recharge"))
    at = (p.get("TXMN Animation Target") or "").strip()
    fm["animation_target"] = ANIMATION_TARGETS.get(at, at or None)
    fm["tags"] = split_list(p.get("Tags", ""))
    fm["sources"] = split_list(p.get("Sources", ""))
    fm["source_explanation"] = to_markdown(p.get("Source Explanation", "")) or None
    fm["translations"] = translations_from(p)

    known = {"TXMN ID", "TXMN Blurb", "TXMN Completed", "TXMN Tech Completed Exists", "TXMN Category",
             "TXMN Type 1", "TXMN Type 2", "TXMN Sub-Elements", "TXMN Accuracy", "TXMN Power",
             "TXMN Effects", "TXMN Healing Power", "TXMN Potency", "TXMN Recharge", "TXMN Is fast",
             "TXMN Is area", "TXMN User Condition", "TXMN Target Condition", "TXMN Animation Target",
             "TXMN Family", "Tags", "Main Details", "Sources", "Source Explanation"}
    extra = sorted(k for k in p if k not in known and p[k] and not TRANSLATION_PARAM.match(k))
    if extra:
        warnings.append(f"unmapped params kept under other_fields: {', '.join(extra)}")
        fm["other_fields"] = {k: plain_text(p[k]) for k in extra}
    return fm, strip_templates_body(code, p.get("Main Details", "")), warnings


def convert_contributor(title: str, wikitext: str) -> tuple[dict, str, list[str]]:
    code = mwparserfromhell.parse(wikitext)
    main = next((t for t in code.filter_templates() if tname(t) == "contributor"), None)
    if main is None:
        return {"title": title}, to_markdown(wikitext), ["no {{Contributor}} template"]
    p = {k.strip(): v for k, v in params(main).items()}
    fm: dict = {"title": title}
    fm["preferred_attribution"] = plain_text(p.get("Preferred Attribution", "")) or None
    site = plain_text(p.get("Main Website", ""))
    # Keep the URL, not the link text, if it was written as [https://... label]
    m = re.search(r"https?://\S+", p.get("Main Website", ""))
    fm["main_website"] = (m.group(0).rstrip("]") if m else site) or None
    fm["contributor_types"] = split_list(p.get("Contributor Types", ""))
    known = {"Preferred Attribution", "Main Website", "Contributor Types", "Main Details"}
    extra = sorted(k for k in p if k not in known and p[k] and not k.isdigit())
    warnings = [f"unmapped params kept under other_fields: {', '.join(extra)}"] if extra else []
    if extra:
        fm["other_fields"] = {k: plain_text(p[k]) for k in extra}
    return fm, strip_templates_body(code, p.get("Main Details", "")), warnings


def convert_condition(title: str, wikitext: str) -> tuple[dict, str, list[str]]:
    code = mwparserfromhell.parse(wikitext)
    main = next((t for t in code.filter_templates() if tname(t) == "condition"), None)
    if main is None:
        return {"title": title}, to_markdown(wikitext), ["no {{Condition}} template"]
    p = {k.strip(): v for k, v in params(main).items()}
    text = lambda k: plain_text(p.get(k, "")) or None
    fm: dict = {"title": title}
    fm["txmn_id"] = num(p.get("TXMN ID"))
    fm["positive_or_negative"] = text("Positive or Negative")
    fm["response_to_positive_condition"] = text("Response to Positive Condition")
    fm["response_to_negative_condition"] = text("Response to Negative Condition")
    fm["response_to_technique_use"] = text("Response to Technique Use")
    fm["response_to_item_use"] = text("Response to Item Use")
    fm["response_to_end_of_round"] = text("Response to End of Round")
    fm["replacement_conditions"] = split_list(plain_text(p.get("Replacement Conditions", "")))
    fm["text_when_gained"] = text("Text When Gained")
    fm["end_of_round_text"] = text("End of Round Text")
    for k in ("Speed", "Melee", "Ranged", "Armour", "Dodge"):
        fm[f"{k.lower()}_multiplier"] = num(p.get(f"{k} Multiplier"))
    fm["translations"] = translations_from(p)
    known = {"TXMN ID", "Positive or Negative", "Response to Positive Condition", "Response to Negative Condition",
             "Response to Technique Use", "Response to Item Use", "Response to End of Round",
             "Replacement Conditions", "Text When Gained", "End of Round Text", "Speed Multiplier",
             "Melee Multiplier", "Ranged Multiplier", "Armour Multiplier", "Dodge Multiplier", "Details"}
    extra = sorted(k for k in p if k not in known and p[k] and not TRANSLATION_PARAM.match(k))
    warnings = [f"unmapped params kept under other_fields: {', '.join(extra)}"] if extra else []
    if extra:
        fm["other_fields"] = {k: plain_text(p[k]) for k in extra}
    return fm, strip_templates_body(code, p.get("Details", "")), warnings


def yes(v: str):
    """Radio button "yes" -> True, empty -> None (absent)."""
    v = plain_text(v or "").strip().lower()
    return True if v in ("yes", "true", "1") else (False if v in ("no", "false", "0") else None)


def convert_item(title: str, wikitext: str) -> tuple[dict, str, list[str]]:
    code = mwparserfromhell.parse(wikitext)
    main = next((t for t in code.filter_templates() if tname(t) == "item"), None)
    if main is None:
        return {"title": title}, to_markdown(wikitext), ["no {{Item}} template"]
    p = {k.strip(): v for k, v in params(main).items()}
    fm: dict = {"title": title}
    fm["txmn_id"] = num(p.get("TXMN ID"))
    fm["item_category"] = split_list(p.get("Item Category", ""))
    fm["effects"] = split_list(plain_text(p.get("TXMN Effects", "")))
    fm["target"] = split_list(p.get("TXMN Target", ""))
    fm["cost"] = num(p.get("TXMN Cost"))
    fm["type"] = plain_text(p.get("TXMN Type", "")) or None
    fm["requirements"] = plain_text(p.get("TXMN Requirements", "")) or None
    fm["usable_in"] = split_list(p.get("TXMN Usable In", ""))
    fm["description"] = plain_text(p.get("TXMN Description", "")) or None
    fm["consumable"] = yes(p.get("TXMN Consumable", ""))
    fm["key_item"] = yes(p.get("TXMN Key Item", ""))
    fm["spyder_campaign"] = to_markdown(p.get("SpyderCampaign", "")) or None
    fm["sources"] = split_list(p.get("Sources", ""))
    fm["source_explanation"] = to_markdown(p.get("Source Explanation", "")) or None
    fm["translations"] = translations_from(p)
    known = {"TXMN ID", "Item Category", "TXMN Effects", "TXMN Target", "TXMN Cost", "TXMN Type",
             "TXMN Requirements", "TXMN Usable In", "TXMN Description", "TXMN Consumable", "TXMN Key Item",
             "Main Details", "SpyderCampaign", "Sources", "Source Explanation"}
    extra = sorted(k for k in p if k not in known and p[k] and not TRANSLATION_PARAM.match(k))
    warnings = [f"unmapped params kept under other_fields: {', '.join(extra)}"] if extra else []
    if extra:
        fm["other_fields"] = {k: plain_text(p[k]) for k in extra}
    return fm, strip_templates_body(code, p.get("Main Details", "")), warnings


def techniques_from(code) -> list[dict]:
    """Repeated {{Technique Allocation}} templates -> [{technique, level}]."""
    out = []
    for t in code.filter_templates():
        if tname(t) in ("technique allocation", "technique_allocation"):
            tp = params(t)
            tech = tp.get("Has_Technique") or tp.get("Has Technique")
            if tech:
                out.append(technique_entry(plain_text(tech), tp.get("Technique_Level", tp.get("Technique Level"))))
    return out


def technique_entry(technique: str, level: str | None) -> dict:
    """A level such as "Evolution" means it's learned when evolving into this monster."""
    if "evol" in (level or "").lower():
        return {"technique": technique, "on_evolution": True}
    return {"technique": technique, "level": num(level)}


def spec_converter(template: str, fields: list[tuple[str, str, str]],
                   body_param: str = "Main Details", with_techniques: bool = False,
                   ignore: set[str] = frozenset()):
    """Build a converter from a field list: (wiki parameter, our field, kind).
    Kinds: text, list, num, frac, md, yes."""
    readers = {
        "text": lambda v: plain_text(v) or None,
        "list": lambda v: split_list(plain_text(v)),
        "num": num,
        "frac": fraction,
        "md": lambda v: to_markdown(v) or None,
        "yes": yes,
    }

    def convert(title: str, wikitext: str) -> tuple[dict, str, list[str]]:
        code = mwparserfromhell.parse(wikitext)
        main = next((t for t in code.filter_templates() if tname(t) == template.lower()), None)
        if main is None:
            return {"title": title}, to_markdown(wikitext), [f"no {{{{{template}}}}} template"]
        p = {k.strip(): v for k, v in params(main).items()}
        fm: dict = {"title": title}
        for param, key, kind in fields:
            fm[key] = readers[kind](p.get(param, ""))
        if with_techniques:
            fm["techniques"] = techniques_from(code)
        fm["translations"] = translations_from(p)
        known = {f[0] for f in fields} | {body_param} | set(ignore)
        extra = sorted(k for k in p if k not in known and p[k] and not TRANSLATION_PARAM.match(k) and not k.isdigit())
        warnings = []
        if extra:
            warnings.append(f"unmapped params kept under other_fields: {', '.join(extra)}")
            fm["other_fields"] = {k: plain_text(p[k]) for k in extra}
        return fm, strip_templates_body(code, p.get(body_param, "")), warnings

    return convert


CREDITS = [("Sources", "sources", "list"), ("Source Explanation", "source_explanation", "md")]

convert_trainer = spec_converter("Trainer", [
    ("Alternative Names", "alternative_names", "list"),
    ("Genre", "genre", "list"),
    ("Combat Type", "combat_type", "list"),
] + CREDITS)

convert_character = spec_converter("Character", [
    ("Trainer Class", "trainer_class", "list"),
    ("First URL", "first_url", "text"),
] + CREDITS)

convert_type = spec_converter("Type", [
    ("TXMN ID", "txmn_id", "num"),
    ("Present In", "present_in", "list"),
    ("TXMN Generative Type", "generative_type", "list"),
    ("TXMN Overcoming Type", "overcoming_type", "list"),
    ("13_Weak", "more_damage_against", "list"),
    ("13_Strong", "less_damage_against", "list"),
])

convert_body_shape = spec_converter("Body Shape", [
    ("Speed Multiplier", "speed_multiplier", "num"),
    ("HP Multiplier", "hp_multiplier", "num"),
    ("Melee Multiplier", "melee_multiplier", "num"),
    ("Ranged Multiplier", "ranged_multiplier", "num"),
    ("Armour Multiplier", "armour_multiplier", "num"),
    ("Dodge Multiplier", "dodge_multiplier", "num"),
], ignore={"Dodge Modifier"})   # leftover parameter on old pages; the template never used it

convert_environment = spec_converter("Environment", [("First URL", "first_url", "text")] + CREDITS)

convert_effect = spec_converter("Effect", [("TXMN ID", "txmn_id", "num")], body_param="Details")


# collection -> (wiki category, converter, fetch files?). Contributors' files come with other pages.
TYPES = {
    "monsters": ("Monster", convert_monster, True),
    "techniques": ("Technique", convert_technique, True),
    "contributors": ("Contributor", convert_contributor, False),
    "conditions": ("Condition", convert_condition, True),
    "items": ("Item", convert_item, True),
    "trainers": ("Trainer", convert_trainer, True),
    "characters": ("Character", convert_character, True),
    "types": ("Type", convert_type, True),
    "body_shapes": ("Body Shape", convert_body_shape, True),
    # The wiki's Environment pages are island sheets here (the game's gfx/ui/island_sheet).
    "island_sheets": ("Environment", convert_environment, True),
    "effects": ("Effect", convert_effect, False),
}


MAGIC_WORD = re.compile(r"__[A-Z]+__")
# Page settings rather than content: nothing to rebuild.
IGNORED_TEMPLATES = {"#default_form", "DISPLAYTITLE", "DEFAULTSORT"}
# Value pages ("Desert"): the site generates these lists at monsters/values/<value>/.
VALUE_TEMPLATES = {"Terrains": "terrains", "Stage": "stages", "Sex": "sexes"}


def convert_article(title: str, wikitext: str) -> tuple[dict, str, list[str]]:
    """A free-form wiki page: its categories become a field, its prose Markdown.
    Templates and #ask queries can't be carried over as-is; their names are kept
    (old_templates) so someone can rebuild them."""
    wikitext, templates = parser_functions(wikitext)
    code = mwparserfromhell.parse(wikitext)
    categories = []
    for link in code.filter_wikilinks():
        t = str(link.title).strip()
        if t.lower().startswith("category:"):
            categories.append(t.split(":", 1)[1].strip().replace("_", " "))
            try:
                code.remove(link)
            except ValueError:
                pass
    for t in code.filter_templates():
        name = str(t.name).strip()
        name = name.split(":", 1)[0] if name.startswith("#") else name.replace("_", " ")
        if name and name not in templates and name not in IGNORED_TEMPLATES:
            templates.append(name)
    body = to_markdown(MAGIC_WORD.sub("", str(code)))
    value_of = next((VALUE_TEMPLATES[t] for t in templates if t in VALUE_TEMPLATES), None)
    templates = [t for t in templates if t not in VALUE_TEMPLATES]
    fm = {"title": title, "categories": list(dict.fromkeys(categories)), "old_templates": templates}
    if value_of:
        fm["value_of"] = value_of
    warns = [f"templates/queries not carried over: {', '.join(templates)}"] if templates else []
    return fm, body, warns


def typed_by_template(wikitext: str) -> str | None:
    """A page that uses a type's main template (e.g. {{Contributor}}) but isn't in
    that type's category (the template's category didn't apply): its kind."""
    code = mwparserfromhell.parse(parser_functions(wikitext)[0])
    names = {tname(t) for t in code.filter_templates(recursive=False)}
    return next((kind for kind, (category, _, _) in TYPES.items() if category.lower() in names), None)


def export_articles(titles, src, args, out, fmeta_dir=None, bin_dir=None) -> None:
    page_dir = out / "src/content/pages"
    page_dir.mkdir(parents=True, exist_ok=True)
    if args.limit:
        titles = titles[: args.limit]
    todo = [t for t in titles if not (args.skip_existing and (page_dir / f"{slugify(t)}.md").exists())]
    print(f"pages: {len(titles)} other pages, {len(todo)} to export")
    report = {"pages": 0, "warnings": {}, "errors": {}, "slug_clashes": {}, "generated_instead": [],
              "moved_to_their_type": {}, "value_pages": []}
    texts = src.wikitext(todo)
    # Pages that are really monsters/contributors/… by their template, and value
    # pages (Desert, Stage1, Male…): note where links to them should go first.
    moved: dict[str, list[str]] = {}
    for t in todo:
        kind = typed_by_template(texts.get(t, ""))
        if kind:
            moved.setdefault(kind, []).append(t)
            KNOWN_PAGES[slugify(t)] = kind
            report["moved_to_their_type"][t] = kind
        elif any(re.search(r"\{\{\s*" + v + r"\s*[|}\n]", texts.get(t, "")) for v in VALUE_TEMPLATES):
            KNOWN_PAGES[slugify(t)] = "monsters/values"
            report["value_pages"].append(t)
    for kind, ts in moved.items():
        export_type(kind, ts, src, args, out, fmeta_dir, bin_dir)
        for t in ts:
            (page_dir / f"{slugify(t)}.md").unlink(missing_ok=True)
    todo = [t for t in todo if slugify(t) not in {slugify(x) for ts in moved.values() for x in ts}]
    try:
        contribs = src.contributors(todo)
    except OSError as e:
        print(f"warning: contributor lists unavailable ({e}); rerun later to fill them in", file=sys.stderr)
        contribs = {}
    seen: dict[str, str] = {}
    for i, title in enumerate(todo, 1):
        slug = slugify(title)
        if slug in seen:
            report["slug_clashes"][title] = f"same address as {seen[slug]}; not exported"
            continue
        seen[slug] = title
        if title not in texts:
            report["errors"][title] = "page text could not be fetched"
            continue
        try:
            fm, body, warns = convert_article(title, texts[title])
            c = contribs.get(title, {})
            fm["contributors"] = c.get("users", [])
            if c.get("anonymous_edits"):
                fm["anonymous_edits"] = c["anonymous_edits"]
            fm["wiki_title"] = title
            keep_site_fields(page_dir / f"{slug}.md", fm)
            write_markdown(page_dir / f"{slug}.md", fm, body)
            report["pages"] += 1
            if warns:
                report["warnings"][title] = warns
        except Exception as e:
            print(f"    error, skipped {title}: {e}", file=sys.stderr)
            report["errors"][title] = str(e)
        if i % 50 == 0:
            print(f"  [{i}/{len(todo)}]", flush=True)
    report["skipped_pages"] = getattr(src, "failed", [])
    report["generated_instead"] = sorted(GENERATED_PAGES)
    n = relink_content(out)
    path = out / "tools/export-report-pages.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8", newline="\n")
    print(f"pages done: {report['pages']} pages, {len(report['warnings'])} with templates to rebuild, "
          f"{len(report['errors'])} errors; links to the old wiki updated in {n} files "
          f"(see {path.relative_to(out)})")


def export_category_pages(src, args, out) -> None:
    """The text written on category pages, and which categories they sit in
    (their parents). The list of members is rebuilt by the site."""
    folder = out / "src/content/category_pages"
    folder.mkdir(parents=True, exist_ok=True)
    titles = src.category_pages()
    texts = src.wikitext(titles)
    report = {"category_pages": 0, "with_text": 0, "warnings": {}, "errors": {}}
    for title in titles:
        name = title.split(":", 1)[1]
        if title not in texts:
            report["errors"][title] = "page text could not be fetched"
            continue
        fm, body, warns = convert_article(name, texts[title])
        fm["wiki_title"] = title
        if not body.strip() and not fm["categories"] and not fm["old_templates"]:
            continue   # an empty category page: the site makes its own
        write_markdown(folder / f"{slugify(name)}.md", fm, body)
        report["category_pages"] += 1
        report["with_text"] += bool(body.strip())
        if warns:
            report["warnings"][title] = warns
    path = out / "tools/export-report-category-pages.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8", newline="\n")
    print(f"category pages done: {report['category_pages']} saved ({report['with_text']} with text), "
          f"{len(report['errors'])} errors (see {path.relative_to(out)})")


def export_redirects(redirects: dict[str, str], out: Path) -> None:
    """One small file per redirect: the old name and where it now leads."""
    folder = out / "src/content/redirects"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.yaml"):
        old.unlink()   # redirects can be removed on the wiki too
    report = {"redirects": 0, "to_missing_pages": {}, "slug_clashes": {}}
    for old, target in sorted(redirects.items()):
        slug = slugify(old)
        if not slug or slug in KNOWN_PAGES or slug in GENERATED_PAGES:
            report["slug_clashes"][old] = "same address as a real page; not needed"
            continue
        page, _, section = target.partition("#")
        page = page.strip().lstrip(":").strip()
        entry = {"from": old, "to": REDIRECT_NAMES.get(slug, page)}
        if slug in REDIRECT_PATHS:
            entry["to_slug"] = ""
            entry["generated"] = REDIRECT_PATHS[slug]
        else:
            to_slug = REDIRECTS.get(slug, slugify(page))
            entry["to_slug"] = to_slug
            if to_slug in GENERATED_PAGES:
                entry["generated"] = GENERATED_PAGES[to_slug]
            elif to_slug not in KNOWN_PAGES:
                report["to_missing_pages"][old] = target
        if section:
            entry["section"] = section.strip()
        (folder / f"{slug}.yaml").write_text(yaml.safe_dump(entry, allow_unicode=True, sort_keys=False),
                                             encoding="utf-8", newline="\n")
        report["redirects"] += 1
    path = out / "tools/export-report-redirects.json"
    path.write_text(json.dumps(report, indent=2), encoding="utf-8", newline="\n")
    print(f"redirects done: {report['redirects']} saved, {len(report['to_missing_pages'])} point at pages "
          f"that weren't migrated (see {path.relative_to(out)})")


# Frontmatter added on this site, not on the wiki: kept when a page is exported again.
SITE_FIELDS = ("section", "subsection")


def keep_site_fields(path: Path, fm: dict) -> None:
    if not path.exists():
        return
    m = re.match(r"---\n(.*?)\n---\n", path.read_text(encoding="utf-8"), re.S)
    old = (yaml.safe_load(m.group(1)) or {}) if m else {}
    kept = {k: old[k] for k in SITE_FIELDS if old.get(k)}
    if kept:   # put them just after the title, where they were
        title, rest = fm.get("title"), {k: v for k, v in fm.items() if k != "title"}
        fm.clear()
        fm.update({"title": title, **kept, **rest})


def write_markdown(path: Path, fm: dict, body: str) -> None:
    fm = {k: v for k, v in fm.items() if v not in (None, [], {}, "")}
    text = "---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=1000) + "---\n"
    if body:
        text += "\n" + body.strip() + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def export_type(kind, titles, src, args, out, fmeta_dir, bin_dir) -> None:
    category, convert, with_files = TYPES[kind]
    store = FileStore(fmeta_dir)
    page_dir = out / "src/content" / kind
    page_dir.mkdir(parents=True, exist_ok=True)
    if args.limit:
        titles = titles[: args.limit]
    todo = titles
    if args.skip_existing:
        todo = [t for t in titles if not (page_dir / f"{slugify(t)}.md").exists()]
        print(f"{kind}: {len(titles)} pages, {len(titles) - len(todo)} already exported, {len(todo)} to go")
    else:
        print(f"{kind}: {len(titles)} pages")
    texts = src.wikitext(todo)
    try:
        contribs = src.contributors(todo)
    except OSError as e:
        print(f"warning: contributor lists unavailable ({e}); rerun later to fill them in", file=sys.stderr)
        contribs = {}

    report = {"warnings": {}, "errors": {}, "files": 0, "pages": 0}
    report_path = out / f"tools/export-report-{kind}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)

    def save_report():
        report["skipped_pages"] = getattr(src, "failed", [])
        report_path.write_text(json.dumps(report, indent=2), encoding="utf-8", newline="\n")

    for i, title in enumerate(todo, 1):
        print(f"  [{i}/{len(todo)}] {title}", flush=True)
        if title not in texts:
            report["errors"][title] = "page text could not be fetched"
            continue
        try:
            fm, body, warns = convert(title, texts[title])
            slug = slugify(title)

            # Which file fills which slot isn't stored: the site works it out from each
            # file's details (src/lib/slots.ts). Clashes are only reported here.
            placed: list[tuple[str, set[str]]] = []
            for f in (src.files_in_category(title) if with_files else []):
                public = f"/files/{binary_name(f['name'])}"
                placed.append((public, set(f["categories"])))
                dest = bin_dir / binary_name(f["name"])
                if not args.no_download and f["url"] and not dest.exists():
                    src.download(f["url"], dest)
                store.write(structure_file(f, {slug}))
                report["files"] += 1

            for n in slot_conflicts(kind, placed):
                warns.append(f"{n['issue']}: {n['file']} (shown on the Needs fixing page)")
            c = contribs.get(title, {})
            fm["contributors"] = c.get("users", [])
            if c.get("anonymous_edits"):
                fm["anonymous_edits"] = c["anonymous_edits"]
            fm["wiki_title"] = title
            keep_site_fields(page_dir / f"{slug}.md", fm)
            write_markdown(page_dir / f"{slug}.md", fm, body)
            report["pages"] += 1
            if warns:
                report["warnings"][title] = warns
        except Exception as e:  # keep going; rerun with --skip-existing to retry
            print(f"    error, skipped: {e}", file=sys.stderr)
            report["errors"][title] = str(e)
        if i % 25 == 0:
            save_report()

    save_report()
    print(f"{kind} done: {report['pages']} pages, {report['files']} files, "
          f"{len(report['warnings'])} with warnings, {len(report['errors'])} errors "
          f"(see {report_path.relative_to(out)})")
    if report["errors"]:
        print("rerun with --skip-existing to retry the ones that failed")


def export_files(src, args, out, fmeta_dir, bin_dir) -> None:
    """Every file on the wiki: structured details, plus a download of any file
    not already in public/files."""
    files = src.files_named(args.file) if args.file else src.all_files()
    if args.limit:
        files = files[: args.limit]
    print(f"files: {len(files)} {'of those named' if args.file else 'on the wiki'}")
    store = FileStore(fmeta_dir)
    report = {"files": 0, "downloaded": 0, "licenses": {}, "unplaced": 0, "case_clashes": [], "errors": {}}
    # Names that differ only in capitals can't both live in one folder on Windows/macOS,
    # so the second of each pair is saved under another name (see CASE_RENAMES).
    report["case_clashes"] = {n: binary_name(n) for n in sorted(CASE_RENAMES)}
    for i, f in enumerate(files, 1):
        try:
            dest = bin_dir / binary_name(f["name"])
            if not args.no_download and f["url"] and not dest.exists():
                src.download(f["url"], dest)
                report["downloaded"] += 1
            meta = structure_file(f, set())
            store.write(meta)
            report["files"] += 1
            report["licenses"][meta["license"]] = report["licenses"].get(meta["license"], 0) + 1
            if not roles_for(meta.get("kinds", []), meta.get("sizes", []), meta.get("status")) and not meta.get("illustrates"):
                report["unplaced"] += 1
        except Exception as e:
            print(f"    error, skipped {f.get('name')}: {e}", file=sys.stderr)
            report["errors"][f.get("name", "?")] = str(e)
        if i % 100 == 0:
            print(f"  [{i}/{len(files)}]", flush=True)
    path = out / "tools/export-report-files.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report, indent=2), encoding="utf-8", newline="\n")
    print(f"files done: {report['files']} files ({report['downloaded']} downloaded), "
          f"licenses: {report['licenses']} (see {path.relative_to(out)})")
    if report["case_clashes"]:
        print(f"note: {len(report['case_clashes'])} file names differ from another only in capitals; "
              "they're saved with ~2 added (listed under case_clashes).")


def main() -> int:
    # Windows consoles default to a legacy code page; avoid crashes printing names.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--api", default=API)
    ap.add_argument("--fixtures", type=Path, help="use offline fixture folder instead of the API")
    ap.add_argument("--out", type=Path, default=ROOT)
    ap.add_argument("--file", action="append", metavar="NAME",
                    help='with --types files: only this file (repeat for more), e.g. --file "Dinoflop front.png"')
    ap.add_argument("--types",
                    help="what to export: " + ", ".join(TYPES) + ", files, pages, a comma list, or all "
                         "(default: monsters, or nothing with --archive)")
    ap.add_argument("--limit", type=int, help="only the first N pages of each type")
    ap.add_argument("--no-download", action="store_true", help="skip downloading file binaries")
    ap.add_argument("--archive", action="store_true", help="also archive raw wikitext of every page")
    ap.add_argument("--skip-existing", action="store_true",
                    help="resume: skip pages that already have a file in src/content/<type>")
    args = ap.parse_args()

    src = FixtureSource(args.fixtures) if args.fixtures else WikiSource(args.api)
    out = args.out
    fmeta_dir = out / "src/content/files"
    bin_dir = out / "public/files"
    for d in (fmeta_dir, bin_dir):
        d.mkdir(parents=True, exist_ok=True)

    if not HAVE_PANDOC:
        print("warning: pandoc not found; prose fields will stay as wikitext", file=sys.stderr)

    if args.types is None:   # --archive on its own only archives; it doesn't re-export monsters
        args.types = "" if args.archive else "monsters"
    selected = list(TYPES) + ["pages", "files"] if args.types == "all" else [t.strip() for t in args.types.split(",") if t.strip()]
    unknown = [t for t in selected if t not in TYPES and t not in ("files", "pages")]
    if unknown:
        ap.error(f"unknown type(s): {', '.join(unknown)}; choose from {', '.join(TYPES)} or all")

    # Links are rewritten for every page of every known type, not just this run's batch.
    titles_by_type = {}
    for kind, (category, _, _) in TYPES.items():
        titles_by_type[kind] = src.category_titles(category)
        for t in titles_by_type[kind]:
            KNOWN_PAGES.setdefault(slugify(t), kind)
    # Every other article becomes a plain page; redirects point at their targets.
    typed = {t for ts in titles_by_type.values() for t in ts}
    articles = [t for t in src.article_titles() if t not in typed and slugify(t) not in GENERATED_PAGES]
    for t in articles:
        KNOWN_PAGES.setdefault(slugify(t), "pages")
    # Pages using a type's template outside its category (Hugop) are known from their folders.
    for kind in TYPES:
        for path in (out / "src/content" / kind).glob("*.md"):
            if KNOWN_PAGES.get(path.stem) == "pages":
                KNOWN_PAGES[path.stem] = kind
    plan_case_renames(src.file_names())
    redirects = src.redirects()
    resolve_redirects(redirects)

    for kind in selected:
        if kind == "pages":
            export_articles(articles, src, args, out, fmeta_dir, bin_dir)
            export_category_pages(src, args, out)
            export_redirects(redirects, out)
        elif kind == "files":
            export_files(src, args, out, fmeta_dir, bin_dir)
        else:
            export_type(kind, titles_by_type[kind], src, args, out, fmeta_dir, bin_dir)

    if args.archive:
        arch = out / "archive/wikitext"
        all_titles = src.all_titles()
        namespaces = src.namespaces()
        print(f"archiving {len(all_titles)} pages")
        used: dict[Path, set[str]] = defaultdict(set)
        for title, text in src.wikitext(all_titles).items():
            # Only a real namespace is a folder: "Property:Foaf:name" -> Property/Foaf_name,
            # "TM: Acid" (an article) -> Main/TM_ Acid.
            prefix, sep, rest = title.partition(":")
            ns, name = (prefix, rest) if sep and prefix in namespaces else ("Main", title)
            d = arch / safe_filename(ns)
            d.mkdir(parents=True, exist_ok=True)
            stem = safe_filename(name)
            # Titles that differ only in case would overwrite each other on Windows and macOS.
            base, n = stem, 1
            while stem.lower() in used[d]:
                n += 1
                stem = f"{base}~{n}"
            used[d].add(stem.lower())
            (d / (stem + ".wiki")).write_text(text, encoding="utf-8", newline="\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
