"""mdlite -- a small Markdown to HTML converter.

Supports:
  - ATX headings (# .. ######) with generated ids
  - paragraphs, hard line breaks (two trailing spaces)
  - unordered (-, *, +) and ordered (1.) lists, one level of nesting
  - fenced code blocks (```lang)
  - block quotes (>)
  - horizontal rules (---, ***)
  - inline: `code`, **strong**, *em* / _em_, [links](url), <autolinks>
  - HTML escaping of everything that is not markup
  - table of contents generation

Public API: render(text, toc=False) -> str, slugify(text) -> str,
            toc_entries(text) -> list of (level, title, slug), escape(text) -> str
"""

import re

# ---------------------------------------------------------------------------
# Escaping and slugs
# ---------------------------------------------------------------------------

_ESCAPES = {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}

_SWEDISH = {"å": "a", "ä": "a", "ö": "o", "Å": "a", "Ä": "a", "Ö": "o", "é": "e", "ü": "u"}


def escape(text):
    return "".join(_ESCAPES.get(ch, ch) for ch in text)


def slugify(text):
    """'Hello, Wörld!' -> 'hello-world'"""
    text = "".join(_SWEDISH.get(ch, ch) for ch in text)
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s-]+", "-", text).strip("-")
    return text or "section"


class SlugRegistry:
    """Makes slugs unique within one document: intro, intro-1, intro-2 ..."""

    def __init__(self):
        self.seen = {}

    def unique(self, text):
        base = slugify(text)
        if base not in self.seen:
            self.seen[base] = 0
            return base
        self.seen[base] += 1
        return "%s-%d" % (base, self.seen[base])


# ---------------------------------------------------------------------------
# Inline formatting
# ---------------------------------------------------------------------------

_CODE_SPAN = re.compile(r"`([^`]+)`")
_AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_STRONG = re.compile(r"\*\*(.+?)\*\*")
_EM_STAR = re.compile(r"(?<![*\w])\*(?!\s)(.+?)(?<!\s)\*(?![*\w])")
_EM_UNDERSCORE = re.compile(r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)")

_SAFE_SCHEMES = ("http://", "https://", "mailto:", "/", "#", "./", "../")


def _safe_url(url):
    if url.startswith(_SAFE_SCHEMES) or ":" not in url:
        return url
    return "#"  # drop javascript: and other surprises


def render_inline(text):
    """Render inline markup. Code spans are protected from other rules."""
    placeholders = []

    def stash(html):
        placeholders.append(html)
        return "\x00%d\x00" % (len(placeholders) - 1)

    text = _CODE_SPAN.sub(lambda m: stash("<code>%s</code>" % escape(m.group(1))), text)
    text = _AUTOLINK.sub(lambda m: stash('<a href="%s">%s</a>' % (escape(m.group(1)), escape(m.group(1)))), text)

    def link(m):
        label, url = m.group(1), _safe_url(m.group(2))
        return stash('<a href="%s">%s</a>' % (escape(url), render_inline(label)))

    text = _LINK.sub(link, text)
    text = escape(text)
    text = _STRONG.sub(r"<strong>\1</strong>", text)
    text = _EM_STAR.sub(r"<em>\1</em>", text)
    text = _EM_UNDERSCORE.sub(r"<em>\1</em>", text)
    text = text.replace("  \n", "<br>\n")

    def unstash(m):
        return placeholders[int(m.group(1))]

    while "\x00" in text:
        text = re.sub(r"\x00(\d+)\x00", unstash, text)
    return text


# ---------------------------------------------------------------------------
# Block parsing
# ---------------------------------------------------------------------------

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_HR = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
_FENCE = re.compile(r"^```\s*([\w+-]*)\s*$")
_UL_ITEM = re.compile(r"^(\s*)[-*+]\s+(.*)$")
_OL_ITEM = re.compile(r"^(\s*)(\d+)[.)]\s+(.*)$")
_QUOTE = re.compile(r"^>\s?(.*)$")


class Block:
    def __init__(self, kind, **attrs):
        self.kind = kind
        self.attrs = attrs

    def __repr__(self):
        return "Block(%r, %r)" % (self.kind, self.attrs)


def _list_item(line):
    m = _UL_ITEM.match(line)
    if m:
        return "ul", len(m.group(1)), m.group(2), None
    m = _OL_ITEM.match(line)
    if m:
        return "ol", len(m.group(1)), m.group(3), int(m.group(2))
    return None


def _parse_list(lines, i):
    """Parse a list starting at lines[i]. Returns (Block, next_index)."""
    kind, indent, _, start = _list_item(lines[i])
    items = []
    while i < len(lines):
        info = _list_item(lines[i])
        if info is None:
            # lazy continuation of the previous item
            if items and lines[i].strip() and lines[i].startswith(" "):
                items[-1]["text"] += "\n" + lines[i].strip()
                i += 1
                continue
            break
        k, ind, text, _ = info
        if ind > indent and items:
            sub, i = _parse_list(lines, i)
            items[-1]["children"].append(sub)
            continue
        if ind < indent or k != kind:
            break
        items.append({"text": text, "children": []})
        i += 1
    return Block(kind, items=items, start=start), i


def parse_blocks(text):
    lines = text.replace("\r\n", "\n").replace("\t", "    ").split("\n")
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue

        m = _FENCE.match(line)
        if m:
            lang = m.group(1)
            body = []
            i += 1
            while i < len(lines) and not _FENCE.match(lines[i]):
                body.append(lines[i])
                i += 1
            i += 1  # skip closing fence (or run off the end)
            blocks.append(Block("code", lang=lang, text="\n".join(body)))
            continue

        m = _HEADING.match(line)
        if m:
            blocks.append(Block("heading", level=len(m.group(1)), text=m.group(2)))
            i += 1
            continue

        if _HR.match(line):
            blocks.append(Block("hr"))
            i += 1
            continue

        if _QUOTE.match(line):
            quoted = []
            while i < len(lines) and _QUOTE.match(lines[i]):
                quoted.append(_QUOTE.match(lines[i]).group(1))
                i += 1
            blocks.append(Block("quote", children=parse_blocks("\n".join(quoted))))
            continue

        if _list_item(line):
            block, i = _parse_list(lines, i)
            blocks.append(block)
            continue

        para = []
        while i < len(lines) and lines[i].strip():
            if para and (_HEADING.match(lines[i]) or _FENCE.match(lines[i]) or _HR.match(lines[i])
                         or _QUOTE.match(lines[i]) or _list_item(lines[i])):
                break
            para.append(lines[i])
            i += 1
        blocks.append(Block("para", text="\n".join(para)))
    return blocks


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def _render_list(block):
    tag = block.kind
    start = block.attrs.get("start")
    open_tag = '<ol start="%d">' % start if tag == "ol" and start not in (None, 1) else "<%s>" % tag
    out = [open_tag]
    for item in block.attrs["items"]:
        inner = render_inline(item["text"])
        for child in item["children"]:
            inner += "\n" + _render_list(child)
        out.append("<li>%s</li>" % inner)
    out.append("</%s>" % tag)
    return "\n".join(out)


def render_blocks(blocks, slugs):
    out = []
    for b in blocks:
        if b.kind == "heading":
            level = b.attrs["level"]
            slug = slugs.unique(b.attrs["text"])
            out.append('<h%d id="%s">%s</h%d>' % (level, slug, render_inline(b.attrs["text"]), level))
        elif b.kind == "para":
            out.append("<p>%s</p>" % render_inline(b.attrs["text"]))
        elif b.kind == "code":
            cls = ' class="language-%s"' % b.attrs["lang"] if b.attrs["lang"] else ""
            out.append("<pre><code%s>%s</code></pre>" % (cls, escape(b.attrs["text"])))
        elif b.kind == "hr":
            out.append("<hr>")
        elif b.kind == "quote":
            out.append("<blockquote>\n%s\n</blockquote>" % render_blocks(b.attrs["children"], slugs))
        elif b.kind in ("ul", "ol"):
            out.append(_render_list(b))
        else:  # pragma: no cover
            raise ValueError("unknown block kind %r" % b.kind)
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Table of contents
# ---------------------------------------------------------------------------


def toc_entries(text, max_level=3):
    slugs = SlugRegistry()
    entries = []
    for b in parse_blocks(text):
        if b.kind == "heading":
            slug = slugs.unique(b.attrs["text"])
            if b.attrs["level"] <= max_level:
                entries.append((b.attrs["level"], b.attrs["text"], slug))
    return entries


def render_toc(entries):
    if not entries:
        return ""
    base = min(level for level, _, _ in entries)
    out = ['<nav class="toc">', "<ul>"]
    for level, title, slug in entries:
        indent = "  " * (level - base)
        out.append('%s<li><a href="#%s">%s</a></li>' % (indent, slug, render_inline(title)))
    out.append("</ul>")
    out.append("</nav>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def render(text, toc=False):
    blocks = parse_blocks(text)
    body = render_blocks(blocks, SlugRegistry())
    if toc:
        nav = render_toc(toc_entries(text))
        if nav:
            body = nav + "\n" + body
    return body + "\n" if body else ""


if __name__ == "__main__":
    import sys

    want_toc = "--toc" in sys.argv
    sys.stdout.write(render(sys.stdin.read(), toc=want_toc))
