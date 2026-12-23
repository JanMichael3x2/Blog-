import rss from '@astrojs/rss';
import type { APIContext } from 'astro';
import { dateOf, langInfo, postsIn, text, urlOf, type Lang } from './site';

/** The RSS feed of one language. */
export async function feed(lang: Lang, context: APIContext) {
  return rss({
    title: text[lang].siteTitle,
    description: text[lang].intro,
    site: context.site!,
    customData: `<language>${langInfo(lang).tag}</language>`,
    items: (await postsIn(lang)).map((post) => ({
      title: post.data.title, description: post.data.description, pubDate: dateOf(post), link: urlOf(post),
    })),
  });
}
