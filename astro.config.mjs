import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { comingSoon } from './site.config.mjs';

// The two home pages (/ and /ar/) import '~home'. It is the "Coming soon" page
// while comingSoon is true in site.config.mjs, and the real blog home once it is false.
const homePage = fileURLToPath(
  new URL(`./src/components/${comingSoon ? 'ComingSoon' : 'Home'}.astro`, import.meta.url),
);

export default defineConfig({
  // Change this if the blog moves to another address.
  site: 'https://blog.newlookbusinessae.com',
  trailingSlash: 'always',
  integrations: [
    sitemap({ i18n: { defaultLocale: 'en', locales: { en: 'en', ar: 'ar' } } }),
  ],
  vite: { resolve: { alias: { '~home': homePage } } },
});
