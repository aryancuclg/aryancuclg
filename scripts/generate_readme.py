import html
import json
import math
import os
import urllib.error
import urllib.request

USERNAME = os.getenv("GITHUB_USERNAME", "aryancuclg")
TOKEN = os.getenv("GITHUB_TOKEN", "")

LANG_COLORS = {
    "Python": "#3572A5",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "C++": "#F34B7D",
    "C": "#555555",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Shell": "#89E051",
    "Java": "#B07219",
    "Jupyter Notebook": "#DA5B0B",
    "Rust": "#DEA584",
    "Go": "#00ADD8",
}


def github_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-readme-generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_github_data():
    user = github_get(f"https://api.github.com/users/{USERNAME}")
    repos = github_get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner&sort=updated"
    )
    own_repos = [r for r in repos if not r.get("fork")]

    total_stars = sum(r.get("stargazers_count", 0) for r in own_repos)
    total_forks = sum(r.get("forks_count", 0) for r in own_repos)

    top_repos = sorted(
        own_repos,
        key=lambda r: (r.get("stargazers_count", 0), r.get("pushed_at", "")),
        reverse=True,
    )[:4]

    lang_bytes = {}
    for repo in own_repos[:25]:
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            langs = github_get(lang_url)
            for lang, count in langs.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + count
        except urllib.error.URLError:
            continue

    if not lang_bytes:
        for repo in own_repos:
            lang = repo.get("language")
            if lang:
                lang_bytes[lang] = lang_bytes.get(lang, 0) + 1

    total_bytes = sum(lang_bytes.values()) or 1
    sorted_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:5]
    top_languages = [
        {
            "name": lang,
            "bytes": count,
            "pct": round((count / total_bytes) * 100, 1),
            "color": LANG_COLORS.get(lang, "#38BDF8"),
        }
        for lang, count in sorted_langs
    ]

    return {
        "name": user.get("name") or "Aryan Pratap Singh",
        "bio": user.get("bio") or "Frontend or full-stack engineer",
        "public_repos": user.get("public_repos", len(own_repos)),
        "followers": user.get("followers", 0),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "top_repos": top_repos,
        "top_languages": top_languages,
        "total_bytes": total_bytes,
    }


def truncate(text: str, max_len: int) -> str:
    if not text:
        return "No description provided."
    text = " ".join(text.split())
    return text if len(text) <= max_len else text[: max_len - 1].rstrip() + "…"


def svg_defs() -> str:
    return """
  <defs>
    <radialGradient id="nebula-tl" cx="15%" cy="15%" r="65%">
      <stop offset="0%" stop-color="#1A2B52" stop-opacity="0.58"/>
      <stop offset="55%" stop-color="#111729" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#090B10" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebula-br" cx="85%" cy="85%" r="65%">
      <stop offset="0%" stop-color="#281B4B" stop-opacity="0.52"/>
      <stop offset="55%" stop-color="#0E2438" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#090B10" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="border-glow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0.42"/>
      <stop offset="50%" stop-color="#1F293D" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#818CF8" stop-opacity="0.42"/>
    </linearGradient>
    <linearGradient id="bar-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#818CF8"/>
    </linearGradient>
    <linearGradient id="shimmer-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0"/>
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#818CF8" stop-opacity="0"/>
    </linearGradient>
    <filter id="star-glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <style>
      .font-sans { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, Helvetica, Arial, sans-serif; }
      .title { fill: #F8FAFC; font-weight: 700; }
      .muted { fill: #8B949E; }
      .accent { fill: #38BDF8; }
      .card-bg { fill: #0D111A; fill-opacity: 0.86; stroke: #1F293D; stroke-width: 1; }

      @keyframes twinkle {
        0%, 100% { opacity: 0.18; }
        50% { opacity: 0.92; }
      }
      @keyframes pulseNode {
        0%, 100% { transform: scale(1); opacity: 0.75; }
        50% { transform: scale(1.65); opacity: 1; }
      }
      @keyframes dashFlow {
        to { stroke-dashoffset: -24; }
      }
      @keyframes floatSlow {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-4px); }
      }
      @keyframes fillBar {
        from { transform: scaleX(0); }
        to { transform: scaleX(1); }
      }
      @keyframes sweepGlow {
        0%, 100% { opacity: 0.45; }
        50% { opacity: 1; }
      }

      .star-a { animation: twinkle 3.2s ease-in-out infinite; }
      .star-b { animation: twinkle 4.5s ease-in-out 1.1s infinite; }
      .star-c { animation: twinkle 5.3s ease-in-out 2.2s infinite; }
      .constellation-line { animation: dashFlow 2.6s linear infinite; }
      .constellation-group { animation: floatSlow 6s ease-in-out infinite; }
      .node-pulse { transform-box: fill-box; transform-origin: center; animation: pulseNode 2.8s ease-in-out infinite; }
      .bar-anim { transform-box: fill-box; transform-origin: left center; animation: fillBar 1.3s cubic-bezier(0.22, 1, 0.36, 1) forwards; }
      .pill-pulse { animation: sweepGlow 3s ease-in-out infinite; }
    </style>
  </defs>"""


def render_hero_svg(data: dict) -> str:
    stars = []
    classes = ["star-a", "star-b", "star-c"]
    for i in range(65):
        sx = (i * 157 + 43) % 810 + 15
        sy = (i * 97 + 29) % 270 + 15
        r = 0.8 if i % 3 else 1.45
        cls = classes[i % 3]
        stars.append(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#E2E8F0" class="{cls}"/>')

    coords = [(435, 145), (540, 88), (665, 128), (598, 218), (742, 185)]
    lines = []
    for idx in range(len(coords) - 1):
        x1, y1 = coords[idx]
        x2, y2 = coords[idx + 1]
        lines.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#38BDF8" stroke-opacity="0.38" '
            f'stroke-width="1.2" stroke-dasharray="4 4" class="constellation-line"/>'
        )

    nodes = []
    for idx, (cx, cy) in enumerate(coords):
        label = ""
        if idx < len(data["top_repos"]):
            label = html.escape(truncate(data["top_repos"][idx]["name"], 18))
        delay = f"{idx * 0.45:.2f}s"
        nodes.append(
            f'<circle cx="{cx}" cy="{cy}" r="6" fill="#38BDF8" fill-opacity="0.25" class="node-pulse" style="animation-delay:{delay}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="#38BDF8" filter="url(#star-glow)"/>'
            f'<circle cx="{cx}" cy="{cy}" r="1.5" fill="#FFFFFF"/>'
            + (
                f'<text x="{cx + 10}" y="{cy + 4}" class="font-sans muted" font-size="11">{label}</text>'
                if label
                else ""
            )
        )

    stats = [
        ("Public Repos", str(data["public_repos"]), "#38BDF8"),
        ("Total Stars", str(data["total_stars"]), "#FBBF24"),
        ("Followers", str(data["followers"]), "#818CF8"),
        ("Total Forks", str(data["total_forks"]), "#34D399"),
    ]
    stat_rows = []
    for i, (label, val, color) in enumerate(stats):
        y = 118 + i * 38
        stat_rows.append(
            f'<rect x="34" y="{y - 16}" width="250" height="28" rx="7" fill="#121826" fill-opacity="0.78" stroke="#1E293B" stroke-width="1"/>'
            f'<circle cx="50" cy="{y - 2}" r="4" fill="{color}"/>'
            f'<text x="64" y="{y + 2}" class="font-sans muted" font-size="12.5">{label}</text>'
            f'<text x="268" y="{y + 2}" text-anchor="end" class="font-sans title" font-size="13">{val}</text>'
        )

    return f"""<svg width="840" height="300" viewBox="0 0 840 300" fill="none" xmlns="http://www.w3.org/2000/svg">
  {svg_defs()}
  <rect x="0.5" y="0.5" width="839" height="299" rx="16" fill="#090B10" stroke="url(#border-glow)"/>
  <rect x="1" y="1" width="838" height="298" rx="16" fill="url(#nebula-tl)"/>
  <rect x="1" y="1" width="838" height="298" rx="16" fill="url(#nebula-br)"/>
  {''.join(stars)}
  <g class="constellation-group">
    {''.join(lines)}
    {''.join(nodes)}
  </g>
  <text x="34" y="54" class="font-sans title" font-size="22">@{html.escape(USERNAME)}</text>
  <text x="34" y="76" class="font-sans muted" font-size="12.5">Deep Galaxy Telemetry · Live GitHub Profile</text>
  {''.join(stat_rows)}
</svg>
"""


def render_brightest_stars_svg(data: dict) -> str:
    repos = data["top_repos"]
    if not repos:
        repos = [
            {
                "name": "aryancuclg",
                "description": "GitHub profile README generator",
                "language": "Python",
                "stargazers_count": 1,
            }
        ]

    rows = math.ceil(len(repos) / 2)
    height = 64 + rows * 118 + 14
    max_stars = max((r.get("stargazers_count", 0) for r in repos), default=1) or 1

    cards = []
    for idx, repo in enumerate(repos):
        col = idx % 2
        row = idx // 2
        x = 24 + col * 402
        y = 50 + row * 118
        w = 390
        h = 104

        name = html.escape(truncate(repo.get("name", ""), 28))
        desc = html.escape(truncate(repo.get("description") or "No description provided.", 48))
        lang = repo.get("language") or "Code"
        lang_color = LANG_COLORS.get(lang, "#38BDF8")
        stars_count = repo.get("stargazers_count", 0)

        radius = 18
        circ = 2 * math.pi * radius
        ratio = min(1.0, max(0.25, (stars_count + 1) / (max_stars + 1)))
        dash = circ * ratio
        cx, cy = x + w - 44, y + 52

        cards.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" class="card-bg"/>'
            f'<text x="{x + 18}" y="{y + 30}" class="font-sans title" font-size="15">{name}</text>'
            f'<text x="{x + 18}" y="{y + 53}" class="font-sans muted" font-size="12">{desc}</text>'
            f'<circle cx="{x + 23}" cy="{y + 80}" r="4.5" fill="{lang_color}"/>'
            f'<text x="{x + 34}" y="{y + 84}" class="font-sans muted" font-size="12">{html.escape(lang)}</text>'
            f'<text x="{x + 135}" y="{y + 84}" class="font-sans muted" font-size="12">★ {stars_count}</text>'
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" stroke="#1E293B" stroke-width="3.5" fill="none"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{radius}" stroke="url(#bar-grad)" stroke-width="3.5" fill="none" '
            f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 {cx} {cy})">'
            f'<animate attributeName="stroke-dasharray" from="0 {circ:.1f}" to="{dash:.1f} {circ:.1f}" dur="1.2s" fill="freeze"/>'
            f'</circle>'
            f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" class="font-sans title" font-size="11">{stars_count}</text>'
        )

    return f"""<svg width="840" height="{height}" viewBox="0 0 840 {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  {svg_defs()}
  <rect x="0.5" y="0.5" width="839" height="{height - 1}" rx="16" fill="#090B10" stroke="url(#border-glow)"/>
  <rect x="1" y="1" width="838" height="{height - 2}" rx="16" fill="url(#nebula-tl)"/>
  <rect x="1" y="1" width="838" height="{height - 2}" rx="16" fill="url(#nebula-br)"/>
  <text x="28" y="33" class="font-sans muted" font-size="11" letter-spacing="1.4" font-weight="600">PROJECTS LIST</text>
  <text x="812" y="33" text-anchor="end" class="font-sans muted" font-size="11.5">Total repositories: {data["public_repos"]}</text>
  {''.join(cards)}
</svg>
"""


def render_elements_svg(data: dict) -> str:
    langs = data["top_languages"] or [
        {"name": "Python", "pct": 100.0, "color": "#3572A5"}
    ]
    height = 104 + len(langs) * 36

    rows = []
    for idx, item in enumerate(langs):
        y = 92 + idx * 36
        bar_max = 460
        bar_w = max(8, int((item["pct"] / 100.0) * bar_max))
        delay = f"{idx * 0.14:.2f}s"
        rows.append(
            f'<circle cx="52" cy="{y - 4}" r="4.5" fill="{item["color"]}"/>'
            f'<text x="66" y="{y}" class="font-sans title" font-size="13">{html.escape(item["name"])}</text>'
            f'<text x="275" y="{y}" text-anchor="end" class="font-sans muted" font-size="12.5">{item["pct"]:.1f}%</text>'
            f'<rect x="295" y="{y - 10}" width="{bar_max}" height="8" rx="4" fill="#161B26"/>'
            f'<rect x="295" y="{y - 10}" width="{bar_w}" height="8" rx="4" fill="url(#bar-grad)" class="bar-anim" style="animation-delay:{delay}"/>'
        )

    return f"""<svg width="840" height="{height}" viewBox="0 0 840 {height}" fill="none" xmlns="http://www.w3.org/2000/svg">
  {svg_defs()}
  <rect x="0.5" y="0.5" width="839" height="{height - 1}" rx="16" fill="#090B10" stroke="url(#border-glow)"/>
  <rect x="1" y="1" width="838" height="{height - 2}" rx="16" fill="url(#nebula-br)"/>
  <rect x="24" y="22" width="792" height="{height - 44}" rx="12" class="card-bg"/>
  <text x="46" y="54" class="font-sans title" font-size="16">Language Stack</text>
  <rect x="688" y="37" width="104" height="24" rx="12" fill="#131B2E" stroke="#26334D" stroke-width="1"/>
  <text x="740" y="53" text-anchor="middle" class="font-sans accent" font-size="11.5">{data["public_repos"]} repositories</text>
  {''.join(rows)}
</svg>
"""


def render_transmission_svg() -> str:
    return f"""<svg width="840" height="96" viewBox="0 0 840 96" fill="none" xmlns="http://www.w3.org/2000/svg">
  {svg_defs()}
  <rect x="0.5" y="0.5" width="839" height="95" rx="16" fill="#090B10" stroke="url(#border-glow)"/>
  <rect x="1" y="1" width="838" height="94" rx="16" fill="url(#nebula-tl)"/>
  <rect x="24" y="18" width="792" height="60" rx="12" class="card-bg"/>
  <rect x="325" y="29" width="190" height="38" rx="19" fill="#131A2B" stroke="url(#border-glow)" stroke-width="1.3" class="pill-pulse"/>
  <circle cx="352" cy="48" r="5" fill="#38BDF8" filter="url(#star-glow)" class="node-pulse"/>
  <text x="430" y="53" text-anchor="middle" class="font-sans title" font-size="13.5">@{html.escape(USERNAME)}</text>
</svg>
"""


def render_readme(data: dict) -> str:
    top_lang = data["top_languages"][0]["name"] if data["top_languages"] else "Python"
    name = html.escape(data["name"])
    bio = html.escape(data["bio"])
    return f"""<div align="center">
  <h1>{name}</h1>
  <p>{bio}</p>
</div>

<p align="center">
  <img src="./assets/hero-galaxy.svg" alt="{USERNAME} Galaxy Constellation" width="840" />
</p>

<p align="center">
  <sub>Total repositories: {data["public_repos"]}  ·  Total stars: {data["total_stars"]}  ·  Top language: {top_lang}  ·  Followers: {data["followers"]}</sub>
</p>

### Brightest stars

<p align="center">
  <img src="./assets/brightest-stars.svg" alt="Brightest Stars Repositories" width="840" />
</p>

### Elements

<p align="center">
  <img src="./assets/elements-stack.svg" alt="Language Stack" width="840" />
</p>

### Transmission

<p align="center">
  <a href="https://github.com/{USERNAME}">
    <img src="./assets/transmission.svg" alt="Connect with @{USERNAME}" width="840" />
  </a>
</p>

<p align="center">
  <sub>GitHub  ·  Updated automatically via GitHub Actions  ·  <a href="https://github.com/{USERNAME}/{USERNAME}">View source</a></sub>
</p>
"""


def main():
    os.makedirs("assets", exist_ok=True)
    data = fetch_github_data()

    with open("assets/hero-galaxy.svg", "w", encoding="utf-8") as f:
        f.write(render_hero_svg(data))

    with open("assets/brightest-stars.svg", "w", encoding="utf-8") as f:
        f.write(render_brightest_stars_svg(data))

    with open("assets/elements-stack.svg", "w", encoding="utf-8") as f:
        f.write(render_elements_svg(data))

    with open("assets/transmission.svg", "w", encoding="utf-8") as f:
        f.write(render_transmission_svg())

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(render_readme(data))

    print(f"Generated animated Deep Galaxy profile README and SVGs for @{USERNAME}")


if __name__ == "__main__":
    main()
