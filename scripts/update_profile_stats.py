#!/usr/bin/env python3
"""Refresh the profile's public-repository analytics using GitHub's REST API.

The charts report default-branch commits authored by the account, not all
GitHub contributions. Language distribution counts primary languages by repo.
No private repositories are queried for commits or included in the charts.
"""
import argparse
import calendar
import datetime as dt
import html
import json
import math
import os
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

USERNAME = "angeldjsv"
ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "profile-assets"
DATA_FILE = ASSETS / "github-data.json"
BG = "#0B1220"
SURFACE = "#121C2D"
LINE = "#26364E"
INK = "#E8F0FB"
MUTED = "#9CABBF"
CYAN = "#5DD8FF"
VIOLET = "#AA9CFF"
COLORS = {
    "Python": "#57C7F5", "HTML": "#F4A261", "CSS": "#A99BFF",
    "Jupyter Notebook": "#F5CB73", "JavaScript": "#E8D66D",
    "PowerShell": "#74A6FF", "C#": "#B5A2FF",
}
EXTRA_COLORS = ["#76DBB5", "#F09ABA", "#A7C5E7", "#C9B997"]


def get(path, params=None):
    url = "https://api.github.com" + path
    if params:
        url += "?" + urlencode(params)
    headers = {"Accept": "application/vnd.github+json",
               "User-Agent": "angeldjsv-profile-analytics",
               "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    try:
        with urlopen(Request(url, headers=headers), timeout=30) as resp:
            return json.load(resp)
    except HTTPError as exc:
        # A repository may have no commits (HTTP 409).
        if exc.code == 409 and "/commits" in path:
            return []
        # The repo-scoped workflow token can be restricted on other public
        # repositories; retry as a public request, never query private repos.
        if token and exc.code in (403, 404):
            headers.pop("Authorization", None)
            try:
                with urlopen(Request(url, headers=headers), timeout=30) as resp:
                    return json.load(resp)
            except HTTPError as public_exc:
                if public_exc.code == 409 and "/commits" in path:
                    return []
                raise
        raise


def paginate(path, **params):
    page = 1
    while True:
        items = get(path, {**params, "per_page": 100, "page": page})
        if not isinstance(items, list):
            raise ValueError(f"Expected list from {path}")
        yield from items
        if len(items) < 100:
            break
        page += 1


def rolling_months(today):
    return [f"{(today.year * 12 + today.month - 1 - offset) // 12:04d}-{(today.year * 12 + today.month - 1 - offset) % 12 + 1:02d}"
            for offset in range(11, -1, -1)]


def collect(today):
    months = rolling_months(today)
    month_counts = dict.fromkeys(months, 0)
    repos = [
        repo for repo in paginate(f"/users/{USERNAME}/repos", type="owner")
        if repo.get("owner", {}).get("login", "").lower() == USERNAME.lower()
        and repo.get("private") is False
        and not repo.get("fork")
        and not repo.get("archived")
    ]
    langs = Counter(repo["language"] for repo in repos if repo.get("language"))
    for repo in repos:
        if repo.get("size") == 0:
            continue
        name = quote(repo["name"], safe="")
        for commit in paginate(
            f"/repos/{USERNAME}/{name}/commits",
            author=USERNAME, since=months[0] + "-01T00:00:00Z",
            sha=repo["default_branch"]
        ):
            day = commit.get("commit", {}).get("author", {}).get("date", "")
            if day[:7] in month_counts:
                month_counts[day[:7]] += 1
    return {
        "updated": today.isoformat(),
        "public_repositories": len(repos),
        "commits": sum(month_counts.values()),
        "months": [{"month": key, "commits": value}
                   for key, value in month_counts.items()],
        "languages": dict(sorted(langs.items())),
    }


def esc(s):
    return html.escape(str(s), quote=True)


def txt(x, y, s, size=24, fill=INK, bold=False, anchor="start", mono=False):
    family = "ui-monospace, SFMono-Regular, Consolas, monospace" if mono else "system-ui, -apple-system, Segoe UI, sans-serif"
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" font-size="{size}" font-weight="{650 if bold else 400}" fill="{fill}">{esc(s)}</text>'


def rect(x, y, w, h, fill, radius=0, stroke=None):
    border = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"{border}/>'


def svg(w, h, title, description, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{esc(title)}</title><desc>{esc(description)}</desc>{"".join(body)}</svg>\n'


def activity(data):
    w, h = 1280, 380
    b = [rect(1, 1, w-2, h-2, BG, 16, LINE)]
    b += [rect(26, 28, 5, 37, CYAN, 2), txt(46, 55, "Commit activity", 29, INK, True),
          txt(w-28, 54, "PUBLIC REPOSITORIES", 19, MUTED, True, "end", True)]
    b += [rect(28, 84, 267, 226, SURFACE, 12, LINE),
          txt(49, 142, data["commits"], 57, CYAN, True),
          txt(49, 174, "Authored commits", 21, INK),
          txt(49, 215, data["public_repositories"], 34, VIOLET, True),
          txt(49, 242, "Public repositories", 21, INK),
          txt(49, 282, "Last 12 calendar months", 16, MUTED, mono=True)]
    values=[int(m["commits"]) for m in data["months"]]
    maxval=max(values, default=0)
    raw_step=max(1, math.ceil(maxval/5))
    # Round up tick interval for clean axis values.
    magnitude=10**int(math.floor(math.log10(raw_step)))
    step=next(k*magnitude for k in [1,2,5,10] if k*magnitude>=raw_step)
    cap=max(5*step, maxval)
    plot_x, plot_y, plot_w, plot_h = 355, 88, 883, 203
    for v in range(0, cap+1, step):
        y=plot_y+plot_h-(v/cap)*plot_h
        b.append(f'<line x1="{plot_x}" y1="{y:.1f}" x2="{plot_x+plot_w}" y2="{y:.1f}" stroke="{LINE}" stroke-width="1"/>')
        b.append(txt(plot_x-12,round(y+6),v,17,MUTED,False,"end",True))
    bw=32
    stride=plot_w/12
    first=data["months"][0]["month"]
    last=data["months"][-1]["month"]
    for i, m in enumerate(data["months"]):
        v=int(m["commits"])
        x=plot_x+stride*(i+0.5)
        height=(v/cap)*plot_h
        if v:
            b.append(rect(round(x-bw/2),round(plot_y+plot_h-height),bw,max(2,round(height)),CYAN if i==len(values)-1 else VIOLET,5))
            b.append(txt(round(x),round(plot_y+plot_h-height-8),v,20,INK,True,"middle",True))
        else:
            b.append(rect(round(x-bw/2),plot_y+plot_h-2,bw,2,LINE,1))
        month=calendar.month_abbr[int(m["month"][5:7])]
        b.append(txt(round(x),plot_y+plot_h+28,month,17,MUTED,False,"middle",True))
    b += [txt(28,346,"Default-branch commits authored in owned public, non-fork repositories.",19,MUTED),
          txt(w-28,346,f"{first} — {last}   |   Updated {data['updated']}",17,MUTED,False,"end",True)]
    return svg(w,h,"Public commit activity",f"{data['commits']} authored commits across the last 12 calendar months and {data['public_repositories']} public repositories. "+", ".join(m["month"]+": "+str(m["commits"]) for m in data["months"]),b)


def lang_chart(data):
    langs=sorted(data["languages"].items(),key=lambda x:(-x[1],x[0]))
    total=sum(v for _,v in langs)
    if len(langs)>6:
        langs=langs[:5]+[("Other",sum(v for _,v in langs[5:]))]
    w,h=1280,max(320,105+len(langs)*43)
    b=[rect(1,1,w-2,h-2,BG,16,LINE),rect(26,28,5,37,VIOLET,2),
       txt(46,55,"Primary languages",29,INK,True),
       txt(w-28,54,"BY REPOSITORY",19,MUTED,True,"end",True)]
    b.append(rect(28,82,388,h-112,SURFACE,12,LINE))
    cx,cy,r=222,82+(h-112)//2, min(77,(h-112)//2-22)
    circumference=2*math.pi*r
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE}" stroke-width="33"/>')
    offset=0
    for i,(name,count) in enumerate(langs):
        color=COLORS.get(name,EXTRA_COLORS[i%len(EXTRA_COLORS)])
        arc=circumference*count/total if total else 0
        if arc:
            b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{color}" stroke-width="33" stroke-dasharray="{max(0,arc-3):.3f} {circumference-max(0,arc-3):.3f}" stroke-dashoffset="{-offset:.3f}" transform="rotate(-90 {cx} {cy})"/>')
            offset+=arc
    b += [txt(cx,cy-3,total,41,INK,True,"middle"),
          txt(cx,cy+23,"classified repos",15,MUTED,False,"middle")]
    for i,(name,count) in enumerate(langs):
        y=100+i*43
        color=COLORS.get(name,EXTRA_COLORS[i%len(EXTRA_COLORS)])
        b += [rect(456,y-17,21,21,color,5),txt(494,y,name,24,INK,True),txt(995,y,f"{count} repo" if count == 1 else f"{count} repos",22,MUTED,False,"end",True),
              txt(1222,y,f"{count/total:.1%}" if total else "0%",24,color,True,"end",True)]
        b.append(f'<line x1="456" y1="{y+15}" x2="1222" y2="{y+15}" stroke="{LINE}" stroke-width="1"/>')
    b.append(txt(456,h-30,"Repository counts, not proficiency or source-code volume.",19,MUTED))
    return svg(w,h,"Primary language distribution",", ".join(f"{n}: {c} repositories" for n,c in langs)+f"; {total} repositories classified.",b)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--render-only", action="store_true", help="Render the existing verified JSON snapshot.")
    opts=parser.parse_args()
    ASSETS.mkdir(exist_ok=True)
    if opts.render_only:
        data=json.loads(DATA_FILE.read_text(encoding="utf-8"))
    else:
        today=dt.datetime.now(dt.timezone.utc).date()
        data=collect(today)
        old=json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {}
        old_comparable={k:v for k,v in old.items() if k not in ("updated","stars")}
        new_comparable={k:v for k,v in data.items() if k!="updated"}
        if old_comparable == new_comparable:
            # Keep the last meaningful update date and avoid synthetic commits.
            data=old
        else:
            DATA_FILE.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (ASSETS/"commit-activity.svg").write_text(activity(data),encoding="utf-8")
    (ASSETS/"language-distribution.svg").write_text(lang_chart(data),encoding="utf-8")


if __name__=="__main__":
    main()
