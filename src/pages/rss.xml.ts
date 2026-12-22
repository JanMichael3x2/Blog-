import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { postsIn, text, urlOf } from '../site';

export async function GET(context: APIContext) {
  return rss({
    title: text.en.siteTitle,
    description: text.en.intro,
    site: context.site!,
    customData: '<language>en</language>',
    items: (await postsIn('en')).map((post) => ({
      title: post.data.title, description: post.data.description, pubDate: post.data.date, link: urlOf(post),
    })),
  });
}
