import html
import json
import math
import os
import urllib.error
import time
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
    )[:5]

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
      <stop offset="0%" stop-color="#1A2B52" stop-opacity="0.55"/>
      <stop offset="55%" stop-color="#111729" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#090B10" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="nebula-br" cx="72%" cy="62%" r="65%">
      <stop offset="0%" stop-color="#1D2747" stop-opacity="0.48"/>
      <stop offset="55%" stop-color="#13192E" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#090B10" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="core-glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="35%" stop-color="#93C5FD" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#3B82F6" stop-opacity="0"/>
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
    <filter id="star-glow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.8" result="blur"/>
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
      .star-badge { fill: #818CF8; font-weight: 600; }
      .card-bg { fill: #0D111A; fill-opacity: 0.86; stroke: #1F293D; stroke-width: 1; }

      @keyframes twinkle {
        0%, 100% { opacity: 0.2; }
        50% { opacity: 0.9; }
      }
      @keyframes pulseHalo {
        0%, 100% { transform: scale(1); opacity: 0.28; }
        50% { transform: scale(1.45); opacity: 0.62; }
      }
      @keyframes coreBreathe {
        0%, 100% { opacity: 0.82; }
        50% { opacity: 1; }
      }
      @keyframes galaxyDrift {
        0%, 100% { transform: translate(0px, 0px); }
        50% { transform: translate(0px, -3px); }
      }
      @keyframes fillBar {
        from { transform: scaleX(0); }
        to { transform: scaleX(1); }
      }
      @keyframes sweepGlow {
        0%, 100% { opacity: 0.5; }
        50% { opacity: 1; }
      }

      .star-a { animation: twinkle 3.1s ease-in-out infinite; }
      .star-b { animation: twinkle 4.4s ease-in-out 1.2s infinite; }
      .star-c { animation: twinkle 5.2s ease-in-out 2.3s infinite; }
      .node-halo { transform-box: fill-box; transform-origin: center; animation: pulseHalo 3s ease-in-out infinite; }
      .core-anim { animation: coreBreathe 3.6s ease-in-out infinite; }
      .galaxy-drift { animation: galaxyDrift 7s ease-in-out infinite; }
      .bar-anim { transform-box: fill-box; transform-origin: left center; animation: fillBar 1.3s cubic-bezier(0.22, 1, 0.36, 1) forwards; }
      .pill-pulse { animation: sweepGlow 3s ease-in-out infinite; }
    </style>
  </defs>"""


def render_hero_svg(data: dict) -> str:
    # Subtle background field stars
    bg_stars = []
    classes = ["star-a", "star-b", "star-c"]
    for i in range(60):
        sx = (i * 173 + 37) % 810 + 15
        sy = (i * 101 + 23) % 290 + 15
        r = 0.7 if i % 3 else 1.2
        bg_stars.append(
            f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="#CBD5E1" class="{classes[i % 3]}"/>'
        )

    # Spiral galaxy center on the right side
    gx, gy = 555.0, 185.0

    # Three spiral arms matching reference:
    # 1. Gold/amber arm sweeping left and arching up-top
    # 2. Cyan/blue arm sweeping up-right and arcing wide right
    # 3. Purple/violet arm sweeping down-right and arcing wide bottom-left
    arms = [
        {"base_angle": 2.35, "color": "#EAB308", "alt": "#FDE047", "spread": 1.05, "x_scale": 1.45, "y_scale": 0.62},
        {"base_angle": -0.35, "color": "#38BDF8", "alt": "#60A5FA", "spread": 1.15, "x_scale": 1.55, "y_scale": 0.58},
        {"base_angle": 0.95, "color": "#A855F7", "alt": "#818CF8", "spread": 1.15, "x_scale": 1.65, "y_scale": 0.55},
    ]

    spiral_dots = []
    for a_idx, arm in enumerate(arms):
        for i in range(78):
            t = i / 77.0
            radius = 12.0 + (t ** 1.08) * 168.0
            theta = arm["base_angle"] + t * 2.55

            # Deterministic organic scatter perpendicular/along the arm
            jitter_r = (((i * 29 + a_idx * 17) % 19) - 9) * (0.45 + t * 0.95)
            jitter_t = (((i * 43 + a_idx * 31) % 23) - 11) * 0.018

            px = gx + (radius + jitter_r) * math.cos(theta + jitter_t) * arm["x_scale"]
            py = gy + (radius + jitter_r) * math.sin(theta + jitter_t) * arm["y_scale"]

            if px < 310 or px > 825 or py < 18 or py > 305:
                continue

            dot_r = 0.85 + ((i * 7 + a_idx) % 4) * 0.32
            op = max(0.18, min(0.88, (0.35 + (1.0 - abs(t - 0.45)) * 0.55) * (0.65 + (i % 3) * 0.18)))
            fill = arm["alt"] if i % 4 == 0 else arm["color"]
            twinkle_cls = f' class="{classes[(i + a_idx) % 3]}"' if i % 6 == 0 else ""
            spiral_dots.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{dot_r:.2f}" fill="{fill}" opacity="{op:.2f}"{twinkle_cls}/>'
            )

    # Galactic core (tilted concentric ellipses + glowing white nucleus)
    core_svg = f"""
    <g transform="translate({gx}, {gy}) rotate(-6)" class="core-anim">
      <ellipse cx="0" cy="0" rx="54" ry="22" fill="#1E294B" fill-opacity="0.52"/>
      <ellipse cx="0" cy="0" rx="23" ry="9.5" fill="#3B4D80" fill-opacity="0.72"/>
      <circle cx="0" cy="0" r="11" fill="url(#core-glow)"/>
      <circle cx="0" cy="0" r="4.2" fill="#FFFFFF"/>
    </g>"""

    # 5 Repository star nodes positioned around the spiral arms like the reference
    # Left nodes have text right-aligned to the left of the star; right nodes have text left-aligned to the right
    node_specs = [
        {"x": 496, "y": 152, "align": "end", "dx": -11},    # top-left of core
        {"x": 492, "y": 204, "align": "end", "dx": -11},    # mid-left of core
        {"x": 438, "y": 248, "align": "end", "dx": -11},    # bottom-left outer
        {"x": 608, "y": 152, "align": "start", "dx": 11},   # top-right of core
        {"x": 600, "y": 212, "align": "start", "dx": 11},   # bottom-right of core
    ]

    repo_nodes = []
    for idx, spec in enumerate(node_specs):
        if idx >= len(data["top_repos"]):
            break
        repo = data["top_repos"][idx]
        rname = html.escape(truncate(repo.get("name", ""), 20))
        rstars = repo.get("stargazers_count", 0)
        nx, ny = spec["x"], spec["y"]
        tx = nx + spec["dx"]
        delay = f"{idx * 0.5:.2f}s"

        repo_nodes.append(
            f'<circle cx="{nx}" cy="{ny}" r="9.5" fill="#38BDF8" fill-opacity="0.22" class="node-halo" style="animation-delay:{delay}"/>'
            f'<circle cx="{nx}" cy="{ny}" r="4.8" fill="#172A46" stroke="#38BDF8" stroke-opacity="0.55" stroke-width="1"/>'
            f'<circle cx="{nx}" cy="{ny}" r="2.4" fill="#E0F2FE" filter="url(#star-glow)"/>'
            f'<text x="{tx}" y="{ny + 4}" text-anchor="{spec["align"]}" class="font-sans" font-size="12">'
            f'<tspan class="title">{rname}</tspan>'
            f'<tspan class="star-badge"> ★ {rstars}</tspan>'
            f'</text>'
        )

    stats = [
        ("Public Repos", str(data["public_repos"]), "#38BDF8"),
        ("Total Stars", str(data["total_stars"]), "#FBBF24"),
        ("Followers", str(data["followers"]), "#818CF8"),
        ("Total Forks", str(data["total_forks"]), "#34D399"),
    ]
    stat_rows = []
    for i, (label, val, color) in enumerate(stats):
        y = 124 + i * 40
        stat_rows.append(
            f'<rect x="32" y="{y - 17}" width="248" height="30" rx="8" fill="#121826" fill-opacity="0.80" stroke="#1E293B" stroke-width="1"/>'
            f'<circle cx="48" cy="{y - 2}" r="4" fill="{color}"/>'
            f'<text x="62" y="{y + 2}" class="font-sans muted" font-size="12.5">{label}</text>'
            f'<text x="264" y="{y + 2}" text-anchor="end" class="font-sans title" font-size="13">{val}</text>'
        )

    return f"""<svg width="840" height="320" viewBox="0 0 840 320" fill="none" xmlns="http://www.w3.org/2000/svg">
  {svg_defs()}
  <rect x="0.5" y="0.5" width="839" height="319" rx="16" fill="#090B10" stroke="url(#border-glow)"/>
  <rect x="1" y="1" width="838" height="318" rx="16" fill="url(#nebula-tl)"/>
  <rect x="1" y="1" width="838" height="318" rx="16" fill="url(#nebula-br)"/>
  {''.join(bg_stars)}
  <g class="galaxy-drift">
    {''.join(spiral_dots)}
    {core_svg}
    {''.join(repo_nodes)}
  </g>
  <text x="32" y="54" class="font-sans title" font-size="22">@{html.escape(USERNAME)}</text>
  <text x="32" y="76" class="font-sans muted" font-size="12.5">Deep Galaxy Telemetry · Live GitHub Profile</text>
  {''.join(stat_rows)}
</svg>
"""


def render_brightest_stars_svg(data: dict) -> str:
    repos = data["top_repos"][:4]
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
  <circle cx="352" cy="48" r="5" fill="#38BDF8" filter="url(#star-glow)" class="node-halo"/>
  <text x="430" y="53" text-anchor="middle" class="font-sans title" font-size="13.5">@{html.escape(USERNAME)}</text>
</svg>
"""


def render_readme(data: dict) -> str:
    v = int(time.time())
    top_lang = data["top_languages"][0]["name"] if data["top_languages"] else "Python"
    name = html.escape(data["name"])
    bio = html.escape(data["bio"])
    return f"""<div align="center">
  <h1>{name}</h1>
  <p>{bio}</p>
</div>

<p align="center">
  <img src="./assets/hero-galaxy.svg?v={v}" alt="{USERNAME} Spiral Galaxy" width="840" />
</p>

<p align="center">
  <sub>Total repositories: {data["public_repos"]}  ·  Total stars: {data["total_stars"]}  ·  Top language: {top_lang}  ·  Followers: {data["followers"]}</sub>
</p>

### Brightest stars

<p align="center">
  <img src="./assets/brightest-stars.svg?v={v}" alt="Brightest Stars Repositories" width="840" />
</p>

### Elements

<p align="center">
  <img src="./assets/elements-stack.svg?v={v}" alt="Language Stack" width="840" />
</p>

### Transmission

<p align="center">
  <a href="https://github.com/{USERNAME}">
    <img src="./assets/transmission.svg?v={v}" alt="Connect with @{USERNAME}" width="840" />
  </a>
</p>

<p align="center">
  <sub>GitHub  ·  Updated automatically via GitHub Actions  ·  <a href="https://github.com/{USERNAME}/{USERNAME}">View source</a></sub>
</p>
"""


def main():
    os.makedirs("assets", exist_ok=True)
    data = fetch_github_data()

    with open("assets/hero-galaxy.svg?v={v}", "w", encoding="utf-8") as f:
        f.write(render_hero_svg(data))

    with open("assets/brightest-stars.svg?v={v}", "w", encoding="utf-8") as f:
        f.write(render_brightest_stars_svg(data))

    with open("assets/elements-stack.svg?v={v}", "w", encoding="utf-8") as f:
        f.write(render_elements_svg(data))

    with open("assets/transmission.svg?v={v}", "w", encoding="utf-8") as f:
        f.write(render_transmission_svg())

    with open("README.md", "w", encoding="utf-8") as f:
        f.write(render_readme(data))

    print(f"Generated spiral galaxy profile README and SVGs for @{USERNAME}")


if __name__ == "__main__":
    main()

