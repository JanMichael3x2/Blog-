import { getCollection, type CollectionEntry } from 'astro:content';
// The "Coming soon" switch lives in site.config.mjs, at the top of the project.
import { comingSoon } from '../site.config.mjs';

export type Lang = 'en' | 'ar';
export type Post = CollectionEntry<'posts'>;

/** All the fixed words on the site. Edit here, not in the pages. */
export const text = {
  en: {
    dir: 'ltr',
    name: 'New Look 1973',
    siteTitle: 'New Look 1973 blog: haircuts, hairstyles and barbering',
    headline: 'Know what to ask your barber for',
    intro: 'Haircuts, hairstyles and barbering in plain words, in English and Arabic.',
    guard: 'Guard',
    mm: 'mm',
    posts: 'Latest posts',
    more: 'Keep reading',
    all: 'All posts',
    skip: 'Skip to content',
    other: 'العربية',
    phrasesTitle: 'Say it at the chair',
    phrasesIntro: 'The same request in both languages, so nothing gets lost between you and your barber.',
    footer: 'Haircuts, hairstyles and barbering from New Look 1973.',
    rss: 'RSS feed',
    lost: 'This page isn’t here',
    lostText: 'The link may be old or mistyped. All the posts are on the home page.',
    fades: ['Low', 'Mid', 'High'],
    growth: ['Fresh cut', '2 weeks', '4 weeks', '6 weeks'],
    faces: ['Oval', 'Round', 'Square', 'Oblong', 'Heart', 'Diamond', 'Triangle'],
    taper: ['Taper', 'Fade'],
    beard: ['Hard line', 'Blended'],
    types: ['Straight', 'Wavy', 'Curly', 'Coily'],
    products: [['Clay', 'Matte'], ['Wax', 'Low shine'], ['Pomade', 'Shine'], ['Gel', 'Wet look']],
    soonTitle: 'Blog coming soon | New Look 1973',
    soonChip: 'Blog',
    soonHeadline: 'Our blog is',
    soonHeadlineGold: 'coming soon',
    soonFirst: 'First up',
    soonVisit: 'Visit our website',
    soonPlace: 'New Look 1973 Gents Salon · Umm Al Sheif, Dubai',
  },
  ar: {
    dir: 'rtl',
    name: 'نيو لوك 1973',
    siteTitle: 'مدونة نيو لوك 1973: قصّات الشعر والتسريحات والحلاقة',
    headline: 'اعرف ماذا تطلب من حلّاقك',
    intro: 'قصّات الشعر والتسريحات وفنّ الحلاقة بكلام واضح، بالعربية والإنجليزية.',
    guard: 'رقم',
    mm: 'مم',
    posts: 'أحدث المقالات',
    more: 'اقرأ أيضًا',
    all: 'كل المقالات',
    skip: 'انتقل إلى المحتوى',
    other: 'English',
    phrasesTitle: 'قلها على كرسي الحلاقة',
    phrasesIntro: 'الطلب نفسه باللغتين، حتى لا يضيع شيء بينك وبين حلّاقك.',
    footer: 'قصّات الشعر والتسريحات والحلاقة من نيو لوك 1973.',
    rss: 'خلاصة RSS',
    lost: 'هذه الصفحة غير موجودة',
    lostText: 'قد يكون الرابط قديمًا أو مكتوبًا بشكل خاطئ. تجد كل المقالات في الصفحة الرئيسية.',
    fades: ['منخفض', 'متوسط', 'عالٍ'],
    growth: ['بعد القص', 'أسبوعان', '4 أسابيع', '6 أسابيع'],
    faces: ['بيضاوي', 'دائري', 'مربّع', 'مستطيل', 'قلب', 'ماسي', 'مثلّث'],
    taper: ['تيبر', 'فيد'],
    beard: ['خط حادّ', 'دمج متدرّج'],
    types: ['أملس', 'مموّج', 'مجعّد', 'شديد التجعيد'],
    products: [['كلاي', 'مطفي'], ['واكس', 'لمعة خفيفة'], ['بوميد', 'لامع'], ['جل', 'مظهر مبلول']],
    soonTitle: 'المدونة قريبًا | نيو لوك 1973',
    soonChip: 'المدونة',
    soonHeadline: 'مدونتنا',
    soonHeadlineGold: 'تنطلق قريبًا',
    soonFirst: 'أولى المقالات',
    soonVisit: 'زوروا موقعنا',
    soonPlace: 'نيو لوك 1973 · أم الشيف، دبي',
  },
} as const;

/** The brand mark on the "Coming soon" page. It stays in English in both languages. */
export const crest = { top: 'New Look', year: '1973', bottom: 'Gents Salon · Dubai' };

export const phrases = [
  ['Low fade, number 2 on the sides', 'تدريج منخفض، ورقم 2 على الجوانب'],
  ['Just a trim, keep the length on top', 'تشذيب خفيف فقط، واترك الطول من فوق'],
  ['Scissors only, no clippers', 'بالمقص فقط، من دون ماكينة'],
  ['Leave the back natural, not squared', 'اترك حدّ الرقبة طبيعيًا، لا مربّعًا'],
  ['A little shorter, please', 'أقصر قليلًا، من فضلك'],
];

/** Guard number and the hair length it leaves, in millimetres. */
export const guards: [string, number][] = [
  ['0.5', 1.5], ['1', 3], ['1.5', 4.5], ['2', 6], ['3', 10],
  ['4', 13], ['5', 16], ['6', 19], ['7', 22], ['8', 25],
];

export const home = (lang: Lang) => (lang === 'ar' ? '/ar/' : '/');
export const slugOf = (post: Post) => post.id.split('/')[1];
export const langOf = (post: Post) => post.id.split('/')[0] as Lang;
export const urlOf = (post: Post) => home(langOf(post)) + slugOf(post) + '/';

// Posts marked `draft: true` stay off the site. A private preview build includes them: PREVIEW_DRAFTS=1 npm run build
const withDrafts = process.env.PREVIEW_DRAFTS === '1';

/** Every finished post in one language, newest first. */
export async function allPosts(lang: Lang): Promise<Post[]> {
  const all = await getCollection('posts', (p) => p.id.startsWith(lang + '/') && (withDrafts || !p.data.draft));
  return all.sort((a, b) => +b.data.date - +a.data.date || a.id.localeCompare(b.id));
}

/** The posts visitors can open. None while the blog is "coming soon". */
export async function postsIn(lang: Lang): Promise<Post[]> {
  return comingSoon ? [] : allPosts(lang);
}

export const showDate = (date: Date, lang: Lang) =>
  new Intl.DateTimeFormat(lang === 'ar' ? 'ar-AE-u-nu-latn' : 'en-GB', {
    day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC',
  }).format(date);
