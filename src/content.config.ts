import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

// One folder per language. The same file name in every folder = the same post.
// Dates, drawings, sections and photos are shared by all languages: see src/data/posts.json.
const posts = defineCollection({
  loader: glob({ pattern: '*/*.md', base: './src/content/posts' }),
  schema: z.object({
    // The headline readers see
    title: z.string(),
    // The title search engines show; falls back to the headline
    seoTitle: z.string().optional(),
    // The line under the headline, also shown by search engines
    description: z.string(),
    // Search phrases this post is written for, most important first
    keywords: z.array(z.string()).default([]),
    // What the cover photo shows, for screen readers and image search
    coverAlt: z.string().default(''),
  }),
});

export const collections = { posts };
