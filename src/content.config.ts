import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// Publications: one folder per paper, `src/content/publications/<slug>/index.md`
// Put `featured.png` next to index.md and reference it as "./featured.png".
// Put PDFs in `public/papers/` and reference them as "/papers/<slug>.pdf".
const publications = defineCollection({
  loader: glob({ base: './src/content/publications', pattern: '**/index.md' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      titleEn: z.string().default(''),
      authors: z.array(z.string()),
      date: z.coerce.date(),
      venue: z.string().default(''),
      venueShort: z.string().default(''),
      volume: z.string().default(''),
      issue: z.string().default(''),
      pages: z.string().default(''),
      doi: z.string().default(''),
      abstract: z.string().default(''),
      summary: z.string().default(''),
      category: z.enum(['english', 'chinese', 'submitted']).default('english'),
      correspondingAuthor: z.boolean().default(false),
      featured: z.boolean().default(false),
      note: z.string().default(''),
      pdf: z.string().optional(),
      dataset: z.string().optional(),
      code: z.string().optional(),
      image: image().optional(),
    }),
});

export const collections = { publications };
