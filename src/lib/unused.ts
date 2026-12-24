// Unused art: files no page uses yet. Sprites and animations of a kind that has a
// natural home elsewhere get their own page, filed under that section (sections.ts
// links them); everything else is left to "Files to sort" on /files/.
import { getCollection } from 'astro:content';
import { fileInfo, type FileEntry, type FileInfo } from './wiki';

export type UnusedKind = {
  slug: string;            // /unused/<slug>/
  kind: string;            // the file kind it collects
  title: string;
  section: string;         // where it's filed (see sections.ts)
  intro: string;
};

export const UNUSED_KINDS: UnusedKind[] = [
  { slug: 'overland-sprites', kind: 'Overland Sprite', title: 'Unused overland sprites', section: 'trainers',
    intro: 'Overland sprites that no trainer, character or other page uses yet.' },
  { slug: 'main-sprites', kind: 'Main Sprite', title: 'Unused main sprites', section: 'items',
    intro: 'Main sprites that no item or other page uses yet.' },
  { slug: 'technique-animations', kind: 'Technique Animation', title: 'Unused technique animations', section: 'techniques',
    intro: 'Technique animations that no technique page uses yet.' },
  { slug: 'sound-effects', kind: 'Call', title: 'Unused sound effects', section: 'techniques',
    intro: 'Sound effects that no technique or monster page uses yet.' },
];

/** Kinds with a page of their own, which "Files to sort" leaves out: the unused lists above,
 *  tilesheets, all of which are on the Tilesheets page, and songs, game sounds and interface art, which have category pages. */
export const HOMED_KINDS = new Set([...UNUSED_KINDS.map((k) => k.kind), 'Tilesheet', 'Song', 'Game Sound', 'Interface Art']);

/** Not linked to any page and in no category of its own: needs sorting. Kinds with a list or page of
 *  their own (HOMED_KINDS) are left out. */
export const unsorted = (d: FileEntry['data']) => !d.illustrates.length && !d.other_categories.length
  && !d.kinds.some((k) => HOMED_KINDS.has(k));

/** Files of one kind that nothing uses. */
export async function unusedOfKind(k: UnusedKind): Promise<FileInfo[]> {
  return sortByName((await getCollection('files'))
    .filter((f) => f.data.kinds.includes(k.kind) && !f.data.illustrates.length));
}

const sortByName = (fs: FileEntry[]) => fs.map(fileInfo).sort((a, b) => a.name.localeCompare(b.name));
