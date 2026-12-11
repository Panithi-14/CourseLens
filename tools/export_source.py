"""Archive an explicit allowlist of committed files, without Git history."""
import subprocess
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent.parent

def git(*args):
    return subprocess.check_output(['git', *args], cwd=root, text=True).strip()

if git('status', '--porcelain'):
    raise SystemExit('Commit or review all changes before exporting.')
allowed = {'.gitignore', '.env.example', 'compose.yaml', 'requirements.txt', 'app.py', 'README.md',
           'src/db.py', 'src/extract_registration.py', 'src/profile_registration.py', 'src/extract_curriculum.py',
           'src/load_data.py', 'src/queries.py', 'src/day_mapping.py', 'src/seed_demo.py',
           'sql/schema.sql', 'sql/quality_checks.sql', 'tests/test_queries.py',
           'demo/curriculum.json', 'demo/registration.json', 'tools/check_day_mapping.py', 'tools/export_source.py',
           'docs/architecture.dot', 'docs/architecture.svg', 'docs/erd.dot', 'docs/erd.svg',
           'docs/day_mapping.md', 'docs/RELEASE_NOTES.md', 'docs/MOBILE_LEARNING.md'}
tracked = set(git('ls-tree','-r','--name-only','HEAD').splitlines())
files = sorted(allowed & tracked)
missing = allowed - tracked
if missing:
    raise SystemExit('Expected tracked files missing: ' + ', '.join(sorted(missing)))
commit = git('rev-parse','--short','HEAD')
out = root.parent / f'CourseLens-source-{commit}.zip'
subprocess.run(['git','archive','--format=zip',f'--output={out}','HEAD','--',*files],cwd=root,check=True)
with zipfile.ZipFile(out) as z:
    members = {i.filename for i in z.infolist() if not i.is_dir()}
    if members != set(files) or z.testzip() is not None:
        raise RuntimeError('Archive verification failed')
    for name in sorted(members):
        print(name)
print('Source archive:', out)
print('Review file CONTENTS (including .env.example and docs) for secrets or private information before sharing.')
