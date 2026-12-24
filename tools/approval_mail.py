"""Write the morning approval email for the next waiting post. It sends nothing.
usage: python3 tools/approval_mail.py OUT_DIR [--date YYYY-MM-DD]

Writes into OUT_DIR:
  subject.txt            the subject line
  body.html              the message: what the approver can do, then the post in English and in Arabic
  search.txt             the Gmail search that finds today's approval email again
  search-yesterday.txt   the same search for yesterday's email
and prints the post's name on the last line. The scheduled task "Morning approval" sends the email
(README, "Morning approval"). No address is kept in this repository.

Exit codes are those of publish_next.py --check: 0 written; 3 today's post is already out;
4 no post is waiting; 5 the approver stopped today's post. On 3, 4 and 5 only the two search files are written."""
import datetime, html, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://blog.newlookbusinessae.com'
ANSWER_BY = '9:00'      # the task reads the answers at this time ...
ONLINE_AT = '9:30'      # ... and the daily run publishes at this one. Keep both in step with the scheduled tasks.
NAMES = {'bn': 'Bengali', 'fa': 'Farsi', 'hi': 'Hindi', 'ml': 'Malayalam', 'ne': 'Nepali', 'ru': 'Russian',
         'ta': 'Tamil', 'tl': 'Tagalog', 'ur': 'Urdu', 'zh': 'Chinese'}
SPAN = re.compile(r'<span lang="([a-z-]{2,5})" dir="(ltr|rtl)">|</span>')


def front(text):
    """The header lines of a post file, and the text under them."""
    _, head, body = text.split('---', 2)
    out = {}
    for line in head.splitlines():
        m = re.match(r'^(title|description):\s*(.*)$', line)
        if m:
            v = m.group(2).strip()
            try: out[m.group(1)] = json.loads(v) if v.startswith('"') else v
            except ValueError: out[m.group(1)] = v.strip('"')
    return out, body.strip('\n')


def inline(s):
    """One line of a post as safe HTML: bold stays, links keep their words, the bilingual spans stay."""
    s = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', s)                      # a link to another post: keep the words
    s = SPAN.sub(lambda m: f'\x00{m.group(1)}:{m.group(2)}\x00' if m.group(1) else '\x01', s)
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub('\x00([a-z-]+):(ltr|rtl)\x00', r'<span lang="\1" dir="\2">', s).replace('\x01', '</span>')
    return s


def to_html(md):
    """The small part of Markdown the posts use: headings, lists, tables, quotes, bold."""
    out, lines, i = [], md.split('\n'), 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            out.append(f'<h{min(level + 1, 4)}>{inline(line.lstrip("#").strip())}</h{min(level + 1, 4)}>'); i += 1
        elif re.match(r'^\s*[-*] ', line) or re.match(r'^\s*\d+\. ', line):
            tag = 'ol' if re.match(r'^\s*\d+\. ', line) else 'ul'
            mark = r'^\s*\d+\. ' if tag == 'ol' else r'^\s*[-*] '
            out.append(f'<{tag}>')
            while i < len(lines) and re.match(mark, lines[i]):
                out.append(f'<li>{inline(re.sub(mark, "", lines[i]).strip())}</li>'); i += 1
            out.append(f'</{tag}>')
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-{2,}:?', c) for c in cells): rows.append(cells)
                i += 1
            out.append('<table border="1" cellpadding="6" cellspacing="0">')
            for n, cells in enumerate(rows):
                cell = 'th' if n == 0 else 'td'
                out.append('<tr>' + ''.join(f'<{cell}>{inline(c)}</{cell}>' for c in cells) + '</tr>')
            out.append('</table>')
        elif line.startswith('>'):
            while i < len(lines) and lines[i].startswith('>'):
                said = lines[i].lstrip('>').strip()
                if said: out.append(f'<p><i>{inline(said)}</i></p>')
                i += 1
        else:
            para = []
            while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||>|\s*[-*] |\s*\d+\. )', lines[i]):
                para.append(lines[i].strip()); i += 1
            out.append(f'<p>{inline(" ".join(para))}</p>')
    return '\n'.join(out)


def main():
    args = sys.argv[1:]
    date = []
    if '--date' in args:
        i = args.index('--date'); date = args[i:i + 2]; del args[i:i + 2]
    day = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).date()   # Dubai, as in publish_next.py
    try:
        if date: day = datetime.date.fromisoformat(date[1])
    except (IndexError, ValueError):
        args = []
    if len(args) != 1:
        print(__doc__); sys.exit(2)
    stamp = lambda d: f'{d.day} {d.strftime("%b %Y")}'
    search = lambda d: f'in:sent subject:("New Look blog" "for approval {stamp(d)}")\n'
    out = pathlib.Path(args[0]); out.mkdir(parents=True, exist_ok=True)
    (out / 'search.txt').write_text(search(day), encoding='utf-8')
    (out / 'search-yesterday.txt').write_text(search(day - datetime.timedelta(days=1)), encoding='utf-8')
    check = subprocess.run([sys.executable, str(ROOT / 'tools' / 'publish_next.py'), '--check', *date], capture_output=True, text=True)
    said = check.stdout.strip()
    m = re.match(r'would publish (\S+) on (\d{4}-\d\d-\d\d)', said)
    if check.returncode != 0 or not m:
        print(said or check.stderr.strip()); sys.exit(check.returncode or 2)
    slug, when = m.group(1), stamp(day)

    posts = ROOT / 'src' / 'content' / 'posts'
    en, en_body = front((posts / 'en' / f'{slug}.md').read_text(encoding='utf-8'))
    ar_file = posts / 'ar' / f'{slug}.md'
    others = sorted(NAMES.get(d.name, d.name) for d in posts.iterdir() if d.name not in ('en', 'ar') and (d / f'{slug}.md').exists())
    meta = json.loads((ROOT / 'src' / 'data' / 'posts.json').read_text(encoding='utf-8'))[slug]
    photo = (json.loads((ROOT / 'src' / 'data' / 'photos.json').read_text(encoding='utf-8')).get(meta.get('photo') or '') or {})
    picture = photo.get('mid') or photo.get('file')

    b = ['<p>Good morning,</p>',
         f'<p>This is today\'s post for the New Look Business blog. <b>It goes online at {ONLINE_AT} this morning.</b></p>',
         '<ul>',
         '<li><b>It is fine:</b> you do not need to answer.</li>',
         f'<li><b>Stop it:</b> answer this email with the word NO before {ANSWER_BY}.</li>',
         f'<li><b>Change something:</b> answer before {ANSWER_BY} and write the change, for example '
         '"change the headline to ..." or "take out the part about ...".</li>',
         '</ul>']
    if picture:
        b.append(f'<p>The picture of this post: <a href="{SITE}{picture}">{SITE}{picture}</a></p>')
    b += ['<hr>', f'<h2>{inline(en.get("title", slug))}</h2>']
    if en.get('description'): b.append(f'<p><i>{inline(en["description"])}</i></p>')
    b.append(to_html(en_body))
    if ar_file.exists():
        ar, ar_body = front(ar_file.read_text(encoding='utf-8'))
        b += ['<hr>', '<div dir="rtl" lang="ar">', f'<h2>{inline(ar.get("title", slug))}</h2>']
        if ar.get('description'): b.append(f'<p><i>{inline(ar["description"])}</i></p>')
        b += [to_html(ar_body), '</div>']
    b.append('<hr>')
    if others:
        b.append(f'<p>The same post goes out in {len(others)} more languages: {", ".join(others[:-1])} and {others[-1]}.</p>'
                 if len(others) > 1 else f'<p>The same post goes out in {others[0]} too.</p>')
    b.append('<p>This message is sent automatically every morning at 7:00.</p>')

    subject = f'New Look blog, for approval {when}: {en.get("title", slug)}'
    (out / 'subject.txt').write_text(subject + '\n', encoding='utf-8')
    (out / 'body.html').write_text('\n'.join(b) + '\n', encoding='utf-8')
    print(f'approval email written for {slug} ({when}): {subject}')
    print(slug)


if __name__ == '__main__':
    main()
