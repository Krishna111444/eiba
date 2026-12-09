"""Embed authored feature panels in static index.html; no runtime HTML fetch.

Run from any directory after editing web/fragments/*.html. Re-running is
idempotent. API and service-worker continue to serve a complete offline shell.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def main():
    path = ROOT / 'web/index.html'
    page = path.read_text(encoding='utf-8')
    for name, anchor in [('place', '<section id="panel-sort"'),
                         ('live-earth', '<section id="panel-report"'),
                         ('learning', '<section id="panel-report"'),
                         ('analysis', '<section id="panel-evidence"')]:
        fragment = (ROOT / f'web/fragments/{name}.html').read_text(encoding='utf-8').strip()
        if name == 'place':
            context = (ROOT / 'web/fragments/scene.html').read_text(encoding='utf-8').strip()
            fragment = fragment.replace('<!-- scene-context -->', context)
        start, end = f'<!-- BEGIN {name} -->', f'<!-- END {name} -->'
        block = start + '\n' + fragment + '\n' + end
        if start in page:
            page = re.sub(re.escape(start) + r'.*?' + re.escape(end), lambda _: block, page, flags=re.S)
        else:
            if anchor not in page:
                raise RuntimeError(f'missing integration anchor for {name}')
            page = page.replace(anchor, block + '\n' + anchor, 1)
    page = '\n'.join(line.rstrip() for line in page.splitlines()) + '\n'
    path.write_text(page, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
