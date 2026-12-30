"""Publish the next waiting post by editing src/data/posts.json.
usage: python3 tools/publish_next.py [--date YYYY-MM-DD] [--check]
       python3 tools/publish_next.py --hold NAME "why"     set a waiting post aside
       python3 tools/publish_next.py --release NAME         put it back at the front of the line

Exit code 0: done, the post's name is printed on the last line.
Exit code 2: wrong use, nothing was changed.
Exit code 3: a post dated today is already out, nothing was changed.
Exit code 4: no post is waiting in all 12 languages, nothing was changed.
Exit code 5: the approver stopped today's post, nothing was changed. Nothing goes out on such a day.
--check changes nothing and only says what would happen.

A post that is set aside keeps "draft": true and gets a line "hold" that says when and why. It is not
published and not sent for approval again until it is released. Setting aside the post that is next in
line stops today's publication ("stopped YYYY-MM-DD: why"); any other post is just taken out of the line
("set aside YYYY-MM-DD: why").

Only a post that exists in all 12 languages can go out. A waiting post that is still missing a language
keeps its place in the line but is passed over until its files are there (the feature series was written
in English first and translated afterwards)."""
import json, sys, datetime, pathlib

FILE = pathlib.Path(__file__).resolve().parent.parent / 'src' / 'data' / 'posts.json'
POSTS = FILE.parent.parent / 'content' / 'posts'
LANGS = ('en', 'ar', 'hi', 'ur', 'ml', 'bn', 'tl', 'fa', 'ta', 'ne', 'ru', 'zh')
DUBAI = datetime.timezone(datetime.timedelta(hours=4))   # Dubai has no summer time

args = sys.argv[1:]
day = datetime.datetime.now(DUBAI).date()
if '--date' in args:
    i = args.index('--date')
    day = datetime.date.fromisoformat(args[i + 1]); del args[i:i + 2]
posts = json.loads(FILE.read_text(encoding='utf-8'))
live = [s for s, m in posts.items() if not m.get('draft')]
held = [s for s, m in posts.items() if m.get('draft') and m.get('hold')]
waiting = [s for s, m in posts.items() if m.get('draft') and not m.get('hold')]
ready = lambda s: all((POSTS / lang / f'{s}.md').exists() for lang in LANGS)
complete = [s for s in waiting if ready(s)]          # the ones that can go out, in order
out_today = any(posts[s]['date'] == day.isoformat() for s in live)
stopped_today = [s for s in held if posts[s]['hold'].startswith(f'stopped {day.isoformat()}')]
tomorrow = day + datetime.timedelta(days=1)


def state():
    languages = f' ({len(complete)} in all 12 languages)' if len(complete) != len(waiting) else ''
    return f'live {len(live)}, waiting {len(waiting)}{languages}' + (f', set aside {len(held)}' if held else '')


def save(first):
    """Published posts first, in the order they went out, then the waiting ones, one a day from `first`,
    then those set aside, dated after them so they never stand before a published post."""
    for i, s in enumerate(waiting + held):
        posts[s]['date'] = (first + datetime.timedelta(days=i)).isoformat()
    lines = ['  ' + json.dumps(s) + ': { ' + json.dumps(posts[s], ensure_ascii=False)[1:-1] + ' }' for s in live + waiting + held]
    FILE.write_text('{\n' + ',\n'.join(lines) + '\n}\n', encoding='utf-8')
    json.loads(FILE.read_text(encoding='utf-8'))    # still valid


if args[:1] == ['--hold']:
    slug, why = (args[1] if len(args) > 1 else ''), ' '.join(args[2:]).strip()
    if slug not in waiting or not why:
        print(f'usage: publish_next.py --hold NAME "why"; NAME must be a waiting post: {", ".join(waiting) or "none"}'); sys.exit(2)
    todays = bool(complete) and slug == complete[0] and not out_today and not stopped_today
    posts[slug]['hold'] = f'{"stopped" if todays else "set aside"} {day.isoformat()}: {why}'
    waiting.remove(slug); held.append(slug)
    save(tomorrow if todays or out_today or stopped_today else day)
    print(f'{"stopped today" if todays else "set aside"} ({day}): {slug}; {state()}')
    print(slug); sys.exit(0)

if args[:1] == ['--release']:
    slug = args[1] if len(args) > 1 else ''
    if slug not in held:
        print(f'usage: publish_next.py --release NAME; NAME must be a post that is set aside: {", ".join(held) or "none"}'); sys.exit(2)
    del posts[slug]['hold']
    held.remove(slug); waiting.insert(0, slug)
    stopped_today = [s for s in stopped_today if s != slug]
    save(tomorrow if out_today or stopped_today else day)
    print(f'released ({day}): {slug} is next in line; {state()}')
    print(slug); sys.exit(0)

if args and args != ['--check']:
    print(__doc__); sys.exit(2)
if out_today:
    print(f'already out today ({day}); {state()}'); sys.exit(3)
if stopped_today:
    print(f'stopped today ({day}): the approver stopped {stopped_today[0]}, nothing goes out today; {state()}'); sys.exit(5)
if not complete:
    print(f'no post is waiting in all 12 languages; {state()}'); sys.exit(4)
slug = complete[0]
if args == ['--check']:
    print(f'would publish {slug} on {day}; {state()}'); sys.exit(0)
posts[slug]['date'] = day.isoformat()
del posts[slug]['draft']
live.append(slug); waiting.remove(slug)
save(tomorrow)                                  # the rest keep their order, one a day from tomorrow
print(f'published No. {len(live)} on {day}; {state()}')
print(slug)
