"""Markdown -> HTML с якорями, оглавлением и маркерами <!-- include: ... -->

Поддерживает подмножество Markdown, которым написаны файлы в docs/:
заголовки, абзацы, списки, цитаты, fenced-код, **жирный**, *курсив*,
`код`, [ссылки](url).

Маркеры `<!-- include: имя -->` заменяются HTML-фрагментами из словаря
includes; заголовки внутри вставленных фрагментов тоже попадают в TOC.
"""

import re

_CYR = {
    'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
    'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
    'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
    'ф': 'f', 'х': 'h', 'ц': 'c', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
    'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
}


def slugify(text):
    text = text.lower()
    chars = []
    for ch in text:
        if ch in _CYR:
            chars.append(_CYR[ch])
        elif ch.isalnum():
            chars.append(ch)
        else:
            chars.append('-')
    slug = ''.join(chars)
    slug = re.sub(r'-{2,}', '-', slug).strip('-')
    return slug or 'section'


def _inline(text):
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'(?<!\*)\*([^*]+?)\*(?!\*)', r'<em>\1</em>', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
    return text


_HEADING = re.compile(r'^(#{1,6})\s+(.+?)\s*#*\s*$')
_MARKER = re.compile(r'^<!--\s*include:\s*([\w-]+)\s*-->\s*$')
_UL = re.compile(r'^[-*]\s+(.+)$')
_OL = re.compile(r'^(\d+)\.\s+(.+)$')
_QUOTE = re.compile(r'^>\s?(.*)$')
_HHTML = re.compile(r'<h([1-6])([^>]*)>(.*?)</h\1>', re.IGNORECASE)
_HID = re.compile(r'id="([^"]+)"')
_TAG = re.compile(r'<[^>]+>')


def render_markdown(md_text, includes=None, toc_max_level=3):
    """Конвертирует Markdown в HTML. Возвращает (html, toc).

    toc — список {'level', 'text', 'anchor'} для заголовков уровня
    <= toc_max_level, включая заголовки внутри вставленных фрагментов.
    """
    includes = includes or {}
    toc = []
    out = []
    lines = md_text.split('\n')
    i = 0

    def add_toc(level, text, anchor):
        if level <= toc_max_level:
            toc.append({'level': level, 'text': text, 'anchor': anchor})

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # fenced-код
        if stripped.startswith('```'):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                buf.append(lines[i].replace('&', '&amp;')
                           .replace('<', '&lt;').replace('>', '&gt;'))
                i += 1
            i += 1
            out.append('<pre><code>' + '\n'.join(buf) + '</code></pre>')
            continue

        # markdown-заголовок
        m = _HEADING.match(line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            anchor = slugify(text)
            out.append(f'<h{level} id="{anchor}">{_inline(text)}</h{level}>')
            add_toc(level, text, anchor)
            i += 1
            continue

        # маркер-включение
        mm = _MARKER.match(line)
        if mm:
            name = mm.group(1)
            html = includes.get(name, '')
            if not html:
                out.append(f'<p class="doc-missing">include «{name}» не найден</p>')
            else:
                for lvl, attrs, inner in _HHTML.findall(html):
                    level = int(lvl)
                    text = _TAG.sub('', inner).strip()
                    idm = _HID.search(attrs)
                    anchor = idm.group(1) if idm else slugify(text)
                    add_toc(level, text, anchor)
                out.append(html)
            i += 1
            continue

        # цитата
        q = _QUOTE.match(line)
        if q:
            buf = [q.group(1)]
            i += 1
            while i < len(lines):
                qm = _QUOTE.match(lines[i])
                if not qm:
                    break
                buf.append(qm.group(1))
                i += 1
            out.append('<blockquote>' + ''.join(
                f'<p>{_inline(b)}</p>' for b in buf) + '</blockquote>')
            continue

        # маркированный список
        um = _UL.match(line)
        if um:
            items = [um.group(1)]
            i += 1
            while i < len(lines):
                m2 = _UL.match(lines[i])
                if not m2:
                    break
                items.append(m2.group(1))
                i += 1
            out.append('<ul>' + ''.join(
                f'<li>{_inline(t)}</li>' for t in items) + '</ul>')
            continue

        # нумерованный список
        om = _OL.match(line)
        if om:
            items = [om.group(2)]
            i += 1
            while i < len(lines):
                m2 = _OL.match(lines[i])
                if not m2:
                    break
                items.append(m2.group(2))
                i += 1
            out.append('<ol>' + ''.join(
                f'<li>{_inline(t)}</li>' for t in items) + '</ol>')
            continue

        # пустая строка
        if not stripped:
            i += 1
            continue

        # абзац
        para = [line.strip()]
        i += 1
        while i < len(lines):
            s = lines[i].strip()
            if (not s or s.startswith('```') or s.startswith('#')
                    or s.startswith('<!--') or s.startswith('>')
                    or _UL.match(s) or _OL.match(s)):
                break
            para.append(s)
            i += 1
        out.append('<p>' + _inline(' '.join(para)) + '</p>')

    return '\n'.join(out), toc
