"""Refresh the blog's copy of the main website's menu and footer.
usage: sync_website.py [--check]

The website (newlookbusinessae.com) keeps the names in its menu, its footer text, its phone, email and
address, and the switches that show or hide menu items in its database. It reads them in the visitor's
browser. This tool reads the same public values in the same way and saves them in src/data/website.json.
src/website.ts turns that file into the blog's header and footer.

It never stops a build: when the website cannot be reached, or an answer looks wrong, the saved copy
stays as it is and the reason is printed. --check prints what would change and writes nothing."""
import sys, re, json, base64, pathlib, urllib.request

SITE = 'https://newlookbusinessae.com'
ROOT = pathlib.Path(__file__).resolve().parent.parent
SAVED = ROOT / 'src' / 'data' / 'website.json'
BLOG_COPY = ROOT / 'src' / 'website.ts'
# The website's switches for menu items, as its settings name them, and the short name website.ts uses.
SWITCHES = {'show_about_page': 'about', 'show_workshops_section': 'workshops', 'show_projects_section': 'projects',
            'show_team_page': 'team', 'show_clients_page': 'clients', 'show_testimonials_section': 'testimonials',
            'show_contact_page': 'contact'}
LONGEST = {'footer.company_description': 1500}   # every other text: 80 characters


def fetch(url, headers=None, body=None):
    request = urllib.request.Request(url, data=body, headers={'User-Agent': 'Mozilla/5.0 (compatible; website-copy-sync)', **(headers or {})})
    with urllib.request.urlopen(request, timeout=25) as answer:
        return answer.read(8_000_000).decode('utf-8', 'replace')


def clean(value, longest=80):
    """A plain line of text, or None when the value is not one. Blank lines between paragraphs are kept."""
    if not isinstance(value, str): return None
    value = re.sub(r'[\x00-\x09\x0b-\x1f\x7f]', '', value)
    value = '\n\n'.join(' '.join(part.split()) for part in re.split(r'\n\s*\n', value) if part.strip())
    return value if 0 < len(value) <= longest else None


def read_website():
    """What the website shows now: (texts, switches, contact, notes). A part that could not be read is None."""
    notes = []
    page = fetch(SITE + '/')
    script = re.search(r'<script[^>]+src="(/assets/[^"]+\.js)"', page)
    if not script: raise RuntimeError("the website's page names no script")
    code = fetch(SITE + script.group(1))

    # The texts written into the website's own code: what it shows while its database has no other value.
    texts = {}
    for key, text in re.findall(r'\("((?:header|footer)\.[a-z0-9_]+)","((?:[^"\\]|\\.)*)"\)', code):
        try: texts[key] = json.loads(f'"{text}"')
        except ValueError: pass
    for key, text in re.findall(r'\("((?:header|footer)\.[a-z0-9_]+)",`([^`\\$]*)`\)', code):
        texts[key] = text

    # The database address and the visitor key are in the website's script, where every browser reads them.
    address = re.search(r'https://([a-z0-9]{12,40})\.supabase\.co', code)
    key = None
    for token in set(re.findall(r'eyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}', code)):
        try:
            middle = token.split('.')[1]
            if json.loads(base64.urlsafe_b64decode(middle + '=' * (-len(middle) % 4))).get('role') == 'anon': key = token
        except ValueError: pass
    if not (address and key): raise RuntimeError("the website's script names no database")
    api = address.group(0) + '/rest/v1/'
    head = {'apikey': key, 'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'}

    def part(name, read):
        try: return read()
        except Exception as error:
            notes.append(f'{name} could not be read ({type(error).__name__}); the saved copy is kept for it')
            return None

    rows = part('the texts', lambda: json.loads(fetch(api + 'site_content?select=content_key,content_value&limit=5000', head)))
    if rows is not None:
        for row in rows:
            name = str(row.get('content_key', ''))
            text = clean(row.get('content_value'), LONGEST.get(name, 80))   # a value that is no plain text leaves the code's text in place
            if re.fullmatch(r'(header|footer)\.[a-z0-9_]+', name) and text: texts[name] = text
    else: texts = None

    settings = part('the settings', lambda: json.loads(fetch(api + 'rpc/get_public_settings', head, b'{}')))
    switches = None
    if isinstance(settings, dict):
        switches = {short: settings.get(name) is True for name, short in SWITCHES.items()}
        if clean(settings.get('site_name')) and texts is not None: texts['header.site_name'] = settings['site_name']

    answer = part('the contact details', lambda: json.loads(fetch(api + 'rpc/get_public_contact_info', head, b'{}')))
    contact = None
    if isinstance(answer, dict):
        contact = {}
        phone, email, place = (clean(answer.get('contact_' + name), 200) for name in ('phone', 'email', 'location'))
        if phone and re.fullmatch(r'\+?[0-9][0-9 ()-]{6,24}', phone): contact['phone'] = phone
        if email and re.fullmatch(r'[\w.+-]+@[\w-]+(\.[\w-]+)+', email): contact['email'] = email
        if place: contact['place'] = place

    # Only the texts the blog shows are kept: the ones src/website.ts asks for by name.
    blog = BLOG_COPY.read_text(encoding='utf-8')
    known = set(re.findall(r"say\(\s*'((?:header|footer)\.[a-z0-9_]+)'", blog))
    if texts is not None:
        texts = {name: clean(text, LONGEST.get(name, 80)) for name, text in texts.items() if name in known}
        texts = {name: text for name, text in sorted(texts.items()) if text}

    # What the blog cannot follow by itself: pages added to or taken out of the website's menu and footer.
    in_code = set(re.findall(r'"((?:header|footer)\.nav_[a-z0-9_]+)"', code))
    for name in sorted(in_code - known): notes.append(f'the website has a menu or footer link the blog does not show: {name}')
    for name in sorted(n for n in known - in_code if '.nav_' in n): notes.append(f'the blog shows a link the website no longer has: {name}')
    for path in sorted(set(re.findall(r"page\('(/[a-z0-9/-]+)'\)", blog))):
        if f'"{path}"' not in code: notes.append(f'the blog links to a page the website no longer has: {path}')
    for line in re.findall(r'^  (?:services|industries): \[(.*)\],$', blog, re.M):
        for item in re.findall(r"'((?:[^'\\]|\\.)*)'|\"([^\"]*)\"", line):
            text = (item[0] or item[1]).replace("\\'", "'")
            if text not in code: notes.append(f'the blog\'s footer has a line the website no longer has: {text}')
    return texts, switches, contact, notes


def main():
    check = '--check' in sys.argv[1:]
    saved = json.loads(SAVED.read_text(encoding='utf-8'))
    try:
        texts, switches, contact, notes = read_website()
    except Exception as error:   # no network, the website is down, or it was rebuilt in another way
        print(f'WEBSITE COPY: kept as saved. The website could not be read ({type(error).__name__}: {error}).')
        return
    fresh = dict(saved)
    if texts is not None: fresh['texts'] = texts
    if switches is not None: fresh['show'] = switches
    if contact is not None: fresh['contact'] = {**saved.get('contact', {}), **contact}

    changes = []
    for part in ('texts', 'show', 'contact'):
        old, new = saved.get(part, {}), fresh.get(part, {})
        for name in sorted(set(old) | set(new)):
            if old.get(name) != new.get(name):
                changes.append(f'  {name}: {json.dumps(old.get(name), ensure_ascii=False)} -> {json.dumps(new.get(name), ensure_ascii=False)}')
    if not changes: print('WEBSITE COPY: no change.')
    else:
        print(f"WEBSITE COPY: {len(changes)} {'difference' if len(changes) == 1 else 'differences'}{' (not saved: --check)' if check else ', saved'}.")
        print('\n'.join(changes))
        if not check: SAVED.write_text(json.dumps(fresh, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for note in notes: print('NOTE: ' + note)
    if any('link' in note or 'line' in note or 'page' in note for note in notes):
        print('      These are set in src/website.ts. Open the website, compare, and change that file by hand.')


if __name__ == '__main__':
    main()
