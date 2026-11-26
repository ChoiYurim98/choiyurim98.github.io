"""Build only the portfolio's known pages and referenced assets into _site.
Run from the repository root: python tools/build_portfolio.py
Original Markdown and assets are never modified.
"""
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, urlunsplit, unquote, quote
from html import escape
import posixpath
import re
import shutil
import sys
from markdown_it import MarkdownIt
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '_site'
PAGES = [
    ('README.md', 'Home'),
    ('sections/featured-project.md', 'Featured Project'),
    ('sections/professional-experience.md', 'Experience'),
    ('sections/technical-competencies.md', 'Technical Competencies'),
    ('sections/projects-contributions.md', 'Projects & Contributions'),
    ('projects/brainon/README.md', 'BrainOn Engineering'),
    ('projects/brainon/01-overview/README.md', '01 · Project Overview'),
    ('projects/brainon/02-architecture/README.md', '02 · Architecture'),
    ('projects/brainon/03-backend-ai/README.md', '03 · Backend & AI'),
    ('projects/brainon/04-data-async/README.md', '04 · Data & Async'),
    ('projects/brainon/05-cloud-observability/README.md', '05 · Cloud & Observability'),
    ('projects/brainon/06-troubleshooting/README.md', '06 · Troubleshooting'),
    ('projects/brainon/07-validation/README.md', '07 · Validation'),
]
DEST = {p: str(PurePosixPath(p).with_name('index.html') if PurePosixPath(p).name == 'README.md' else PurePosixPath(p).with_suffix('.html')) for p, _ in PAGES}
MD = MarkdownIt('commonmark', {'html': True}).enable(['table', 'strikethrough'])
errors = []
assets = set()
fragments = []
rendered = {}
# Reuse the beige skills icon consistently where it already exists.
ALIASES = {'assets/icon-skills.png':'assets/icon-skills-beige.png',
           'assets/accent-skills-beige.png':'assets/accent-line-beige.png'}

# A single 24x24 outline icon system for the rendered website, not the source Markdown.
ICONS = {
    'about-me': '<rect x="5" y="3" width="14" height="18" rx="2"/><circle cx="12" cy="9" r="2.5"/><path d="M8 17v-1a4 4 0 0 1 8 0v1"/>',
    'background': '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    'experience': '<rect x="3" y="7" width="18" height="14" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 12h18M10 12v3h4v-3"/>',
    'featured': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m9 9-3 3 3 3m6-6 3 3-3 3m-2-7-2 8"/>',
    'cloud': '<path d="M7 18a5 5 0 1 1 .8-9.9 6 6 0 0 1 11.4 2.1A4 4 0 0 1 18 18H7Z"/><path d="M12 14v7m-3-3 3 3 3-3"/>',
    'overview': '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 9v12m4-8h4m-4 4h4"/>',
    'skills': '<path d="m12 3 2.7 5.4 6 .9-4.4 4.3 1 6.1-5.3-2.8-5.3 2.8 1-6.1L3.3 9.3l6-.9L12 3Z"/>',
    'education': '<path d="m2 9 10-5 10 5-10 5L2 9Zm4 2v6c3 3 9 3 12 0v-6m4-2v7"/>',
    'certifications': '<circle cx="12" cy="9" r="6"/><path d="m8 14-2 7 6-3 6 3-2-7m-7-5 2 2 4-4"/>',
    'projects': '<path d="M3 7V5a2 2 0 0 1 2-2h5l2 3h7a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7Z"/><path d="M3 10h18"/>',
    'backend': '<path d="m8 6-6 6 6 6m8-12 6 6-6 6m-2-15-4 18"/>',
    'assistant': '<rect x="4" y="7" width="16" height="12" rx="3"/><path d="M12 7V3m-2 0h4M2 11v4m20-4v4M9 12h.01M15 12h.01m-6 4h6"/>',
    'database': '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 4 16 4 16 0V5M4 12c0 4 16 4 16 0"/>',
    'async': '<rect x="3" y="3" width="6" height="6" rx="1"/><rect x="15" y="15" width="6" height="6" rx="1"/><path d="M9 6h6a3 3 0 0 1 3 3v6m-3-3 3 3 3-3M15 18H9a3 3 0 0 1-3-3V9m-3 3 3-3 3 3"/>',
    'monitor': '<rect x="3" y="3" width="18" height="14" rx="2"/><path d="M8 21h8m-4-4v4M6 11h3l2-4 3 7 2-3h2"/>',
    'safety': '<path d="M12 3 4 6v6c0 5 4 8 8 10 4-2 8-5 8-10V6l-8-3Z"/><path d="m8 12 3 3 5-6"/>',
    'quality': '<rect x="5" y="5" width="14" height="16" rx="2"/><rect x="9" y="3" width="6" height="4" rx="1"/><path d="m8 13 3 3 5-6"/>',
    'employer1': '<rect x="3" y="3" width="18" height="7" rx="2"/><rect x="3" y="14" width="18" height="7" rx="2"/><path d="M7 6.5h.01m0 11h.01M11 6.5h6m-6 11h6"/>',
    'employer2': '<path d="M4 21V5h16v16M2 21h20M9 21v-5h6v5M12 7v5m-2.5-2.5h5"/>',
    'employer3': '<path d="M9 3h6m-5 0v7L4 19a1 1 0 0 0 1 2h14a1 1 0 0 0 1-2l-6-9V3M8 14h8"/>',
}
ICONS['skills-beige'] = ICONS['skills']

def apply_icon(soup, node, filename):
    key = PurePosixPath(filename).stem.removeprefix('icon-')
    glyph = ICONS.get(key, ICONS['overview'])
    svg = BeautifulSoup(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" class="section-icon" aria-hidden="true" focusable="false">{glyph}</svg>', 'html.parser').svg
    # Preserve informative alt text, when present.
    if node.get('alt'):
        del svg['aria-hidden']
        svg['role'] = 'img'; svg['aria-label'] = node['alt']
    node.replace_with(svg)


def rel(target, source):
    return quote(posixpath.relpath(target, posixpath.dirname(DEST[source]) or '.'), safe='/.-_~')

def rewrite(value, source, kind):
    parts = urlsplit(value)
    if parts.scheme or parts.netloc or value.startswith('//'):
        if parts.scheme and parts.scheme.lower() not in ('http','https','mailto','tel'):
            errors.append(f'{source}: unsupported URL {value}')
        return value
    if not parts.path:
        if parts.fragment and kind == 'href':
            fragments.append((source, source, unquote(parts.fragment)))
        return value
    target = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(parts.path)))
    if target.startswith('../') or target.startswith('/'):
        errors.append(f'{source}: outside repository: {value}')
        return value
    if target in DEST:
        if parts.fragment and kind == 'href':
            fragments.append((source, target, unquote(parts.fragment)))
        return urlunsplit(('', '', rel(DEST[target], source), parts.query, parts.fragment))
    if target.startswith('assets/'):
        alias = ALIASES.get(target)
        if alias and (ROOT / alias).is_file():
            target = alias
        f = ROOT / target
        if not f.is_file() or not f.resolve().is_relative_to(ROOT.resolve()):
            errors.append(f'{source}: missing asset {target}')
        elif f.suffix.lower() not in ('.png','.jpg','.jpeg','.webp','.svg','.gif','.ico','.avif'):
            errors.append(f'{source}: asset type not allowed: {target}')
        else:
            assets.add(target)
        return urlunsplit(('', '', rel(target, source), parts.query, parts.fragment))
    errors.append(f'{source}: unknown local link {value}')
    return value

def slug(text):
    text = text.strip().lower()
    text = re.sub(r'[^\w\s\-]', '', text, flags=re.UNICODE)
    return re.sub(r'\s', '-', text)

def render_body(source):
    f = ROOT / source
    if not f.is_file():
        errors.append(f'missing page: {source}')
        return None
    soup = BeautifulSoup(MD.render(f.read_text(encoding='utf-8-sig')), 'html.parser')
    used = {t['id'] for t in soup.find_all(id=True)} | {t['name'] for t in soup.find_all('a', attrs={'name':True})}
    for h in soup.find_all(re.compile(r'^h[1-6]$')):
        if h.has_attr('id'):
            continue
        base = slug(h.get_text()) or 'section'
        anchor = base
        i = 1
        while anchor in used:
            anchor = f'{base}-{i}'; i += 1
        h['id'] = anchor
        used.add(anchor)
    for node in soup.find_all(['a','img']):
        attr = 'href' if node.name == 'a' else 'src'
        if not node.has_attr(attr):
            continue
        old = node[attr]
        node[attr] = rewrite(old, source, attr)
        if node.name == 'img':
            filename = PurePosixPath(urlsplit(old).path).name
            if filename.startswith('icon-'):
                apply_icon(soup, node, filename)
                continue
            elif filename.startswith('accent-'):
                node['class'] = [*node.get('class', []), 'accent-line']
            elif filename == 'brainon-thumbnail.png':
                node['class'] = [*node.get('class', []), 'video-thumb']
            elif filename == 'profile.jpg':
                node['class'] = [*node.get('class', []), 'profile-photo']
            elif filename == 'main.png':
                node['class'] = [*node.get('class', []), 'main-banner']
            node['decoding'] = 'async'
            if not node.has_attr('alt'):
                node['alt'] = ''
    # Keep native HTML tables (including the original profile grid and contribution cards).
    # Wrap data tables to allow horizontal scrolling on narrow screens.
    for table in soup.find_all('table'):
        if table.find('th'):
            wrapper = soup.new_tag('div', attrs={'class':'table-scroll', 'tabindex':'0', 'role':'region', 'aria-label':'표 상세 내용'})
            table.wrap(wrapper)
        else:
            table['class'] = [*table.get('class', []), 'layout-table']
            if table.select_one('.profile-photo'):
                table['class'].append('about-table')
    # Unified detail shortcuts (website only).
    for link in soup.find_all('a', href=True):
        parts = urlsplit(link['href'])

        if parts.scheme or parts.netloc or not parts.path.endswith('.html'):
            continue

        badge = link.find('img')
        label = link.get_text(' ', strip=True)

        if badge:
            alt = badge.get('alt', '')

            if '상세 보기' not in alt:
                continue

            link['aria-label'] = alt
            link.clear()
            link.append('상세 보기')

        elif not link.find(['img', 'svg', 'code']) and (
            re.search(r'자세히 보기|상세 보기|바로가기', label)
            or label in (
                'BrainOn 구현 내용 · 엔지니어링 기여 · 코드 증빙',
                '전체 기술 문서'
            )
        ):
            link.clear()
            link.append(re.sub(r'^↗\s*', '', label))

        else:
            continue

        link['class'] = [
            *link.get('class', []),
            'detail-shortcut'
        ]

    # Home section heading shortcuts v2.
    if source == 'README.md':
        targets = {
            'Featured Project': 'sections/featured-project.md',
            'Professional Experience': 'sections/professional-experience.md',
            'Technical Competencies': 'sections/technical-competencies.md',
            'Projects & Contributions': 'sections/projects-contributions.md',
        }
        for heading in soup.find_all('h2'):
            heading_text = heading.get_text(' ', strip=True)
            title = next((key for key in targets if heading_text == key or heading_text.startswith(key + ' ')), None)
            if not title:
                continue
            href = rel(DEST[targets[title]], source)
            links = [a for a in soup.find_all('a', href=href)
                     if a.find_parent('h2') is heading or 'detail-shortcut' in a.get('class', [])]
            label = title + ' 상세 보기'
            for old in links:
                parent = old.parent
                if parent.name == 'strong' and parent.get_text(strip=True) == old.get_text(strip=True):
                    old = parent
                    parent = old.parent
                old.extract()
                if parent.name == 'p':
                    for child in list(parent.contents):
                        if str(child).strip() == '·':
                            child.extract()
                        elif str(child).lstrip().startswith('·') and child.name is None:
                            child.replace_with(str(child).lstrip()[1:].lstrip())
                        elif str(child).strip() or getattr(child, 'name', None):
                            break
                    if not parent.get_text(strip=True) and not parent.find(['img', 'svg', 'a']):
                        parent.decompose()
            title_span = soup.new_tag('span', attrs={'class': 'section-heading-title'})
            for child in list(heading.contents):
                title_span.append(child.extract())
            heading.append(title_span)
            button = soup.new_tag('a', href=href, attrs={'class': 'detail-shortcut section-heading-shortcut', 'aria-label': label, 'title': label})
            button.string = '상세 보기'
            heading.append(button)
            heading['class'] = [*heading.get('class', []), 'shortcut-heading']

    # Compact document navigation v1 (website only).
    if source != 'README.md':
        first = soup.find('p', recursive=False)
        nav_labels = {'Portfolio Home', 'Featured Project', 'Experience',
                      'Technical Competencies', 'Projects & Contributions',
                      'BrainOn Overview', 'Original Team Repository'}
        if first:
            old_links = first.find_all('a', href=True, recursive=False)
            labels = [a.get_text(' ', strip=True).lstrip('← ').strip() for a in old_links]
            # Only transform the dedicated link-only paragraph at the top.
            remainder = ''.join(str(c) for c in first.contents if getattr(c, 'name', None) != 'a')
            if (len(old_links) >= 2 and 'Portfolio Home' in labels
                    and all(label in nav_labels for label in labels)
                    and not first.find(['img', 'svg'])
                    and not remainder.replace('·', '').strip()):
                doc_nav = soup.new_tag('nav', attrs={'class': 'document-nav', 'aria-label': '문서 바로가기'})
                if source.startswith('sections/'):
                    for target, label in PAGES[:5]:
                        a = soup.new_tag('a', href=rel(DEST[target], source))
                        a.string = '← Portfolio Home' if target == 'README.md' else label
                        if target == source:
                            a['aria-current'] = 'page'
                        doc_nav.append(a)
                else:
                    for old in old_links:
                        a = soup.new_tag('a', href=old['href'])
                        a.string = old.get_text(' ', strip=True)
                        if a['href'] == rel(DEST[source], source):
                            a['aria-current'] = 'page'
                        doc_nav.append(a)
                next_node = first.find_next_sibling()
                first.replace_with(doc_nav)
                if next_node is not None and next_node.name == 'hr':
                    next_node.decompose()

    return soup, used

def nav(source):
    return ''.join(f'<a href="{rel(DEST[p], source)}"'+(' aria-current="page"' if source == p else '')+f'>{escape(label)}</a>' for p,label in PAGES[:6])

def project_nav(source):
    if not source.startswith('projects/brainon/'):
        return ''
    return '<nav class="project-nav" aria-label="BrainOn 상세 기술 문서">'+''.join(f'<a href="{rel(DEST[p], source)}"'+(' aria-current="page"' if p == source else '')+f'>{escape(label)}</a>' for p,label in PAGES[5:])+'</nav>'

def layout(source, title, body):
    home = rel('index.html',source)
    css = rel('site-theme/portfolio.css',source)
    js = rel('site-theme/portfolio.js',source)
    favicon = rel('assets/profile.jpg',source)
    brand = 'Yurim Choi · Engineering Portfolio'
    return f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Backend Engineering, Cloud Infrastructure and Healthcare IT Portfolio"><title>{escape(title)} | {brand}</title><link rel="icon" type="image/jpeg" href="{favicon}"><link rel="stylesheet" href="{css}"></head>
<body class="{'home-page' if source == 'README.md' else 'detail-page'}"><a class="skip" href="#main-content">본문으로 건너뛰기</a>
<header class="site-header"><div class="header-inner"><a class="brand" href="{home}"><img class="brand-mark" src="{rel('assets/profile.jpg', source)}" alt="" width="42" height="42"><span>YURIM CHOI<small>ENGINEERING PORTFOLIO</small></span></a><nav class="site-nav" aria-label="주 메뉴">{nav(source)}</nav></div></header>
<div class="page-shell">{project_nav(source)}<main class="content" id="main-content">{body}</main></div>
<footer class="site-footer"><a href="{home}">Portfolio Home</a><span> · Backend Engineering · Cloud &amp; Infrastructure · Healthcare IT</span></footer><script type="module" src="{js}"></script></body></html>'''

def main():
    for source, title in PAGES:
        result = render_body(source)
        if result is not None:
            rendered[source] = result
    for source, target, fragment in fragments:
        if target in rendered and fragment not in rendered[target][1]:
            errors.append(f'{source}: missing anchor {target}#{fragment}')
    if errors:
        print('\n'.join(dict.fromkeys(errors)), file=sys.stderr)
        print('Build stopped: fix the paths above. Existing Markdown and assets were not modified.', file=sys.stderr)
        return 1
    # Only remove the generated output directory after the input checks pass.
    if OUT.is_symlink():
        raise RuntimeError('_site must not be a symlink')
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for source,title in PAGES:
        dest = OUT / DEST[source]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(layout(source,title,str(rendered[source][0])),encoding='utf-8')
    for path in sorted(assets):
        dest = OUT/path; dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/path,dest)
    for name in ('portfolio.css','portfolio.js',):
        dest = OUT/'site-theme'/name; dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/'site-theme'/name,dest)
    (OUT/'.nojekyll').touch()
    print(f'BUILD PASS: {len(PAGES)} pages, {len(assets)} referenced assets, {len(fragments)} fragment links checked')
    print(f'Preview: python -m http.server 8000 --directory {OUT}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
