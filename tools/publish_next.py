"""Publish the next waiting post by editing src/data/posts.json.
usage: python3 tools/publish_next.py [--date YYYY-MM-DD] [--check]

Exit code 0: published, the slug is printed on the last line.
Exit code 3: a post dated today is already out, nothing was changed.
Exit code 4: no post is waiting, nothing was changed.
--check changes nothing and only says what would happen."""
import json, sys, datetime, pathlib

FILE = pathlib.Path(__file__).resolve().parent.parent / 'src' / 'data' / 'posts.json'
DUBAI = datetime.timezone(datetime.timedelta(hours=4))   # Dubai has no summer time

args = sys.argv[1:]
day = datetime.date.fromisoformat(args[args.index('--date') + 1]) if '--date' in args else datetime.datetime.now(DUBAI).date()
posts = json.loads(FILE.read_text(encoding='utf-8'))
live = [s for s, m in posts.items() if not m.get('draft')]
waiting = [s for s, m in posts.items() if m.get('draft')]
state = f'live {len(live)}, waiting {len(waiting)}'
if any(posts[s]['date'] == day.isoformat() for s in live):
    print(f'already out today ({day}); {state}'); sys.exit(3)
if not waiting:
    print(f'no post is waiting; {state}'); sys.exit(4)
slug = waiting[0]
if '--check' in args:
    print(f'would publish {slug} on {day}; {state}'); sys.exit(0)
posts[slug]['date'] = day.isoformat()
del posts[slug]['draft']
for i, s in enumerate(waiting[1:], 1):          # the rest keep their order, one a day from tomorrow
    posts[s]['date'] = (day + datetime.timedelta(days=i)).isoformat()
ordered = live + [slug] + waiting[1:]           # published posts first, in the order they went out
lines = ['  ' + json.dumps(s) + ': { ' + json.dumps(posts[s], ensure_ascii=False)[1:-1] + ' }' for s in ordered]
FILE.write_text('{\n' + ',\n'.join(lines) + '\n}\n', encoding='utf-8')
json.loads(FILE.read_text(encoding='utf-8'))    # still valid
print(f'published No. {len(live) + 1} on {day}; live {len(live) + 1}, waiting {len(waiting) - 1}')
print(slug)
