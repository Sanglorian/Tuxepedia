// Elements as coloured badges, and the colours a page's infobox takes from its element(s).
import { getCollection } from 'astro:content';
import { spritesOf } from './slots';
import { slugify } from './resolve';
import { url } from './url';

/** Each element's colour, taken from its icons (the 12px one, or the 24px one where two elements' 12px icons look alike). */
export const ELEMENT_COLOURS: Record<string, string> = {
  cosmic: '#5d61ed', earth: '#b95234', fire: '#ff6027', frost: '#438da3', heroic: '#4bd1b6', lightning: '#fee762', metal: '#787878',
  normal: '#dbca8f', shadow: '#7e6094', sky: '#7fdfff', venom: '#c743b7', water: '#0082e5', wood: '#56b527',
};
const types = new Map((await getCollection('types')).map((t) => {
  const s = spritesOf(t);
  const icon = s['main-sprite-12px'] ?? s['main-sprite-24px'];
  return [t.id, icon && url(icon)];
}));
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

/** "--el:#b95234;--el2:#5d61ed" for a page's element(s); undefined when none has a colour. */
export function elementStyle(names: string[]): string | undefined {
  const cs = names.map((n) => ELEMENT_COLOURS[slugify(n)]).filter(Boolean);
  return cs.length ? `--el:${cs[0]};--el2:${cs[1] ?? cs[0]}` : undefined;
}

/** An element as a badge: its icon and name on its colour. `after` follows the name ("×2"). */
export function elementBadge(name: string, { link = false, after = '' } = {}): string {
  const id = slugify(name);
  const icon = types.get(id);
  const inner = `${icon ? `<img class="px" src="${esc(icon)}" alt="" />` : ''}${esc(name)}${after ? ` <small>${esc(after)}</small>` : ''}`;
  const style = ELEMENT_COLOURS[id] ? ` style="--el:${ELEMENT_COLOURS[id]}"` : '';
  return link && types.has(id) ? `<a class="el" href="${url(`/types/${id}/`)}"${style}>${inner}</a>` : `<span class="el"${style}>${inner}</span>`;
}
export const elementBadges = (names: string[], options: { link?: boolean } = {}) =>
  (names.length ? `<span class="els">${names.map((n) => elementBadge(n, options)).join(' ')}</span>` : '');
