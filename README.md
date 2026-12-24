# New Look Business blog

The blog of New Look 1973 Gents Salon, Dubai. Its name on the page is **New Look Business** (`blogName` in `src/site.ts`, `siteTitle` in `src/i18n/text/*.json`). The name search results show for the whole blog is **New Look Business Blog** (`searchName` in `src/site.ts`); the English front page opens its title and its first sentence with it (`siteTitle` and `intro` in `src/i18n/text/en.json`), so a search for that name finds the blog.

A blog about men's haircuts, hairstyles and barbering in 12 languages.
Built with [Astro](https://astro.build). Every page is plain HTML, so it is fast and has no server or database to maintain.

- English: `/`. Every other language: `/<code>/`
- Languages: `en` English, `ar` Arabic, `hi` Hindi, `ur` Urdu, `ml` Malayalam, `bn` Bengali, `tl` Filipino, `fa` Persian, `ta` Tamil, `ne` Nepali, `ru` Russian, `zh` Chinese. The list is in `src/i18n/langs.ts`.
- Address: `https://blog.newlookbusinessae.com` (set in `astro.config.mjs`)
- Look: the look of the main website, newlookbusinessae.com: its header and menu, black and white colours, cards, buttons and footer (`src/styles/global.css`). The header and footer follow the website by themselves: see "The website's menu and footer" below. The header shows the full menu from 1160px wide and a menu button below that. The earlier magazine look (black, white and gold) is kept on the branch `edit-2-live`.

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
- `photo` names an entry in `src/data/photos.json`: `{ "file": "/photos/name.jpg", "mid": "/photos/name-960.jpg", "thumb": "/photos/name-640.jpg", "width": 1600, "height": 900 }`, with the three files in `public/photos/`. While an entry is `null` the drawing is the cover.
- Covers are illustrations drawn by `tools/paint.py` (no photographs, no outside files). For a new post: `pip install cairocffi opencv-python-headless numpy pillow`, then `python3 tools/paint.py public/photos <post-name> --like <scene> --seed 7`. It redraws one of the ten scenes (`fade`, `taper`, `beard`, `hair-type`, `face-shape`, `confidence`, `briefing`, `how-often`, `clippers`, `products`) with other lights, skin, hair colour and fade height, and writes the three sizes. Look at the picture before using it; change the seed if it looks wrong. Never add hands or close-up faces.
- `"draft": true` keeps a post off the site until its day. `python3 tools/publish_next.py` publishes the next waiting post.
- Links to other posts are written with the language in front, for example `/hi/taper-vs-fade/` (English: `/taper-vs-fade/`).
- Each post ends with "Say it at the chair": the request in the post's language and, under it, in English (Arabic on the English pages).

Save to the `main` branch and the site rebuilds by itself.

## Search engines

Every page carries its own search title and description, a link to the same page in each other language (`hreflang`), article data for Google (`BlogPosting` and breadcrumbs), share-preview tags, and a place in the sitemap. They are built from the post's header lines, so writing those lines well is the whole job:

- Put the main search phrase first in `seoTitle`, and once in `description` and in the opening lines of the post.
- Use the other `keywords` in the section headings where they fit naturally.
- `coverAlt` describes the photo in the page's language.

## Waiting posts

The blog opened on 23 December 2026 with post No. 1. Written posts wait in `src/data/posts.json` with `"draft": true`, in the order they will go out. `PLAN.md` lists what to write after them.

**Cover story.** The home page's cover story is the post named by `coverStory` in `site.config.mjs` (now `find-your-face-shape`, which Kai chose on 23 December 2026 and which went out that day as No. 2). It stays at the top while each day's new post appears under it. The daily run does not change it. To make the newest post the cover story again, set `coverStory` to `''`.

To see waiting posts in a private build, run `PREVIEW_DRAFTS=1 npm run build`.

## Daily run

The scheduled task "Daily blog post" follows these steps twice a day, at 7:46 and 11:46 Dubai time. The second run is a safety net: it changes nothing when the first one has published. Nobody is asked anything.

1. **See where things stand:** `python3 tools/publish_next.py --check`
   - "already out today": do the health check below, log it, and stop.
   - "no post is waiting": write one first (step 5), then go on.
2. **Publish:** `python3 tools/publish_next.py`. It dates the next waiting post today, removes its draft mark, and prints the post's name on the last line.
3. **Build and check:** `npm ci && npm run build && python3 tools/seo_check.py dist src/content/posts`. The check must say `PROBLEMS: none`. If it does not, fix the cause in the post's own files when it is simple. If it is not, undo with `git checkout .`, log the failure and stop: never push a broken site.
4. **Put it online:** commit as `Publish No. N: <English headline>` and `git push origin main`. GitHub then rebuilds the site (workflow "Publish the blog") and serves it within about three minutes.
5. **Keep three posts waiting:** when fewer than three are waiting, write new ones from the queue in `PLAN.md`, as "Write a new post" above describes: 12 language files, a line in `src/data/posts.json` with `"draft": true` after the other waiting posts, and a cover with its line in `src/data/photos.json`. Build and check again, then commit as `Add waiting post: <name>` and push.
6. **Confirm:** wait three minutes, then run `gh api "repos/JanMichael3x2/Blog-/actions/runs?per_page=4" --jq '.workflow_runs[] | [.name, .head_branch, .status, .conclusion] | @tsv'`. The newest "Publish the blog" (main) and "pages build and deployment" (gh-pages) must both say `completed success`. If one is still running, wait two minutes and look again, three times at most. The blog's own address cannot be opened from the run's tools, so this is the proof.
7. **Log:** `python3 tools/runlog.py "OK published No. N <name>; waiting W"`. The log is the file `runs.md` on the `run-log` branch.
8. **Tell Kai** in two or three plain sentences what went live, with the link `https://blog.newlookbusinessae.com/<name>/`.

**Health check** (for a run that finds today's post already out): `npm ci && npm run build && python3 tools/seo_check.py dist src/content/posts && git push --dry-run origin main`, then `python3 tools/runlog.py "OK already out today; build, check and push access fine; waiting W"`.

**When something fails:** log a line that starts with `FAILED` and says what failed, and tell Kai in plain words what failed and what he can do.

## Weekly search check

Two things run every Sunday, so that the blog follows what people really type into Google and a broken search set-up is noticed within a week.

**1. The workflow "Search watch" on GitHub, at 05:17 Dubai time** (`.github/workflows/search-watch.yml`). It runs `python3 tools/search_watch.py` on GitHub's computers, which can read the open internet. The tool:

- asks Google's search box what people in the UAE type after each line of `search/seeds.json`, in English and Arabic: new haircuts and hairstyles, fades, beards, the questions men ask, barbers in Dubai, and the name New Look. Google gives no numbers with these phrases, only an order: the first is the one typed most. To watch another style or question, add a line to `search/seeds.json`;
- opens the main website and the blog as a visitor would and checks what they tell Google: the title, the description, the hidden business details, whether search engines are let in, and whether every published post is online.

It saves the results on the branch `search-data` and never on `main`: `report.md` in plain words, `report.json` with the same facts, and `terms.json`, which remembers every phrase and the day it first appeared. It changes no site and needs no password. To run it by hand: Actions > Search watch > Run workflow. On a computer: `python3 tools/search_watch.py some-folder`.

**2. The scheduled task "Weekly search check", at 14:16 Dubai time,** follows these steps. Nobody is asked anything.

1. **Read the week's results:** `git fetch origin search-data`, then `git show origin/search-data:report.md`. If the branch is missing, or the date in the report's first line is more than 8 days old, the workflow did not run: log `FAILED weekly search check: no fresh search report`, tell Kai, and stop.
2. **Deal with "Needs attention" and "Changed since the last run".**
   - A problem with the blog that the files here can fix (a post missing from the site, a lost title, the "Coming soon" switch): fix it and save it as step 5 says. A post published less than an hour before the report was made is not a problem: the site was still rebuilding.
   - Anything about the main website cannot be fixed from here. Put it first in the message to Kai: one plain sentence on what is wrong and what he should ask for.
   - A change that was made on purpose is fine. Tell Kai only when the main website's title or hidden details lost the words that say what the business is: gents salon, barber, Dubai.
3. **Steer the queue in `PLAN.md`.** Compare "People looking for a style" and "Questions men ask" in the report with the posts in `src/data/posts.json` and with the lines of the queue.
   - Fill in the "Search phrase" of a queue line that has none, when the report has a phrase for that topic.
   - Add at most three new lines a week, each for a style or a question that people type and that no post and no queue line covers yet. A phrase counts when Google offers it in the first three places after a line of `search/seeds.json`, or when it stands under "New this week". Give each new line a theme, an English and an Arabic working title, and the phrase.
   - Leave out: names of celebrities and brands, other cities and countries, cuts for children and for women, medical questions, and anything whose facts cannot be checked (`PLAN.md`, rules 1 to 3).
   - Put the new lines under the last line that has a date under "Added" and no post yet, so that the lines of an earlier week are written first. When no such line is left, put them above the first line that has no post yet. Write today's date under "Added" in each new line. Then number the "No." column again: the first line that has no post yet gets the number of posts in `src/data/posts.json` plus one.
4. **Tune at most two posts that are already out.** Only a post that has been out for 28 days or more and has not been tuned in the last 90 days. Only when Google's search box does not offer the phrase its English `seoTitle` starts with (the phrase is not in `terms.json` on the `search-data` branch) while it does offer another phrase for the same topic. Then change `seoTitle`, `description` and the first of the `keywords` in the English file, and in the Arabic file when the report has an Arabic phrase for the topic. Never change a post's file name: it is the post's address. Note the post and the date under "Tuned posts" at the end of `PLAN.md`.
5. **Save:** `npm ci && npm run build && python3 tools/seo_check.py dist src/content/posts` must say `PROBLEMS: none`. If it does not and the fix is not simple, undo with `git checkout .`, log the failure and stop. Then `git pull --rebase origin main`, commit as `Weekly search check: <what changed>`, `git push origin main`, and confirm the two builds as in "Daily run" step 6. When nothing changed, push nothing.
6. **Log:** `python3 tools/runlog.py "OK weekly search check: queue +N, tuned M, needs Kai P"`.
7. **Tell Kai** in three or four short plain sentences: first anything he must do; then the two or three styles people typed most, or newly, this week; then what was added to the queue or tuned. When nothing needs him, say so.

The weekly task never publishes a post (the daily run does that), and never changes the main website, the Google Maps listing or any setting.

## The website's menu and footer

The blog's header and footer are the main website's. The website keeps part of them in its database and part in its code, so the blog follows them in two ways.

- **By itself:** the names in the menu, the company text, the phone, email and address, and the switches that show or hide menu items. `tools/sync_website.py` reads them from the website, the same public values a visitor's browser reads, and saves them in `src/data/website.json`. The publish step on GitHub runs it before every build, so a change made on the website is on the blog at the next day's post at the latest. To have it sooner, run the workflow "Publish the blog" by hand on GitHub (Actions > Publish the blog > Run workflow).
- **By hand:** which pages the menu and footer hold and in what order, the Services and Industries lists, and the small links at the bottom. These are written in the website's code and again in `src/website.ts`. When the two stop agreeing, the tool prints a line that starts with `NOTE:` and names the difference; then change `src/website.ts`.

The tool never stops a build. When the website cannot be read, it says so and the saved copy in `src/data/website.json` is used. Run it on a computer with `python3 tools/sync_website.py` (add `--check` to see the differences without saving); commit `src/data/website.json` when it changes, so the saved copy stays close to the website. It needs no password: it uses only what the website already hands to every visitor.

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

## How it is online (GitHub Pages)

- `.github/workflows/deploy.yml` builds the site every time `main` changes and puts the result on the `gh-pages` branch. Before it builds, it refreshes the website's menu and footer (`tools/sync_website.py`, see above).
- In this repository's **Settings > Pages**, the source is **Deploy from a branch: gh-pages / (root)**, the custom domain is `blog.newlookbusinessae.com` (read from `public/CNAME`), and **Enforce HTTPS** is on. `public/.nojekyll` keeps the `_astro` folder in the published site.
- The repository is public, because GitHub's free plan publishes sites from public repositories only.
- Three branches are written by machines and are not edited by hand: `gh-pages` (the built site), `run-log` (what each run did) and `search-data` (the weekly search report).
- In IONOS, the DNS settings for `newlookbusinessae.com` have this record:

| Type | Host name | Points to |
|---|---|---|
| CNAME | `blog` | `janmichael3x2.github.io` |

Leave every other record and the name servers alone: the main site and email use them.
