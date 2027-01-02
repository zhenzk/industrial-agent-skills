#!/usr/bin/env python3
"""Repo checks for industrial-agent-skills (run by CI, no dependencies).

  python3 scripts/check_repo.py [--extract-inline PATH]

Checks:
  1. Every skills/*/SKILL.md has valid frontmatter: `name` matches the
     folder name (kebab-case, 1-64 chars, no leading/trailing/double
     hyphens) and `description` exists and is <= 1024 characters.
  2. factory-screen example/index.html parses with html.parser with no
     unclosed or stray tags, all element ids are unique, and the file is
     self-contained (no http(s):// URLs, no <img>/<link>/external script).
  3. Every relative Markdown link inside plugins/ and the root README
     resolves to an existing file (catches moved docs, e.g. BUILD_STEPS.md
     -> references/BUILD_STEPS.md). Backticked `@path` mentions inside a
     skill (iotdashboard's `@references/...`, `@templates/...` routing)
     resolve relative to that skill's root — the Markdown-link check
     cannot see them, and a renamed reference would silently break the
     skill's routing table.
  4. Version consistency: marketplace.json and plugin.json agree, the
     README verification-status headings (EN "current as of vX.Y.Z" and
     ZH "截至 vX.Y.Z") name the same version, and the cold-chain guard
     holds (SKILL.md states chilled storage is 2-6 C and the example
     defaults stay LOW=2 / HIGH=6, never a frozen range), and the
     release-notes file for the current version exists under docs/
     (it is the auto-release trigger — bumping the version without
     it would silently publish nothing), and the iotdashboard skill
     keeps its pinned V1.0 / zhenzk attribution line. Each marketplace plugin
     entry's `source` must resolve to a directory whose
     .claude-plugin/plugin.json name matches the entry — a typo'd
     source path makes the plugin uninstallable while CI stays green.
  5. CI coverage: every skill folder is named in ci.yml's skills-ref
     validation loop, every example .js file is named in ci.yml, and
     every .py file under the skills tree (plus scripts/ itself) is
     named in ci.yml or covered by a `<dir>/*.py` glob there (the
     node --check / py_compile / run steps hardcode paths, so a new
     skill or example that nobody wired in would ship unvalidated).
  6. Every JSON file under the skills tree (example payloads, register
     maps, package.json) parses as JSON — a trailing comma in an
     example would otherwise only surface when a user copies it.
  7. Backticked relative paths in each SKILL.md (e.g.
     `example/mqtt-demo.js`, `references/BUILD_STEPS.md`) resolve
     against that skill's root — SKILL.md is the entry point an agent
     follows, and neither the Markdown-link check nor the @-reference
     check sees these, so a renamed example would silently break the
     instructions.
  8. Every skill folder is listed in both README skill tables (EN
     linked row and ZH plain row) — a new skill that nobody added to
     the README would be invisible to users while CI stayed green.
  9. The README verification-status lists carry a changelog entry
     for the current version in both languages (EN "- vX.Y.Z:" and
     ZH "- vX.Y.Z：") — the heading guard (check 4) catches a
     half-bumped heading, but a release whose entry was never
     written would still pass with the previous version's entry
     on top.
 10. License consistency: plugin.json's `license` field must match
     the root LICENSE file's title line (e.g. "MIT" vs
     "MIT License") — the marketplace shows the manifest field,
     users read the file, and a drift between them would
     misstate the terms while CI stayed green.
 11. README install commands must match the manifests (EN + ZH
     `/plugin install <plugin>@<marketplace>`), and every
     `npx skills add <owner>/<repo> --skill <name>` example must
     name a skill folder that exists, with the slug matching the
     marketplace owner/name — a renamed skill or repo would break
     the copy-paste install for non-Claude-Code agents while CI
     stayed green.

With --extract-inline PATH, the inline <script> of index.html is written
to PATH so CI can run `node --check` on it.
Exits 0 when everything passes, 1 otherwise.
"""
import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / 'plugins' / 'industrial-agent-skills' / 'skills'
DEMO = SKILLS / 'factory-screen' / 'example' / 'index.html'

failures = []


def ok(msg):
    print('  ok - ' + msg)


def fail(msg):
    failures.append(msg)
    print('  FAIL - ' + msg)


# ---------- 1. SKILL.md frontmatter ----------
NAME_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


def parse_frontmatter(text, path):
    m = re.match(r'^---\n(.*?)\n---\n', text, re.S)
    if not m:
        fail(f'{path}: missing YAML frontmatter')
        return {}
    fields = {}
    for line in m.group(1).splitlines():
        if ':' not in line:
            continue
        k, v = line.split(':', 1)
        fields[k.strip()] = v.strip().strip('"').strip("'")
    return fields


print('frontmatter checks:')
for skill_dir in sorted(SKILLS.iterdir()):
    if not skill_dir.is_dir():
        continue
    md = skill_dir / 'SKILL.md'
    if not md.exists():
        fail(f'{skill_dir.name}: SKILL.md missing')
        continue
    f = parse_frontmatter(md.read_text(encoding='utf-8'), md)
    name = f.get('name', '')
    if name != skill_dir.name:
        fail(f'{skill_dir.name}: frontmatter name {name!r} != folder name')
    elif not NAME_RE.match(name) or len(name) > 64:
        fail(f'{skill_dir.name}: name {name!r} breaks the kebab-case / length rule')
    else:
        ok(f'{skill_dir.name}: name matches folder')
    desc = f.get('description', '')
    if not desc:
        fail(f'{skill_dir.name}: description missing')
    elif len(desc) > 1024:
        fail(f'{skill_dir.name}: description {len(desc)} chars > 1024')
    else:
        ok(f'{skill_dir.name}: description present ({len(desc)} chars)')

# ---------- 2. factory-screen demo HTML ----------
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
        'meta', 'param', 'source', 'track', 'wbr'}


class TagChecker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append(f'stray </{tag}> at {self.getpos()}')
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            names = [t for t, _ in self.stack]
            if tag in names:
                while self.stack and self.stack[-1][0] != tag:
                    self.errors.append(
                        f'unclosed <{self.stack[-1][0]}> opened at {self.stack[-1][1]}')
                    self.stack.pop()
                self.stack.pop()
            else:
                self.errors.append(f'stray </{tag}> at {self.getpos()}')


print('demo HTML checks:')
html = DEMO.read_text(encoding='utf-8')
checker = TagChecker()
checker.feed(html)
checker.close()
for tag, pos in checker.stack:
    checker.errors.append(f'unclosed <{tag}> opened at {pos}')
if checker.errors:
    for e in checker.errors:
        fail('index.html: ' + e)
else:
    ok('index.html: no unclosed or stray tags (html.parser)')

ids = re.findall(r'id="([^"]+)"', html)
dupes = sorted(set(i for i in ids if ids.count(i) > 1))
if dupes:
    fail(f'index.html: duplicate ids: {dupes}')
else:
    ok(f'index.html: all {len(ids)} element ids unique')
if re.search(r'https?://', html):
    fail('index.html: contains http(s):// URL (not self-contained)')
else:
    ok('index.html: no http(s):// URLs')
for pat, label in [(r'<img[\s>]', '<img>'), (r'<link[\s>]', '<link>'),
                   (r'<script[^>]+src=', 'external script src')]:
    if re.search(pat, html):
        fail(f'index.html: contains {label}')
    else:
        ok(f'index.html: no {label}')
if '<meta name="viewport" content="width=device-width, initial-scale=1">' in html:
    ok('index.html: viewport meta present')
else:
    fail('index.html: viewport meta missing')

# ---------- 3. relative Markdown links ----------
print('markdown link checks:')
LINK_RE = re.compile(r'\]\(([^)\s]+)\)')
checked = 0
for md_path in sorted(ROOT.rglob('*.md')):
    if '.git' in md_path.parts or 'node_modules' in md_path.parts:
        continue
    text = md_path.read_text(encoding='utf-8')
    for target in LINK_RE.findall(text):
        if target.startswith(('http://', 'https://', '#', 'mailto:')):
            continue
        target = target.split('#')[0]
        if not target:
            continue
        resolved = (md_path.parent / target).resolve()
        checked += 1
        if not resolved.exists():
            fail(f'{md_path.relative_to(ROOT)}: broken link -> {target}')
if not failures:
    ok(f'all {checked} relative markdown links resolve')

# Backticked `@path` mentions resolve against the owning skill's root
# (e.g. skills/iotdashboard/references/x.md mentioning `@templates/y.md`).
print('@-reference checks:')
AT_RE = re.compile(r'`@([^`\s]+)`')
at_checked = 0
at_failures_before = len(failures)
for md_path in sorted(SKILLS.rglob('*.md')):
    if 'node_modules' in md_path.parts:
        continue
    skill_root = SKILLS / md_path.relative_to(SKILLS).parts[0]
    for ref in sorted(set(AT_RE.findall(
            md_path.read_text(encoding='utf-8')))):
        at_checked += 1
        if not (skill_root / ref).exists():
            fail(f'{md_path.relative_to(ROOT)}: broken @-reference '
                 f'-> @{ref} (resolved against {skill_root.name}/)')
if len(failures) == at_failures_before:
    ok(f'all {at_checked} @-references resolve against their skill root')

# ---------- 4. version consistency + cold-chain guard ----------
print('version / cold-chain checks:')
try:
    marketplace = json.loads(
        (ROOT / '.claude-plugin' / 'marketplace.json').read_text(encoding='utf-8'))
    plugin = json.loads(
        (ROOT / 'plugins' / 'industrial-agent-skills' / '.claude-plugin'
         / 'plugin.json').read_text(encoding='utf-8'))
    m_versions = [p.get('version') for p in marketplace.get('plugins', [])]
    if m_versions == [plugin.get('version')] and plugin.get('version'):
        ok(f"marketplace.json and plugin.json agree on version "
           f"{plugin['version']}")
    else:
        fail(f'version drift: marketplace {m_versions} vs '
             f"plugin {plugin.get('version')!r}")
    for entry in marketplace.get('plugins', []):
        src = entry.get('source', '')
        manifest = ROOT / src / '.claude-plugin' / 'plugin.json'
        if not manifest.exists():
            fail(f"marketplace plugin {entry.get('name')!r}: source "
                 f'{src!r} has no .claude-plugin/plugin.json '
                 f'(plugin would be uninstallable)')
            continue
        found = json.loads(manifest.read_text(encoding='utf-8'))
        if found.get('name') != entry.get('name'):
            fail(f"marketplace plugin {entry.get('name')!r}: plugin.json "
                 f"name is {found.get('name')!r}")
        else:
            ok(f"marketplace source {src} resolves and names match")
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    for label, pat in [('EN', r'current as of v(\d+\.\d+\.\d+)'),
                       ('ZH', r'截至 v(\d+\.\d+\.\d+)')]:
        m = re.search(pat, readme)
        if m and m.group(1) == plugin.get('version'):
            ok(f'README {label} verification status names '
               f"v{plugin['version']}")
        else:
            fail(f'README {label} verification status names '
                 f"{m.group(1) if m else 'no version'}, plugin is "
                 f"{plugin.get('version')!r} (half-bumped release?)")
    notes = ROOT / 'docs' / f"RELEASE_NOTES_v{plugin.get('version')}.md"
    if notes.exists():
        ok(f'release notes for v{plugin["version"]} exist '
           f'(docs/{notes.name}, the auto-release trigger)')
    else:
        fail(f'docs/{notes.name} missing: version bumped without '
             f'release notes, auto-release would silently not fire')
except (OSError, ValueError) as e:
    fail(f'version files unreadable: {e}')

cc_skill = (SKILLS / 'cold-chain-monitor' / 'SKILL.md').read_text(encoding='utf-8')
if '2–6' in cc_skill:
    ok('cold-chain SKILL.md states chilled storage is 2-6 C')
else:
    fail('cold-chain SKILL.md no longer states the 2-6 C chilled range')
cc_example = (SKILLS / 'cold-chain-monitor' / 'example'
              / 'cold-chain-check.js').read_text(encoding='utf-8')
if re.search(r'const LOW = 2, HIGH = 6;', cc_example):
    ok('cold-chain example defaults stay LOW=2 / HIGH=6')
else:
    fail('cold-chain example defaults drifted from LOW=2 / HIGH=6 '
         '(frozen range must stay behind --demo-wrong-threshold)')

iot_skill = (SKILLS / 'iotdashboard' / 'SKILL.md').read_text(encoding='utf-8')
if '定版 V1.0 / 署名 zhenzk' in iot_skill:
    ok('iotdashboard SKILL.md keeps pinned V1.0 / zhenzk attribution')
else:
    fail('iotdashboard SKILL.md lost its pinned V1.0 / zhenzk '
         'attribution line (version/attribution are pinned, do not '
         'bump or re-attribute without the maintainer)')

# ---------- 5. CI coverage ----------
print('CI coverage checks:')
ci_path = ROOT / '.github' / 'workflows' / 'ci.yml'
try:
    ci_text = ci_path.read_text(encoding='utf-8')
except OSError as e:
    ci_text = ''
    fail(f'ci.yml unreadable: {e}')
if ci_text:
    loop = re.search(r'for s in ([^;]+); do', ci_text)
    loop_skills = loop.group(1).split() if loop else []
    skill_names = sorted(d.name for d in SKILLS.iterdir() if d.is_dir())
    missing = [n for n in skill_names if n not in loop_skills]
    if missing:
        fail(f'skills missing from ci.yml skills-ref loop: {missing} '
             f'(new skill would ship unvalidated)')
    else:
        ok(f'all {len(skill_names)} skills are in the ci.yml '
           f'skills-ref loop')
    js_files = sorted(p for p in SKILLS.rglob('*.js')
                      if 'node_modules' not in p.parts)
    unwired = [str(p.relative_to(ROOT)) for p in js_files
               if str(p.relative_to(ROOT)) not in ci_text]
    if unwired:
        fail(f'example JS not wired into ci.yml: {unwired}')
    else:
        ok(f'all {len(js_files)} example JS files are wired into ci.yml')
    py_files = sorted(
        [p for p in SKILLS.rglob('*.py')
         if '__pycache__' not in p.parts]
        + list((ROOT / 'scripts').glob('*.py')))

    def py_wired(path):
        rel = str(path.relative_to(ROOT))
        if rel in ci_text:
            return True
        # iotdashboard is wired by directory glob, e.g.
        # `py_compile .../iotdashboard/scripts/*.py`
        return f'{path.parent.relative_to(ROOT)}/*.py' in ci_text

    unwired_py = [str(p.relative_to(ROOT)) for p in py_files
                  if not py_wired(p)]
    if unwired_py:
        fail(f'Python files not wired into ci.yml: {unwired_py} '
             f'(new .py would ship without even a syntax check)')
    else:
        ok(f'all {len(py_files)} Python files are wired into ci.yml')

# ---------- 6. example JSON parses ----------
print('example JSON checks:')
json_files = sorted(p for p in SKILLS.rglob('*.json')
                    if 'node_modules' not in p.parts)
json_failures_before = len(failures)
for p in json_files:
    try:
        json.loads(p.read_text(encoding='utf-8'))
    except (OSError, ValueError) as e:
        fail(f'{p.relative_to(ROOT)}: invalid JSON: {e}')
if len(failures) == json_failures_before:
    ok(f'all {len(json_files)} JSON files under skills/ parse')

# ---------- 7. backticked paths in SKILL.md ----------
print('SKILL.md path checks:')
PATH_RE = re.compile(
    r'`([A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)+\.(?:js|py|json|html|md))`')
path_checked = 0
path_failures_before = len(failures)
for skill_dir in sorted(SKILLS.iterdir()):
    md = skill_dir / 'SKILL.md'
    if not md.exists():
        continue
    for ref in sorted(set(PATH_RE.findall(
            md.read_text(encoding='utf-8')))):
        path_checked += 1
        if not (skill_dir / ref).exists():
            fail(f'{skill_dir.name}/SKILL.md: broken path -> `{ref}` '
                 f'(resolved against {skill_dir.name}/)')
if len(failures) == path_failures_before:
    ok(f'all {path_checked} backticked paths in SKILL.md files resolve')

# ---------- 8. README skill tables list every skill ----------
print('README skill table checks:')
readme_text = (ROOT / 'README.md').read_text(encoding='utf-8')
table_failures_before = len(failures)
for skill_dir in sorted(SKILLS.iterdir()):
    if not skill_dir.is_dir():
        continue
    en_row = f'| [{skill_dir.name}](' in readme_text
    zh_row = f'| {skill_dir.name} |' in readme_text
    if not en_row:
        fail(f'README EN skill table missing row for {skill_dir.name} '
             f'(skill would be invisible to users)')
    if not zh_row:
        fail(f'README ZH skill table missing row for {skill_dir.name} '
             f'(skill would be invisible to users)')
if len(failures) == table_failures_before:
    ok('every skill is listed in both README skill tables (EN + ZH)')

# ---------- 9. README changelog entry for current version ----------
print('README changelog checks:')
try:
    current_version = json.loads(
        (ROOT / 'plugins' / 'industrial-agent-skills' / '.claude-plugin'
         / 'plugin.json').read_text(encoding='utf-8')).get('version', '')
except (OSError, ValueError):
    current_version = ''
changelog_failures_before = len(failures)
if current_version:
    for label, marker in [('EN', f'- v{current_version}:'),
                          ('ZH', f'- v{current_version}：')]:
        if marker not in readme_text:
            fail(f'README {label} verification status has no changelog '
                 f'entry for v{current_version} (release shipped '
                 f'without its README entry?)')
if len(failures) == changelog_failures_before and current_version:
    ok(f'README EN + ZH changelog entries exist for v{current_version}')

# ---------- 10. license consistency ----------
print('license checks:')
try:
    declared = json.loads(
        (ROOT / 'plugins' / 'industrial-agent-skills' / '.claude-plugin'
         / 'plugin.json').read_text(encoding='utf-8')).get('license', '')
    title = (ROOT / 'LICENSE').read_text(encoding='utf-8').splitlines()[0].strip()
    if declared and title == f'{declared} License':
        ok(f'plugin.json license {declared!r} matches root LICENSE title')
    else:
        fail(f'license drift: plugin.json declares {declared!r} but root '
             f'LICENSE title is {title!r}')
except (OSError, ValueError, IndexError) as e:
    fail(f'license files unreadable: {e}')

# ---------- 11. README install commands match manifests ----------
print('install command checks:')
try:
    market_name = json.loads(
        (ROOT / '.claude-plugin' / 'marketplace.json')
        .read_text(encoding='utf-8')).get('name', '')
    plugin_name = json.loads(
        (ROOT / 'plugins' / 'industrial-agent-skills' / '.claude-plugin'
         / 'plugin.json').read_text(encoding='utf-8')).get('name', '')
    install_cmd = f'/plugin install {plugin_name}@{market_name}'
    count = readme_text.count(install_cmd)
    if market_name and plugin_name and count >= 2:
        ok(f'README EN + ZH install commands read {install_cmd!r}')
    else:
        fail(f'README install command {install_cmd!r} appears '
             f'{count} time(s), expected EN + ZH (renamed plugin/'
             f'marketplace would break copy-paste install)')
except (OSError, ValueError) as e:
    fail(f'install command check unreadable: {e}')

# npx skills examples must name a real skill and this repo's slug
print('npx skills command checks:')
try:
    market = json.loads(
        (ROOT / '.claude-plugin' / 'marketplace.json')
        .read_text(encoding='utf-8'))
    slug = f"{market.get('owner', {}).get('name', '')}/{market.get('name', '')}"
    skill_names = {d.name for d in SKILLS.iterdir() if d.is_dir()}
    examples = re.findall(
        r'npx skills add (\S+) --skill (\S+)', readme_text)
    npx_failures_before = len(failures)
    if len(examples) < 2:
        fail(f'README npx skills --skill examples: {len(examples)} '
             f'found, expected EN + ZH')
    for found_slug, skill in examples:
        if found_slug != slug:
            fail(f'README npx skills slug {found_slug!r} != {slug!r} '
                 f'(copy-paste install would fetch the wrong repo)')
        if skill not in skill_names:
            fail(f'README npx skills --skill {skill!r} is not a skill '
                 f'folder in this repo (renamed skill?)')
    if len(failures) == npx_failures_before:
        ok(f'all {len(examples)} README npx skills examples name a '
           f'real skill in {slug}')
except (OSError, ValueError) as e:
    fail(f'npx skills command check unreadable: {e}')

# ---------- 12. optional inline-script extraction ----------
parser = argparse.ArgumentParser()
parser.add_argument('--extract-inline', default=None)
args = parser.parse_args()
if args.extract_inline:
    m = re.search(r'<script>(.*?)</script>', html, re.S)
    if not m:
        fail('index.html: no inline script to extract')
    else:
        Path(args.extract_inline).write_text(m.group(1), encoding='utf-8')
        ok(f'inline script extracted to {args.extract_inline}')

print()
if failures:
    print(f'{len(failures)} check(s) FAILED')
    sys.exit(1)
print('all repo checks passed')
