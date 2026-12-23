import { getCollection, type CollectionEntry } from 'astro:content';
// The "Coming soon" switch lives in site.config.mjs, at the top of the project.
import { comingSoon } from '../site.config.mjs';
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

/** The salon's brand mark on the "Coming soon" page. It stays in English in every language. */
export const crest = { top: 'New Look', year: '1973', bottom: 'Gents Salon · Dubai' };
export const salonSite = 'https://newlookbusinessae.com';

/** Guard number and the hair length it leaves, in millimetres. */
export const guards: [string, number][] = [
  ['0.5', 1.5], ['1', 3], ['1.5', 4.5], ['2', 6], ['3', 10],
  ['4', 13], ['5', 16], ['6', 19], ['7', 22], ['8', 25],
];

export type Section = keyof Words['sections'];
export type Art = 'fades' | 'guards' | 'growth' | 'faces' | 'taper' | 'products' | 'beard' | 'types' | 'plain';
/** What every language of a post shares. Edit in src/data/posts.json. */
export interface Meta { date: string; art: Art; section: Section; photo?: string; draft?: boolean }
export const meta = postData as Record<string, Meta>;

/** A stock or salon photo. Edit in src/data/photos.json; null = no photo yet, the drawing is used. */
export interface Photo { file: string; thumb?: string; width: number; height: number; by?: string; source?: string; url?: string }
const photos = photoData as Record<string, Photo | null>;

export const home = (lang: Lang) => (lang === 'en' ? '/' : `/${lang}/`);
export const slugOf = (post: Post) => post.id.split('/')[1];
export const langOf = (post: Post) => post.id.split('/')[0] as Lang;
export const urlOf = (post: Post) => home(langOf(post)) + slugOf(post) + '/';
export const metaOf = (post: Post) => meta[slugOf(post)];
export const dateOf = (post: Post) => new Date(metaOf(post).date + 'T00:00:00Z');
export const photoOf = (post: Post) => photos[metaOf(post).photo ?? ''] ?? null;

/** "No. 04": a post's place in the order of publication. */
const order = Object.keys(meta).sort((a, b) => meta[a].date.localeCompare(meta[b].date) || a.localeCompare(b));
export const numberOf = (post: Post) => String(order.indexOf(slugOf(post)) + 1).padStart(2, '0');

// Posts marked `draft` in posts.json stay off the site. A private preview build includes them: PREVIEW_DRAFTS=1 npm run build
export const preview = process.env.PREVIEW_DRAFTS === '1';

/** Every finished post in one language, newest first. */
export async function allPosts(lang: Lang): Promise<Post[]> {
  const all = await getCollection('posts', (p) => {
    const m = meta[p.id.split('/')[1]];
    if (!m) throw new Error(`${p.id}: add this post to src/data/posts.json`);
    return p.id.startsWith(lang + '/') && (preview || !m.draft);
  });
  return all.sort((a, b) => metaOf(b).date.localeCompare(metaOf(a).date) || a.id.localeCompare(b.id));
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
