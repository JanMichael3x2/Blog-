"""Add one line to the run log, which lives on the run-log branch (file runs.md), and push it.
usage: python3 tools/runlog.py "what happened"
The log is how Kai, and the next run, can see what each daily run did. It never touches main."""
import subprocess, sys, tempfile, datetime, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
url = subprocess.check_output(['git', '-C', str(root), 'remote', 'get-url', 'origin'], text=True).strip()
msg = ' '.join(sys.argv[1:]).strip() or 'run'
stamp = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).strftime('%Y-%m-%d %H:%M')
tmp = tempfile.mkdtemp(prefix='runlog-')
git = lambda *a: subprocess.run(['git', '-C', tmp, '-c', 'user.name=Claude', '-c', 'user.email=noreply@anthropic.com', *a], check=True)
if subprocess.run(['git', 'clone', '-q', '--depth', '1', '--branch', 'run-log', url, tmp]).returncode != 0:
    subprocess.run(['git', 'init', '-q', '-b', 'run-log', tmp], check=True)
    git('remote', 'add', 'origin', url)
log = pathlib.Path(tmp) / 'runs.md'
if not log.exists(): log.write_text('# Daily run log (Dubai time)\n\n', encoding='utf-8')
with log.open('a', encoding='utf-8') as f: f.write(f'- {stamp} | {msg}\n')
git('add', 'runs.md'); git('commit', '-q', '-m', f'Run log: {msg[:60]}'); git('push', '-q', 'origin', 'run-log')
print('logged:', stamp, '|', msg)
