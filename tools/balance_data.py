"""Read the types' and body shapes' fields from their pages, for the balance reports
(type_report.py, double_type_report.py, shape_report.py).

Standard library only, so the reports run in the build without installing anything:
the fields read here are plain `key: value` lines and `- item` lists.
"""
import re
import sys
from pathlib import Path

CONTENT = Path(__file__).resolve().parent.parent / "src" / "content"
TYPES_DIR = CONTENT / "types"
SHAPES_DIR = CONTENT / "body_shapes"

ATTRIBUTES = ("speed", "hp", "melee", "ranged", "armour", "dodge")


def front_matter(path):
    """Top-level fields of a page: scalars as strings, block lists as lists."""
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    fields, key = {}, None
    for line in m.group(1).splitlines():
        item = re.match(r"-\s+(.*)", line)
        if item and key is not None:
            if not isinstance(fields.get(key), list):
                fields[key] = []
            fields[key].append(item.group(1).strip().strip("'\""))
            continue
        pair = re.match(r"([A-Za-z_][\w-]*):\s*(.*)", line)
        if pair:
            key, value = pair.group(1), pair.group(2).strip()
            if value.startswith("[") and value.endswith("]"):
                fields[key] = [v.strip().strip("'\"") for v in value[1:-1].split(",") if v.strip()]
            else:
                fields[key] = value.strip("'\"") if value else None
        elif not line.startswith(" "):
            key = None
    return fields


def load_type_records():
    """Each type with a damage chart, as {"slug", "title", "matchups": {slug: multiplier}}.

    "Does more damage against" counts as 2x, "Does less damage against" as 0.5x, any
    other charted type as 1x. Types with neither field (an idea not yet in the chart)
    are left out. Returns (records, problems).
    """
    pages = []
    for path in sorted(TYPES_DIR.glob("*.md")):
        fm = front_matter(path)
        more = fm.get("more_damage_against") or []
        less = fm.get("less_damage_against") or []
        if more or less:
            pages.append((path.stem, fm.get("title") or path.stem, more, less))
    if not pages:
        sys.exit(f"No types with damage fields in {TYPES_DIR}")

    by_title = {title.lower(): slug for slug, title, _, _ in pages}
    slugs = [slug for slug, _, _, _ in pages]
    records, problems = [], []
    for slug, title, more, less in pages:
        def resolve(names, field):
            out = set()
            for name in names:
                target = by_title.get(name.lower())
                if target is None:
                    problems.append(f"**{slug}** `{field}` names an unknown or uncharted type: {name}")
                else:
                    out.add(target)
            return out

        strong = resolve(more, "more_damage_against")
        weak = resolve(less, "less_damage_against")
        for both in sorted(strong & weak):
            problems.append(f"**{slug}** lists {both} as both more and less damage")
        matchups = {t: 2.0 if t in strong else 0.5 if t in weak else 1.0 for t in slugs}
        records.append({"slug": slug, "title": title, "matchups": matchups})
    return records, problems


def load_shapes():
    """Each body shape with all six multipliers, as (slug, {attribute: int})."""
    shapes = []
    for path in sorted(SHAPES_DIR.glob("*.md")):
        fm = front_matter(path)
        attributes = {}
        for name in ATTRIBUTES:
            value = fm.get(f"{name}_multiplier")
            if value is None:
                break
            try:
                attributes[name] = int(value)
            except ValueError:
                raise ValueError(f"{path}: {name}_multiplier must be a whole number, not {value!r}")
        else:
            shapes.append((path.stem, attributes))
            continue
        print(f"Skipping {path.name}: not all six multipliers are set", file=sys.stderr)
    if not shapes:
        sys.exit(f"No body shapes with multipliers in {SHAPES_DIR}")
    return shapes
