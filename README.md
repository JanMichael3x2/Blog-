# New Look 1973 blog

A bilingual (English and Arabic) blog about haircuts, hairstyles and barbering.
Built with [Astro](https://astro.build). Every page is plain HTML, so it is fast and has no server or database to maintain.

- English: `/`
- Arabic: `/ar/`
- Address: `https://blog.newlookbusinessae.com` (set in `astro.config.mjs`)

## Write a new post

1. Add a file in `src/content/posts/en/`, for example `textured-crop.md`.
2. Add the Arabic version in `src/content/posts/ar/` **with the same file name**. The language button then links the two.
3. Start each file like this:

```md
---
title: The textured crop
description: One or two sentences shown on the home page and in Google.
date: 2027-01-05
cover: ./textured-crop.jpg
coverAlt: What the photo shows
---

Write the post here.
```

- The file name becomes the address: `/textured-crop/` and `/ar/textured-crop/`.
- `cover` is optional. Put the photo in the same folder as the post. Without one, the post gets a drawing.
- Add `draft: true` to keep a post off the site until it is ready.
- `art` picks the drawing when there is no photo: `fades`, `guards`, `growth`, `faces`, `taper`, `products`, `beard`, `types`, or `plain` (used when `art` is left out). The drawings are made by `npm run art`.
- Each post ends with "Say it at the chair": the request in both languages, written as a quote.

Save to the `main` branch and the site rebuilds by itself once hosting is connected.

## Week 1 drafts

The seven posts for the first week of daily publishing are in the posts folders, dated 23 to 29 December 2026 and marked `draft: true`. To publish one, remove its `draft` line in both languages and set its real date.

To see drafts in a private build, turn the "Coming soon" switch off for that build only and run `PREVIEW_DRAFTS=1 npm run build`.

## "Coming soon" switch

`site.config.mjs` holds one line: `export const comingSoon = true;`

- `true`: visitors see only the "Coming soon" page at `/` and `/ar/`. The posts are not published, the RSS feeds are empty, and search engines are told not to list the page.
- `false`: the blog is open, with the home page, every post and the RSS feeds.

Change the word, save to `main`, and the site rebuilds. The page itself is `src/components/ComingSoon.astro`. Its colours are at the top of that file's style block, and its words are the `soon…` lines and `crest` in `src/site.ts`.

## Change the fixed words

Headlines, buttons and the English/Arabic phrase list are all in `src/site.ts`. Colours are at the top of `src/styles/global.css`. The blog pages use the same black and gold as the "Coming soon" page.

## Run it on a computer

Needs Node 22.23.4 or newer.

```sh
npm install
npm run dev      # preview at http://localhost:4321
npm run build    # final site in dist/
```

## Put it online (GitHub Pages)

Already in place:

- `.github/workflows/deploy.yml` builds the site and publishes it every time `main` changes.
- In IONOS, the DNS settings for `newlookbusinessae.com` have this record:

| Type | Host name | Points to |
|---|---|---|
| CNAME | `blog` | `janmichael3x2.github.io` |

Leave every other record and the name servers alone: the main site and email use them.

Still to do once, in this repository's **Settings** on GitHub:

1. GitHub Pages on the free plan works only for a public repository. Either make this repository public (**General**, at the bottom) or move the account to a paid plan.
2. **Pages**: under "Build and deployment", set Source to **GitHub Actions**.
3. **Pages**: under "Custom domain", type `blog.newlookbusinessae.com` and save. The `public/CNAME` file does not do this by itself.
4. When GitHub has issued the certificate, tick **Enforce HTTPS**.

Then run the "Deploy blog to GitHub Pages" workflow again from the **Actions** tab, or save any change to `main`.
