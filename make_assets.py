# -*- coding: utf-8 -*-
"""Genera la portada y los titulos SVG del perfil de GitHub de Javiiii12."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

THEMES = {
    "dark": {
        "bg": "#020617", "panel": "#0B1220", "panel2": "#0F172A",
        "border": "#1E293B", "grid": "#334155",
        "text": "#F8FAFC", "muted": "#94A3B8", "dim": "#64748B",
        "cyan": "#22D3EE", "green": "#4ADE80", "amber": "#FBBF24", "red": "#F87171",
    },
    "light": {
        "bg": "#F8FAFC", "panel": "#FFFFFF", "panel2": "#F1F5F9",
        "border": "#E2E8F0", "grid": "#94A3B8",
        "text": "#0F172A", "muted": "#475569", "dim": "#64748B",
        "cyan": "#0891B2", "green": "#16A34A", "amber": "#D97706", "red": "#DC2626",
    },
}

FF = "'JetBrains Mono','SFMono-Regular',Menlo,Consolas,'Liberation Mono',monospace"


def hero(theme: str) -> str:
    c = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="620" viewBox="0 0 1180 620" role="img" aria-label="Javier MV - Cybersecurity Specialist and Full Stack Developer">
<defs>
  <clipPath id="frame"><rect width="1180" height="620" rx="18"/></clipPath>
  <clipPath id="portrait"><rect x="56" y="96" width="330" height="400" rx="10"/></clipPath>
  <pattern id="dots" width="26" height="26" patternUnits="userSpaceOnUse">
    <circle cx="1.5" cy="1.5" r="1" fill="{c['grid']}" opacity="0.45"/>
  </pattern>
  <radialGradient id="fade" cx="28%" cy="32%" r="85%">
    <stop offset="0%" stop-color="#fff" stop-opacity="0.9"/>
    <stop offset="60%" stop-color="#fff" stop-opacity="0.25"/>
    <stop offset="100%" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <mask id="gridMask"><rect width="1180" height="620" fill="url(#fade)"/></mask>
  <radialGradient id="glowCyan" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c['cyan']}" stop-opacity="0.16"/>
    <stop offset="100%" stop-color="{c['cyan']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="glowGreen" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{c['green']}" stop-opacity="0.12"/>
    <stop offset="100%" stop-color="{c['green']}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{c['cyan']}"/>
    <stop offset="100%" stop-color="{c['green']}"/>
  </linearGradient>
  <linearGradient id="photoShade" x1="0" y1="0" x2="0" y2="1">
    <stop offset="55%" stop-color="{c['bg']}" stop-opacity="0"/>
    <stop offset="100%" stop-color="{c['bg']}" stop-opacity="0.55"/>
  </linearGradient>
</defs>

<g clip-path="url(#frame)">
  <rect width="1180" height="620" fill="{c['bg']}"/>
  <rect width="1180" height="620" fill="url(#dots)" mask="url(#gridMask)"/>
  <ellipse cx="250" cy="300" rx="330" ry="300" fill="url(#glowCyan)"/>
  <ellipse cx="980" cy="540" rx="360" ry="260" fill="url(#glowGreen)"/>

  <!-- barra de terminal -->
  <circle cx="28" cy="27" r="5" fill="{c['red']}" opacity="0.9"/>
  <circle cx="46" cy="27" r="5" fill="{c['amber']}" opacity="0.9"/>
  <circle cx="64" cy="27" r="5" fill="{c['green']}" opacity="0.9"/>
  <text x="590" y="32" text-anchor="middle" font-family="{FF}" font-size="12" fill="{c['muted']}" letter-spacing="1.5">javier@jmv: ~/profile &#8212; zsh</text>
  <text x="1132" y="32" text-anchor="end" font-family="{FF}" font-size="11" fill="{c['green']}" letter-spacing="2">&#9679; SECURE_SESSION</text>
  <line x1="0" y1="54" x2="1180" y2="54" stroke="{c['border']}"/>

  <!-- avatar / monograma JMV (sin foto) -->
  <rect x="54" y="94" width="334" height="404" rx="12" fill="{c['panel']}" stroke="{c['border']}"/>
  <g clip-path="url(#portrait)">
    <rect x="56" y="96" width="330" height="400" fill="{c['panel2']}"/>
    <rect x="56" y="96" width="330" height="400" fill="url(#dots)" opacity="0.5"/>
    <circle cx="221" cy="300" r="128" fill="url(#glowCyan)"/>
    <circle cx="221" cy="300" r="122" fill="none" stroke="{c['border']}"/>
    <circle cx="221" cy="300" r="104" fill="none" stroke="{c['cyan']}" opacity="0.22" stroke-dasharray="2 7"/>
    <text x="221" y="318" text-anchor="middle" font-family="{FF}" font-size="96" font-weight="800" fill="{c['cyan']}" letter-spacing="6">JMV</text>
    <line x1="146" y1="342" x2="296" y2="342" stroke="url(#accent)" stroke-width="2"/>
    <text x="221" y="365" text-anchor="middle" font-family="{FF}" font-size="9" fill="{c['muted']}" letter-spacing="3">CYBERSECURITY</text>
    <text x="221" y="381" text-anchor="middle" font-family="{FF}" font-size="9" fill="{c['dim']}" letter-spacing="3">FULL STACK</text>
    <path d="M96 136 h-24 v-24" fill="none" stroke="{c['cyan']}" stroke-width="1.5" opacity="0.45"/>
    <path d="M346 136 h24 v-24" fill="none" stroke="{c['cyan']}" stroke-width="1.5" opacity="0.45"/>
    <path d="M96 456 h-24 v24" fill="none" stroke="{c['cyan']}" stroke-width="1.5" opacity="0.45"/>
    <path d="M346 456 h24 v24" fill="none" stroke="{c['cyan']}" stroke-width="1.5" opacity="0.45"/>
  </g>
  <rect x="56" y="96" width="330" height="400" rx="10" fill="none" stroke="{c['cyan']}" opacity="0.35"/>

  <!-- esquinas -->
  <g stroke="{c['cyan']}" stroke-width="2" fill="none" opacity="0.85">
    <path d="M44 118 V84 H78"/>
    <path d="M364 84 H398 V118"/>
    <path d="M44 474 V508 H78"/>
    <path d="M364 508 H398 V474"/>
  </g>

  <!-- identidad -->
  <text x="430" y="132" font-family="{FF}" font-size="12" fill="{c['green']}" letter-spacing="3.5">[ CYBERSECURITY SPECIALIST ]</text>
  <text x="428" y="232" font-family="{FF}" font-size="54" font-weight="800" fill="{c['text']}" letter-spacing="1">JAVIER <tspan fill="{c['cyan']}">MV</tspan></text>
  <text x="430" y="305" font-family="{FF}" font-size="18" fill="{c['muted']}">Cybersecurity Specialist &amp; Full Stack Developer</text>

  <!-- prompt -->
  <text x="430" y="352" font-family="{FF}" font-size="14" fill="{c['cyan']}">javier@jmv:~$<tspan fill="{c['muted']}"> cat ./profile.json</tspan></text>
  <line x1="430" y1="366" x2="1124" y2="366" stroke="{c['border']}" opacity="0.8"/>

  <g font-family="{FF}" font-size="15" fill="{c['muted']}">
    <text x="430" y="397"><tspan fill="{c['cyan']}">certs</tspan><tspan fill="{c['border']}">   :</tspan> OSWE &#183; OSWP &#183; eCCPT &#183; eWPT &#183; eJPT</text>
    <text x="430" y="431"><tspan fill="{c['cyan']}">focus</tspan><tspan fill="{c['border']}">   :</tspan> Offensive Security &#183; DevSecOps &#183; AI Security</text>
    <text x="430" y="465"><tspan fill="{c['cyan']}">labs</tspan><tspan fill="{c['border']}">    :</tspan> Hack The Box &#183; PortSwigger &#183; YesWeHack</text>
    <text x="430" y="499"><tspan fill="{c['cyan']}">rank</tspan><tspan fill="{c['border']}">    :</tspan> HTB MASTER &#183; LVL 68 &#183; Top 8% Echo Response</text>
  </g>

  <!-- pie -->
  <line x1="0" y1="566" x2="1180" y2="566" stroke="{c['border']}"/>
  <line x1="0" y1="566" x2="1180" y2="566" stroke="url(#accent)" opacity="0.55" stroke-width="1.5"/>
  <g font-family="{FF}" font-size="11.5" fill="{c['muted']}" letter-spacing="1">
    <path d="M56 578h-1.5a1.5 1.5 0 0 0-1.5 1.5v11a1.5 1.5 0 0 0 1.5 1.5h11a1.5 1.5 0 0 0 1.5-1.5v-1.5M68 578h2.5v2.5M70.5 578 61 587.5" fill="none" stroke="{c['muted']}" stroke-width="1.6" stroke-linecap="round"/>
    <text x="82" y="592">github.com/Javiiii12</text>
    <text x="1124" y="592" text-anchor="end">javiiii12.github.io/portfolio-jmv</text>
    <text x="590" y="592" text-anchor="middle" fill="{c['dim']}" letter-spacing="2">[ EST. 2022 ]</text>
  </g>
</g>
<rect x="0.5" y="0.5" width="1179" height="619" rx="18" fill="none" stroke="{c['border']}"/>
</svg>
'''


SECTIONS = [
    ("01", "STACK", "TACTICAL_ARSENAL"),
    ("02", "CERTIFICATIONS", "VERIFIED_CREDENTIALS"),
    ("03", "OPERATIONS", "FIELD_RECORD"),
    ("04", "PROJECTS", "DEPLOYED_SYSTEMS"),
    ("05", "EXPERIENCE", "SERVICE_HISTORY"),
    ("06", "GITHUB_METRICS", "SIGNAL_INTEL"),
    ("07", "CONNECT", "SECURE_CHANNELS"),
]


def title(theme: str, idx: str, name: str, code: str) -> str:
    c = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="96" viewBox="0 0 1180 96" role="img" aria-label="{name.title()}">
  <g font-family="{FF}">
    <text x="0" y="16" font-size="11" fill="{c['cyan']}" letter-spacing="3.5">// {idx} &#183; {code}</text>
    <text x="0" y="64" font-size="34" font-weight="800" fill="{c['text']}" letter-spacing="6">{name}</text>
    <text x="1180" y="62" text-anchor="end" font-size="11" fill="{c['dim']}" letter-spacing="3">[ {idx} / 07 ]</text>
    <line x1="0" y1="82" x2="1180" y2="82" stroke="{c['border']}" stroke-width="1"/>
    <line x1="0" y1="82" x2="130" y2="82" stroke="{c['cyan']}" stroke-width="2"/>
    <line x1="130" y1="82" x2="210" y2="82" stroke="{c['green']}" stroke-width="2" opacity="0.7"/>
    <circle cx="1180" cy="82" r="2.5" fill="{c['cyan']}"/>
  </g>
</svg>
'''


for theme in ("dark", "light"):
    (ASSETS / f"hero-{theme}.svg").write_text(hero(theme), encoding="utf-8")
    for idx, name, code in SECTIONS:
        slug = name.lower().replace("_", "-")
        (ASSETS / f"title-{slug}-{theme}.svg").write_text(
            title(theme, idx, name, code), encoding="utf-8"
        )

print("Assets generados:")
for p in sorted(ASSETS.glob("*.svg")):
    print(f"  {p.name} ({p.stat().st_size / 1024:.1f} KB)")
