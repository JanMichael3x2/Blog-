import type { APIContext } from 'astro';
import { feed } from '../../feed';
import { openLangs, type Lang } from '../../site';

// One feed per language: /ar/rss.xml, /hi/rss.xml and so on. English is at /rss.xml.
export const getStaticPaths = () => openLangs.filter((lang) => lang !== 'en').map((lang) => ({ params: { lang } }));
export const GET = (context: APIContext) => feed(context.params.lang as Lang, context);
