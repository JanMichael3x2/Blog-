"""Search watch: what people type into Google about men's hair, and what our pages tell Google.
usage: search_watch.py OUT_DIR [--no-search] [--no-pages]

Run once a week by the workflow "Search watch" on GitHub (.github/workflows/search-watch.yml), where the
open internet can be read. It does two things and saves the result in OUT_DIR, which the workflow keeps on
the search-data branch:

1. It asks Google's search box (the list that drops down while someone types) what people in the UAE type
   after each line of search/seeds.json. Google gives no numbers with these, only an order: the first
   phrase is the one typed most. terms.json remembers every phrase and the day it first appeared, so a
   phrase that is new this week stands out.
2. It opens the main website and the blog the way a visitor's browser does and checks what they tell
   Google: the title, the description, the hidden business details, whether search engines are let in,
   and whether every published post is online.

It writes report.md (plain words), report.json (the same, for the weekly task) and terms.json (the memory).
It needs no password and saves nothing to main. It never stops the workflow over what it finds: a part
that could not be read is named in the report, and the phrases from earlier weeks are kept."""
import sys, re, json, time, pathlib, datetime, hashlib, urllib.request, urllib.parse, urllib.error
from html import unescape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SEEDS = ROOT / 'search' / 'seeds.json'
POSTS = ROOT / 'src' / 'data' / 'posts.json'
WEBSITE, BLOG = 'https://newlookbusinessae.com', 'https://blog.newlookbusinessae.com'
TODAY = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).date()   # Dubai has no summer time
VISITOR = 'Mozilla/5.0 (compatible; search-watch)'
SEARCH_BOX = 'Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0'
SALON_KINDS = {'BarberShop', 'HairSalon', 'LocalBusiness'}
GROUP_TITLES = {'styles': 'People looking for a style', 'questions': 'Questions men ask',
                'local': 'People looking for a barber in Dubai', 'name': 'Around the name New Look'}


def fetch(url, agent=VISITOR):
    """(answer code, text). Code 0, with the reason as the text, when nothing answered."""
    try:
        request = urllib.request.Request(url, headers={'User-Agent': agent, 'Accept-Language': 'en'})
        with urllib.request.urlopen(request, timeout=25) as answer:
            raw = answer.read(4_000_000)
            return answer.status, raw.decode(answer.headers.get_content_charset() or 'utf-8', 'replace')
    except urllib.error.HTTPError as error:
        return error.code, ''
    except Exception as error:   # no connection, a timeout, a bad certificate
        return 0, f'{type(error).__name__}: {error}'[:120]


def load(path, empty):
    try: return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError): return empty


# ---------- 1. What people type ----------

def searches(seeds):
    """Every search to try, as (group, language, seed line, what to type)."""
    years = [str(TODAY.year)] + ([str(TODAY.year + 1)] if TODAY.month >= 10 else [])
    for group, part in seeds['groups'].items():
        for lang in ('en', 'ar'):
            forms = part.get('ask', ['{q}']) if lang == 'en' else ['{q}', '{q} ']   # the English joining words suit English only
            for line in part.get(lang, []):
                for seed in ([line.replace('{year}', y) for y in years] if '{year}' in line else [line]):
                    for form in forms:
                        yield group, lang, seed, form.replace('{q}', seed)


def suggestions(typed, lang, country):
    """What Google's search box offers after `typed`, in its order. None when it did not answer."""
    query = urllib.parse.urlencode({'client': 'firefox', 'hl': lang, 'gl': country, 'ie': 'utf-8', 'oe': 'utf-8', 'q': typed})
    code, text = fetch('https://suggestqueries.google.com/complete/search?' + query, SEARCH_BOX)
    if code != 200: return None
    try: offered = json.loads(text)[1]
    except (ValueError, IndexError, KeyError, TypeError): return None
    if not isinstance(offered, list): return None
    return [' '.join(s.lower().split()) for s in offered if isinstance(s, str) and s.strip()]


def collect(seeds, memory):
    """Ask every search and fold the answers into the memory. Returns what was offered now, and the counts."""
    now, asked, answered = {}, 0, 0          # now: group -> seed -> phrases in Google's order
    best = {}                                # 'lang|phrase' -> (place in the list, group, seed)
    for group, lang, seed, typed in searches(seeds):
        asked += 1
        offered = suggestions(typed, lang, seeds.get('country', 'ae'))
        time.sleep(0.6)
        if offered is None: continue
        answered += 1
        listed = now.setdefault(group, {}).setdefault(seed, [])
        for place, phrase in enumerate(offered, 1):
            if phrase not in listed: listed.append(phrase)
            key = f'{lang}|{phrase}'
            if key not in best or place < best[key][0]: best[key] = (place, group, seed)
    today = TODAY.isoformat()
    for key, (place, group, seed) in best.items():
        term = memory['terms'].setdefault(key, {'group': group, 'seed': seed, 'first': today, 'seen': 0})
        if term.get('last') != today: term['seen'] += 1      # a second run on one day counts once
        term['last'], term['place'] = today, place
    if answered and today not in memory['runs']: memory['runs'].append(today)
    return now, asked, answered


# ---------- 2. What our pages tell Google ----------

def kinds(node):
    """Every @type named anywhere in a page's hidden details."""
    if isinstance(node, list):
        for item in node: yield from kinds(item)
    elif isinstance(node, dict):
        kind = node.get('@type')
        for k in (kind if isinstance(kind, list) else [kind]):
            if isinstance(k, str): yield k
        for value in node.values(): yield from kinds(value)


def every_dict(node):
    if isinstance(node, list):
        for item in node: yield from every_dict(item)
    elif isinstance(node, dict):
        yield node
        for value in node.values(): yield from every_dict(value)


def read_head(html):
    """What a page tells a search engine, and its hidden details as data."""
    head = html.split('</head>')[0]
    meta = {}
    for tag in re.findall(r'<meta\b[^>]*>', head, re.I):
        attrs = {k.lower(): unescape(v) for k, _, v in re.findall(r'([\w:-]+)\s*=\s*(["\'])(.*?)\2', tag, re.S)}
        name = (attrs.get('name') or attrs.get('property') or '').lower()
        if name and 'content' in attrs: meta.setdefault(name, attrs['content'].strip())
    title = re.search(r'<title[^>]*>(.*?)</title>', head, re.S | re.I)
    canonical = re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*>', head, re.I)
    blocks, unreadable = [], 0
    for raw in re.findall(r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', html, re.S | re.I):
        try: blocks.append(json.loads(raw))
        except ValueError: unreadable += 1
    facts = {
        'title': unescape(title.group(1)).strip() if title else '',
        'description': meta.get('description', ''),
        'keywords': meta.get('keywords', ''),
        'robots': meta.get('robots', ''),
        'canonical': (re.search(r'href=["\'](.*?)["\']', canonical.group(0)) or [None, ''])[1] if canonical else '',
        'languages': len(re.findall(r'hreflang=', head)),
        'details': sorted(set(kinds(blocks))),
        'details_unreadable': unreadable,
        'details_mark': hashlib.sha256(json.dumps(blocks, sort_keys=True, ensure_ascii=False).encode('utf-8')).hexdigest()[:12],
    }
    return facts, blocks


def shut_out(robots):
    """True when robots.txt tells every search engine to stay out of the whole site."""
    agents, in_rules, shut = [], False, False
    for line in robots.splitlines():
        line = line.split('#')[0].strip()
        if ':' not in line: continue
        key, value = (part.strip() for part in line.split(':', 1))
        key = key.lower()
        if key == 'user-agent':
            if in_rules: agents, in_rules = [], False
            agents.append(value)
        elif key in ('allow', 'disallow'):
            in_rules = True
            if key == 'disallow' and value == '/' and '*' in agents: shut = True
    return shut


def check_website(problems):
    code, html = fetch(WEBSITE + '/')
    if code != 200:
        problems.append(f'The main website did not open (answer: {code or html}).')
        return {'answer': code}
    facts, blocks = read_head(html)
    facts['answer'] = code
    if 'noindex' in facts['robots'].lower():
        problems.append('The main website tells search engines not to list it (its page says "noindex").')
    if len(facts['title']) < 15:
        problems.append(f'The main website has no proper search title (it reads "{facts["title"]}").')
    if len(facts['description']) < 50:
        problems.append('The main website has no proper search description.')
    salon = [d for d in every_dict(blocks) if SALON_KINDS & set(d['@type'] if isinstance(d.get('@type'), list) else [d.get('@type')])]
    if facts['details_unreadable'] or not blocks:
        problems.append("The main website's hidden business details are missing or cannot be read.")
    elif not salon:
        problems.append("The main website's hidden business details no longer say that it is a barber shop or hair salon.")
    else:
        address = salon[0].get('address')
        missing = [name for name, there in (('phone', salon[0].get('telephone')),
                                            ('street address', isinstance(address, dict) and address.get('streetAddress')),
                                            ('opening hours', salon[0].get('openingHoursSpecification'))) if not there]
        if missing: problems.append("The main website's hidden business details have lost: " + ', '.join(missing) + '.')
    if 'newlookbusiness.ae' in html:
        problems.append('The main website names newlookbusiness.ae again, an address that does not exist.')
    code, robots = fetch(WEBSITE + '/robots.txt')
    if code == 200 and shut_out(robots):
        problems.append("The main website's robots.txt file tells every search engine to stay out.")
    facts['sitemap'] = fetch(WEBSITE + '/sitemap.xml')[0] == 200
    return facts


def check_blog(problems):
    code, html = fetch(BLOG + '/')
    if code != 200:
        problems.append(f'The blog did not open (answer: {code or html}).')
        return {'answer': code}
    facts, _ = read_head(html)
    facts['answer'] = code
    if 'noindex' in facts['robots'].lower():
        problems.append('The blog tells search engines not to list it. Its "Coming soon" switch may be on (site.config.mjs).')
    if 'New Look Business' not in facts['title']:
        problems.append(f'The blog\'s front page title has lost the name New Look Business (it reads "{facts["title"]}").')
    listed = []
    code, index = fetch(BLOG + '/sitemap-index.xml')
    if code == 200:
        for part in re.findall(r'<loc>(.*?)</loc>', index):
            code, body = fetch(unescape(part))
            if code == 200: listed += [unescape(u) for u in re.findall(r'<loc>(.*?)</loc>', body)]
    facts['pages_listed'] = len(listed)
    if not listed:
        problems.append("The blog's list of pages for Google (its sitemap) could not be read or is empty.")
    posts = load(POSTS, {})
    out = [slug for slug, post in posts.items() if not post.get('draft') and post.get('date', '') <= TODAY.isoformat()]
    wrong = []
    for slug in out:
        address = f'{BLOG}/{slug}/'
        code, page = fetch(address)
        if code != 200: wrong.append(f'{slug} (did not open, answer {code or "none"})')
        elif listed and address not in listed: wrong.append(f'{slug} (online, but missing from the sitemap)')
        elif 'noindex' in read_head(page)[0]['robots'].lower(): wrong.append(f'{slug} (hidden from search engines)')
        time.sleep(0.2)
    facts['posts_out'] = len(out)
    if wrong: problems.append('Published posts that are not properly online: ' + '; '.join(wrong) + '.')
    return facts


WATCHED = [('website', 'title', "The main website's search title"), ('website', 'description', "The main website's search description"),
           ('website', 'keywords', "The main website's keywords line"), ('website', 'details', "The kind of business in the main website's hidden details"),
           ('blog', 'title', "The blog's front page title"), ('blog', 'description', "The blog's front page description")]


def changes_since(before, pages):
    found = []
    for site, fact, name in WATCHED:
        old, new = before.get(site, {}).get(fact), pages.get(site, {}).get(fact)
        if old is not None and new is not None and old != new:
            show = lambda v: ', '.join(v) if isinstance(v, list) else str(v)
            found.append(f'{name} changed. Before: "{show(old)}". Now: "{show(new)}".')
    old, new = before.get('website', {}).get('details_mark'), pages.get('website', {}).get('details_mark')
    if old and new and old != new: found.append("The main website's hidden business details were edited.")
    return found


# ---------- The report ----------

def write_report(out, report, now, memory):
    today = TODAY.isoformat()
    lines = [f'# Search watch, {today}', '',
             "What people in the UAE type into Google about men's hair, beards and barbers, and what the main website and the blog",
             'tell Google. Made by `tools/search_watch.py`. Google gives no numbers with these phrases, only an order: the first',
             'phrase after each line is the one typed most.', '']
    lines += ['## Needs attention', ''] + ([f'- {p}' for p in report['problems']] or ['Nothing. Every check passed.']) + ['']
    lines += ['## Changed since the last run', ''] + ([f'- {c}' for c in report['changes']] or ['Nothing.']) + ['']
    search = report['search']
    if not search['asked']:
        lines += ['## What people type', '', 'Not asked in this run.', '']
    elif not search['answered']:
        lines += ['## What people type', '', "Google's search box did not answer in this run. The phrases from earlier runs are kept in `terms.json`.", '']
    else:
        lines += ['## New this week', '']
        if report['first_run']:
            lines += ['This is the first run, so every phrase is new. From the next run on, this part lists only the phrases that were not there before.', '']
        elif not report['new']:
            lines += ['No new phrase this week.', '']
        else:
            for group, title in GROUP_TITLES.items():
                fresh = [t for t in report['new'] if t['group'] == group]
                if fresh: lines += [f'**{title}:** ' + '; '.join(f'{t["phrase"]} (after "{t["seed"]}")' for t in fresh), '']
        for group, title in GROUP_TITLES.items():
            if group not in now: continue
            lines += [f'## {title}', '']
            for seed, phrases in now[group].items():
                lines.append(f'- **{seed}:** ' + ('; '.join(phrases) or 'nothing offered'))
            lines.append('')
        lines += [f'Asked {search["asked"]} searches; Google answered {search["answered"]}. Runs so far: {len(memory["runs"])}.', '']
    lines += ['## What the pages told Google', '']
    for site, name in (('website', 'Main website'), ('blog', 'Blog')):
        page = report['pages'].get(site)
        if page is None: lines.append(f'- **{name}:** not read in this run.'); continue
        if page.get('answer') != 200: lines.append(f'- **{name}:** did not open.'); continue
        extra = (f'; sitemap: {"yes" if page.get("sitemap") else "none"}' if site == 'website'
                 else f'; pages in the sitemap: {page.get("pages_listed")}; posts out: {page.get("posts_out")}')
        lines.append(f'- **{name}:** title "{page["title"]}"; description {len(page["description"])} characters; '
                     f'hidden details: {", ".join(page["details"]) or "none"}{extra}')
    (out / 'report.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    (out / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    (out / 'terms.json').write_text(json.dumps(memory, ensure_ascii=False, indent=0, sort_keys=True) + '\n', encoding='utf-8')


def main():
    args = sys.argv[1:]
    out = pathlib.Path(next((a for a in args if not a.startswith('--')), 'search-data'))
    out.mkdir(parents=True, exist_ok=True)
    memory = load(out / 'terms.json', {'runs': [], 'terms': {}})
    before = load(out / 'report.json', {}).get('pages', {})
    today = TODAY.isoformat()
    first_run = not [day for day in memory['runs'] if day != today]

    now, asked, answered = ({}, 0, 0) if '--no-search' in args else collect(load(SEEDS, {'groups': {}}), memory)
    problems = []
    if '--no-pages' in args: pages = before
    else: pages = {'website': check_website(problems), 'blog': check_blog(problems)}
    if asked and not answered: problems.append("Google's search box did not answer, so this week has no new list of phrases.")

    new = [] if first_run else sorted(
        ({'lang': key.split('|', 1)[0], 'phrase': key.split('|', 1)[1], 'group': t['group'], 'seed': t['seed'], 'place': t['place']}
         for key, t in memory['terms'].items() if t['first'] == today), key=lambda t: (t['group'], t['seed'], t['place']))
    report = {'made': today, 'first_run': first_run, 'search': {'asked': asked, 'answered': answered},
              'problems': problems, 'changes': changes_since(before, pages) if '--no-pages' not in args else [],
              'pages': pages, 'new': new, 'now': now}
    write_report(out, report, now, memory)
    print(f'search watch {today}: asked {asked}, answered {answered}, new {len(new)}, problems {len(problems)}, changes {len(report["changes"])}')
    for problem in problems: print('PROBLEM:', problem)


if __name__ == '__main__':
    main()
