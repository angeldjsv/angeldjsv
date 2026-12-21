"""Generate the dark, syntax-coloured profile card without external assets."""
import html
from pathlib import Path
root=Path(__file__).resolve().parents[1]
assets=root/"profile-assets"
assets.mkdir(exist_ok=True)
bg="#0B1220"; panel="#111B2B"; border="#2B3B50"; muted="#8192AA"; fg="#E7EFFB"
cyan="#63D6F8"; lavender="#B4A6FF"; green="#A6E5B8"; orange="#F8CC96"
# Highlight actual source rather than baking a disconnected screenshot.
import io
import tokenize
source=(assets/"profile.py").read_text(encoding="utf-8")
source_lines=source.splitlines()
lines=[[] for _ in source_lines]
positions=[0 for _ in source_lines]
tokens=list(tokenize.generate_tokens(io.StringIO(source).readline))
for index, token in enumerate(tokens):
    typ,value,start_pos,end_pos,_=token
    row,column=start_pos
    end_row,end_column=end_pos
    if row < 1 or row > len(source_lines) or row!=end_row or typ in (
        tokenize.INDENT, tokenize.DEDENT, tokenize.NEWLINE, tokenize.NL, tokenize.ENDMARKER
    ):
        continue
    line=source_lines[row-1]
    if positions[row-1]<column:
        lines[row-1].append((line[positions[row-1]:column],fg))
    color=fg
    if typ==tokenize.STRING:
        following=tokens[index+1].string if index+1<len(tokens) else ""
        color=lavender if following==":" else green
    elif typ==tokenize.NAME:
        color=orange if value in ("True","False","None") else cyan
    elif typ==tokenize.NUMBER:
        color=orange
    elif typ==tokenize.COMMENT:
        color=muted
    lines[row-1].append((value,color))
    positions[row-1]=end_column
for i,line in enumerate(source_lines):
    if positions[i]<len(line):
        lines[i].append((line[positions[i]:],fg))
def esc(t): return html.escape(t,quote=True)
W,H=1280,420
p=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img"><title>Ángel Silva — profile.py</title><desc>Python dictionary describing Ángel Silva, IT Support and Systems, with focus on ITSM, infrastructure and automation, using Python, SQL, Linux and GLPI.</desc>']
p += [f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="16" fill="{bg}" stroke="{border}" stroke-width="2"/>',
      f'<path d="M17 1 H1263 Q1279 1 1279 17 V64 H1 V17 Q1 1 17 1" fill="{panel}"/>',
      f'<line x1="1" y1="64" x2="1279" y2="64" stroke="{border}" stroke-width="1.5"/>',
      f'<rect x="28" y="13" width="259" height="51" rx="8" fill="{bg}"/>',
      f'<rect x="28" y="61" width="259" height="3" fill="{cyan}"/>',
      f'<rect x="43" y="25" width="30" height="29" rx="6" fill="#213748"/>',
      f'<text x="58" y="45" text-anchor="middle" fill="{cyan}" font-family="ui-monospace,Consolas,monospace" font-size="16" font-weight="700">py</text>',
      f'<text x="90" y="45" fill="{fg}" font-family="ui-monospace,Consolas,monospace" font-size="24">profile.py</text>',
      f'<text x="1241" y="43" text-anchor="end" fill="{muted}" font-family="ui-monospace,Consolas,monospace" font-size="20">PYTHON</text>',
      f'<line x1="92" y1="81" x2="92" y2="385" stroke="{border}" stroke-width="1"/>']
for i,line in enumerate(lines):
    y=107+32*i
    p.append(f'<text x="65" y="{y}" text-anchor="end" fill="{muted}" font-family="ui-monospace,Consolas,monospace" font-size="23">{i+1:02d}</text>')
    p.append(f'<text x="117" y="{y}" fill="{fg}" font-family="ui-monospace,SFMono-Regular,Consolas,monospace" font-size="26" xml:space="preserve">')
    for s,c in line:
        p.append(f'<tspan fill="{c}">{esc(s)}</tspan>')
    p.append("</text>")
p += [f'<rect x="1" y="386" width="1278" height="33" fill="{panel}" rx="8"/>',
      f'<circle cx="34" cy="402" r="5" fill="{cyan}"/>',
      f'<text x="49" y="408" fill="{muted}" font-family="ui-monospace,Consolas,monospace" font-size="16">angeldjsv / profile.py</text>',
      f'<text x="1240" y="408" text-anchor="end" fill="{muted}" font-family="ui-monospace,Consolas,monospace" font-size="16">UTF-8  ·  Python</text>','</svg>']
(assets/"profile-editor.svg").write_text("".join(p)+"\n",encoding="utf-8")
