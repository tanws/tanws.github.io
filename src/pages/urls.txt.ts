import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

export const GET: APIRoute = async ({ site }) => {
  const base = (site?.toString() ?? 'https://tanwangshu.com').replace(/\/$/, '');
  const pubs = (await getCollection('publications')).sort(
    (a, b) => b.data.date.getTime() - a.data.date.getTime()
  );

  const urls = [
    `${base}/`,
    `${base}/cv/`,
    `${base}/publications/`,
    ...pubs.map((p) => `${base}/publications/${p.id}/`),
  ];

  return new Response(urls.join('\n') + '\n', {
    headers: { 'Content-Type': 'text/plain; charset=utf-8' },
  });
};
