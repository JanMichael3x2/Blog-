import { fileURLToPath } from 'node:url';
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import { comingSoon } from './site.config.mjs';

// The home page of every language imports '~home'. It is the "Coming soon" page
// while comingSoon is true in site.config.mjs, and the real blog home once it is false.
const homePage = fileURLToPath(
  new URL(`./src/components/${comingSoon ? 'ComingSoon' : 'Home'}.astro`, import.meta.url),
);

export default defineConfig({
  // Change this if the blog moves to another address.
  site: 'https://blog.newlookbusinessae.com',
  trailingSlash: 'always',
  integrations: [
    // Tells search engines which pages are the same story in another language.
    sitemap({
      i18n: {
        defaultLocale: 'en',
        locales: { en: 'en', ar: 'ar', hi: 'hi', ur: 'ur', ml: 'ml', bn: 'bn', tl: 'tl', fa: 'fa', ta: 'ta', ne: 'ne', ru: 'ru', zh: 'zh-Hans' },
      },
    }),
  ],
  vite: { resolve: { alias: { '~home': homePage } } },
});
