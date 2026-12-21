"""Generate Graphite's Python editor, text links and homelab diagram."""
import ast
import html
import io
import keyword
import tokenize
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "profile-assets"
MONO = "ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace"
SANS = "Arial, Liberation Sans, sans-serif"
BG, PANEL, LINE = "#1E1E1E", "#292929", "#404040"
TEXT, DIM, SAGE = "#EBEBEB", "#A2A2A2", "#B5CEA8"
BLUE, LILAC, AMBER, PEACH = "#9FC9E5", "#C6A7D8", "#E5B779", "#D9A17E"


def label(x, y, value, size, color, anchor="start", font=MONO, weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">'
            f'{html.escape(value)}</text>')


def write_svg(filename, w, h, title, body):
    target = ASSETS / filename
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img"><title>{html.escape(title)}</title>\n'
        + "\n".join(body) + "\n</svg>\n", encoding="utf-8"
    )


def token_color(t, following):
    if t.type == tokenize.STRING:
        return BLUE if following == ":" else PEACH
    if t.type == tokenize.NAME:
        if keyword.iskeyword(t.string):
            return LILAC
        return AMBER if t.string == "AngelSilva" else BLUE
    if t.type == tokenize.OP and t.string in "[]{}":
        return SAGE
    return TEXT


def compact_view(source):
    """Use equivalent Python with two-space indentation on narrow screens."""
    result = []
    for line in source.splitlines():
        indent = len(line) - len(line.lstrip())
        code = line.strip()
        if indent == 8 and '": [' in code:
            key, items = code.split(": ", 1)
            result += ["    " + key + ":", "      " + items]
        else:
            result.append(" " * (indent // 2) + code)
    compact = "\n".join(result) + "\n"
    assert ast.dump(ast.parse(source)) == ast.dump(ast.parse(compact))
    return compact


def editor(source, mobile=False):
    lines = source.splitlines()
    width, size, pitch, x = (738, 27, 38, 68) if mobile else (1080, 25, 32, 87)
    height = 114 + len(lines) * pitch
    spans = [[] for _ in lines]
    tokens = list(tokenize.generate_tokens(io.StringIO(source).readline))
    for i, t in enumerate(tokens):
        if t.type in (tokenize.STRING, tokenize.NAME, tokenize.OP,
                      tokenize.COMMENT, tokenize.NUMBER):
            spans[t.start[0] - 1].append((t.start[1], t.string, token_color(t, tokens[i+1].string)))
    out = [
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="15" fill="{BG}" stroke="{LINE}" stroke-width="2"/>',
        f'<path d="M16 1H{width-16}Q{width-1} 1 {width-1} 16V56H1V16Q1 1 16 1" fill="{PANEL}"/>',
        f'<path d="M1 56H{width-1}" stroke="{LINE}"/>',
        f'<path d="M18 56V17Q18 9 26 9H236Q244 9 244 17V56" fill="{BG}"/>',
        f'<path d="M18 55H244" stroke="{SAGE}" stroke-width="3"/>',
        label(39, 39, "py", 20, SAGE, weight=700),
        label(83, 40, "profile.py", 23, TEXT),
        label(width-26, 37, "Python", 20, DIM, "end"),
        f'<path d="M{x-18} 73V{height-49}" stroke="{LINE}"/>',
    ]
    advance = size * .605
    for i, words in enumerate(spans):
        y = 94 + pitch * i
        out.append(label(x-31, y, str(i+1), 19, DIM, "end"))
        for col, word, color in words:
            left = x + advance * col
            assert left + len(word) * advance < width - 10, (word, i+1, width)
            out.append(label(round(left, 2), y, word, size, color))
    out += [
        f'<path d="M1 {height-37}H{width-1}V{height-16}q0 15 -15 15H16q-15 0 -15 -15Z" fill="{PANEL}"/>',
        f'<circle cx="23" cy="{height-19}" r="5" fill="{SAGE}"/>',
        label(40, height-13, "angeldjsv / profile.py", 16, DIM),
        label(width-25, height-13, "UTF-8", 16, DIM, "end")
    ]
    file = "profile-mobile.svg" if mobile else "profile-editor.svg"
    write_svg(file, width, height, "Ángel Silva · profile.py", out)


def links():
    for text, w, color in [("Portfolio", 103, SAGE), ("LinkedIn", 103, BLUE),
                           ("CV", 61, AMBER), ("Email", 82, LILAC)]:
        write_svg("links/" + text.lower() + ".svg", w, 34, text, [
            f'<rect width="{w}" height="34" rx="7" fill="{color}"/>',
            label(w/2, 22.5, text, 15, "#191919", "middle", SANS, 700)
        ])


def homelab():
    out = [f'<rect x="1" y="1" width="1078" height="180" rx="14" fill="{BG}" stroke="{LINE}" stroke-width="2"/>']
    # Outline drawings represent the real client, server and backup copy.
    monitor = 'M-28 -19H28V17H-28Z M0 17V26 M-13 26H13 M-28 8H28'
    server = 'M-27 -22H27V-3H-27Z M-27 4H27V23H-27Z M-18 -12H-13 M-18 14H-13 M5 -12H17 M5 14H17'
    copy = 'M-13 15H-22V-23H10V-13 M-12 -13H20V25H-12Z M-3 -1H11 M-3 7H11 M-3 15H6'
    for x, name, detail, color, shape in [
            (145, "Windows app", "Python · PySide6", BLUE, monitor),
            (540, "Debian server", "MariaDB · Daily backups", SAGE, server),
            (935, "Windows copy", "PowerShell", AMBER, copy)]:
        out.append(f'<path d="{shape}" transform="translate({x} 55)" fill="none" stroke="{color}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>')
        out.extend([label(x, 117, name, 25, TEXT, "middle", SANS, 700),
                    label(x, 148, detail, 20, "#BDBDBD", "middle", SANS)])
    for x, text, color in [(342, "SSH tunnel", BLUE), (737, "At sign-in", AMBER)]:
        out.append(label(x, 64, text, 21, color, "middle", SANS, 600))
        out.append(f'<path d="M{x-108} 83h216m-9 -8 9 8 -9 8" stroke="{color}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
    write_svg("homelab.svg", 1080, 182, "Cantina R.R. · Application, database and backup path", out)


if __name__ == "__main__":
    source = (ASSETS / "profile.py").read_text(encoding="utf-8")
    editor(source)
    editor(compact_view(source), mobile=True)
    links()
    homelab()
