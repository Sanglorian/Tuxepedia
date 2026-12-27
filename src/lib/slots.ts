// Which file fills which slot on a page, worked out from each file's own details
// (illustrates, kinds, sizes, status), using the old wiki templates' rules.
// Pages don't store this, so it can't disagree with the files.
import { getCollection } from 'astro:content';

// The templates ignore size for these kinds: the main art is just Art + Main.
const SIZELESS = new Set(['Art', 'Call', 'Technique Animation']);

type FileData = { file: string; illustrates: string[]; kinds: string[]; sizes: string[]; status?: string | null };

/** Every slot a file fills: "front-sprite-64px", "art-main", "icon-16px", or "gallery". */
export function rolesFor(d: FileData): string[] {
  const { kinds, sizes } = d;
  if (d.status === 'main') {
    if (!kinds.length) return sizes.map((s) => `icon-${s}`);
    return [...new Set(kinds.flatMap((k) => {
      const key = k.toLowerCase().replace(/ /g, '-');
      return SIZELESS.has(k) || !sizes.length ? [`${key}-main`] : sizes.map((s) => `${key}-${s}`);
    }))];
  }
  return d.status === 'alternative' && kinds.length ? ['gallery'] : [];
}

/** The wiki categories a template's slot query looks at. */
const categoriesOf = (d: FileData) =>
  new Set([...d.kinds, ...d.sizes, d.status === 'main' ? 'Main' : d.status === 'alternative' ? 'Alternative' : null].filter(Boolean) as string[]);

const sized = (kinds: string[], sizes: string[], main = true) =>
  sizes.flatMap((s) => kinds.map((k) => (main ? [k, s, 'Main'] : [k, s])));

// The single-file slots each page type's template looks up. A second file matching one isn't shown.
const SLOT_QUERIES: Record<string, string[][]> = {
  monsters: [['Art', 'Main'], ['Call', 'Main'],
    ...sized(['Front Sprite', 'Back Sprite'], ['64px', '48px', '56px', '80px']),
    ...sized(['Face Sprite 1', 'Face Sprite 2'], ['24px']),
    ...sized(['Overland Sprite'], ['16px', '32px']),
    ['Wilds Overland Sprite', 'Main'],
    ...sized(['Menu Sprite 1', 'Menu Sprite 2'], ['32px', '24px', '16px']),
    ['Fusion Blank', '64px', 'Main']],
  techniques: [['Technique Animation', 'Main'], ['Call', 'Main']],
  items: [['Main Sprite', 'Main'], ['Art', 'Main']],
  conditions: [['16px', 'Main'], ['9px', 'Main']],
  trainers: [['Art', 'Main'], ...sized(['Front Sprite', 'Back Sprite'], ['48px', '56px', '64px', '80px', '128px']),
    ['Overland Sprite', '16px', 'Main'], ['Face Sprite', 'Main']],
  types: sized(['Main Sprite'], ['12px', '24px', '32px', '64px']),
  body_shapes: [['Overland Sprite', '16px']],
  island_sheets: [...sized(['Front Island', 'Back Island'], ['96px']), ['Island Sheet', 'Main']],
  // Backgrounds: 256px is the game's current size, 280px the wiki's older one; an environment can have both.
  environments: [...sized(['Background'], ['256px', '280px']), ...sized(['Island 1', 'Island 2'], ['96px'])],
  characters: [],
};

export type NeedsFixing = { issue: string; file?: string | null; conflicts_with?: string | null };
type PageSlots = { sprites: Record<string, string>; gallery: string[]; files: FileData[] };

const byName = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
const files = (await getCollection('files'))
  .map((f) => ({ name: `${f.id}.yaml`.toLowerCase(), d: f.data as FileData }))
  .sort((a, b) => byName(a.name, b.name));

const index = new Map<string, PageSlots>();
for (const { d } of files) {
  for (const page of d.illustrates) {
    const p = index.get(page) ?? { sprites: {}, gallery: [], files: [] };
    p.files.push(d);
    for (const role of rolesFor(d)) {
      if (role === 'gallery') { if (!p.gallery.includes(d.file)) p.gallery.push(d.file); }
      else p.sprites[role] ??= d.file;
    }
    index.set(page, p);
  }
}
for (const p of index.values()) {
  p.gallery.sort(byName);
  p.sprites = Object.fromEntries(Object.entries(p.sprites).sort(([a], [b]) => byName(a, b)));
}

const EMPTY: PageSlots = { sprites: {}, gallery: [], files: [] };
const slotsOf = (id: string) => index.get(id) ?? EMPTY;

/** Slot -> file path for a page. */
export const spritesOf = (x: { id: string }) => slotsOf(x.id).sprites;
/** Alternative art and sprites for a page. */
export const galleryOf = (x: { id: string }) => slotsOf(x.id).gallery;

/** Files competing for one slot on a page: the first is shown, the rest are listed here. */
export function slotConflicts(collection: string, id: string): NeedsFixing[] {
  const placed = slotsOf(id).files.map((d) => ({ file: d.file, cats: categoriesOf(d) }));
  return (SLOT_QUERIES[collection] ?? []).flatMap((q) => {
    const matches = placed.filter((p) => q.every((c) => p.cats.has(c))).map((p) => p.file);
    return matches.slice(1).map((file) => ({
      issue: `Two files tagged as ${q.join(' + ')}; this one isn't shown in the slot`, file, conflicts_with: matches[0],
    }));
  });
}

/** A page's problems: slot clashes from its files, plus anything noted by hand. */
export const needsFixing = (collection: string, x: { id: string; data: { needs_fixing?: NeedsFixing[] } }) =>
  [...slotConflicts(collection, x.id), ...(x.data.needs_fixing ?? []).filter((n) => !n.issue.startsWith('Two files tagged as '))];
