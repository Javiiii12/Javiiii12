# -*- coding: utf-8 -*-
"""Genera las tarjetas de metricas del perfil (stats + top languages).

Uso local:
    GITHUB_TOKEN=$(gh auth token --user Javiiii12) python scripts/generate_stats.py
En GitHub Actions lo ejecuta .github/workflows/stats.yml con el token del repo.
"""
import json
import os
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path

LOGIN = "Javiiii12"
API = "https://api.github.com"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
UA = "Javiiii12-profile-metrics"

THEMES = {
    "dark": {
        "bg": "#020617", "panel": "#0B1220", "border": "#1E293B", "grid": "#334155",
        "text": "#F8FAFC", "muted": "#94A3B8", "dim": "#64748B",
        "cyan": "#22D3EE", "green": "#4ADE80", "amber": "#FBBF24",
        "langs": {
            "TypeScript": "#60A5FA", "JavaScript": "#FDE047", "HTML": "#FB923C",
            "CSS": "#C084FC", "Python": "#38BDF8", "PHP": "#A78BFA",
            "Java": "#F87171", "SCSS": "#F472B6", "Shell": "#4ADE80",
        },
    },
    "light": {
        "bg": "#F8FAFC", "panel": "#FFFFFF", "border": "#E2E8F0", "grid": "#94A3B8",
        "text": "#0F172A", "muted": "#475569", "dim": "#64748B",
        "cyan": "#0891B2", "green": "#16A34A", "amber": "#D97706",
        "langs": {
            "TypeScript": "#2563EB", "JavaScript": "#CA8A04", "HTML": "#EA580C",
            "CSS": "#9333EA", "Python": "#0284C7", "PHP": "#7C3AED",
            "Java": "#DC2626", "SCSS": "#DB2777", "Shell": "#16A34A",
        },
    },
}

FF = "'JetBrains Mono','SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace"


def request(url, data=None):
    headers = {"User-Agent": UA, "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    body = None
    if data is not None:
        body = json.dumps(data).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def graphql(query, variables):
    payload = request(f"{API}/graphql", {"query": query, "variables": variables})
    if "errors" in payload:
        raise RuntimeError(payload["errors"])
    return payload["data"]


def fmt(n):
    return f"{n:,}".replace(",", ".")


def get_data():
    user = request(f"{API}/users/{LOGIN}")
    repos = request(f"{API}/users/{LOGIN}/repos?per_page=100&type=owner")

    langs = defaultdict(int)
    for repo in repos:
        if repo.get("fork"):
            continue
        data = request(f"{API}/repos/{LOGIN}/{repo['name']}/languages")
        for lang, size in data.items():
            langs[lang] += size

    q = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """
    data = graphql(q, {"login": LOGIN})
    cal = data["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    counts = [(date.fromisoformat(d["date"]), d["contributionCount"]) for d in days]

    longest = current = 0
    prev = None
    for day, count in counts:
        if count > 0:
            if prev is not None and (day - prev).days == 1 and prev_count > 0:
                current += 1
            else:
                current = 1
            longest = max(longest, current)
        else:
            current = 0
        prev, prev_count = day, count

    total_lang = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)[:5]
    active_days = sum(1 for _, count in counts if count > 0)

    return {
        "repos": len([r for r in repos if not r.get("fork")]),
        "contributions": cal["totalContributions"],
        "active_days": active_days,
        "longest": longest,
        "langs": top,
        "total_lang": total_lang,
        "updated": counts[-1][0].isoformat() if counts else date.today().isoformat(),
    }


def card(theme, d):
    c = THEMES[theme]
    boxes = [
        ("CONTRIBUTIONS_12M", fmt(d["contributions"]), c["cyan"]),
        ("ACTIVE_DAYS_12M", fmt(d["active_days"]), c["green"]),
        ("LONGEST_STREAK", f'{d["longest"]}d', c["amber"]),
        ("PUBLIC_REPOS", fmt(d["repos"]), c["text"]),
    ]
    box_svg = []
    for i, (label, value, color) in enumerate(boxes):
        x = 40 + (i % 2) * 270
        y = 112 + (i // 2) * 82
        box_svg.append(
            f'<rect x="{x}" y="{y}" width="250" height="70" rx="9" fill="{c["panel"]}" stroke="{c["border"]}"/>'
            f'<text x="{x + 18}" y="{y + 30}" font-family="{FF}" font-size="10" fill="{c["dim"]}" letter-spacing="2">{label}</text>'
            f'<text x="{x + 18}" y="{y + 58}" font-family="{FF}" font-size="28" font-weight="800" fill="{color}">{value}</text>'
        )

    bars = []
    for i, (lang, size) in enumerate(d["langs"]):
        pct = size / d["total_lang"] * 100
        y = 126 + i * 29
        color = c["langs"].get(lang, c["muted"])
        w = max(6, round(pct / 100 * 500))
        bars.append(
            f'<text x="620" y="{y}" font-family="{FF}" font-size="12" fill="{c["muted"]}">{lang}</text>'
            f'<text x="1120" y="{y}" text-anchor="end" font-family="{FF}" font-size="11" fill="{c["dim"]}">{pct:.1f}%</text>'
            f'<rect x="620" y="{y + 7}" width="500" height="6" rx="3" fill="{c["border"]}" opacity="0.55"/>'
            f'<rect x="620" y="{y + 7}" width="{w}" height="6" rx="3" fill="{color}"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="320" viewBox="0 0 1180 320" role="img" aria-label="GitHub metrics of {LOGIN}">
<defs>
  <clipPath id="frame"><rect width="1180" height="320" rx="18"/></clipPath>
  <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
    <circle cx="1.5" cy="1.5" r="1" fill="{c['grid']}" opacity="0.4"/>
  </pattern>
  <radialGradient id="fade" cx="40%" cy="20%" r="90%">
    <stop offset="0%" stop-color="#fff" stop-opacity="0.8"/>
    <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <mask id="gridMask"><rect width="1180" height="320" fill="url(#fade)"/></mask>
  <radialGradient id="glow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c['cyan']}" stop-opacity="0.12"/>
    <stop offset="100%" stop-color="{c['cyan']}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{c['cyan']}"/>
    <stop offset="100%" stop-color="{c['green']}"/>
  </linearGradient>
</defs>
<g clip-path="url(#frame)">
  <rect width="1180" height="320" fill="{c['bg']}"/>
  <rect width="1180" height="320" fill="url(#dots)" mask="url(#gridMask)"/>
  <ellipse cx="300" cy="140" rx="320" ry="240" fill="url(#glow)"/>

  <circle cx="28" cy="27" r="5" fill="{c['amber']}" opacity="0.9"/>
  <circle cx="46" cy="27" r="5" fill="{c['green']}" opacity="0.9"/>
  <circle cx="64" cy="27" r="5" fill="{c['cyan']}" opacity="0.9"/>
  <text x="590" y="32" text-anchor="middle" font-family="{FF}" font-size="12" fill="{c['muted']}" letter-spacing="1.5">javier@jmv: ~/metrics &#8212; auto</text>
  <text x="1132" y="32" text-anchor="end" font-family="{FF}" font-size="10.5" fill="{c['green']}" letter-spacing="1.5">[ UPDATED {d['updated']} ]</text>
  <line x1="0" y1="54" x2="1180" y2="54" stroke="{c['border']}"/>

  <text x="40" y="94" font-family="{FF}" font-size="11" fill="{c['cyan']}" letter-spacing="3">// ACTIVITY_LOG</text>
  <text x="620" y="94" font-family="{FF}" font-size="11" fill="{c['cyan']}" letter-spacing="3">// TOP_LANGUAGES</text>
  <text x="1120" y="94" text-anchor="end" font-family="{FF}" font-size="10" fill="{c['dim']}" letter-spacing="1.5">{fmt(d['total_lang'])} BYTES</text>

  {''.join(box_svg)}
  {''.join(bars)}

  <line x1="594" y1="84" x2="594" y2="258" stroke="{c['border']}" opacity="0.9"/>

  <line x1="0" y1="286" x2="1180" y2="286" stroke="{c['border']}"/>
  <line x1="0" y1="286" x2="1180" y2="286" stroke="url(#accent)" opacity="0.5"/>
  <text x="40" y="309" font-family="{FF}" font-size="10.5" fill="{c['dim']}" letter-spacing="1">github.com/{LOGIN}</text>
  <text x="590" y="309" text-anchor="middle" font-family="{FF}" font-size="10.5" fill="{c['dim']}" letter-spacing="2">[ AUTO-GENERATED &#183; GITHUB ACTIONS ]</text>
  <text x="1140" y="309" text-anchor="end" font-family="{FF}" font-size="10.5" fill="{c['dim']}" letter-spacing="1">JMV // {d['updated'][:4]}</text>
</g>
<rect x="0.5" y="0.5" width="1179" height="319" rx="18" fill="none" stroke="{c['border']}"/>
</svg>
'''


def main():
    d = get_data()
    for theme in ("dark", "light"):
        (ASSETS / f"stats-{theme}.svg").write_text(card(theme, d), encoding="utf-8")
    print(
        f"OK · contribs={d['contributions']} active_days={d['active_days']} "
        f"longest={d['longest']} repos={d['repos']} langs={len(d['langs'])}"
    )


if __name__ == "__main__":
    main()
