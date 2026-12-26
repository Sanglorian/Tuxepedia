# Tuxepedia

The [Tuxemon](https://github.com/Tuxemon/Tuxemon) wiki, as a static site built with Astro
and hosted on GitHub Pages. It replaces the Semantic MediaWiki at wiki.tuxemon.org.

See [CONTRIBUTING.md](CONTRIBUTING.md) to edit pages.

## Running locally

```sh
npm install
npm run dev        # http://localhost:4321
npm run build      # full site with search, in dist/
npm run preview    # serve dist/
```

## Layout

| Path | What's there |
|---|---|
| `src/content/<type>/` | One Markdown file per page: monsters, techniques, items, trainers, characters, conditions, types, body shapes, island sheets, effects, contributors, and free-form `pages` (environments are YAML, in `environments/`) |
| `src/content/files/` | Credit, license and use of each file in `public/files/` |
| `src/content.config.ts` | Fields for each type (the old wiki's properties) |
| `src/lib/wiki.ts` | Lookups that replace the wiki's `#ask` queries |
| `src/lib/slots.ts` | Which file fills which slot on a page, from each file's details |
| `src/lib/render.ts` | Turns wiki links and categories in page text into links here |
| `src/lib/ask.ts` | `<x-ask>` placeholders in page text |
| `src/lib/sections.ts` | The site's sections and menus |
| `public/admin/` | The form editor (Sveltia CMS) |
| `tools/` | Export from the old wiki, and checks |
| `archive/wikitext/` | Raw wikitext of every old page |

Page history is the git log; each page links to it.

## Exporting from the old wiki

Needs Python 3 and pandoc.

```sh
pip install mwparserfromhell pyyaml
python3 tools/export_wiki.py --limit 10           # trial: 10 monsters
python3 tools/export_wiki.py --types all          # everything
python3 tools/export_wiki.py --types items,files  # some types
python3 tools/export_wiki.py --archive            # raw wikitext only
python3 tools/export_wiki.py --skip-existing      # resume a stopped run
```

Each run writes a report to `tools/export-report-<type>.json` (unmapped fields, clashes,
failures). Check it before committing. `npm run export:fixtures` runs the export offline.

Other tools:

- `tools/build_set_posters.py`: build the A3 poster (PDF and PNG) of each set. Run it again when a set changes.
- `tools/evolutions.py`: convert old evolution phrases ("Time Night,30") to fields.
- `tools/check_links.py`: after a build, ask the old wiki about links with no page here.
- `tools/migrate_export.py`: update exports made before 20 November 2026.
- `tools/import_environments.py`, `tools/import_effects.py`, `tools/import_game_tables.py`: bring in the
  game's environments, its effects, and its tastes, terrains, weather, flairs, wild encounters and shops
  (`npm run import:environments` / `import:effects` / `import:game-tables -- path/to/tuxemon`).
- `tools/import_game_fields.py`: copy the game's gameplay fields that the old wiki had no place for
  (catch resistance, sex ratio, a condition's duration, an item's element resistances...) onto the monster,
  technique, item and condition pages, and report any field the game has that the wiki doesn't know yet
  (`npm run import:game-fields -- path/to/tuxemon`). Run it whenever the game changes.
- `tools/type_report.py`, `tools/double_type_report.py`, `tools/shape_report.py`: balance reports in
  Markdown for the types' damage chart, every pairing of two types, and the body shapes' multipliers
  (`npm run report:types` / `report:dual-types` / `report:shapes`; add `-- --matrix` to the first for
  the full table). The site's Balance reports page (`/balance/`, `src/pages/balance.astro`) runs them at
  build time, so building the site needs `python3`; every build on GitHub also adds them to its summary.

## Old addresses

`404.html` redirects old wiki URLs (`/Page_name`, `index.php?title=…`, `File:`,
`Category:`, image paths, redirects and alternative names) using `/data/old-urls.json`.

## Look

Colours and fonts are set at the top of `src/layouts/Base.astro`. Headings use Fredoka
(SIL Open Font License). The logo is Rockitten's face sprite by Leo (CC BY-SA 3.0):
replace `public/favicon.png` and `public/apple-touch-icon.png` to change it.

## Deploying

1. Settings → Pages → Source: **GitHub Actions**.
2. Set `repo:` in `public/admin/config.yml` to this repository.
3. Protect `master` if you want review before changes go live.

Every push to `master` deploys. Pull requests are built too, so schema errors and missing
file credits fail the check.

## Not migrated yet

- Talk pages (archived as wikitext).
- Header Tabs, ImageMap and similar extensions on a few pages.
