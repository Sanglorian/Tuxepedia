# Contributing to Tuxepedia

You need a GitHub account. There are three ways to make changes.

## 1. The editor (forms, no git needed)

The site's **Edit** link opens a form-based editor, similar to the wiki's "Edit with form".

1. Ask a maintainer for write access to the repository.
2. Create a personal access token at
   <https://github.com/settings/personal-access-tokens/new>:
   - Repository access: only this repository
   - Permissions → Contents: **Read and write**
3. Open the editor, choose **Sign In with Token**, and paste the token.

Saving commits straight to the repository; the site rebuilds within a few minutes.
If maintainers turn on review mode, saves become pull requests instead.

Images are added under **Files**, not on the page. Upload the file there and fill in
the pages it illustrates (monsters, items, techniques and so on), its kinds (Front Sprite,
Art…), sizes and status: **main** puts it in its slot on the page, **alternative** puts it
under Variations. A file can have several kinds and sizes, and fills a slot for each.
If an AI tool generated the file or helped make it, tick **AI assisted or generated** and
say how in the description.
You don't need category links in the description: the fields replace them. Add the credit and license
(CC BY-SA compatible, or a fair use note) too; the build checks for this. If two main
files compete for one slot, the page and the Needs fixing list say so.

## 2. Edit on GitHub

Every monster is a text file in `src/content/monsters/`. Click the pencil icon on GitHub,
edit, and propose the change. GitHub opens a pull request for you.

## 3. Locally

Clone, edit, `npm run dev` to preview, and open a pull request.

## Rules of thumb

- Field names and allowed values are defined in `src/content.config.ts`; the build
  tells you if something doesn't fit.
- Link to another monster in Markdown with a relative link: `[Fixturex](../fixturex/)`.
- When the game has one item per element or technique (Fire Mantle, Sky Mantle…; TM: Acid,
  TM: Blade…), keep one item page and list each game item under **Variants**. The page shows
  them in a table, and links to "Fire Mantle" or "TM: Acid" go to the right row. A sprite for one
  variant illustrates the variant itself (`fire_mantle`, `tm_acid`) instead of the item.
- A monster's shinies, colourings and regional forms go under **Forms** on its page, which is the
  default form: list only what's different. A form's sprites illustrate the form (`delichick_eastern`)
  and fill its own slots. A form that the game treats as a separate monster gets a page of its own.
  A form can have its own body shape, height, weight, catch rate and techniques (extra ones, and ones
  it doesn't learn). It evolves into the next stage's form of the same name (Eastern Delichick into
  Eastern Herotint) unless **Evolves into form** says otherwise.
- Monsters connected in some way other than evolution (counterparts, a fusion and its parents) go under
  **Connected tuxemon** on one of the two pages; the other's page shows it too. Give the name for each
  direction if they differ ("Fusion of" and "Fusions"). A monster can also get the other's tags, as fusions do.
- A trainer's colourings and alternative outfits go under **Variants** on its page. A variant's sprites
  illustrate the variant (`adventurer_blue`) and fill its own slots. To bring in the game's, run
  `npm run import:trainer-variants -- path/to/tuxemon` (add `--dry-run` first).
- Use the game's names. Environments mirror the game's `mods/tuxemon/db/environment` files: one YAML file
  each in `src/content/environments/`, named after the game's slug (`arid.yaml`), or `<slug>_environment.yaml`
  when another page has that name (`desert_environment.yaml`). Their pictures illustrate the environment, as kind
  **Background** (size 256px for the game's current backgrounds, 280px for the older wiki ones; an environment
  can have both), **Island 1** (the back island: the left half of the game's island sheet) or **Island 2**
  (the front island: the right half). The islands themselves are **island sheets** (`src/content/island_sheets/`),
  as in the game's `gfx/ui/island_sheet`.
- A file's **Files in the game** lists the game files made from it. To check them, run
  `npm run check:game-files -- path/to/tuxemon`. It lists game files with no page, links to files that
  are gone, and files that have changed on either side since the last check. Once you've looked at the
  changes, add `--accept` to record them in `tools/game_files.json`. It never edits a page.
- To bring in the game's environments, backgrounds and island sheets, clone the game and run
  `npm run import:environments -- path/to/tuxemon` (add `--dry-run` to see what would change first).
  It updates the environments' game fields and adds the game's pictures with their credits from its
  `ATTRIBUTIONS.md`, and leaves alone anything people have written or corrected. Run it again whenever
  the game changes.
- Effects, and the effects of items and conditions, are stored as the game stores them (`type` and
  `parameters`, with `stat_modifiers` for a Stat Change). To bring in the game's, run
  `npm run import:effects -- path/to/tuxemon` (add `--dry-run` first). It gives each effect that
  techniques or items use a page with the description from the game's code, and sets items' and
  conditions' effects from the game. An effect only conditions use (Burnt, Charging) is described on
  the condition's page. A description already on a page is left alone, so correct it there.
  It also makes a page under Usage conditions for each of the game's condition types that
  techniques or items use (the rules in their "Usable only if").
- Tastes, terrains, weather, flairs, wild encounters and shops are the game's own tables, one
  file per entry with the game's fields as the game has them. To bring in the game's, run
  `npm run import:game-tables -- path/to/tuxemon` (add `--dry-run` first). It keeps each entry's
  title and notes, and lists the maps that use each encounter and shop. It also gives each place
  page `game_maps`, the game's maps it is about (correct them on the page; it won't change them
  again). A place page shows its maps' wild encounters and shops: where the text has
  `<x-encounters></x-encounters>` and `<x-shops></x-shops>`, or else at the end. For one shop on
  its own, use `<x-shop id="spyder_cotton_scoop"></x-shop>` (its id is in its page's address).
- Don't edit the `contributors` field: it records who worked on the page on the old wiki.
- Text exported from the wiki still contains wiki links such as
  `<a href="Nudiflot_♀" class="wikilink">` and category tags such as
  `<a href="Category:Variant" class="wikilink" title="Category:Variant">Category:Variant</a>`.
  Leave them: the build points the links at the right page and turns the tags into
  the page's categories.
- To show an automatic list (the wiki's `{{#ask}}`), put a placeholder on its own line:
  `<x-ask query="monsters" tag="Bird"></x-ask>`. For a number in a sentence:
  `There are <x-ask query="items" format="count"></x-ask> items.` The queries and their
  options are listed at the top of `src/lib/ask.ts`.
