// Build-time "queries": the work SMW's #ask did at page-view time.
import { getCollection, type CollectionEntry } from 'astro:content';
import { spritesOf } from './slots';
import { givenConditions, statusPage } from './effects';

export type Monster = CollectionEntry<'monsters'>;

import { url } from './url';
export { url };

// Same rule as the exporter and the game repo (defined in resolve.ts, which the browser uses too).
import { slugify } from './resolve';
export { slugify };

export async function allMonsters(): Promise<Monster[]> {
  const ms = withInheritedTags(await getCollection('monsters'));
  return ms.sort((a, b) =>
    (a.data.txmn_id ?? 1e9) - (b.data.txmn_id ?? 1e9) || a.data.title.localeCompare(b.data.title));
}

/** Gives a monster the tags of those it inherits them from (a fusion's parents), after its own. "Universal" stays last. */
function withInheritedTags(ms: Monster[]): Monster[] {
  const byId = new Map(ms.map((m) => [m.id, m]));
  return ms.map((m) => {
    const from = m.data.connections.filter((c) => c.inherit_tags);
    if (!from.length) return m;
    const all = new Set([...m.data.tags, ...from.flatMap((c) => byId.get(c.monster)?.data.tags ?? [])]);
    const tags = [...all].filter((t) => t !== 'Universal');
    if (all.has('Universal')) tags.push('Universal');
    return { ...m, data: { ...m.data, tags } };
  });
}

/** The monsters connected to this one, from its own page and from theirs. Its own entry for a monster wins. */
export function connectionsOf(ms: Monster[], m: Monster) {
  const own = m.data.connections.map((c) => ({ monster: c.monster, connection: c.connection }));
  const listed = new Set(own.map((c) => c.monster));
  const theirs = ms.filter((x) => x.id !== m.id && !listed.has(x.id)).flatMap((x) => x.data.connections
    .filter((c) => c.monster === m.id)
    .map((c) => ({ monster: x.id, connection: c.reverse_connection || c.connection })));
  return [...own, ...theirs];
}

/** Evolution graph, with inverse links computed (SMW's "Evolves from ..."). */
export type Evolution = Monster['data']['evolutions'][number];
export function evolutionGraph(ms: Monster[]) {
  const into = new Map<string, Evolution[]>();
  const from = new Map<string, Set<string>>();
  const bare = (e: Evolution) => Object.keys(e).length === 1;
  const add = (a: string, e: Evolution) => {
    const list = into.get(a) ?? [];
    // A link known only from the child's "evolves from" is added bare; the
    // parent's own entries (with their conditions) replace it.
    if (bare(e)) { if (!list.some((x) => x.to === e.to)) list.push(e); }
    else { const i = list.findIndex((x) => x.to === e.to && bare(x)); if (i >= 0) list.splice(i, 1); list.push(e); }
    into.set(a, list);
    from.set(e.to, (from.get(e.to) ?? new Set()).add(a));
  };
  for (const m of ms) {
    for (const e of m.data.evolutions) add(m.id, e);
    if (m.data.evolves_from) add(m.data.evolves_from, { to: m.id } as Evolution);
  }
  return {
    into: (id: string) => into.get(id) ?? [],
    from: (id: string) => [...(from.get(id) ?? [])],
  };
}

const STAT_NAMES: Record<string, string> = { hp: 'HP', armour: 'Armour', armor: 'Armour' };
const statName = (s: string) => STAT_NAMES[s] ?? s.charAt(0).toUpperCase() + s.slice(1);
const COMPARE: Record<string, string> = { greater_than: 'greater than', less_than: 'less than', equals: 'equal to' };

/** The condition of an evolution in words, e.g. " at level 30, at night".
 *  nameOf turns a monster slug into its name. Empty when there's no condition. */
export function describeEvolution(e: Evolution, nameOf: (slug: string) => string = (s) => s): string {
  const or = (xs: string[]) => (xs.length < 2 ? xs.join('') : `${xs.slice(0, -1).join(', ')} or ${xs[xs.length - 1]}`);
  const parts: string[] = [];
  if (e.at_level != null) parts.push(`at level ${e.at_level}`);
  if (e.items?.length) parts.push(`with ${/^[aeiou]/i.test(e.items[0]) ? 'an' : 'a'} ${or(e.items)}`);
  if (e.gender) parts.push(`if ${e.gender}`);
  if (e.time_of_day) parts.push(e.time_of_day === 'night' ? 'at night' : 'during the day');
  if (e.season) parts.push(`in ${e.season}`);
  if (e.min_bond != null) parts.push(`with a bond of at least ${e.min_bond}`);
  if (e.party_monster) parts.push(`with ${e.party_count && e.party_count > 1 ? `${e.party_count} ` : ''}${nameOf(e.party_monster)} in the party`);
  if (e.party_element) parts.push(`with a ${e.party_element} monster in the party`);
  if (e.technique) parts.push(`while knowing ${e.technique}`);
  if (e.inside) parts.push('while inside a building');
  if (e.taste) parts.push(`if it has the ${e.taste} taste`);
  if (e.stats) parts.push(`if its ${statName(e.stats.stat)} is ${COMPARE[e.stats.comparison] ?? e.stats.comparison} its ${statName(e.stats.than)}`);
  if (e.steps != null) parts.push(`after walking ${e.steps.toLocaleString('en')} steps`);
  if (e.form) parts.push(`from its ${e.form} form`);
  let out = parts.length ? ` ${parts.join(', ')}` : '';
  if (e.note) out += ` (${e.note})`;
  return out;
}

/** Pick the best available image for a role list, in order of preference. */
export function sprite(m: { id: string }, ...roles: string[]): string | undefined {
  for (const r of roles) if (spritesOf(m)[r]) return url(spritesOf(m)[r]);
  return undefined;
}

export const thumb = (m: Monster) =>
  sprite(m, 'front-sprite-64px', 'front-sprite-main', 'front-sprite', 'art-main', 'menu-sprite-1-32px');

/** The four sprites the game needs (its 128×88 sheet). Only these are flagged "Missing". */
export const CORE_SPRITES = [
  { role: 'front-sprite-64px', label: 'Front' },
  { role: 'back-sprite-64px', label: 'Back' },
  { role: 'face-sprite-1-24px', label: 'Face 1' },
  { role: 'face-sprite-2-24px', label: 'Face 2' },
] as const;
const CORE_ROLES = new Set<string>(CORE_SPRITES.map((c) => c.role));

/** Sprites beyond the core four, for the "Other standards" table. */
export const otherSprites = (m: Monster) =>
  Object.entries(spritesOf(m)).filter(([r]) => !CORE_ROLES.has(r) && !r.startsWith('art') && !r.startsWith('call'));

export const call = (m: Monster) => sprite(m, 'call-main', 'call');

// Reverse calls: each names the call it reverses (reverse_of). Built once.
let _reverses: { of: Map<string, string>; by: Map<string, string> } | undefined;
async function reverseTables() {
  if (_reverses) return _reverses;
  const of = new Map<string, string>(), by = new Map<string, string>();
  for (const f of await getCollection('files')) {
    if (!f.data.reverse_of) continue;
    of.set(f.data.file, f.data.reverse_of);  // reverse -> forward
    by.set(f.data.reverse_of, f.data.file);  // forward -> reverse
  }
  return (_reverses = { of, by });
}
/** The fainting sound: the reverse of the main call; if the main call is itself a reverse, the call it reverses. */
export async function faintCall(m: Monster): Promise<string | undefined> {
  const main = spritesOf(m)['call-main'] ?? spritesOf(m)['call'];
  if (!main) return undefined;
  const { of, by } = await reverseTables();
  const p = of.get(main) ?? by.get(main);
  return p ? url(p) : undefined;
}

export const isComplete = (m: Monster) => m.data.completed.includes('Complete');

/** Threats are monster pages whose Completed is "Complete Threat" (no Threat pages exist). */
export const isThreat = (m: Monster) => m.data.completed.includes('Complete Threat');

/** Sets only apply to completed monsters: 1–155, 156–305, 306+. */
export function setOf(m: Monster): 1 | 2 | 3 | null {
  const id = m.data.txmn_id;
  if (!isComplete(m) || id == null) return null;
  return id <= 155 ? 1 : id <= 305 ? 2 : 3;
}

/** Previous / next monster by TXMN ID. */
export function neighbours(m: Monster, ms: Monster[]) {
  const withId = ms.filter((x) => x.data.txmn_id != null).sort((a, b) => a.data.txmn_id! - b.data.txmn_id!);
  const i = withId.findIndex((x) => x.id === m.id);
  return i < 0 ? { prev: undefined, next: undefined } : { prev: withId[i - 1], next: withId[i + 1] };
}

export const monsterUrl = (id: string) => url(`/monsters/${id}/`);

/** Pages that act like the old "Category:<value>" listings. */
export const FACETS = {
  types: 'Type',
  sub_elements: 'Element',
  stages: 'Stage',
  terrains: 'Terrain',
  body_shape: 'Body shape',
  completed: 'Status',
} as const;
export type Facet = keyof typeof FACETS;

// ---------------------------------------------------------------- techniques
export type Technique = CollectionEntry<'techniques'>;

export async function allTechniques(): Promise<Technique[]> {
  const ts = await getCollection('techniques');
  return ts.sort((a, b) => a.data.title.localeCompare(b.data.title));
}

export const techniqueUrl = (id: string) => url(`/techniques/${id}/`);

/** Monsters that learn each technique, with level (the wiki's list has no levels). */
export function learnedBy(ms: Monster[]) {
  const map = new Map<string, { monster: Monster; level: number | null | undefined; onEvolution: boolean }[]>();
  for (const m of ms) {
    for (const t of m.data.techniques) {
      const id = slugify(t.technique);
      const list = map.get(id) ?? [];
      list.push({ monster: m, level: t.level, onEvolution: !!t.on_evolution });
      map.set(id, list);
    }
  }
  for (const list of map.values()) {
    list.sort((a, b) => (a.onEvolution ? -1 : a.level ?? 0) - (b.onEvolution ? -1 : b.level ?? 0) || a.monster.data.title.localeCompare(b.monster.data.title));
  }
  return (id: string) => map.get(id) ?? [];
}

export const pct = (n?: number | null) => (n == null ? '' : `${Math.round(n * 100)}%`);

/** Every page slug -> its URL, for files that can illustrate any content type. */
export async function pageIndex() {
  const idx = new Map<string, { title: string; href: string }>();
  for (const m of await getCollection('monsters')) idx.set(m.id, { title: m.data.title, href: monsterUrl(m.id) });
  for (const t of await getCollection('techniques')) idx.set(t.id, { title: t.data.title, href: techniqueUrl(t.id) });
  for (const c of await getCollection('conditions')) idx.set(c.id, { title: c.data.title, href: conditionUrl(c.id) });
  for (const i of await getCollection('items')) idx.set(i.id, { title: i.data.title, href: itemUrl(i.id) });
  const more: [Parameters<typeof getCollection>[0], (id: string) => string][] = [
    ['trainers', trainerUrl], ['characters', characterUrl], ['types', typeUrl], ['body_shapes', bodyShapeUrl],
    ['island_sheets', islandSheetUrl], ['effects', effectUrl],
  ];
  for (const [c, f] of more) for (const e of await getCollection(c) as any[]) idx.set(e.id, { title: e.data.title, href: f(e.id) });
  for (const p of await getCollection('pages')) if (!idx.has(p.id)) idx.set(p.id, { title: p.data.title, href: articleHref(p) });
  // Environments: their row on the list of environments.
  for (const e of await getCollection('environments')) if (!idx.has(e.id)) idx.set(e.id, { title: `${e.data.title} (environment)`, href: environmentUrl(e.id) });
  // Variants of family items ("TM: Acid", "Fire Mantle") and monster forms ("Delichick (Eastern)"): their row.
  // (Imported here, not at the top: those modules import this one.)
  const { allVariants } = await import('./variants');
  for (const v of await allVariants()) if (!idx.has(v.anchor)) idx.set(v.anchor, { title: v.label, href: v.href });
  const { allForms } = await import('./forms');
  for (const f of await allForms()) if (!idx.has(f.anchor)) idx.set(f.anchor, { title: f.label, href: f.href });
  const { allTrainerVariants } = await import('./trainer-variants');
  for (const v of await allTrainerVariants()) if (!idx.has(v.anchor)) idx.set(v.anchor, { title: v.label, href: v.href });
  return idx;
}

/** A technique's animation, whatever size category it carries
 *  (files are tagged e.g. "Technique Animation" + "Main" + "64px"). */
export function animation(t: { id: string }): string | undefined {
  const roles = Object.keys(spritesOf(t)).filter((r) => r.startsWith('technique-animation'));
  const pick = roles.find((r) => r.endsWith('-main')) ?? roles.find((r) => r.endsWith('-64px')) ?? roles.sort()[0];
  return pick ? url(spritesOf(t)[pick]) : undefined;
}

// -------------------------------------------------------------- contributors
export type Contributor = CollectionEntry<'contributors'>;
export const contributorUrl = (id: string) => url(`/contributors/${id}/`);

export async function allContributors(): Promise<Contributor[]> {
  const cs = await getCollection('contributors');
  return cs.sort((a, b) => a.data.title.localeCompare(b.data.title, undefined, { sensitivity: 'base' }));
}

// File kinds shown in a contributor's "Sprites" gallery (as on Template:Contributor).
const SPRITE_CATEGORIES = new Set(['Menu Sprite', 'Menu Sprite 1', 'Menu Sprite 2', 'Back Sprite', 'Main Sprite',
  'Front Sprite', 'Other Sprite', 'Technique Animation', 'Face Sprite 1', 'Face Sprite 2', 'Front Island',
  'Back Island', 'Island 1', 'Island 2', 'Island Sheet', 'Background', 'Tilesheet']);

export type CreditedPage = { title: string; href: string; kind: string; complete: boolean; explanation?: string | null };
export type CreditedFile = { file: string; name: string; categories: string[]; page: string };

/** Everything credited to each contributor: pages whose Sources name them, and
 *  files carrying their name as a category. Keyed by contributor slug. */
export async function creditIndex() {
  const [ms, ts, is, fs] = await Promise.all([getCollection('monsters'), getCollection('techniques'), getCollection('items'), getCollection('files')]);
  const pages = new Map<string, CreditedPage[]>();
  const files = new Map<string, { art: CreditedFile[]; sprites: CreditedFile[]; other: CreditedFile[] }>();
  const addPage = (name: string, p: CreditedPage) => {
    const k = slugify(name);
    pages.set(k, [...(pages.get(k) ?? []), p]);
  };
  for (const m of ms) for (const n of m.data.sources) addPage(n, {
    title: m.data.title, href: monsterUrl(m.id), kind: 'Monster',
    complete: m.data.completed.includes('Complete'), explanation: m.data.source_explanation,
  });
  for (const t of ts) for (const n of t.data.sources) addPage(n, {
    title: t.data.title, href: techniqueUrl(t.id), kind: 'Technique',
    complete: t.data.completed.includes('Complete'), explanation: t.data.source_explanation,
  });
  for (const it of is) for (const n of it.data.sources) addPage(n, {
    title: it.data.title, href: itemUrl(it.id), kind: 'Item',
    complete: true, explanation: it.data.source_explanation,
  });
  const credited: [Parameters<typeof getCollection>[0], string, (id: string) => string][] = [
    ['trainers', 'Trainer', trainerUrl], ['characters', 'Character', characterUrl],
    ['island_sheets', 'Island sheet', islandSheetUrl],
  ];
  for (const [c, kind, f] of credited) {
    for (const e of await getCollection(c) as any[]) for (const n of e.data.sources ?? []) addPage(n, {
      title: e.data.title, href: f(e.id), kind,
      complete: e.data.completed ? e.data.completed.includes('Complete') : true,
      explanation: e.data.source_explanation,
    });
  }
  for (const f of fs) {
    const cats = catsOf(f.data);
    const entry: CreditedFile = {
      file: url(f.data.file), name: decodeURIComponent(f.data.file.split('/').pop() ?? ''), categories: cats, page: filePageUrl(f.id),
    };
    const bucket = cats.includes('Art') ? 'art' : cats.some((c) => SPRITE_CATEGORIES.has(c)) ? 'sprites' : 'other';
    for (const c of cats) {
      const k = slugify(c);
      const b = files.get(k) ?? { art: [], sprites: [], other: [] };
      b[bucket].push(entry);
      files.set(k, b);
    }
  }
  for (const list of pages.values()) list.sort((a, b) => a.title.localeCompare(b.title));
  return {
    pages: (slug: string) => pages.get(slug) ?? [],
    files: (slug: string) => files.get(slug) ?? { art: [], sprites: [], other: [] },
  };
}

// ---------------------------------------------------------------- conditions
export type Condition = CollectionEntry<'conditions'>;
export const conditionUrl = (id: string) => url(`/conditions/${id}/`);

export async function allConditions(): Promise<Condition[]> {
  const cs = await getCollection('conditions');
  return cs.sort((a, b) => a.data.title.localeCompare(b.data.title));
}

/** Condition/type icon of a size. Icons may be tagged with just a size + Main
 *  (icon-16px) or also with a kind such as "Main Sprite" (main-sprite-16px). */
export const icon = (c: { id: string }, size: '16px' | '9px' = '16px') => {
  const direct = sprite(c, `icon-${size}`);
  if (direct) return direct;
  const role = Object.keys(spritesOf(c)).sort().find((r) => r.endsWith(`-${size}`));
  return role ? url(spritesOf(c)[role]) : undefined;
};

/** Techniques that give each condition (their `give` effects), to their user or their target. */
export async function causedBy(ts: Technique[]) {
  const page = statusPage((await getCollection('conditions')).map((c) => c.id));
  const map = new Map<string, { technique: Technique; to: 'user' | 'target' }[]>();
  for (const t of ts) {
    for (const { status, to } of givenConditions(t.data.effects)) {
      const k = page(status) ?? status;
      map.set(k, [...(map.get(k) ?? []), { technique: t, to }]);
    }
  }
  return (id: string) => map.get(id) ?? [];
}

// --------------------------------------------------------------------- items
export type Item = CollectionEntry<'items'>;
export const itemUrl = (id: string) => url(`/items/${id}/`);

export async function allItems(): Promise<Item[]> {
  const is = await getCollection('items');
  return is.sort((a, b) => a.data.title.localeCompare(b.data.title));
}

/** An item's main sprite / main art, whatever size tag the file carries. */
function firstRole(x: { id: string }, prefix: string) {
  const roles = Object.keys(spritesOf(x)).filter((r) => r.startsWith(prefix));
  const pick = roles.find((r) => r.endsWith('-main')) ?? roles.sort()[0];
  return pick ? url(spritesOf(x)[pick]) : undefined;
}
export const mainSprite = (x: { id: string }) => firstRole(x, 'main-sprite');
export const mainArt = (x: { id: string }) => firstRole(x, 'art');
/** An item's animation (the Tuxeballs' capture animations): a main file with no kind, at any
 *  size but its sprite's 24px. Such files fill "icon-<size>" slots (see slots.ts). */
export function itemAnimation(x: { id: string }) {
  const roles = Object.keys(spritesOf(x)).filter((r) => r.startsWith('icon-') && r !== 'icon-24px');
  const pick = roles.find((r) => r === 'icon-64px') ?? roles.sort()[0];
  return pick ? url(spritesOf(x)[pick]) : undefined;
}

// ------------------------------------------------------ the smaller page types
export const trainerUrl = (id: string) => url(`/trainers/${id}/`);
export const characterUrl = (id: string) => url(`/characters/${id}/`);
export const typeUrl = (id: string) => url(`/types/${id}/`);
export const bodyShapeUrl = (id: string) => url(`/body-shapes/${id}/`);
/** Environments have no page of their own: each is a row on the list of environments. */
export const environmentUrl = (id: string) => url(`/environments/#${id}`);
export const islandSheetUrl = (id: string) => url(`/island-sheets/${id}/`);
export const effectUrl = (id: string) => url(`/effects/${id}/`);
export const usageConditionUrl = (id: string) => url(`/usage-conditions/${id}/`);

type Collection = Parameters<typeof getCollection>[0];
/** All entries of a collection, sorted by title. */
export async function sorted<C extends Collection>(c: C) {
  const es = await getCollection(c);
  return es.sort((a: any, b: any) => a.data.title.localeCompare(b.data.title, undefined, { sensitivity: 'base' }));
}

/** First file whose role starts with any of the prefixes (preferring -main / exact). */
export function pick(x: { id: string }, ...prefixes: string[]): string | undefined {
  for (const p of prefixes) {
    if (spritesOf(x)[p]) return url(spritesOf(x)[p]);
    const roles = Object.keys(spritesOf(x)).filter((r) => r.startsWith(p)).sort();
    const r = roles.find((k) => k.endsWith('-main')) ?? roles[0];
    if (r) return url(spritesOf(x)[r]);
  }
  return undefined;
}

/** Lookup from a name used in a field (e.g. "Fire", "Quadruped") to its page, if migrated. */
export async function linker(c: 'types' | 'body_shapes' | 'trainers' | 'conditions' | 'techniques' | 'effects') {
  const toUrl = { types: typeUrl, body_shapes: bodyShapeUrl, trainers: trainerUrl, conditions: conditionUrl,
    techniques: techniqueUrl, effects: effectUrl }[c];
  const ids = new Map((await getCollection(c)).map((e: any) => [e.id, e.data.title as string]));
  return (name: string) => {
    const id = slugify(name);
    return ids.has(id) ? { title: ids.get(id)!, href: toUrl(id) } : undefined;
  };
}

// ------------------------------------------------------ category tags in text
const ENTITIES: Record<string, string> = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ' };
export const decodeEntities = (s: string) => s.replace(/&(#x?[0-9a-f]+|\w+);/gi, (m, e: string) =>
  e[0] === '#' ? String.fromCodePoint(e[1] === 'x' || e[1] === 'X' ? parseInt(e.slice(2), 16) : parseInt(e.slice(1), 10))
    : ENTITIES[e.toLowerCase()] ?? m);

// [[Category:X]] as pandoc writes it (link text "Category:X"), with any stray "[" before it.
const CATEGORY_TAG = /<a href="\[?Category:[^"]*" class="wikilink" title="\[?Category:([^"]*)">\[?Category:[^<]*<\/a>/g;

/** The categories a page's text puts it in ([[Category:X]] left in the export). */
export function categoryTags(text?: string | null): string[] {
  if (!text) return [];
  return [...new Set([...text.matchAll(CATEGORY_TAG)].map((m) => decodeEntities(m[1]).replace(/_/g, ' ').trim()))];
}

/** Remove category tags, and any paragraph or line left empty by that. */
export const stripCategoryTags = (html: string) =>
  html.replace(CATEGORY_TAG, '').replace(/<p>\s*<\/p>\n?/g, '').replace(/[ \t]+\n/g, '\n');

// Collections whose page text can carry category tags, and where each lives.
const TAGGABLE: [Collection, (id: string) => string][] = [
  ['monsters', monsterUrl], ['techniques', techniqueUrl], ['items', itemUrl], ['conditions', conditionUrl],
  ['trainers', trainerUrl], ['characters', characterUrl], ['types', typeUrl], ['body_shapes', bodyShapeUrl],
  ['island_sheets', islandSheetUrl], ['effects', effectUrl], ['contributors', contributorUrl],
];
let _tagged: { title: string; href: string; categories: string[] }[] | undefined;
/** Every non-article page with [[Category:X]] tags in its text. */
export async function taggedPages() {
  if (_tagged) return _tagged;
  const out: { title: string; href: string; categories: string[] }[] = [];
  for (const [c, f] of TAGGABLE) for (const e of await getCollection(c) as any[]) {
    const categories = categoryTags(e.body);
    if (categories.length) out.push({ title: e.data.title, href: f(e.id), categories });
  }
  return (_tagged = out);
}

// ------------------------------------------------- files by page + categories
// catsOf() turns a file's fields back into wiki categories, so lookups read like the old queries.
export type FileEntry = CollectionEntry<'files'>;
// assigned: the file illustrates at least one page (a monster, item…).
export type FileInfo = { id: string; path: string; src: string; page: string; name: string; categories: string[]; assigned: boolean };

// The category every file flagged ai_assisted is listed in.
export const AI_CATEGORY = 'AI assisted or generated';

export const filePageUrl = (id: string) => url(`/file/${encodeURIComponent(id)}/`);

export function catsOf(d: FileEntry['data']): string[] {
  return [
    ...d.kinds, ...d.sizes,
    d.status === 'main' ? 'Main' : d.status === 'alternative' ? 'Alternative' : undefined,
    d.variant ? 'Variant' : undefined,
    d.ai_assisted ? AI_CATEGORY : undefined,
    ...d.credits, ...d.other_categories, ...d.categories,
  ].filter((c): c is string => !!c);
}

export const fileInfo = (f: FileEntry): FileInfo => ({
  id: f.id, path: f.data.file, src: url(f.data.file), page: filePageUrl(f.id),
  name: decodeURIComponent(f.data.file.split('/').pop() ?? ''), categories: catsOf(f.data),
  assigned: f.data.illustrates.length > 0,
});

let _files: { byPage: Map<string, FileInfo[]>; byPath: Map<string, FileInfo>; all: FileInfo[] } | undefined;
async function fileTables() {
  if (_files) return _files;
  const byPage = new Map<string, FileInfo[]>();
  const byPath = new Map<string, FileInfo>();
  const all: FileInfo[] = [];
  for (const f of await getCollection('files')) {
    const info = fileInfo(f);
    all.push(info);
    byPath.set(f.data.file, info);
    for (const id of f.data.illustrates) byPage.set(id, [...(byPage.get(id) ?? []), info]);
  }
  for (const list of byPage.values()) list.sort((a, b) => a.name.localeCompare(b.name));
  all.sort((a, b) => a.name.localeCompare(b.name));
  return (_files = { byPage, byPath, all });
}
export async function filesByPage() { return (await fileTables()).byPage; }
export async function allFiles() { return (await fileTables()).all; }

/** The file page for an image path ("/files/X.png" or with the base prefix). */
export async function filePageFor(path?: string | null): Promise<string | undefined> {
  if (!path) return undefined;
  const base = import.meta.env.BASE_URL.replace(/\/$/, '');
  const p = base && path.startsWith(base + '/') ? path.slice(base.length) : path;
  return (await fileTables()).byPath.get(p)?.page;
}

/** Files for a page that carry ALL of `all` and at least one of `any` (if given). */
export async function filesWhere(id: string, all: string[], any: string[] = []) {
  return ((await filesByPage()).get(id) ?? []).filter((f) =>
    all.every((c) => f.categories.includes(c)) && (any.length === 0 || any.some((c) => f.categories.includes(c))));
}

// Every wiki category a file is in, including the pages it illustrates.
export type FileCategory = { slug: string; label: string; group: string; href?: string; files: FileInfo[];
  articles: { title: string; href: string }[];
  text?: string;                              // id in category_pages, if the wiki page had text
  parents: string[]; children: string[];      // category slugs
  list?: { label: string; href: string };     // the site's own list, for Category:Monster etc.
  main?: { title: string; href: string; page: string } };  // its main page (an article with `category`)

// Wiki categories whose members are a whole collection here.
const CATEGORY_LISTS: Record<string, [string, string]> = {
  monster: ['All monsters', '/monsters/'], technique: ['All techniques', '/techniques/'],
  item: ['All items', '/items/'], trainer: ['All trainers', '/trainers/'],
  character: ['All characters', '/characters/'], contributor: ['All contributors', '/contributors/'],
  condition: ['All conditions', '/conditions/'], type: ['All types', '/types/'],
  body_shape: ['All body shapes', '/body-shapes/'], environment: ['All environments', '/environments/'],
  effect: ['All effects', '/effects/'], taste: ['All tastes', '/tastes/'],
};
let _cats: Map<string, FileCategory> | undefined;
export async function categoryIndex(): Promise<Map<string, FileCategory>> {
  if (_cats) return _cats;
  const pages = await pageIndex();
  const cats = new Map<string, FileCategory>();
  const add = (label: string | null | undefined, group: string, f: FileInfo, slug = slugify(label ?? '')) => {
    if (!label || !slug) return;
    const c = cats.get(slug) ?? { slug, label, group, files: [], articles: [], parents: [], children: [] };
    if (group === 'Pages' && c.group !== 'Pages') Object.assign(c, { label, group });
    if (!c.files.includes(f)) c.files.push(f);
    cats.set(slug, c);
  };
  const blank = (slug: string, label: string) =>
    cats.get(slug) ?? cats.set(slug, { slug, label, group: 'Page categories', files: [], articles: [], parents: [], children: [] }).get(slug)!;
  const link = (child: string, parentLabel: string) => {
    const ps = slugify(parentLabel);
    if (!ps || ps === child) return;
    const c = cats.get(child)!;
    if (!c.parents.includes(ps)) c.parents.push(ps);
    const p = blank(ps, parentLabel);
    if (!p.children.includes(child)) p.children.push(child);
  };
  const files = await getCollection('files');
  const infos = new Map((await allFiles()).map((i) => [i.id, i]));
  for (const e of files) {
    const d = e.data, f = infos.get(e.id)!;
    for (const id of d.illustrates) {
      const pg = pages.get(id);
      add(pg?.title ?? id, 'Pages', f, id);
      if (pg) cats.get(id)!.href = pg.href;
    }
    d.kinds.forEach((k) => add(k, 'Kinds', f));
    d.sizes.forEach((s) => add(s, 'Sizes', f));
    add(d.status === 'main' ? 'Main' : d.status === 'alternative' ? 'Alternative' : null, 'Status', f);
    if (d.variant) add('Variant', 'Status', f);
    if (d.ai_assisted) add(AI_CATEGORY, 'Status', f);
    d.credits.forEach((c) => add(c, 'Credits', f));
    [...d.other_categories, ...d.categories].forEach((c) => add(c, 'Other categories', f));
  }
  // Articles in the category. Its own main page counts as a subcategory of its parents.
  for (const p of await getCollection('pages')) if (p.data.category) {
    const slug = slugify(p.data.category);
    const c = blank(slug, p.data.category);
    c.label = p.data.category;
    c.main = { title: p.data.title, href: articleHref(p), page: p.id };
    MAIN_PAGES.set(slug, c.main.href);
    for (const parent of p.data.categories) link(slug, parent);
  }
  for (const p of await getCollection('pages')) for (const label of p.data.category ? [] : p.data.categories) {
    const slug = slugify(label);
    if (!slug) continue;
    const c = cats.get(slug) ?? { slug, label, group: 'Page categories', files: [], articles: [], parents: [], children: [] };
    c.articles.push({ title: p.data.title, href: articleUrl(p.id) });
    cats.set(slug, c);
  }
  // Other pages (monsters, techniques…) whose text carries [[Category:X]].
  for (const t of await taggedPages()) for (const label of t.categories) {
    const slug = slugify(label);
    if (!slug) continue;
    const c = cats.get(slug) ?? { slug, label, group: 'Page categories', files: [], articles: [], parents: [], children: [] };
    if (!c.articles.some((a) => a.href === t.href)) c.articles.push({ title: t.title, href: t.href });
    cats.set(slug, c);
  }
  // Text from the wiki's own category pages, and the category tree (parents/children).
  for (const cp of await getCollection('category_pages')) {
    const c = blank(cp.id, cp.data.title);
    c.text = cp.id;
    for (const parent of cp.data.categories) link(cp.id, parent);
  }
  // Categories that old page names redirected to get a page even if nothing here is tagged yet.
  for (const r of await getCollection('redirects')) {
    const m = r.data.generated?.match(/^category\/([^/]+)\/$/);
    if (m) blank(m[1], r.data.to);
  }
  for (const [slug, [label, href]] of Object.entries(CATEGORY_LISTS)) {
    const c = cats.get(slug);
    if (c) c.list = { label, href: url(href) };
  }
  for (const c of cats.values()) {
    c.files.sort((a, b) => a.name.localeCompare(b.name));
    c.articles.sort((a, b) => a.title.localeCompare(b.title));
  }
  return (_cats = cats);
}

/** Every file in a wiki category, by the category's slug (e.g. "aardart", "art", "64px"). */
export async function filesInCategory(slug: string) {
  return (await categoryIndex()).get(slug)?.files ?? [];
}

// Categories with a main page: slug -> its address (filled in by categoryIndex()).
const MAIN_PAGES = new Map<string, string>();

/** A category's main page if it has one, otherwise its category page. */
export const categoryUrl = (slug: string) => MAIN_PAGES.get(slug) ?? url(`/category/${slug}/`);

/** Other wiki articles (Game Bible, guides…). */
export const articleUrl = (id: string) => url(`/pages/${id}/`);

/** Where an article is read: its own page, or, for the main page of a category that
 *  is a whole list (Category:Type), that list page, where its text is shown. */
export const articleHref = (p: { id: string; data: { category?: string | null } }) => {
  const list = p.data.category ? CATEGORY_LISTS[slugify(p.data.category)] : undefined;
  return list ? url(list[1]) : articleUrl(p.id);
};

/** The article that is the main page of a list-backed category (e.g. "type"), if any. */
export const listCategoryText = async (listSlug: string) =>
  (await getCollection('pages')).find((p) => p.data.category && slugify(p.data.category) === listSlug);

export const SPRITE_KINDS_ALT = ['Menu Sprite 1', 'Menu Sprite 2', 'Menu Sprite', 'Face Sprite 1', 'Face Sprite 2',
  'Back Sprite', 'Front Sprite', 'Other Sprite'];

export const LICENSE_NAMES: Record<string, [string, string?]> = {
  'CC-BY-SA-3.0': ['CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0/'],
  'CC-BY-SA-4.0': ['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0/'],
  'CC-BY-SA-2.0': ['CC BY-SA 2.0', 'https://creativecommons.org/licenses/by-sa/2.0/'],
  'CC-BY-4.0': ['CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/'],
  'CC-BY-3.0': ['CC BY 3.0', 'https://creativecommons.org/licenses/by/3.0/'],
  // The source says CC BY or CC BY-SA, but not which version.
  'CC-BY-SA': ['CC BY-SA (version not stated)'],
  'CC-BY': ['CC BY (version not stated)'],
  'CC0-1.0': ['CC0 1.0 (public domain dedication)', 'https://creativecommons.org/publicdomain/zero/1.0/'],
  'Public-Domain': ['Public domain'],
  'OGA-BY-3.0': ['OGA-BY 3.0', 'https://static.opengameart.org/OGA-BY-3.0.txt'],
  'FAL-1.3': ['Free Art License 1.3', 'https://artlibre.org/licence/lal/en/'],
  'XYG-1.1': ['XYG Open Source License 1.1'],
  'GPL': ['GNU GPL', 'https://www.gnu.org/licenses/gpl-3.0.html'],
  'Fair-use': ['Fair use'],
};

/** The license for everything that doesn't state another one (as in the site's footer). */
export const WIKI_LICENSE = 'CC-BY-SA-3.0';
export const licenseUrl = (key: string) => url(`/licenses/${key.toLowerCase()}/`);
/** Files under the wiki-wide license because their source states none. */
export const isWikiWide = (d: { license?: string | null; license_stated?: boolean | null }) =>
  d.license === WIKI_LICENSE && !d.license_stated;
