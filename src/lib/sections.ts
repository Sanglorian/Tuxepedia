// Sections and subsections. Pages pick theirs with `section`/`subsection`;
// generated lists are placed here with `links`.
import { url } from './url';

// menu: false keeps a link out of the section's menu (it lives in another section).
// The menus mirror this: each subsection is a heading there, with its menu links beneath.
export type Link = { title: string; href: string; depth?: number; menu?: boolean };
export type Subsection = { key: string; title: string; intro?: string; links?: Link[] };
export type Section = {
  key: string;
  title: string;
  /** One line under the section's title, written by a person; none yet. */
  intro?: string;
  /** Where the section's overview page lives. */
  home: string;
  /** What the menu calls that page, when it's a list rather than an overview. */
  homeTitle?: string;
  subsections: Subsection[];
};

export const SECTIONS: Section[] = [
  {
    key: 'monsters', title: 'Monsters', home: '/monsters/', homeTitle: 'All monsters',
    subsections: [
      { key: 'sets', title: 'Sets', links: [
        { title: 'Completed tuxemon', href: '/completed/' },
        { title: 'Set 1', href: '/sets/1/', depth: 1 },
        { title: 'Set 2', href: '/sets/2/', depth: 1 },
        { title: 'Set 3', href: '/sets/3/', depth: 1 },
        { title: 'Threats', href: '/threats/' },
        { title: 'Incomplete', href: '/progress/' },
      ] },
      { key: 'properties', title: 'Properties', links: [
        { title: 'Elements', href: '/types/' },
        { title: 'Body shapes', href: '/body-shapes/' },
        { title: 'Balance reports', href: '/balance/' },
        { title: 'Tastes', href: '/tastes/' },
        { title: 'Flairs', href: '/flairs/' },
        { title: 'Capturing', href: '/pages/capturing/' },
        { title: 'Catch rate', href: '/pages/catch_rate/', depth: 1 },
        { title: 'Catch resistance', href: '/pages/catch_resistance/', depth: 1 },
        { title: 'Monster Maths', href: '/pages/monster_maths/', menu: false },
      ] },
      { key: 'groups', title: 'Groups', links: [
        { title: 'Dragons', href: '/pages/dragons/', menu: false },
        { title: 'Unidentified', href: '/category/unidentified_monster/', menu: false },
      ] },
      { key: 'other', title: 'Other', links: [
        { title: 'Tuxemon in different languages', href: '/pages/tuxemon_in_different_languages/', menu: false },
      ] },
    ],
  },
  {
    key: 'techniques', title: 'Techniques', home: '/techniques/', homeTitle: 'All techniques',
    subsections: [
      { key: 'mechanics', title: 'How techniques work', links: [
        { title: 'Effects', href: '/effects/' },
        { title: 'Conditions', href: '/conditions/', depth: 1 },
        { title: 'Usage conditions', href: '/usage-conditions/' },
      ] },
      { key: 'properties', title: 'Properties', links: [
        { title: 'Elements', href: '/types/' },
      ] },
      { key: 'art', title: 'Art', links: [
        { title: 'Unused technique animations', href: '/unused/technique-animations/' },
        { title: 'Unused sound effects', href: '/unused/sound-effects/' },
      ] },
    ],
  },
  {
    key: 'items', title: 'Items', home: '/items/', homeTitle: 'All items',
    subsections: [
      { key: 'using', title: 'Using and buying items', links: [{ title: 'Shops', href: '/shops/' }] },
      { key: 'art', title: 'Art', links: [{ title: 'Unused main sprites', href: '/unused/main-sprites/' }] },
    ],
  },
  {
    key: 'trainers', title: 'Trainers', home: '/trainers/', homeTitle: 'All trainers',
    subsections: [
      { key: 'details', title: 'Details' },
      { key: 'groups', title: 'Groups', links: [
        { title: 'Duo', href: '/category/duo/', menu: false },
        { title: 'Handballers', href: '/category/handballers/', menu: false },
      ] },
      { key: 'art', title: 'Art', links: [{ title: 'Unused overland sprites', href: '/unused/overland-sprites/' }] },
    ],
  },
  {
    key: 'world', title: 'World', home: '/world/',
    subsections: [
      { key: 'regions', title: 'Regions' },
      { key: 'settlements', title: 'Towns and cities' },
      { key: 'routes', title: 'Routes and tunnels' },
      { key: 'places', title: 'Buildings and landmarks' },
      { key: 'environments', title: 'Environments', links: [{ title: 'All environments', href: '/environments/' }, { title: 'Island sheets', href: '/island-sheets/' }, { title: 'Wild encounters', href: '/encounters/' }, { title: 'Terrains', href: '/terrains/' }, { title: 'Weather', href: '/weather/' }] },
      { key: 'factions', title: 'Factions' },
      { key: 'story', title: 'Story', links: [{ title: 'Characters', href: '/characters/' }] },
    ],
  },
  {
    key: 'rules', title: 'Rules', home: '/rules/',
    subsections: [
      { key: 'mechanics', title: 'Mechanics' },
      { key: 'battle', title: 'Battle' },
      { key: 'capturing', title: 'Capturing' },
      { key: 'activities', title: 'Activities and minigames' },
      { key: 'design', title: 'Design principles' },
    ],
  },
  {
    key: 'contributing', title: 'Contributing', home: '/contributing/',
    subsections: [
      { key: 'start', title: 'Getting started', links: [{ title: 'Needs fixing', href: '/needs-fixing/' }, { title: 'Files to sort', href: '/files/?unsorted' }] },
      { key: 'creating', title: 'Creating content' },
      { key: 'art', title: 'Art', links: [{ title: 'All files', href: '/files/' }, { title: 'Licenses', href: '/licenses/' }, { title: 'Songs', href: '/category/song/' }, { title: 'Game sounds', href: '/category/game_sound/' }, { title: 'Interface art', href: '/category/interface_art/' }] },
      { key: 'code', title: 'Code, maps and events' },
    ],
  },
  {
    key: 'about', title: 'About', home: '/about/',
    subsections: [
      { key: 'project', title: 'The project' },
      { key: 'community', title: 'Community and media', links: [{ title: 'Contributors', href: '/contributors/' }] },
      { key: 'index', title: 'Indexes', links: [
        { title: 'All pages', href: '/pages/' },
        { title: 'Categories', href: '/category/' },
      ] },
    ],
  },
];

export const SECTION_KEYS = SECTIONS.map((s) => s.key) as [string, ...string[]];
export const sectionByKey = new Map(SECTIONS.map((s) => [s.key, s]));

/** Categories that mark a page as an idea, not part of the game yet. */
export const PROPOSED_CATEGORIES = ['Proposed content', 'Proposed features'];
export const isProposed = (categories: string[] = []) => categories.some((c) => PROPOSED_CATEGORIES.includes(c));

export type Crumb = { title: string; href?: string };

/** Breadcrumbs for a free-form page from its section and subsection. */
export function crumbsFor(section?: string | null, subsection?: string | null): Crumb[] {
  const s = section ? sectionByKey.get(section) : undefined;
  if (!s) return [];
  const crumbs: Crumb[] = [{ title: s.title, href: url(s.home) }];
  const sub = s.subsections.find((x) => x.key === subsection);
  if (sub && sub.key !== 'browse') crumbs.push({ title: sub.title, href: url(`${s.home}#${sub.key}`) });
  return crumbs;
}

// Generated lists: where each sits in the hierarchy, as [section, subsection, list title].
// A list nested under another (conditions under effects) names its parent's path.
const LISTS: [prefix: string, section: string, subsection: string, title: string, parent?: string, listHref?: string][] = [
  ['/body-shapes/', 'monsters', 'properties', 'Body shapes'],
  ['/threats/', 'monsters', 'sets', 'Threats'],
  ['/completed/', 'monsters', 'sets', 'Completed tuxemon'],
  ['/sets/', 'monsters', 'sets', 'Completed tuxemon', undefined, '/completed/'],
  ['/progress/', 'monsters', 'sets', 'Creature Progress Tracker'],
  ['/monsters/', 'monsters', 'browse', 'All monsters'],
  ['/techniques/', 'techniques', 'browse', 'All techniques'],
  ['/effects/', 'techniques', 'mechanics', 'Effects'],
  ['/conditions/', 'techniques', 'mechanics', 'Conditions', '/effects/'],
  ['/usage-conditions/', 'techniques', 'mechanics', 'Usage conditions'],
  ['/items/', 'items', 'browse', 'All items'],
  ['/trainers/', 'trainers', 'browse', 'All trainers'],
  ['/environments/', 'world', 'environments', 'Environments'],
  ['/encounters/', 'world', 'environments', 'Wild encounters'],
  ['/terrains/', 'world', 'environments', 'Terrains'],
  ['/weather/', 'world', 'environments', 'Weather'],
  ['/shops/', 'items', 'using', 'Shops'],
  ['/tastes/', 'monsters', 'properties', 'Tastes'],
  ['/flairs/', 'monsters', 'properties', 'Flairs'],
  ['/island-sheets/', 'world', 'environments', 'Island sheets'],
  ['/characters/', 'world', 'story', 'Characters'],
  ['/types/', 'monsters', 'properties', 'Elements'],
  ['/needs-fixing/', 'contributing', 'start', 'Needs fixing'],
  ['/files/', 'contributing', 'art', 'All files'],
  ['/licenses/', 'contributing', 'art', 'Licenses'],
  // File pages sit at /file/<Name>/, but their list is /files/ (there is no /file/ page).
  ['/file/', 'contributing', 'art', 'All files', undefined, '/files/'],
  ['/unused/overland-sprites/', 'trainers', 'art', 'Unused overland sprites'],
  ['/unused/main-sprites/', 'items', 'art', 'Unused main sprites'],
  ['/unused/technique-animations/', 'techniques', 'art', 'Unused technique animations'],
  ['/unused/sound-effects/', 'techniques', 'art', 'Unused sound effects'],
  ['/contributors/', 'about', 'community', 'Contributors'],
  ['/category/', 'about', 'index', 'Categories'],
  ['/pages/', 'about', 'index', 'All pages'],
];

/** Breadcrumbs worked out from a URL path, for the generated lists and their entries.
 *  The list's own page shows the trail above it; an entry also links back to the list. */
export function crumbsForPath(pathname: string): Crumb[] {
  const base = url('/');
  const path = '/' + pathname.slice(pathname.startsWith(base) ? base.length : 0).replace(/^\/+/, '');
  const hit = LISTS.find(([prefix]) => path.startsWith(prefix));
  if (!hit) return [];
  const [prefix, section, subsection, title, parent, listHref = prefix] = hit;
  const crumbs = crumbsFor(section, subsection);
  if (parent) {
    const p = LISTS.find(([pre]) => pre === parent);
    if (p) crumbs.push({ title: p[3], href: url(parent) });
  }
  if (path !== listHref) crumbs.push({ title, href: url(listHref) });
  // A section whose home is its list (Monsters) needs no separate "All monsters" step,
  // and a page never links to itself.
  const here = url(path);
  return crumbs.filter((c, i) => c.href !== here && !(i > 0 && c.href === crumbs[0].href));
}
