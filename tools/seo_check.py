"""Check the search set-up of every built page.
usage: seo_check.py DIST CONTENT_DIR [--json OUT]
Reads the built HTML only; nothing is fetched."""
import sys, re, json, pathlib, collections
from html.parser import HTMLParser
try:
    import yaml
    front = lambda text: yaml.safe_load(text.split('---')[1])
except ImportError:   # no PyYAML here: read the keywords list by hand
    def front(text):
        head = text.split('---')[1]; kws = []
        m = re.search(r'^keywords:\s*\[(.*?)\]', head, re.M | re.S)
        if m: kws = [k.strip().strip('"\'') for k in m.group(1).split(',') if k.strip()]
        else:
            m = re.search(r'^keywords:\s*\n((?:\s+-\s.*\n?)+)', head, re.M)
            if m: kws = [l.split('-', 1)[1].strip().strip('"\'') for l in m.group(1).splitlines() if l.strip()]
        return {'keywords': kws}

DIST, CONTENT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
SITE = 'https://blog.newlookbusinessae.com'
LANGS = ['en', 'ar', 'hi', 'ur', 'ml', 'bn', 'tl', 'fa', 'ta', 'ne', 'ru', 'zh']
RTL = {'ar', 'ur', 'fa'}
T_MAX, D_MAX = 580, 920   # where a results page cuts a title (20px type) and a description (14px type)

def width(text):  # the same estimate as titleWidth() in src/site.ts
    import unicodedata
    w = 0
    for ch in text:
        o = ord(ch)
        if unicodedata.category(ch) in ('Mn', 'Cf'): w += 1.2
        elif 0x0400 <= o <= 0x04ff: w += 10.1
        elif 0x0600 <= o <= 0x06ff or 0xfb50 <= o <= 0xfeff: w += 8.3
        elif 0x0900 <= o <= 0x097f: w += 8.6
        elif 0x0980 <= o <= 0x09ff: w += 9.4
        elif 0x0b80 <= o <= 0x0d7f: w += 14.5
        elif o >= 0x2e80: w += 19.9
        elif ch == ' ': w += 10.7
        elif ch.isascii() and (ch.isupper() or ch.isdigit()): w += 11.4
        elif ch in "ilj.,:;|!'\"()[]": w += 7.4
        elif ch in 'mw': w += 12.2
        else: w += 8.8
    return w


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = ''; self.meta = {}; self.links = []; self.h = collections.defaultdict(list); self.imgs = []; self.a = []
        self.ld = []; self.html = {}; self._in = None; self._buf = ''; self._skip = 0; self._article = 0; self.body_text = []; self.body_links = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html': self.html = a
        if tag == 'meta':
            k = a.get('name') or a.get('property')
            if k: self.meta[k] = a.get('content', '')
        if tag == 'link': self.links.append(a)
        if tag == 'img': self.imgs.append(a)
        if tag == 'a':
            self.a.append(a.get('href', ''))
            if self._article: self.body_links.append(a.get('href', ''))
        if tag in ('title', 'h1', 'h2', 'h3'): self._in = tag; self._buf = ''
        if tag == 'script':
            if a.get('type') == 'application/ld+json': self._in = 'ld'; self._buf = ''
            else: self._skip += 1
        if tag == 'style': self._skip += 1
        if tag == 'div' and 'prose' in (a.get('class') or '').split(): self._article = 1
        elif self._article and tag == 'div': self._article += 1

    def handle_endtag(self, tag):
        if self._in == tag or (self._in == 'ld' and tag == 'script'):
            if self._in == 'title': self.title = self._buf.strip()
            elif self._in == 'ld': self.ld.append(self._buf)
            else: self.h[self._in].append(' '.join(self._buf.split()))
            self._in = None
        elif tag in ('script', 'style') and self._skip: self._skip -= 1
        if tag == 'div' and self._article: self._article -= 1

    def handle_data(self, d):
        if self._in: self._buf += d
        if not self._skip and self._in != 'ld' and self._article: self.body_text.append(d)


def url_of(path):
    rel = path.relative_to(DIST).as_posix()
    rel = rel[:-len('index.html')] if rel.endswith('index.html') else rel
    return f'{SITE}/{rel}'

pages = {}
for f in sorted(DIST.rglob('*.html')):
    if f.name == '404.html': continue
    p = Page(); p.feed(f.read_text(encoding='utf-8')); pages[url_of(f)] = (f, p)

problems = collections.defaultdict(list); notes = collections.defaultdict(list)
rows = []
def bad(kind, url, note=''): problems[kind].append((url.replace(SITE, ''), note))
def note(kind, url, text=''): notes[kind].append((url.replace(SITE, ''), text))

seen_title, seen_desc = collections.defaultdict(list), collections.defaultdict(list)
for url, (f, p) in pages.items():
    parts = url.replace(SITE + '/', '').strip('/').split('/')
    lang = parts[0] if parts[0] in LANGS else 'en'
    slug = parts[-1] if parts[-1] and parts[-1] not in LANGS else ''
    title = p.title.replace(' (preview)', '')
    desc = p.meta.get('description', '')
    seen_title[title].append(url); seen_desc[desc].append(url)
    if not title: bad('no title', url)
    elif width(title) > T_MAX: note('title runs past the cut-off (shown with ...)', url, f'{round(width(title))}px: {title}')
    elif width(title) < 200: bad('title short', url, title)
    if not desc: bad('no description', url)
    elif width(desc) * 0.7 > D_MAX: note('description runs past the cut-off (shown with ...)', url, f'{round(width(desc) * 0.7)}px')
    elif width(desc) * 0.7 < 380: bad('description short', url, desc)
    if slug and not any(len(h) > len(p.h['h1'][0]) * 0 and h for h in p.h['h1']): bad('h1 empty', url)
    if len(p.h['h1']) != 1: bad('h1 count', url, str(len(p.h['h1'])))
    canon = [l.get('href') for l in p.links if l.get('rel') == 'canonical']
    if canon != [url]: bad('canonical', url, str(canon))
    if p.html.get('lang', '').split('-')[0] != lang: bad('html lang', url, p.html.get('lang', ''))
    if (p.html.get('dir') == 'rtl') != (lang in RTL): bad('dir', url, str(p.html.get('dir')))
    if 'noindex' in p.meta.get('robots', ''): bad('noindex', url)
    alts = {l.get('hreflang'): l.get('href') for l in p.links if l.get('rel') == 'alternate' and l.get('hreflang')}
    if len(alts) != 13 or 'x-default' not in alts: bad('hreflang set', url, f'{len(alts)} of 13')
    for hl, target in alts.items():
        if target not in pages: bad('hreflang target missing', url, target)
        elif hl != 'x-default':
            back = {l.get('href') for l in pages[target][1].links if l.get('rel') == 'alternate'}
            if url not in back: bad('hreflang not returned', url, target)
    for k in ('og:title', 'og:description', 'og:url', 'og:image', 'og:type', 'og:locale', 'og:site_name', 'twitter:card'):
        if not p.meta.get(k): bad('missing ' + k, url)
    img = p.meta.get('og:image', '')
    if img and not (img.startswith(SITE) and (DIST / img.replace(SITE + '/', '')).exists()): bad('og:image file', url, img)
    if p.meta.get('og:url') and p.meta['og:url'] != url: bad('og:url', url, p.meta['og:url'])
    types = []
    for raw in p.ld:
        try:
            d = json.loads(raw)
        except Exception as e:
            bad('json-ld invalid', url, str(e)[:60]); continue
        for item in (d if isinstance(d, list) else d.get('@graph', [d])):
            types.append(item.get('@type'))
            if item.get('@type') == 'BlogPosting':
                for k in ('headline', 'image', 'datePublished', 'dateModified', 'author', 'publisher', 'inLanguage', 'mainEntityOfPage', 'description'):
                    if not item.get(k): bad('BlogPosting lacks ' + k, url)
                if len(item.get('headline', '')) > 110: bad('headline over 110', url)
    if slug and 'BlogPosting' not in types: bad('no BlogPosting', url, str(types))
    if slug and 'BreadcrumbList' not in types: bad('no BreadcrumbList', url, str(types))
    if not slug and 'Blog' not in types: bad('no Blog schema', url, str(types))
    for im in p.imgs:
        if 'alt' not in im: bad('img without alt', url, im.get('src', ''))
        if not (im.get('width') and im.get('height')): bad('img without size', url, im.get('src', ''))
    if slug and not any(im.get('alt') for im in p.imgs): bad('cover alt empty', url)
    for href in p.a:
        if href.startswith('/') and not href.startswith('//'):
            t = DIST / href.lstrip('/').split('#')[0].split('?')[0]
            if not (t.is_file() or (t / 'index.html').is_file()): bad('broken internal link', url, href)
    words = len(' '.join(p.body_text).split()) if lang != 'zh' else len(''.join(p.body_text)) // 2
    inner = [h for h in p.body_links if h.startswith('/')]
    rows.append(dict(url=url.replace(SITE, ''), lang=lang, slug=slug, title=title, desc=desc, tlen=len(title), dlen=len(desc), h1=p.h['h1'][:1], h2=p.h['h2'], words=words, links=len(inner)))

for t, us in seen_title.items():
    if len(us) > 1: bad('duplicate title', us[0], f'{len(us)} pages: {t}')
for d, us in seen_desc.items():
    if len(us) > 1: bad('duplicate description', us[0], f'{len(us)} pages')

place = collections.Counter(); misses = []
norm = lambda s: ' '.join(re.sub(r'[\u064b-\u0652\u0640]', '', s).lower().replace('\u2019', "'").split())
import os
data = CONTENT.parent.parent / 'data' / 'posts.json'
hidden = set() if os.environ.get('PREVIEW_DRAFTS') == '1' or not data.exists() else {s for s, m in json.loads(data.read_text(encoding='utf-8')).items() if m.get('draft')}
for md in sorted(CONTENT.glob('*/*.md')):
    lang, slug = md.parent.name, md.stem
    if slug in hidden: continue   # waiting posts are not on the site
    fm = front(md.read_text(encoding='utf-8'))
    kws = fm.get('keywords') or []
    if not kws: bad('no keywords', f'/{lang}/{slug}'); continue
    url = f'{SITE}/{slug}/' if lang == 'en' else f'{SITE}/{lang}/{slug}/'
    if url not in pages: bad('post not built', url); continue
    p = pages[url][1]
    main = norm(kws[0])
    body = norm(' '.join(p.body_text)); first = ' '.join(body.split()[:120]) if lang != 'zh' else body[:260]
    words = lambda s: set(re.findall(r'\w+', norm(s)))
    in_h1 = words(kws[0]) <= words(' '.join(p.h['h1']))
    place[(lang, 'h1 has every word')] += in_h1
    hit = dict(title=main in norm(p.title), description=main in norm(p.meta.get('description', '')),
               heading=any(main in norm(h) for h in p.h['h1'] + p.h['h2']), opening=main in first, body=main in body)
    for k, v in hit.items(): place[(lang, k)] += v
    if lang in ('en', 'ar'): misses.append((lang, slug, kws, [k for k, v in hit.items() if not v]))

print(f'pages checked: {len(pages)}')
print('PROBLEMS:' if problems else 'PROBLEMS: none')
for kind, items in sorted(problems.items(), key=lambda kv: -len(kv[1])):
    print(f'  {kind}: {len(items)}')
    for u, n in items[:4]: print(f'      {u}  {n}')
print('NOTES (not errors):' if notes else 'NOTES: none')
for kind, items in sorted(notes.items(), key=lambda kv: -len(kv[1])):
    by = collections.Counter((u.strip('/').split('/')[0] if u.strip('/').split('/')[0] in LANGS else 'en') for u, n in items)
    print(f'  {kind}: {len(items)}  ' + ', '.join(f'{k} {v}' for k, v in by.most_common()))
print('\nENGLISH PAGES (title chars, description chars, body words, links to other pages in the body):')
for r in rows:
    if r['lang'] == 'en': print(f"  {r['tlen']:>3} {r['dlen']:>4} {r['words']:>5} {r['links']:>2}  {r['url']:<30} {r['title']}")
print('\nBY LANGUAGE (posts): title chars min-max | description chars min-max | body words min-max')
for l in LANGS:
    rs = [r for r in rows if r['lang'] == l and r['slug']]
    if rs: print(f"  {l}: {min(r['tlen'] for r in rs)}-{max(r['tlen'] for r in rs)} | {min(r['dlen'] for r in rs)}-{max(r['dlen'] for r in rs)} | {min(r['words'] for r in rs)}-{max(r['words'] for r in rs)}")
print('\nMAIN KEYWORD PLACEMENT (posts out of 10 where the first keyword appears word for word):')
for l in LANGS:
    print(f"  {l}: " + ', '.join(f"{k} {place[(l, k)]}" for k in ('title', 'description', 'heading', 'opening', 'body', 'h1 has every word')))
print('\nENGLISH AND ARABIC: main keyword, and where it is missing')
for lang, slug, kws, miss in misses: print(f'  {lang} {slug}: {kws} -> missing in {miss or "nothing"}')
if '--json' in sys.argv:
    pathlib.Path(sys.argv[sys.argv.index('--json') + 1]).write_text(json.dumps(dict(rows=rows, problems={k: v for k, v in problems.items()}), ensure_ascii=False, indent=1))
sys.exit(1 if problems else 0)
