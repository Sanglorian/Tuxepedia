// Build-time replacements for the wiki's inline {{#ask:…}} queries.
//
// In page text, write a placeholder on its own line (or inline, for counts):
//
//   <x-ask query="monsters" tag="Amphibian"></x-ask>
//   There are <x-ask query="monsters" status="complete" format="count"></x-ask> completed tuxemon.
//
// query: monsters | techniques | items | trainers | conditions | types | body_shapes |
//        effects | environments | files | source_counts | monster_maths | sexes | stages |
//        catch_rates | catch_resistances | strong_starters | tag_mismatches | sex_ratios |
//        technique_groups | reserved_techniques
// sexes: a table of which monsters are male and female, male only, female only or neuter.
// sex_ratios: a table of which monsters have each sex ratio.
// technique_groups: a table of which techniques have each value of a property. by: category |
//   family | accuracy | speed | kind | recharge. Internal techniques are only in by="kind".
// reserved_techniques: a table of the reserved techniques, with who learns each and when.
// stages: a table of which monsters are at each evolution stage.
// catch_rates / catch_resistances: a table of which monsters have each catch rate / catch
//   resistance range, easiest to catch first.
// strong_starters: a table of the monsters whose starting techniques (learned at level 1) have
//   at least the given power (default 2). match: all (every starting technique is that strong) |
//   some (only some are). Takes the monster filters.
// tag_mismatches: a table of the techniques each monster learns that share no tag with it.
//   Takes the monster filters.
// environments: the game's environments, each a row (anchor = its id) with its
//   background and islands. Filter: unused (yes | no).
// effects: the technique effects (effect pages with for_techniques), with each page's own
//   text (up to its "In the game's code" section) and how many techniques use it.
// Filters (monsters): status (complete | incomplete | threat), tag, type, element,
//   body_shape, stage, source, set (1–3), has (a field that must be filled:
//   fusion, spyder_campaign, call, art, translations, species).
//   Comma-separated values match any of them.
// Filters (techniques): tag, type, has (call). (items): category, has (spyder_campaign).
//   (trainers): genre. (files): category (all of them), any (at least one), text
//   (words in the description).
// format: gallery (default) | list | table | count. columns (tables): see COLUMNS.
import { elementBadges } from './elements';
import { getCollection, type CollectionEntry } from 'astro:content';
import { marked } from 'marked';
import { frameImg } from './sheets';
import {
  allMonsters, allTechniques, allItems, sorted, allFiles, thumb, call, isComplete, isThreat, setOf,
  monsterUrl, techniqueUrl, itemUrl, trainerUrl, conditionUrl, typeUrl, bodyShapeUrl, effectUrl, slugify, sprite, pick,
  icon, mainSprite, learnedBy, pct, url, type Monster, type FileInfo,
} from './wiki';
import { sexRatio, techniqueKind } from './gameFields';
import { allVariants } from './variants';

const esc = (s: unknown) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const plain = (s?: string | null) => (s ?? '').replace(/<[^>]+>/g, '').replace(/[*_`]/g, '').trim();

export type AskContext = Awaited<ReturnType<typeof load>>;
async function load() {
  const [monsters, techniques, items, trainers, conditions, types, shapes, files, fileEntries, effects, environments, variants] = await Promise.all([
    allMonsters(), allTechniques(), allItems(), sorted('trainers'), sorted('conditions'), sorted('types'),
    sorted('body_shapes'), allFiles(), getCollection('files'), sorted('effects'), sorted('environments'), allVariants(),
  ]);
  const descriptions = new Map(fileEntries.map((f) => [f.id, (f.data.description ?? '').toLowerCase()]));
  return { monsters, techniques, items, trainers, conditions, types, shapes, files, descriptions, effects, environments, variants };
}
let _ctx: Promise<AskContext> | undefined;
export const askContext = () => (_ctx ??= load());

// ------------------------------------------------------------------ helpers
const list = (v?: string) => (v ?? '').split(',').map((s) => s.trim()).filter(Boolean);
const anyOf = (values: string[], wanted: string[]) =>
  wanted.length === 0 || values.some((v) => wanted.some((w) => slugify(v) === slugify(w)));
const byTitle = <T extends { data: { title: string } }>(a: T, b: T) => a.data.title.localeCompare(b.data.title);

// img: one picture, or several shown side by side (a trainer's battle and overland sprites).
function card(href: string, title: string, img?: string | (string | undefined)[], sub?: string) {
  const imgs = (Array.isArray(img) ? img : [img]).filter((x): x is string => !!x);
  const pics = imgs.map((i) => frameImg(i)).join('');
  return `<a class="ask-card" href="${esc(href)}">${imgs.length > 1 ? `<span class="ask-imgs">${pics}</span>` : pics || '<span class="ask-noimg"></span>'}`
    + `<span>${esc(title)}</span>${sub ? `<small>${esc(sub)}</small>` : ''}</a>`;
}
const gallery = (cards: string[]) => cards.length ? `<div class="ask-gallery">${cards.join('')}</div>` : none();
const ul = (items: string[]) => items.length ? `<ul class="ask-list">${items.map((i) => `<li>${i}</li>`).join('')}</ul>` : none();
const link = (href: string, text: string) => `<a href="${esc(href)}">${esc(text)}</a>`;
const none = () => '<p class="muted ask-none">Nothing matches yet.</p>';
function table(head: string[], rows: string[][]) {
  if (!rows.length) return none();
  return `<div class="ask-scroll"><table class="ask-table cards"><thead><tr>${head.map((h) => `<th>${esc(h)}</th>`).join('')}</tr></thead>`
    + `<tbody>${rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
const audio = (src?: string) => (src ? `<audio controls preload="none" src="${esc(src)}"></audio>` : '');
const img = (src?: string, size?: number) => (src ? `<img class="px" src="${esc(src)}" alt=""${size ? ` width="${size}" height="${size}"` : ''} loading="lazy" />` : '');

// ----------------------------------------------------------------- monsters
const HAS: Record<string, (m: Monster) => boolean> = {
  fusion: (m) => !!(m.data.fusion_first || m.data.fusion_second),
  spyder_campaign: (m) => !!m.data.spyder_campaign,
  call: (m) => !!call(m),
  art: (m) => !!sprite(m, 'art-main', 'art'),
  translations: (m) => Object.keys(m.data.translations).length > 0,
  species: (m) => !!m.data.species,
};

function monsters(ctx: AskContext, a: Record<string, string>) {
  const statuses = list(a.status);
  return ctx.monsters.filter((m) =>
    (!statuses.length || statuses.some((s) => s === 'complete' ? isComplete(m) : s === 'threat' ? isThreat(m)
      : s === 'incomplete' ? m.data.completed.length === 0 : true))
    && anyOf(m.data.tags, list(a.tag)) && anyOf(m.data.types, list(a.type))
    && anyOf(m.data.sub_elements, list(a.element)) && anyOf(m.data.body_shape, list(a.body_shape))
    && anyOf(m.data.stages, list(a.stage)) && anyOf(m.data.sources, list(a.source))
    && (!a.set || String(setOf(m)) === a.set)
    && list(a.has).every((h) => HAS[h]?.(m) ?? true));
}

const LANGS: [string, string][] = [['de', 'German'], ['es', 'Spanish'], ['fr', 'French'], ['pt', 'Portuguese']];
// Table columns for monsters: column key -> [heading, cell].
const COLUMNS: Record<string, [string, (m: Monster) => string]> = {
  id: ['#', (m) => esc(m.data.txmn_id ?? '')],
  sprite: ['', (m) => img(thumb(m))],
  name: ['Monster', (m) => link(monsterUrl(m.id), m.data.title)],
  species: ['Species', (m) => esc(m.data.species ?? '')],
  types: ['Types', (m) => esc(m.data.types.join(', '))],
  elements: ['Elements', (m) => elementBadges(m.data.sub_elements)],
  body_shape: ['Body shape', (m) => esc(m.data.body_shape.join(', '))],
  stage: ['Stage', (m) => esc(m.data.stages.join(', '))],
  fusion_first: ['Prefix', (m) => esc(m.data.fusion_first ?? '')],
  fusion_second: ['Suffix', (m) => esc(m.data.fusion_second ?? '')],
  call: ['Call', (m) => audio(call(m))],
  art: ['Art', (m) => img(sprite(m, 'art-main') ?? pick(m, 'art'))],
  sources: ['Sources', (m) => esc(m.data.sources.join(', '))],
  spyder_campaign: ['Spyder campaign', (m) => esc(plain(m.data.spyder_campaign))],
  ...Object.fromEntries(LANGS.map(([code, label]) => [code, [label, (m: Monster) => esc(m.data.translations[code]?.name ?? '')]])),
};

function showMonsters(ms: Monster[], a: Record<string, string>) {
  const format = a.format ?? 'gallery';
  if (format === 'count') return String(ms.length);
  if (format === 'list') return ul(ms.map((m) => link(monsterUrl(m.id), m.data.title)));
  if (format === 'table') {
    const cols = list(a.columns || 'sprite,name').filter((c) => COLUMNS[c]);
    return table(cols.map((c) => COLUMNS[c][0]), ms.map((m) => cols.map((c) => COLUMNS[c][1](m))));
  }
  if (format === 'art') return gallery(ms.map((m) => card(monsterUrl(m.id), m.data.title, sprite(m, 'art-main') ?? pick(m, 'art') ?? thumb(m))));
  return gallery(ms.map((m) => card(monsterUrl(m.id), m.data.title, thumb(m))));
}

// ------------------------------------------------------------- other types
type Technique = CollectionEntry<'techniques'>;
type Item = CollectionEntry<'items'>;

function showTechniques(ctx: AskContext, a: Record<string, string>) {
  const ts = ctx.techniques.filter((t) => anyOf(t.data.tags, list(a.tag))
    && anyOf([...t.data.type_1, ...t.data.type_2, ...t.data.sub_elements], list(a.type))
    && (a.has !== 'call' || !!pick(t, 'call')));
  const format = a.format ?? 'list';
  if (format === 'count') return String(ts.length);
  if (format === 'table') {
    const callCol = list(a.columns).includes('call');
    return table(['Technique', 'Element', 'Power', 'Accuracy', ...(callCol ? ['Call'] : [])], ts.map((t: Technique) => [
      link(techniqueUrl(t.id), t.data.title), elementBadges(t.data.sub_elements),
      esc(t.data.power ?? ''), esc(pct(t.data.accuracy)), ...(callCol ? [audio(pick(t, 'call'))] : []),
    ]));
  }
  return ul(ts.map((t) => link(techniqueUrl(t.id), t.data.title)));
}

function showItems(ctx: AskContext, a: Record<string, string>) {
  const is = ctx.items.filter((i: Item) => anyOf(i.data.item_category, list(a.category))
    && (a.has !== 'spyder_campaign' || !!i.data.spyder_campaign));
  const format = a.format ?? 'gallery';
  if (format === 'count') return String(is.length);
  if (format === 'list') return ul(is.map((i) => link(itemUrl(i.id), i.data.title)));
  if (format === 'table') return table(['', 'Item', 'Spyder campaign'], is.map((i) => [
    img(mainSprite(i)), link(itemUrl(i.id), i.data.title), esc(plain(i.data.spyder_campaign)),
  ]));
  return gallery(is.map((i) => card(itemUrl(i.id), i.data.title, mainSprite(i))));
}

function showTrainers(ctx: AskContext, a: Record<string, string>) {
  const ts = ctx.trainers.filter((t: any) => anyOf(t.data.genre, list(a.genre)));
  const format = a.format ?? 'gallery';
  if (format === 'count') return String(ts.length);
  if (format === 'list') return ul(ts.map((t: any) => link(trainerUrl(t.id), t.data.title)));
  return gallery(ts.map((t: any) => card(trainerUrl(t.id), t.data.title,
    [sprite(t, 'front-sprite-64px') ?? pick(t, 'front-sprite', 'art'), pick(t, 'overland-sprite')])));
}

function showConditions(ctx: AskContext, a: Record<string, string>) {
  if (a.format === 'count') return String(ctx.conditions.length);
  return gallery(ctx.conditions.map((c: any) => card(conditionUrl(c.id), c.data.title, icon(c, '16px'), c.data.positive_or_negative ?? undefined)));
}

function showTypes(ctx: AskContext, a: Record<string, string>) {
  const names = list(a.names);
  const ts = names.length ? names.map((n) => ctx.types.find((t: any) => slugify(t.data.title) === slugify(n))).filter(Boolean) as any[] : ctx.types;
  const typeLinks = (vs: string[]) => vs.map((v) => {
    const t = ctx.types.find((x: any) => slugify(x.data.title) === slugify(v));
    return t ? link(typeUrl(t.id), t.data.title) : esc(v);
  }).join(', ');
  if (a.columns === 'cycle') {
    return table(['', 'Type', 'Generates', 'Overcomes'], ts.map((t: any) => [img(icon(t, '16px')), link(typeUrl(t.id), t.data.title),
      typeLinks(t.data.generative_type), typeLinks(t.data.overcoming_type)]));
  }
  return table(['', '', 'Type'], ts.map((t: any) => [img(icon(t, '16px')), img(icon(t, '9px')), link(typeUrl(t.id), t.data.title)]));
}

// The text an effect page gives before the game's own description (its first part).
// With none, the first paragraph of the game's description.
const effectText = (body?: string) => {
  const [own, game = ''] = (body ?? '').split(/^## In the game's code/m);
  return own.trim() || game.trim().split(/\n\s*\n/)[0];
};

function showEffects(ctx: AskContext, a: Record<string, string>) {
  const es = (ctx.effects as any[]).filter((e) => e.data.for_techniques).sort((x, y) => x.id.localeCompare(y.id));
  if (a.format === 'count') return String(es.length);
  const uses = (id: string) => ctx.techniques.filter((t) => t.data.effects.some((e) => e.type === id)).length;
  return table(['Effect', 'Details', 'Techniques'], es.map((e) => [
    link(effectUrl(e.id), e.data.title),
    effectText(e.body).split(/\n\s*\n/).map((p) => marked.parseInline(p) as string).join('<br /><br />'),
    String(uses(e.id) || ''),
  ]));
}

function showBodyShapes(ctx: AskContext) {
  const n = (v?: number | null) => esc(v ?? '');
  const count = (id: string) => ctx.monsters.filter((m) => m.data.body_shape.some((b) => slugify(b) === id)).length;
  return table(['', 'Body shape', 'HP', 'Speed', 'Melee', 'Ranged', 'Armour', 'Dodge', 'Monsters'], ctx.shapes.map((s: any) => [
    img(pick(s, 'main-sprite', 'icon', 'art')), link(bodyShapeUrl(s.id), s.data.title), n(s.data.hp_multiplier), n(s.data.speed_multiplier),
    n(s.data.melee_multiplier), n(s.data.ranged_multiplier), n(s.data.armour_multiplier), n(s.data.dodge_multiplier), String(count(s.id) || ''),
  ]));
}

// The game's combat menus other than the usual one, as the list of environments names them.
const MENUS: Record<string, string> = { MainParkMenuState: 'Park battle menu' };

// The game's environments: background, back island (Island 1) and front island (Island 2).
// The background shown is the game's current 256px one when there is one, else the older 280px one.
function showEnvironments(ctx: AskContext, a: Record<string, string>) {
  const ts = (ctx.environments as CollectionEntry<'environments'>[])
    .filter((t) => (a.unused === 'yes' ? t.data.unused : a.unused === 'no' ? !t.data.unused : true));
  if (a.format === 'count') return String(ts.length);
  if (!ts.length) return none();
  const pic = (t: CollectionEntry<'environments'>, slot: string, alt: string) => {
    const src = slot === 'background' ? pick(t, 'background-256px', 'background') : pick(t, slot);
    return src ? `<img class="px" src="${esc(src)}" alt="${esc(alt)}" loading="lazy" />` : '<span class="missing">Missing</span>';
  };
  const rows = ts.map((t) => {
    const edit = url(`/admin/#/collections/environments/entries/${t.id}`);
    const fix = t.data.needs_fixing.length ? `<br /><small class="missing">${t.data.needs_fixing.map((n) => esc(n.issue)).join('<br />')}</small>` : '';
    return `<tr id="${esc(t.id)}"><td><strong>${esc(t.data.title)}</strong><br /><code>${esc(t.data.game_slug)}</code>`
      + (t.data.menu ? `<br /><small>${esc(MENUS[t.data.menu] ?? `Battle menu: ${t.data.menu}`)}</small>` : '')
      + (t.data.description ? `<br /><small>${marked.parseInline(t.data.description)}</small>` : '')
      + `${fix}<br /><small><a href="${esc(edit)}">Edit</a></small></td>`
      + `<td>${pic(t, 'background', 'Background')}</td><td>${pic(t, 'island-1', 'Island 1')}</td><td>${pic(t, 'island-2', 'Island 2')}</td></tr>`;
  });
  return `<div class="ask-scroll"><table class="ask-table cards environments"><thead><tr><th>Environment</th><th>Background</th>`
    + `<th>Island 1 (back)</th><th>Island 2 (front)</th></tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
}

function showFiles(ctx: AskContext, a: Record<string, string>) {
  const all = list(a.category), any = list(a.any), words = list(a.text).map((w) => w.toLowerCase());
  const fs = ctx.files.filter((f: FileInfo) => all.every((c) => f.categories.includes(c))
    && (any.length === 0 || any.some((c) => f.categories.includes(c)))
    && words.every((w) => ctx.descriptions.get(f.id)?.includes(w) || f.name.toLowerCase().includes(w)));
  if (a.format === 'count') return String(fs.length);
  const isImg = (n: string) => /\.(png|gif|jpe?g|webp|svg)$/i.test(n);
  return gallery(fs.map((f) => isImg(f.name) ? card(f.page, f.name, f.src)
    : `<div class="ask-card">${audio(f.src)}<a href="${esc(f.page)}">${esc(f.name)}</a></div>`));
}

// "Name" or "Label=source name" pairs: how many monsters name each as a source.
function sourceCounts(ctx: AskContext, a: Record<string, string>) {
  const rows = list(a.sources).map((s) => {
    const [label, src] = s.includes('=') ? s.split('=').map((x) => x.trim()) : [s, s];
    const ms = ctx.monsters.filter((m) => anyOf(m.data.sources, list(src.replace(/\+/g, ','))));
    return [label, ms.filter((m) => !isComplete(m)).length, ms.filter(isComplete).length] as const;
  });
  if (a.total === 'yes') {
    const done = ctx.monsters.filter(isComplete).length;
    return table(['Name', 'Not completed', 'Completed'], [[`<strong>Total</strong>`, String(ctx.monsters.length - done), String(done)]]);
  }
  return table(['Name', 'Not completed', 'Completed'], rows.map(([l, n, c]) => [`<strong>${esc(l)}</strong>`, String(n), String(c)]));
}

// Every source (contributor or project) and the monsters credited to it.
function monstersBySource(ctx: AskContext, a: Record<string, string>) {
  const by = new Map<string, { label: string; ms: Monster[] }>();
  for (const m of ctx.monsters) for (const s of m.data.sources) {
    if (/^technique:/i.test(s)) continue;
    const k = slugify(s);
    const e = by.get(k) ?? { label: s, ms: [] };
    if (!e.ms.includes(m)) e.ms.push(m);
    by.set(k, e);
  }
  const groups = [...by.values()].sort((x, y) => x.label.localeCompare(y.label, undefined, { sensitivity: 'base' }));
  return groups.map((g) => `<h4>${esc(g.label)} <span class="muted">(${g.ms.length})</span></h4>`
    + showMonsters(g.ms, { format: a.format ?? 'gallery' })).join('\n');
}

// Which monsters have which sexes: one row for each combination of sexes.
function sexes(ctx: AskContext) {
  const order = ['Male, Female', 'Male', 'Female', 'Neuter', ''];
  const label: Record<string, string> = { 'Male, Female': 'Male and female', Male: 'Male only', Female: 'Female only', Neuter: 'Neuter', '': 'Not set' };
  const by = new Map<string, Monster[]>();
  for (const m of [...ctx.monsters].sort(byTitle)) {
    const k = ['Male', 'Female', 'Neuter'].filter((x) => m.data.sexes.includes(x)).join(', ');
    by.set(k, [...(by.get(k) ?? []), m]);
  }
  const keys = [...by.keys()].sort((x, y) => (order.indexOf(x) + 1 || 99) - (order.indexOf(y) + 1 || 99));
  return table(['Sexes', 'Number', 'Monsters'], keys.map((k) => {
    const ms = by.get(k)!;
    const names = ms.map((m) => link(monsterUrl(m.id), m.data.title)).join(', ');
    return [esc(label[k] ?? k), String(ms.length), ms.length > 20 ? `<details><summary>Show all</summary>${names}</details>` : names];
  }));
}

// Monsters grouped by a value, one row per value: the rows in the order given by `rank`
// (higher first), monsters with no value last as "Not set".
function groupedTable(ctx: AskContext, head: string, key: (m: Monster) => string | undefined,
  label: (k: string) => string, rank: (k: string) => number) {
  const by = new Map<string, Monster[]>();
  for (const m of [...ctx.monsters].sort(byTitle)) {
    const k = key(m) ?? '';
    by.set(k, [...(by.get(k) ?? []), m]);
  }
  const keys = [...by.keys()].sort((x, y) => (x === '' ? 1 : 0) - (y === '' ? 1 : 0) || rank(y) - rank(x));
  return table([head, 'Number', 'Monsters'], keys.map((k) => {
    const ms = by.get(k)!;
    const names = ms.map((m) => link(monsterUrl(m.id), m.data.title)).join(', ');
    return [esc(k === '' ? 'Not set' : label(k)), String(ms.length), ms.length > 20 ? `<details><summary>Show all</summary>${names}</details>` : names];
  }));
}

// Which monsters have which sex ratio: one row for each ratio, evenly split first.
function sexRatios(ctx: AskContext) {
  const order = ['Always neuter', 'Always female', 'Always male'];
  return groupedTable(ctx, 'Sex ratio',
    (m) => (m.data.gender_weights ? sexRatio(m.data.gender_weights) : undefined),
    (k) => k, (k) => (order.includes(k) ? order.indexOf(k) : order.length));
}

// Which monsters have which catch rate: one row for each rate.
function catchRates(ctx: AskContext) {
  return groupedTable(ctx, 'Catch rate',
    (m) => m.data.catch_rate == null ? undefined : String(m.data.catch_rate),
    (k) => Number(k) === 0 ? "0 (can't be caught)" : k,
    Number);
}

// Which monsters have which catch resistance range: one row for each range, by its
// middle (the average multiplier), then its top.
function catchResistances(ctx: AskContext) {
  const two = (n: number) => n.toFixed(2);
  return groupedTable(ctx, 'Catch resistance',
    (m) => { const r = m.data.catch_resistance; return r ? `${two(r.lower)}–${two(r.upper)}` : undefined; },
    (k) => k,
    (k) => { const [lo, up] = k.split('–').map(Number); return (lo + up) / 2 + up / 1000; });
}

// Which monsters are at which evolution stage: one row for each stage.
function stages(ctx: AskContext) {
  const order = ['Standalone', 'Basic', 'Stage1', 'Stage2', 'Stage3'];
  const by = new Map<string, Monster[]>();
  for (const m of [...ctx.monsters].sort(byTitle)) {
    for (const k of m.data.stages.length ? m.data.stages : ['']) by.set(k, [...(by.get(k) ?? []), m]);
  }
  const keys = [...by.keys()].sort((x, y) => (order.indexOf(x) + 1 || (x ? 98 : 99)) - (order.indexOf(y) + 1 || (y ? 98 : 99)));
  return table(['Stage', 'Number', 'Monsters'], keys.map((k) => {
    const ms = by.get(k)!;
    const names = ms.map((m) => link(monsterUrl(m.id), m.data.title)).join(', ');
    return [esc(k || 'Not set'), String(ms.length), ms.length > 20 ? `<details><summary>Show all</summary>${names}</details>` : names];
  }));
}

// The damage of each attack category (from the wiki's page on each; the game's range_map.yaml).
const ATTACK_CATEGORIES: Record<string, string> = {
  Melee: 'Multiply damage by User Melee/Target Armor',
  Touch: 'Multiply damage by User Melee/Target Dodge',
  Ranged: 'Multiply damage by User Ranged/Target Dodge',
  Reach: 'Multiply damage by User Ranged/Target Armor',
  Reliable: 'Multiply damage by 1',
  Special: 'Any technique that does not involve an attack',
};
// The properties techniques can be grouped by: heading, a technique's values, and the values'
// order (listed, or else by number). extra: a column about each value.
type Grouping = { head: string; values: (t: Technique) => (string | number | null | undefined)[]; order?: string[];
  desc?: boolean; internal?: boolean; extra?: [string, (ctx: AskContext, k: string) => string] };
const TECHNIQUE_GROUPS: Record<string, Grouping> = {
  category: { head: 'Attack category', values: (t) => t.data.category, order: Object.keys(ATTACK_CATEGORIES),
    extra: ['Damage', (_, k) => esc(ATTACK_CATEGORIES[k] ?? '')] },
  family: { head: 'Technique family', values: (t) => t.data.family,
    order: ['Basic', 'Simple', 'Condition imposer', 'Exotic', 'Powerful', 'Reserved', 'Special'] },
  accuracy: { head: 'Accuracy', values: (t) => [pct(t.data.accuracy)], desc: true },
  speed: { head: 'Speed', values: (t) => [t.data.speed],
    order: ['Extremely Fast', 'Very Fast', 'Fast', 'Normal', 'Slow', 'Very Slow', 'Extremely Slow'],
    extra: ['Icon', (ctx, k) => img(ctx.files.find((f) => slugify(f.name) === slugify(`Speed icon ${k}.png`))?.src)] },
  kind: { head: 'Kind', values: (t) => [t.data.sort ? techniqueKind(t.data.sort) : ''], internal: true,
    order: [techniqueKind('damage'), techniqueKind('meta')] },
  recharge: { head: 'Recharge (turns)', values: (t) => [t.data.recharge] },
};

// Which techniques have each value of a property: one row for each value.
function techniqueGroups(ctx: AskContext, a: Record<string, string>) {
  const g = TECHNIQUE_GROUPS[a.by];
  if (!g) return `<p class="missing">Unknown technique property “${esc(a.by)}”.</p>`;
  const by = new Map<string, Technique[]>();
  for (const t of [...ctx.techniques].sort(byTitle)) {
    if (t.data.internal && !g.internal) continue;
    const vs = g.values(t).map((v) => String(v ?? '')).filter(Boolean);
    for (const k of vs.length ? vs : ['']) by.set(k, [...(by.get(k) ?? []), t]);
  }
  const rank = (k: string) => (k === '' ? Infinity : g.order ? (g.order.indexOf(k) + 1 || 99) : (g.desc ? -1 : 1) * parseFloat(k));
  const keys = [...by.keys()].sort((x, y) => (rank(x) === rank(y) ? x.localeCompare(y) : rank(x) - rank(y)));
  return table([g.head, ...(g.extra ? [g.extra[0]] : []), 'Number', 'Techniques'], keys.map((k) => {
    const ts = by.get(k)!;
    const names = ts.map((t) => link(techniqueUrl(t.id), t.data.title)).join(', ');
    return [esc(k || 'Not set'), ...(g.extra ? [g.extra[1](ctx, k)] : []), String(ts.length),
      ts.length > 20 ? `<details><summary>Show all</summary>${names}</details>` : together(names)];
  }));
}

// The reserved techniques: the monsters that learn each, and the items that teach it.
function reservedTechniques(ctx: AskContext) {
  const users = learnedBy(ctx.monsters);
  const ts = ctx.techniques.filter((t) => t.data.family.includes('Reserved')).sort(byTitle);
  const items = (t: Technique) => ctx.variants.filter((v) => v.technique === t.id)
    .map((v) => link(v.href, v.label) + (v.in_game === false ? ' (not yet in the game)' : v.obtain ? ` (${esc(v.obtain)})` : '')).join(', ');
  const anyItems = ts.some((t) => items(t));
  return table(['Technique', 'Element', 'Learned by', ...(anyItems ? ['Taught by'] : [])], ts.map((t) => [
    link(techniqueUrl(t.id), t.data.title), elementBadges(t.data.sub_elements),
    together(users(t.id).map(({ monster: m, level, onEvolution }) => link(monsterUrl(m.id), m.data.title)
      + (onEvolution ? ' (on evolution)' : level != null ? ` (level ${level})` : '')).join(', ')),
    ...(anyItems ? [together(items(t))] : []),
  ]));
}

// Several links in one cell: kept together, as narrow screens lay out each part of a cell separately.
const together = (html: string) => (html ? `<span>${html}</span>` : '');

// A monster's techniques that have a page, each with the level it learns it at.
function learnset(ctx: AskContext, m: Monster) {
  const byId = new Map(ctx.techniques.map((t) => [t.id, t]));
  return m.data.techniques.flatMap((l) => {
    const t = byId.get(slugify(l.technique));
    return t ? [{ t, level: l.level, onEvolution: !!l.on_evolution }] : [];
  });
}

// Monsters that start with powerful techniques.
function strongStarters(ctx: AskContext, a: Record<string, string>) {
  const min = Number(a.power ?? 2);
  const isStrong = ({ t }: { t: Technique }) => (t.data.power ?? 0) >= min;
  const show = (ls: { t: Technique }[]) =>
    together(ls.map(({ t }) => `${link(techniqueUrl(t.id), t.data.title)}${t.data.power == null ? '' : ` (${esc(t.data.power)})`}`).join(', '));
  const rows = monsters(ctx, a).sort(byTitle).flatMap((m) => {
    const start = learnset(ctx, m).filter((l) => l.level === 1 && !l.onEvolution);
    const strong = start.filter(isStrong);
    const all = strong.length === start.length;
    if (!strong.length || (a.match === 'all' && !all) || (a.match === 'some' && all)) return [];
    return [[link(monsterUrl(m.id), m.data.title), show(strong), show(start.filter((l) => !isStrong(l)))]];
  });
  if (a.format === 'count') return String(rows.length);
  return a.match === 'all' ? table(['Monster', 'Starting techniques (power)'], rows.map((r) => r.slice(0, 2)))
    : table(['Monster', 'Strong starting techniques (power)', 'Other starting techniques (power)'], rows);
}

// Techniques that share no tag with the monster that learns them.
function tagMismatches(ctx: AskContext, a: Record<string, string>) {
  const rows = monsters(ctx, a).sort(byTitle).flatMap((m) => {
    const tags = new Set(m.data.tags.map(slugify));
    const odd = learnset(ctx, m).filter(({ t }) => !t.data.tags.some((x) => tags.has(slugify(x))));
    if (!odd.length) return [];
    return [[link(monsterUrl(m.id), m.data.title), esc(m.data.tags.join(', ')),
      together(odd.map(({ t }) => link(techniqueUrl(t.id), t.data.title)).join(', '))]];
  });
  if (a.format === 'count') return String(rows.length);
  return table(['Monster', 'Its tags', 'Techniques that share none of them'], rows);
}

// How completed monsters spread across types, body shapes and stages.
function monsterMaths(ctx: AskContext) {
  const done = ctx.monsters.filter(isComplete);
  const tally = (f: (m: Monster) => string[]) => {
    const c = new Map<string, number>();
    for (const m of done) for (const v of new Set(f(m))) c.set(v, (c.get(v) ?? 0) + 1);
    return [...c].sort((x, y) => y[1] - x[1] || x[0].localeCompare(y[0]));
  };
  const block = (title: string, rows: [string, number][]) =>
    `<div><h3>${esc(title)}</h3>${table([title, 'Monsters', 'Share'], rows.map(([k, n]) => [esc(k), String(n), `${Math.round((n / done.length) * 100)}%`]))}</div>`;
  return `<p>Counts are of the ${done.length} completed tuxemon.</p><div class="ask-cols">`
    + block('Element', tally((m) => m.data.sub_elements))
    + block('Body shape', tally((m) => m.data.body_shape)) + block('Stage', tally((m) => m.data.stages))
    + '</div>';
}

/** Replace one <x-ask …> placeholder (its attribute string) with HTML. */
export function runAsk(ctx: AskContext, attrs: string): string {
  const a: Record<string, string> = {};
  for (const m of attrs.matchAll(/([\w-]+)="([^"]*)"/g)) a[m[1]] = m[2].replace(/&amp;/g, '&');
  switch (a.query) {
    case 'monsters': return showMonsters(monsters(ctx, a), a);
    case 'monsters_by_source': return monstersBySource(ctx, a);
    case 'techniques': return showTechniques(ctx, a);
    case 'items': return showItems(ctx, a);
    case 'trainers': return showTrainers(ctx, a);
    case 'conditions': return showConditions(ctx, a);
    case 'types': return showTypes(ctx, a);
    case 'body_shapes': return showBodyShapes(ctx);
    case 'effects': return showEffects(ctx, a);
    case 'environments': return showEnvironments(ctx, a);
    case 'files': return showFiles(ctx, a);
    case 'source_counts': return sourceCounts(ctx, a);
    case 'monster_maths': return monsterMaths(ctx);
    case 'sexes': return sexes(ctx);
    case 'sex_ratios': return sexRatios(ctx);
    case 'technique_groups': return techniqueGroups(ctx, a);
    case 'reserved_techniques': return reservedTechniques(ctx);
    case 'stages': return stages(ctx);
    case 'catch_rates': return catchRates(ctx);
    case 'catch_resistances': return catchResistances(ctx);
    case 'strong_starters': return strongStarters(ctx, a);
    case 'tag_mismatches': return tagMismatches(ctx, a);
    default: return `<p class="missing">Unknown query “${esc(a.query)}”.</p>`;
  }
}
