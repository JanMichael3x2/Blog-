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

Save to the `main` branch and the site rebuilds by itself once hosting is connected.

## Change the fixed words

Headlines, buttons and the English/Arabic phrase list are all in `src/site.ts`. Colours are at the top of `src/styles/global.css`.

## Run it on a computer

Needs Node 22.23.4 or newer.

```sh
npm install
npm run dev      # preview at http://localhost:4321
npm run build    # final site in dist/
```

## Put it online (Cloudflare Pages)

1. In Cloudflare: **Workers & Pages**, create a Pages project, connect GitHub and pick this repository.
2. Build command `npm run build`, output folder `dist`.
3. After the first deploy, open **Custom domains** in the project and add `blog.newlookbusinessae.com`.
4. In IONOS, in the DNS settings for `newlookbusinessae.com`, add one record:

| Type | Host name | Points to |
|---|---|---|
| CNAME | `blog` | `<project-name>.pages.dev` |

Do step 3 before step 4. Leave every other record and the name servers alone: the main site and email use them.
