import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { site } from '../data/site';

export const GET: APIRoute = async ({ site: astroSite }) => {
  const base = (astroSite?.toString() ?? 'https://tanwangshu.com').replace(/\/$/, '');
  const pubs = (await getCollection('publications')).sort(
    (a, b) => b.data.date.getTime() - a.data.date.getTime()
  );
  const patents = [...site.patents.granted, ...site.patents.examination];

  const urls = [
    `${base}/`,
    `${base}/cv/`,
    `${base}/publications/`,
    `${base}/patents/`,
    ...pubs.map((p) => `${base}/publications/${p.id}/`),
    ...patents.map((p) => `${base}/patents/${p.number}/`),
  ];

  return new Response(urls.join('\n') + '\n', {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
