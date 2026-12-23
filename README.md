# New Look Business blog

The blog of New Look 1973 Gents Salon, Dubai. Its name on the page is **New Look Business** (`blogName` in `src/site.ts`, `siteTitle` in `src/i18n/text/*.json`).

A blog about men's haircuts, hairstyles and barbering in 12 languages.
Built with [Astro](https://astro.build). Every page is plain HTML, so it is fast and has no server or database to maintain.

- English: `/`. Every other language: `/<code>/`
- Languages: `en` English, `ar` Arabic, `hi` Hindi, `ur` Urdu, `ml` Malayalam, `bn` Bengali, `tl` Filipino, `fa` Persian, `ta` Tamil, `ne` Nepali, `ru` Russian, `zh` Chinese. The list is in `src/i18n/langs.ts`.
- Address: `https://blog.newlookbusinessae.com` (set in `astro.config.mjs`)
- Look: a magazine layout on black, with white type and gold accents (`src/styles/global.css`).

## Write a new post

1. Add one line for the post in `src/data/posts.json`. This is what every language shares:

```json
"textured-crop": { "date": "2027-01-05", "art": "plain", "section": "cut", "photo": "textured-crop", "draft": true }
```

2. Add a file with the same name in each language folder: `src/content/posts/en/textured-crop.md`, `src/content/posts/ar/textured-crop.md`, and so on. A language shows the post once its file is there.
3. Start each file like this, written in that file's language:

```md
---
title: "The headline readers see"
seoTitle: "The title Google shows, led by the main search phrase"
description: "One or two sentences under the headline and in Google, with the main search phrase in them."
keywords:
  - "main search phrase"
  - "second search phrase"
coverAlt: "What the cover photo shows"
---

Write the post here.
```

- The file name becomes the address: `/textured-crop/`, `/ar/textured-crop/`, `/hi/textured-crop/`.
- `section` is one of `face`, `cut`, `styling`, `life`, `beard`, `care`, `chair`.
- `art` picks the drawing: `fades`, `guards`, `growth`, `faces`, `taper`, `products`, `beard`, `types`, or `plain`. The drawings are made by `npm run art`.
- `photo` names an entry in `src/data/photos.json`: `{ "file": "/photos/name.jpg", "thumb": "/photos/name-640.jpg", "width": 1600, "height": 900 }`, with the files in `public/photos/`. While an entry is `null` the drawing is the cover. For a stock photo add `"by"`, `"source"` and `"url"`, and the credit line shows under the picture.
- The ten covers now in `public/photos/` are illustrations drawn by `tools/paint.py` (no photographs, no outside files). To draw a cover for a new post, add a scene to `scene()` in that file and run `pip install cairocffi opencv-python-headless numpy`, then `python3 tools/paint.py public/photos <name>`. It writes `<name>.jpg` (1600×900) and `<name>-640.jpg`.
- `draft: true` keeps a post off the site until it is ready. Remove it, and set the real date, to publish.
- Links to other posts are written with the language in front, for example `/hi/taper-vs-fade/` (English: `/taper-vs-fade/`).
- Each post ends with "Say it at the chair": the request in the post's language and, under it, in English (Arabic on the English pages).

Save to the `main` branch and the site rebuilds by itself once hosting is connected.

## Search engines

Every page carries its own search title and description, a link to the same page in each other language (`hreflang`), article data for Google (`BlogPosting` and breadcrumbs), share-preview tags, and a place in the sitemap. They are built from the post's header lines, so writing those lines well is the whole job:

- Put the main search phrase first in `seoTitle`, and once in `description` and in the opening lines of the post.
- Use the other `keywords` in the section headings where they fit naturally.
- `coverAlt` describes the photo in the page's language.

## Drafts

The blog opened on 23 December 2026 with post No. 1. Posts 2 to 10 are written and wait in `src/data/posts.json` with `"draft": true` and the date each one is due, one a day from 24 December 2026. To publish one, remove its `draft` mark (and correct its date if the day has moved), then push to `main`: the deploy workflow rebuilds the site.

To see drafts in a private build, turn the "Coming soon" switch off for that build only and run `PREVIEW_DRAFTS=1 npm run build`.

## "Coming soon" switch

`site.config.mjs` holds one line: `export const comingSoon = true;`

- `true`: visitors see only the "Coming soon" page at `/` and `/ar/` (it exists in English and Arabic only). The posts are not published, the RSS feeds are empty, and search engines are told not to list the page.
- `false`: the blog is open, with the home page, every post and the RSS feeds.

Change the word, save to `main`, and the site rebuilds. The page itself is `src/components/ComingSoon.astro`. Its colours are at the top of that file's style block, and its words are the `soon…` lines in `src/i18n/text/en.json` and `ar.json`, and `crest` in `src/site.ts`.

## Change the fixed words

Headlines, buttons, section names, drawing labels and the phrase list are in `src/i18n/text/`, one file per language. A word missing from a language's file is shown in English. Colours and each script's fonts are at the top of `src/styles/global.css`.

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
