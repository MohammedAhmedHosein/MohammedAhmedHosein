#!/usr/bin/env python3
"""
Generate an animated, theme-matched stats panel (stats.svg, stats-light.svg) from PUBLIC GitHub data.

Replaces the third-party stats cards, which often fail ("Could not fetch total commits").
Only public endpoints are used (no private repositories, no token needed):
  /users/{u}, /users/{u}/repos, /repos/{r}/languages, /repos/{r}/releases, /search/commits.
Palette and fonts come from generate_projects.py so both panels always match.
"""
import json, math, os, sys, urllib.request
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_projects as gp  # noqa: E402

USER = os.environ.get("PROFILE_USER", "MohammedAhmedHosein")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def gh(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "stats-panel"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=20) as r:
        return json.load(r)


def collect():
    api = "https://api.github.com"
    user = gh(f"{api}/users/{USER}")
    repos = [r for r in gh(f"{api}/users/{USER}/repos?type=owner&per_page=100") if not r.get("fork") and not r.get("private")]
    languages, releases, latest = {}, 0, None
    for r in repos:
        if r["name"] == USER:
            continue  # the profile repository itself
        try:
            for lang, size in gh(f"{api}/repos/{r['full_name']}/languages").items():
                languages[lang] = languages.get(lang, 0) + size
            rel = gh(f"{api}/repos/{r['full_name']}/releases?per_page=100")
            releases += len(rel)
            for x in rel:
                if latest is None or x["published_at"] > latest[2]:
                    latest = (r["name"], x["tag_name"], x["published_at"])
        except Exception as e:
            print(f"warn: {r['full_name']}: {e}", file=sys.stderr)

    def count(q):
        try:
            return gh(f"{api}/search/{q}")["total_count"]
        except Exception as e:
            print(f"warn: search {q}: {e}", file=sys.stderr)
            return None

    return {
        "repos": len([r for r in repos if r["name"] != USER]),
        "stars": sum(r.get("stargazers_count", 0) for r in repos),
        "followers": user.get("followers", 0),
        "commits": count(f"commits?q=author:{USER}&per_page=1"),
        "since": (user.get("created_at") or "")[:4],
        "releases": releases,
        "languages": languages,
        "latest": latest,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }


W, H, M = 1180, 282, 5
LANG_COLORS = ["VIOLET", "CYAN", "EMERALD", "#6366F1", "#F59E0B", "#64748B"]


def color(name):
    return name if name.startswith("#") else getattr(gp, name)


def fmt(n):
    if n is None:
        return "–"
    if isinstance(n, str):
        return n
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


def build(d, theme):
    gp.set_theme(theme)
    esc = gp.esc
    s = []
    a = s.append
    gid = f"stats_acc_{theme}"
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{gp.FONT}" role="img" aria-label="GitHub stats">')
    a(f'<rect width="{W}" height="{H}" fill="{gp.BG}"/>')
    a(f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">'
      f'<stop offset="0" stop-color="{gp.VIOLET2}"><animate attributeName="stop-color" values="{gp.VIOLET2};{gp.CYAN};{gp.EMERALD};{gp.VIOLET2}" dur="10s" repeatCount="indefinite"/></stop>'
      f'<stop offset="1" stop-color="{gp.EMERALD}"><animate attributeName="stop-color" values="{gp.EMERALD};{gp.VIOLET2};{gp.CYAN};{gp.EMERALD}" dur="10s" repeatCount="indefinite"/></stop>'
      '</linearGradient></defs>')
    a(f'<text x="{M+2}" y="18" font-size="11" letter-spacing="2" fill="{gp.CYAN}">STATS.LIVE</text>')
    a(f'<text x="{M+108}" y="18" font-size="10" fill="{gp.DIM}">./stats.sh --public</text>')
    a(f'<line x1="{M}" y1="28" x2="{W-M}" y2="28" stroke="url(#{gid})" stroke-width="1.5" opacity="0.7"/>')

    # left: six metric tiles in a 3 x 2 grid
    tiles = [("REPOS", d["repos"], "public, own"), ("STARS", d["stars"], "earned"), ("FOLLOWERS", d["followers"], "on GitHub"),
             ("COMMITS", d["commits"], "public, all time"), ("ON GITHUB SINCE", d["since"], "building in public"), ("RELEASES", d["releases"], "shipped")]
    tw, th, gap = 186, 96, 12
    for i, (label, value, note) in enumerate(tiles):
        x, y, b = M + (i % 3) * (tw + gap), 42 + (i // 3) * (th + gap), 0.2 + i * 0.12
        accent = color(["CYAN", "VIOLET", "EMERALD"][i % 3])
        a(f'<g opacity="0" transform="translate({x},{y + 8})"><animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{b:.2f}s" fill="freeze"/>'
          f'<animateTransform attributeName="transform" type="translate" from="{x} {y + 8}" to="{x} {y}" dur="0.5s" begin="{b:.2f}s" fill="freeze"/>')
        a(f'<rect width="{tw}" height="{th}" rx="12" fill="{gp.PANEL}" stroke="{gp.STROKE}">'
          f'<animate attributeName="stroke" values="{gp.STROKE_LO};{gp.STROKE_HI};{gp.STROKE_LO}" dur="4.5s" begin="{b + i * 0.6:.2f}s" repeatCount="indefinite"/></rect>')
        a(f'<rect x="14" y="16" width="3" height="20" rx="1.5" fill="{accent}"/>')
        a(f'<text x="24" y="31" font-size="10" letter-spacing="1.5" fill="{gp.MUTED}">{esc(label)}</text>')
        a(f'<text x="16" y="70" font-size="30" font-weight="700" fill="{gp.TEXT}">{esc(fmt(value))}</text>')
        a(f'<text x="16" y="86" font-size="10" fill="{gp.DIM}">{esc(note)}</text>')
        a('</g>')

    # right: language bar and legend from public repositories
    lx, lw = M + 3 * (tw + gap) + 6, W - M - (M + 3 * (tw + gap) + 6)
    a(f'<g opacity="0" transform="translate({lx},42)"><animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="0.5s" fill="freeze"/>')
    a(f'<rect width="{lw}" height="{2 * th + gap}" rx="12" fill="{gp.PANEL}" stroke="{gp.STROKE}"/>')
    a(f'<rect width="{lw}" height="30" rx="12" fill="{gp.PANEL_BAR}"/><rect y="18" width="{lw}" height="12" fill="{gp.PANEL_BAR}"/>')
    a(f'<line x1="0" y1="30" x2="{lw}" y2="30" stroke="{gp.BARLINE}"/>')
    a(f'<text x="16" y="19" font-size="10" fill="{gp.MUTED}"><tspan fill="{gp.CYAN}">&#8226;</tspan> languages --public --by-bytes</text>')
    total = sum(d["languages"].values()) or 1
    top = sorted(d["languages"].items(), key=lambda kv: -kv[1])[:6]
    bar_x, bar_w, offset = 16, lw - 32, 0.0
    a(f'<rect x="{bar_x}" y="48" width="{bar_w}" height="10" rx="5" fill="{gp.RING_BG}"/>')
    for i, (lang, size) in enumerate(top):
        w = bar_w * size / total
        col = color(LANG_COLORS[i])
        a(f'<rect x="{bar_x + offset:.1f}" y="48" width="0" height="10" fill="{col}">'
          f'<animate attributeName="width" from="0" to="{w:.1f}" dur="0.9s" begin="{0.7 + i * 0.12:.2f}s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines="0.4 0 0.2 1"/></rect>')
        offset += w
        cx, cy = 16 + (i % 2) * (lw / 2), 86 + (i // 2) * 30
        a(f'<circle cx="{cx + 5:.0f}" cy="{cy - 4}" r="5" fill="{col}"/>')
        a(f'<text x="{cx + 18:.0f}" y="{cy}" font-size="13" fill="{gp.TEXT}">{esc(lang)}</text>')
        a(f'<text x="{cx + lw / 2 - 40:.0f}" y="{cy}" font-size="12" fill="{gp.MUTED}" text-anchor="end">{100 * size / total:.1f}%</text>')
    a('</g>')

    # footer: latest release with a live dot
    if d.get("latest"):
        repo, tag, when = d["latest"]
        a(f'<circle cx="{M + 9}" cy="{H - 16}" r="3.5" fill="{gp.EMERALD}"><animate attributeName="opacity" values="1;0.25;1" dur="1.8s" repeatCount="indefinite"/></circle>')
        a(f'<text x="{M + 20}" y="{H - 12}" font-size="11" fill="{gp.MUTED}">latest release <tspan fill="{gp.TEXT}">{esc(repo)} {esc(tag)}</tspan>'
          f'<tspan fill="{gp.DIM}">  ·  updated {esc(d["updated"])}</tspan></text>')
    a('</svg>')
    return "".join(s)


if __name__ == "__main__":
    outdir = sys.argv[1] if len(sys.argv) > 1 else "."
    data = collect()
    print(json.dumps({k: v for k, v in data.items() if k != "languages"}))
    for theme, name in (("dark", "stats.svg"), ("light", "stats-light.svg")):
        svg = build(data, theme)
        with open(os.path.join(outdir, name), "w") as f:
            f.write(svg)
        print(f"wrote {name}: {len(svg) // 1024}KB")
