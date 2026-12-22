import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { postsIn, text, urlOf } from '../../site';

export async function GET(context: APIContext) {
  return rss({
    title: text.ar.siteTitle,
    description: text.ar.intro,
    site: context.site!,
    customData: '<language>ar</language>',
    items: (await postsIn('ar')).map((post) => ({
      title: post.data.title, description: post.data.description, pubDate: post.data.date, link: urlOf(post),
    })),
  });
}
