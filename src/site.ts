import { getCollection, type CollectionEntry } from 'astro:content';
// The "Coming soon" switch lives in site.config.mjs, at the top of the project.
import { comingSoon, coverStory } from '../site.config.mjs';
export { coverStory };
import { codes, langInfo, type Lang } from './i18n/langs';
import english from './i18n/text/en.json';
import postData from './data/posts.json';
import photoData from './data/photos.json';

export { codes, langInfo, langs, type Lang } from './i18n/langs';
export type Post = CollectionEntry<'posts'>;
type Words = typeof english;

/**
 * All the fixed words on the site, one file per language in src/i18n/text/.
 * A word missing from a language's file is shown in English.
 */
const files = import.meta.glob<{ default: Partial<Words> }>('./i18n/text/*.json', { eager: true });
export const text = Object.fromEntries(
  codes.map((code) => [code, { ...english, ...(files[`./i18n/text/${code}.json`]?.default ?? {}) }]),
) as Record<Lang, Words>;

/** The blog's own name: the masthead, the browser tab and search results. It stays in English in every language. */
export const blogName = 'New Look Business';

/** The name people type when they look for the blog. Search results show it as the name of the whole blog. */
export const searchName = 'New Look Business Blog';

/** The salon's brand mark on the "Coming soon" page. It stays in English in every language. */
export const crest = { top: 'New Look', year: '1973', bottom: 'Gents Salon · Dubai' };
export const salonSite = 'https://newlookbusinessae.com';

/** The salon as search engines should know it: the same name the main website uses. */
export const salon = {
  '@type': 'HairSalon', name: 'New Look Business', legalName: 'New Look 1973 Gents Salon LLC', alternateName: 'New Look 1973 Gents Salon',
  url: salonSite, address: { '@type': 'PostalAddress', addressLocality: 'Dubai', addressCountry: 'AE' },
};

/** About how wide a search title draws on a results page, in pixels (20px type). Measured per script in Chrome. */
export function titleWidth(text: string): number {
  let w = 0;
  for (const ch of text) {
    const o = ch.codePointAt(0)!;
    if (/[\p{Mn}\p{Cf}]/u.test(ch)) w += 1.2;
    else if (o >= 0x0400 && o <= 0x04ff) w += 10.1;                                     // Cyrillic
    else if ((o >= 0x0600 && o <= 0x06ff) || (o >= 0xfb50 && o <= 0xfeff)) w += 8.3;    // Arabic script
    else if (o >= 0x0900 && o <= 0x097f) w += 8.6;                                      // Devanagari
    else if (o >= 0x0980 && o <= 0x09ff) w += 9.4;                                      // Bengali
    else if (o >= 0x0b80 && o <= 0x0d7f) w += 14.5;                                     // Tamil, Malayalam
    else if (o >= 0x2e80) w += 19.9;                                                    // Chinese
    else if (ch === ' ') w += 10.7;
    else if (/[A-Z0-9]/.test(ch)) w += 11.4;
    else if ("ilj.,:;|!'\"()[]".includes(ch)) w += 7.4;
    else if (ch === 'm' || ch === 'w') w += 12.2;
    else w += 8.8;
  }
  return w;
}
/** Results pages cut a title at about 580px. The blog name goes on the end only when the line still fits. */
export const withBlogName = (title: string) => (titleWidth(`${title} | ${blogName}`) <= 560 ? `${title} | ${blogName}` : title);

/** Guard number and the hair length it leaves, in millimetres. */
export const guards: [string, number][] = [
  ['0.5', 1.5], ['1', 3], ['1.5', 4.5], ['2', 6], ['3', 10],
  ['4', 13], ['5', 16], ['6', 19], ['7', 22], ['8', 25],
];

export type Section = keyof Words['sections'];
export type Art = 'fades' | 'guards' | 'growth' | 'faces' | 'taper' | 'products' | 'beard' | 'types' | 'plain';
/** What every language of a post shares. Edit in src/data/posts.json. */
export interface Meta { date: string; art: Art; section: Section; photo?: string; draft?: boolean; hold?: string }
export const meta = postData as Record<string, Meta>;

/** A cover photo: painted by tools/paint.py, or one of the explainer frames ("frame", made by tools/frames.py --covers;
 *  "focus" says which side the man stands on). Edit in src/data/photos.json; null = no photo yet, the drawing is used. */
export interface Photo { file: string; mid?: string; thumb?: string; width: number; height: number; by?: string; source?: string; url?: string; frame?: string; flip?: boolean; focus?: 'left' | 'right' }
const photos = photoData as Record<string, Photo | null>;

export const home = (lang: Lang) => (lang === 'en' ? '/' : `/${lang}/`);
export const slugOf = (post: Post) => post.id.split('/')[1];
export const langOf = (post: Post) => post.id.split('/')[0] as Lang;
export const urlOf = (post: Post) => home(langOf(post)) + slugOf(post) + '/';
export const metaOf = (post: Post) => meta[slugOf(post)];
export const dateOf = (post: Post) => new Date(metaOf(post).date + 'T00:00:00Z');
export const photoOf = (post: Post) => photos[metaOf(post).photo ?? ''] ?? null;
/** The post's FAQ: under the heading "Questions men ask" (text[lang].faqTitle), each question is a bold line ending in a
 *  question mark with its answer in the same paragraph. Links and emphasis are stripped, so the words can go anywhere. */
const plain = (md: string) => md.replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/\*\*/g, '').replace(/<[^>]+>/g, '').trim();
export function faqOf(post: Post): { q: string; a: string }[] {
  const body = post.body ?? '';
  const start = body.indexOf(`\n## ${text[langOf(post)].faqTitle}\n`);
  if (start < 0) return [];
  const section = body.slice(start + 1).split('\n## ')[0]; // the heading and its paragraphs, up to the next heading
  return [...section.matchAll(/^\*\*([^*\n]+[?？؟])\*\*[ \t]+(.+)$/gm)].map(([, q, a]) => ({ q: plain(q), a: plain(a) }));
}

/** "No. 04": a post's place in the order of publication. Posts that went out on the same day keep the order they have in posts.json. */
const listed = Object.keys(meta);
const order = [...listed].sort((a, b) => meta[a].date.localeCompare(meta[b].date) || listed.indexOf(a) - listed.indexOf(b));
export const numberOf = (post: Post) => String(order.indexOf(slugOf(post)) + 1).padStart(2, '0');

// Posts marked `draft` in posts.json stay off the site. A private preview build includes them: PREVIEW_DRAFTS=1 npm run build
// A draft with a `hold` line was set aside (tools/publish_next.py --hold): it waits until someone releases it.
export const preview = process.env.PREVIEW_DRAFTS === '1';

/** Every finished post in one language, newest first. */
export async function allPosts(lang: Lang): Promise<Post[]> {
  const all = await getCollection('posts', (p) => {
    const m = meta[p.id.split('/')[1]];
    if (!m) throw new Error(`${p.id}: add this post to src/data/posts.json`);
    return p.id.startsWith(lang + '/') && (preview || !m.draft);
  });
  return all.sort((a, b) => order.indexOf(slugOf(b)) - order.indexOf(slugOf(a)));
}

/** The posts visitors can open. None while the blog is "coming soon". */
export async function postsIn(lang: Lang): Promise<Post[]> {
  return comingSoon ? [] : allPosts(lang);
}

/**
 * The languages that have pages right now: every language that has at least one post file.
 * The "Coming soon" page exists in English and Arabic only.
 */
const written = new Set(Object.keys(import.meta.glob('./content/posts/*/*.md')).map((file) => file.split('/')[3]));
export const openLangs: Lang[] = comingSoon ? ['en', 'ar'] : codes.filter((code) => written.has(code));

/** The address of one post in every language that has it. */
export async function twinsOf(slug: string): Promise<Partial<Record<Lang, string>>> {
  const out: Partial<Record<Lang, string>> = {};
  for (const code of codes) {
    const twin = (await postsIn(code)).find((p) => slugOf(p) === slug);
    if (twin) out[code] = urlOf(twin);
  }
  return out;
}

/** Minutes to read a post, counted once on the English version so every language shows the same number. */
export async function minutesOf(post: Post): Promise<number> {
  const en = (await getCollection('posts', (p) => p.id === 'en/' + slugOf(post)))[0] ?? post;
  return Math.max(1, Math.round((en.body ?? '').split(/\s+/).length / 200));
}

export const showDate = (date: Date, lang: Lang) =>
  new Intl.DateTimeFormat(langInfo(lang).dates, { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(date);

export const fill = (template: string, values: Record<string, string | number>) =>
  template.replace(/\{(\w+)\}/g, (_, key) => String(values[key] ?? ''));
