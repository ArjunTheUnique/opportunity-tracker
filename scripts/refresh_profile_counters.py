#!/usr/bin/env python3
"""Refresh profile/assets/github-counters.svg with live GitHub numbers (pastel paper theme).

Runs in GitHub Actions (.github/workflows/refresh-counters.yml) or locally:
    GITHUB_TOKEN=... python3 scripts/refresh_counters.py
Standard library only.
"""
import json
import os
import urllib.request

LOGIN = os.environ.get("GH_LOGIN", "ArjunTheUnique")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN", "")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "profile", "assets", "github-counters.svg")

FONT = "'Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
SERIF = "Garamond,'EB Garamond','Adobe Garamond Pro','Palatino Linotype',Palatino,'Book Antiqua',Baskerville,Georgia,serif"
TEXT = "#2B2A26"
MUTED = "#5C5546"
TILE_TINTS = ["#FBEDE2", "#E9F1F3", "#FBF4DD", "#EFF4E8"]

_uid = [0]


def uid(p="u"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def odometer(x, y, digits, size=32, color=TEXT, weight=700, dur=18.0, begin=0.0, cycles=2):
    cw = round(size * 0.60, 2)
    ch = round(size * 1.08, 2)
    out = []
    for i, dch in enumerate(digits):
        d = int(dch)
        cx = x + i * cw
        cid = uid("od")
        total = cycles * 10 + d
        Y = total * ch
        rows = "".join(
            f'<text x="{cx + cw / 2:.1f}" y="{y + ch * 0.80 + k * ch:.1f}" text-anchor="middle" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}">{k % 10}</text>'
            for k in range(total + 1)
        )
        out.append(
            f'<clipPath id="{cid}"><rect x="{cx:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{ch:.1f}"/></clipPath>'
            f'<g clip-path="url(#{cid})"><g>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;0 0;0 -{Y:.1f};0 -{Y:.1f};0 0" keyTimes="0;0.03;0.20;0.98;1" '
            f'dur="{dur}s" begin="{begin}s" repeatCount="indefinite" calcMode="spline" '
            f'keySplines="0 0 1 1;0.18 0.82 0.3 1;0 0 1 1;0 0 1 1"/>{rows}</g></g>'
        )
    return "".join(out)


def build(repos, contribs, followers, stars):
    W, H = 1000, 220
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="{FONT}" role="img" '
         f'aria-label="GitHub counters: public repositories, contributions, followers and stars">']
    o.append(f'''<defs>
  <clipPath id="frameclip"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <linearGradient id="bgGrad" x1="0" y1="0" x2="0.25" y2="1"><stop offset="0" stop-color="#F7F0DE"/><stop offset="0.55" stop-color="#F2E9D3"/><stop offset="1" stop-color="#EEE3C9"/></linearGradient>
  <linearGradient id="cardGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFDF8"/><stop offset="1" stop-color="#FBF4E5"/></linearGradient>
  <linearGradient id="blobA" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F7C6A8"/><stop offset="1" stop-color="#EE8F79"/></linearGradient>
  <linearGradient id="blobB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#BFE0EA"/><stop offset="1" stop-color="#8FC3D6"/></linearGradient>
  <linearGradient id="blobC" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FBF0C4"/><stop offset="1" stop-color="#F2DC98"/></linearGradient>
  <linearGradient id="ribbonGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#F3B79B"><animate attributeName="stop-color" values="#F3B79B;#F5E3A6;#A9D4E3;#F3B79B" dur="14s" repeatCount="indefinite"/></stop>
    <stop offset="0.5" stop-color="#A9D4E3"><animate attributeName="stop-color" values="#A9D4E3;#F3B79B;#C7DDBF;#A9D4E3" dur="14s" repeatCount="indefinite"/></stop>
    <stop offset="1" stop-color="#F5E3A6"><animate attributeName="stop-color" values="#F5E3A6;#C7DDBF;#F3B79B;#F5E3A6" dur="14s" repeatCount="indefinite"/></stop>
  </linearGradient>
</defs>''')
    o.append(f'<rect width="{W}" height="{H}" rx="18" fill="url(#bgGrad)"/>')
    o.append('<g clip-path="url(#frameclip)">'
             '<rect x="760" y="-200" width="320" height="320" rx="80" fill="url(#blobB)" opacity="0.45" transform="rotate(16 920 -40)"/>'
             '<rect x="-150" y="90" width="300" height="300" rx="76" fill="url(#blobA)" opacity="0.4" transform="rotate(22 0 240)"/>'
             '<rect x="640" y="28" width="66" height="12" rx="6" fill="url(#blobC)" opacity="0.6" transform="rotate(-18 673 34)"/>'
             '</g>')
    o.append(f'<text x="44" y="52" font-size="22" font-weight="700" letter-spacing="0.3" fill="{TEXT}" font-family="{SERIF}">GitHub in numbers</text>')
    o.append(f'<text x="44" y="74" font-size="12.5" fill="{MUTED}">live counters · refreshed every morning by a workflow</text>')
    items = [(str(repos), "Public repositories", "since May 2024"),
             (str(contribs), "Contributions", "last 12 months"),
             (str(followers), "Followers", "thank you — follow along"),
             (str(stars), "Stars", "none yet · be the first")]
    for i, (val, lab, sub) in enumerate(items):
        x = 44 + i * 232
        y = 92
        o.append(f'<rect x="{x}" y="{y}" width="216" height="104" rx="16" fill="{TILE_TINTS[i % 4]}" stroke="#E7DCC6" stroke-width="1.2"/>')
        o.append(odometer(x + 16, y + 14, val, size=40, color=TEXT, dur=14.0, begin=-(0.5 * i)))
        o.append(f'<text x="{x + 16}" y="{y + 80}" font-size="13.5" font-weight="600" fill="{TEXT}">{esc(lab)}</text>')
        o.append(f'<text x="{x + 16}" y="{y + 97}" font-size="11" fill="{MUTED}">{esc(sub)}</text>')
    o.append(f'<rect x="44" y="204" width="{W - 88}" height="8" rx="4" fill="url(#ribbonGrad)"/>')
    o.append('</svg>')
    return "\n".join(o)


def api(url, data=None):
    req = urllib.request.Request(url, data=data)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "profile-counters")
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    user = api(f"https://api.github.com/users/{LOGIN}")
    repos = int(user.get("public_repos", 0))
    followers = int(user.get("followers", 0))

    stars = 0
    page = 1
    while True:
        batch = api(f"https://api.github.com/users/{LOGIN}/repos?per_page=100&page={page}")
        if not batch:
            break
        stars += sum(int(r.get("stargazers_count", 0)) for r in batch)
        if len(batch) < 100:
            break
        page += 1

    q = json.dumps({"query": 'query { user(login: "%s") { contributionsCollection '
                             '{ contributionCalendar { totalContributions } } } }' % LOGIN}).encode()
    try:
        g = api("https://api.github.com/graphql", data=q)
        contribs = int(g["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"])
    except Exception as e:
        print("contributions query failed:", e)
        return 1

    svg = build(repos, contribs, followers, stars)
    old = open(OUT).read() if os.path.exists(OUT) else ""
    if old != svg:
        open(OUT, "w").write(svg)
        print(f"updated: repos={repos} contributions={contribs} followers={followers} stars={stars}")
    else:
        print("no change")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
