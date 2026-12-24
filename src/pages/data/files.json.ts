// The rows of the file list (/files/), which its script draws a screenful at a time.
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { catsOf, pageIndex, LICENCE_NAMES } from '../../lib/wiki';
import { unsorted } from '../../lib/unused';

export const GET: APIRoute = async () => {
  const files = (await getCollection('files')).sort((a, b) => a.data.file.localeCompare(b.data.file));
  const pages = await pageIndex();
  const out = files.map(({ id, data: d }) => {
    const name = decodeURIComponent(d.file.split('/').pop() ?? '');
    return {
      id, name,
      file: d.file === `/files/${name}` ? undefined : d.file,
      mime: d.mime ?? undefined,
      kb: d.bytes ? Math.max(1, Math.round(d.bytes / 1024)) : undefined,
      size: d.width ? `${d.width}×${d.height}` : undefined,
      // [page id, title, address], or just the id when it has no page.
      pages: d.illustrates.map((s) => { const p = pages.get(s); return p ? [s, p.title, p.href] : [s]; }),
      kind: [d.kinds.join(' + '), d.sizes.join(', '), d.status, d.variant ? 'variant' : null, d.ai_assisted ? 'AI' : null].filter(Boolean).join(' · '),
      credits: d.credits.join(', ') || (d.credits_in_description ? 'See description' : ''),
      licence: d.license ? (LICENCE_NAMES[d.license]?.[0] ?? d.license) : '',
      cats: catsOf(d).join(' '),
      unsorted: unsorted(d) || undefined,
    };
  });
  return new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json' } });
};
