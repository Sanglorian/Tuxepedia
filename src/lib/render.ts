// Exported page text (Markdown with wiki links, category tags and <x-ask>) to HTML.
import { Marked, Renderer } from 'marked';
import { getCollection } from 'astro:content';
import { resolveFilesInHtml } from './files.mjs';
import {
  url, slugify, pageIndex, contributorUrl, categoryIndex, categoryUrl, filePageUrl, articleUrl, typeUrl,
  decodeEntities, stripCategoryTags, LICENCE_NAMES, licenceUrl,
} from './wiki';
export { categoryTags } from './wiki';
import { askContext, runAsk } from './ask';
import { allVariants } from './variants';
import { MONSTER_OPTIONS } from '../content.config';
import { resolveTitle, oldWikiTitle, fileKey, type LinkTables, type Resolved } from './resolve';

const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

// Wiki pages the site makes itself under another address.
const GENERATED: Record<string, string> = {
  set_1: '/sets/1/', set_2: '/sets/2/', set_3: '/sets/3/', threats: '/threats/', threat: '/threats/',
  completed_tuxemon: '/completed/', creature_progress_tracker: '/progress/', main_page: '/',
  monsters: '/monsters/', items: '/items/', trainers: '/trainers/',
  characters: '/characters/', conditions: '/conditions/', types: '/types/', contributors: '/contributors/',
  body_shapes: '/body-shapes/', environments: '/environments/', island_sheets: '/island-sheets/', effects: '/effects/', needs_fixing: '/needs-fixing/',
  shops: '/shops/', tastes: '/tastes/', licenses: '/licenses/', licences: '/licenses/',
};

export type { Resolved } from './resolve';

let _tables: Promise<LinkTables> | undefined;
/** Every site address a wiki title can lead to, by slug (also served as data/old-urls.json). */
export function linkTables() {
  return (_tables ??= (async () => {
    const pages = await pageIndex();
    const cats = await categoryIndex();
    const href = new Map<string, string>();
    for (const [id, p] of pages) href.set(id, p.href);
    for (const p of await getCollection('pages')) if (!href.has(p.id)) href.set(p.id, articleUrl(p.id));
    // A monster's sexes, stages and terrains ("Male", "Stage1", "Desert"): the one page about each.
    for (const v of MONSTER_OPTIONS.sexes) href.set(slugify(v), url('/pages/sex/'));
    for (const v of MONSTER_OPTIONS.stages) href.set(slugify(v), url('/pages/stage/'));
    for (const t of await getCollection('terrains')) href.set(slugify(t.data.title), url(`/terrains/#${t.id}`));
    for (const c of await getCollection('contributors')) if (!href.has(c.id)) href.set(c.id, contributorUrl(c.id));
    // Former and alternative names ("Birdbot" for AV8R): pages renamed on the wiki
    // without a redirect left behind are still linked under the old name.
    for (const c of ['monsters', 'trainers'] as const) {
      for (const e of await getCollection(c)) {
        const to = href.get(e.id);
        if (to) for (const a of e.data.alternative_names) if (slugify(a) && !href.has(slugify(a))) href.set(slugify(a), to);
      }
    }
    // Each game item an item page stands for ("Fire Mantle", "TM: Acid") leads to its row there,
    // ahead of redirects that point at the whole page.
    for (const v of await allVariants()) if (!href.has(v.anchor)) href.set(v.anchor, v.href);
    for (const r of await getCollection('redirects')) {
      if (href.has(r.id)) continue;
      const d = r.data;
      const cat = d.generated?.match(/^category\/([^/]+)\/$/)?.[1];
      // A redirect's target may be any kind of page (a contributor, say), not just an article.
      const to = cat ? categoryUrl(cat) : d.generated != null ? url(`/${d.generated}`) : href.get(d.to_slug);
      if (to) href.set(r.id, to);
    }
    for (const [k, v] of Object.entries(GENERATED)) if (!href.has(k)) href.set(k, url(v));
    // Licences by code and by name ("CC-BY-SA-3.0", "CC BY-SA 3.0"), and CC0 without its version.
    const licences = new Set((await getCollection('files')).map((f) => f.data.license));
    for (const [k, [name]] of Object.entries(LICENCE_NAMES)) {
      if (!licences.has(k)) continue;
      for (const n of [k, name.replace(/\s*\(.*\)$/, ''), ...(k === 'CC0-1.0' ? ['CC0'] : [])]) {
        if (!href.has(slugify(n))) href.set(slugify(n), licenceUrl(k));
      }
    }
    // Category pages first, then types ("Category:Fire" is the Fire type page).
    const categories = new Map<string, string>();
    for (const s of cats.keys()) categories.set(s, categoryUrl(s));
    for (const t of await getCollection('types')) if (!categories.has(t.id)) categories.set(t.id, typeUrl(t.id));
    // Files by their wiki name (spaces or underscores, first letter in either case).
    const files = new Map<string, string>();
    for (const f of await getCollection('files')) {
      const name = decodeURIComponent(f.data.file.split('/').pop() ?? '');
      for (const n of [f.id, name, f.data.wiki_name]) if (n) files.set(fileKey(n), filePageUrl(f.id));
    }
    // The wiki's "TM: <Technique>" item pages were merged into one item.
    const prefixes: Record<string, string> = {};
    if (href.has('technical_manual')) prefixes.tm = href.get('technical_manual')!;
    return {
      pages: Object.fromEntries(href), categories: Object.fromEntries(categories), files: Object.fromEntries(files), prefixes,
    };
  })());
}

let _resolver: Promise<(target: string) => Resolved> | undefined;
/** Where a wiki link target ("Nudiflot_♀", "Category:Variant", "File:X.png", "#Plot") leads on this site. */
export function linkResolver() {
  return (_resolver ??= linkTables().then((tables) => (raw: string) => resolveTitle(tables, decodeEntities(raw))));
}

/** Where a wiki page title leads on this site (or, if not migrated, on the old wiki). */
export async function wikiHref(title: string) {
  return (await linkResolver())(title).href;
}

const WIKILINK = /<a href="([^"]*)" class="wikilink"( title="[^"]*")?>([\s\S]*?)<\/a>/g;

/** Point wiki links at their pages here; links to missing pages become red text. */
export function resolveWikiLinks(html: string, resolve: (t: string) => Resolved) {
  return html.replace(WIKILINK, (_, target: string, title = '', text: string) => {
    const r = resolve(target);
    if (r.missing) {
      let name = decodeEntities(target);
      try { name = decodeURIComponent(name); } catch { /* keep as is */ }
      name = name.replace(/_/g, ' ').replace(/^:/, '').trim();
      return `<span class="missing" data-wiki-title="${esc(name)}" title="${esc(`There's no page called “${name}” yet`)}">${text}</span>`;
    }
    return `<a href="${esc(r.href)}"${r.external ? ' rel="external"' : ''}${title}>${text}</a>`;
  });
}

// Full links to the old wiki typed into page text, in any of its URL forms:
// /Page, /index.php?title=Page&…, /index.php/Page, /wiki/Page, /images/x/xy/Name.png.
const OLD_WIKI_URL = /href="https?:\/\/(?:www\.)?wiki\.tuxemon\.org\/([^"]*)"/g;

/** Point full old-wiki URLs at the migrated page, where there is one. */
export function resolveOldWikiUrls(html: string, resolve: (t: string) => Resolved) {
  return html.replace(OLD_WIKI_URL, (all, path: string) => {
    const title = oldWikiTitle(decodeEntities(path));
    if (!title || /^special:/i.test(title)) return all;
    const r = resolve(title);
    return r.missing ? all : `href="${esc(r.href)}"`;
  });
}

// Tags that page text may use. Anything else in angle brackets is a placeholder someone typed
// ("char_at <character>"), which a browser would take for a tag and hide: shown as text instead.
const HTML_TAGS = new Set(('a abbr audio b big blockquote br caption center cite code col colgroup dd del details dfn div dl dt em '
  + 'figcaption figure font h1 h2 h3 h4 h5 h6 hr i iframe img ins kbd li mark ol p picture pre q s samp small source span strike strong '
  + 'sub summary sup table tbody td tfoot th thead tr track tt u ul var video wbr').split(' '));
const escapePlaceholders = (html: string) => html.replace(/<\/?([a-z][\w-]*)[^>]*>/gi, (tag, name: string) =>
  (HTML_TAGS.has(name.toLowerCase()) || name.startsWith('x-') ? tag : esc(tag)));
const parser = new Marked({ renderer: {
  html: ({ text }) => escapePlaceholders(text),
  // A table wider than the page scrolls on its own.
  table(token) { return `<div class="table-scroll">${Renderer.prototype.table.call(this, token)}</div>`; },
} });

const THUMBNAIL_OVER = 1000, THUMBNAIL_WIDTH = 300;

/** The start of some page text, as plain text, for link previews and search engines. */
export function excerpt(html: string, max = 160) {
  for (const [, inner] of html.matchAll(/<p>([\s\S]*?)<\/p>/g)) {
    const text = decodeEntities(inner.replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim();
    if (text.length < 25) continue;
    return text.length <= max ? text : text.slice(0, max).replace(/\s+\S*$/, '') + '…';
  }
  return undefined;
}

/** A Markdown renderer for page text: files, wiki links, category tags and queries. */
export async function markdown() {
  const resolve = await linkResolver();
  const ctx = await askContext();
  const base = import.meta.env.BASE_URL;
  // Very large pictures were thumbnails on the old wiki (the export lost "|thumbnail"):
  // shown at a thumbnail's width unless the text gives one.
  const widths = new Map((await getCollection('files')).map((f) => [f.data.file, f.data.width ?? 0]));
  const thumbnail = (html: string) => html.replace(/<img\b[^>]*>/g, (tag) => {
    const src = tag.match(/\ssrc="(\/files\/[^"]+)"/)?.[1];
    if (!src || /\swidth=/.test(tag)) return tag;
    let path = src; try { path = decodeURIComponent(src); } catch { /* keep as is */ }
    return (widths.get(path) ?? 0) > THUMBNAIL_OVER ? tag.replace(/^<img\b/, `<img width="${THUMBNAIL_WIDTH}"`) : tag;
  });
  const finish = (html: string) => {
    html = resolveFilesInHtml(thumbnail(stripCategoryTags(html)), base);
    html = html.replace(/<x-ask\b([^>]*)>(?:<\/x-ask>)?/g, (_, attrs: string) => runAsk(ctx, attrs));
    return resolveWikiLinks(resolveOldWikiUrls(html, resolve), resolve);
  };
  // Headings get MediaWiki-style ids (Tags#Sound), unless they have one. Repeated headings are
  // numbered, as on the wiki (Characters, Characters_2). The page's title is its only h1, so text
  // that uses "# Heading" has all its headings moved down a level.
  const anchors = (html: string) => {
    const down = /<h1[ >]/.test(html) ? 1 : 0;
    const seen = new Map<string, number>();
    return html.replace(/<h([1-6])>(.*?)<\/h\1>/g, (_, n: string, inner: string) => {
      const level = Math.min(6, Number(n) + down);
      let id = decodeEntities(inner.replace(/<[^>]+>/g, '')).trim().replace(/ /g, '_');
      if (!id) return `<h${level}>${inner}</h${level}>`;
      const count = (seen.get(id) ?? 0) + 1;
      seen.set(id, count);
      if (count > 1) id += `_${count}`;
      return `<h${level} id="${esc(id)}">${inner}</h${level}>`;
    });
  };
  // Pictures the export captioned with nothing but their own file name: no caption. Pictures with
  // no alt text get an empty one, so screen readers don't read out the file's address.
  const pictures = (html: string) => html
    .replace(/<figcaption[^>]*>\s*[^<>]+\.(?:png|gif|jpe?g|webp)\s*<\/figcaption>/gi, '')
    .replace(/<img\b(?![^>]*\salt=)/g, '<img alt=""');
  const md = (s?: string | null) => (s ? finish(pictures(anchors(parser.parse(s) as string))) : '');
  md.inline = (s?: string | null) => (s ? finish(pictures(parser.parseInline(s) as string)) : '');
  return md;
}
