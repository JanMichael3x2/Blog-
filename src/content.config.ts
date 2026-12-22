import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const posts = defineCollection({
  loader: glob({ pattern: '{en,ar}/*.md', base: './src/content/posts' }),
  schema: ({ image }) =>
    z.object({
      title: z.string(),
      description: z.string(),
      date: z.coerce.date(),
      // Optional photo, stored next to the post, e.g. ./my-photo.jpg
      cover: image().optional(),
      coverAlt: z.string().default(''),
      // Built-in drawing used when there is no photo
      art: z.enum(['fades', 'guards', 'growth', 'faces', 'taper', 'products', 'beard', 'types', 'plain']).default('plain'),
      draft: z.boolean().default(false),
    }),
});

export const collections = { posts };
