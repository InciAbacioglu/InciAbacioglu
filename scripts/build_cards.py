"""Build the terminal-style SVG cards in assets/ from live GitHub data (stdlib only).
Needs GITHUB_TOKEN. Edit the settings below to change the text on the cards.
"""
import json
import os
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "InciAbacioglu"
ROLE = "Computer Engineering student"
FOCUS = "Cyber Security, Full-Stack, AI"
ABOUT = ["Blending offensive and defensive security with", "modern software development and AI."]
CONTACT = [
    ("GitHub", "github.com/InciAbacioglu"),
    ("Medium", "@inciabacioglu"),
    ("TryHackMe", "InciAbacioglu"),
]
SKILLS = [
    ("security/", ["Kali", "Linux", "Wireshark", "Metasploit", "Burp Suite"]),
    ("web/", ["TypeScript", "Next.js", "React", "Node.js", "ASP.NET Core"]),
    ("ai+cloud/", ["Python", "RAG", "Docker", "AWS", "SQL"]),
    ("embedded/", ["ESP32", "Arduino", "C++"]),
]
# Styling and markup are left out so the list shows programming languages.
NOT_LANGUAGES = {"CSS", "SCSS", "HTML"}

ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
QUERY = """query($login:String!){user(login:$login){
  name location createdAt followers{totalCount} following{totalCount}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){totalCount nodes{
    stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]


def streaks(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    # A day with nothing yet does not end the current streak.
    tail = counts[:-1] if counts and not counts[-1] else counts
    current = 0
    for c in reversed(tail):
        if not c:
            break
        current += 1
    return current, best


def uptime(created, today):
    months = (today.year - created.year) * 12 + today.month - created.month - (today.day < created.day)
    years, months = divmod(months, 12)
    parts = [f"{n} {unit}{'s' * (n != 1)}" for n, unit in ((years, "year"), (months, "month")) if n]
    return (", ".join(parts) or "under a month") + " on GitHub"


def text(x, y, s, cls, extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" {extra}>{escape(str(s))}</text>'


def row(x1, x2, y, key, value):
    """key: ........ value, with the dots filling whatever space is left."""
    cw = 7.8
    start = x1 + (len(key) + 2) * cw
    end = x2 - (len(str(value)) + 1) * cw
    dots = f'<line x1="{start:.1f}" y1="{y - 3}" x2="{end:.1f}" y2="{y - 3}" class="dots"/>' if end > start else ""
    return text(x1, y, key + ":", "k") + dots + text(x2, y, value, "v", 'text-anchor="end"')


def heading(x1, x2, y, title):
    return text(x1, y, title, "h") + f'<line x1="{x1 + len(title) * 7.8 + 10:.1f}" y1="{y - 4}" x2="{x2}" y2="{y - 4}" class="rule"/>'


def frame(w, h, title, right, body, label):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#151233"/><stop offset=".55" stop-color="#0d1526"/><stop offset="1" stop-color="#063b42"/></linearGradient>
<radialGradient id="glow" cx=".62" cy="0" r=".5"><stop offset="0" stop-color="#a03a7c" stop-opacity=".55"/><stop offset="1" stop-color="#a03a7c" stop-opacity="0"/></radialGradient>
<linearGradient id="art" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8ffcf3"/><stop offset=".6" stop-color="#3fd0d8"/><stop offset="1" stop-color="#8b7cf0"/></linearGradient>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5ff5ea" stop-opacity="0"/><stop offset="1" stop-color="#5ff5ea" stop-opacity=".22"/></linearGradient>
<clipPath id="card"><rect width="{w}" height="{h}" rx="14"/></clipPath>
<clipPath id="panel"><rect x="24" y="60" width="356" height="{h - 84}" rx="10"/></clipPath>
</defs>
<style>
text{{font-family:{FONT};font-size:13px;fill:#dbe4f0;white-space:pre}}
.k{{fill:#4fe3d6;font-weight:600}} .v{{fill:#f1f5fb}} .h{{fill:#fff;font-weight:700}} .m{{fill:#9aa7bd}} .g{{fill:#6ee787;font-weight:600}}
.art{{font-size:6.6px;fill:url(#art)}}
.dots{{stroke:#5d6b85;stroke-width:1.2;stroke-dasharray:1.2 5}} .rule{{stroke:#46546e}}
.scan{{animation:scan 5s linear infinite}} .cur{{animation:blink 1.1s steps(1) infinite}}
@keyframes scan{{from{{transform:translateY(-60px)}}to{{transform:translateY({h}px)}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.scan{{display:none}}.cur{{animation:none}}}}
</style>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#glow)"/>
<rect width="{w}" height="40" fill="#000" opacity=".28"/>
<circle cx="24" cy="20" r="6" fill="#ff5f57"/><circle cx="44" cy="20" r="6" fill="#febc2e"/><circle cx="64" cy="20" r="6" fill="#28c840"/>
{text(88, 24.5, title, "v")}{text(w - 24, 24.5, right, "m", 'text-anchor="end"')}
{body}</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".16"/>
</svg>
"""


def profile_card(u, today):
    w, h, x1, x2 = 960, 540, 408, 936
    repos = u["repositories"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    counts = [d["contributionCount"] for wk in cal["weeks"] for d in wk["contributionDays"]]
    current, best = streaks(counts)
    langs = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    top = [n for n in sorted(langs, key=langs.get, reverse=True) if n not in NOT_LANGUAGES][:4]
    created = datetime.fromisoformat(u["createdAt"].replace("Z", "+00:00")).date()

    lines = (ASSETS / "avatar.txt").read_text().splitlines()
    step = (h - 84 - 24) / len(lines)
    cols = max(map(len, lines))
    # textLength pins the width so the art lines up in whichever monospace font the viewer has.
    art = "".join(
        text(36, round(60 + 12 + step * (i + 0.75), 1), ln.ljust(cols).replace(" ", "\u00a0"), "art", 'textLength="332" lengthAdjust="spacingAndGlyphs"')
        for i, ln in enumerate(lines)
    )
    b = [
        f'<rect x="24" y="60" width="356" height="{h - 84}" rx="10" fill="#05070f" fill-opacity=".5" stroke="#fff" stroke-opacity=".12"/>',
        f'<g clip-path="url(#panel)">{art}<rect class="scan" x="24" y="60" width="356" height="60" fill="url(#scan)"/></g>',
        heading(x1, x2, 76, f"{LOGIN}@github"),
    ]
    info = [
        ("Name", u["name"]), ("Role", ROLE), ("Focus", FOCUS), ("Location", (u["location"] or "").replace("/", ", ")),
        ("Uptime", uptime(created, today)), ("Languages", ", ".join(top)),
    ]
    b += [row(x1, x2, 100 + i * 21, k, v) for i, (k, v) in enumerate(info)]
    b.append(heading(x1, x2, 240, "About"))
    b += [text(x1, 263 + i * 20, ln, "v") for i, ln in enumerate(ABOUT)]
    b.append(heading(x1, x2, 316, "Contact"))
    b += [row(x1, x2, 339 + i * 21, k, v) for i, (k, v) in enumerate(CONTACT)]
    b.append(heading(x1, x2, 415, "GitHub Stats"))
    stars = sum(r["stargazerCount"] for r in repos["nodes"])
    left = [("Repos", repos["totalCount"]), ("Followers", u["followers"]["totalCount"]),
            ("Contributions", f"{cal['totalContributions']:,}"), ("Streak", f"{current}d")]
    right = [("Stars", stars), ("Following", u["following"]["totalCount"]),
             ("Active days", sum(c > 0 for c in counts)), ("Best streak", f"{best}d")]
    mid = (x1 + x2) / 2
    b.append(f'<line x1="{mid}" y1="426" x2="{mid}" y2="506" class="rule"/>')
    for i in range(4):
        b.append(row(x1, mid - 14, 439 + i * 21, *left[i]) + row(mid + 14, x2, 439 + i * 21, *right[i]))
    return frame(w, h, "README.md", "~/" + LOGIN, "\n".join(b), f"{u['name']}, {ROLE}. GitHub profile summary with live statistics.")


def skills_card():
    w, h, y = 960, 276, 72
    prompt = lambda y, cmd: text(24, y, f"{LOGIN}@github:~$", "g") + text(24 + (len(LOGIN) + 11) * 7.8, y, cmd, "v")
    b = [prompt(y, "ls skills/*")]
    for i, (folder, items) in enumerate(SKILLS):
        ty, x = y + 38 + i * 36, 130
        b.append(text(24, ty, folder, "k"))
        for s in items:
            pw = len(s) * 7.8 + 24
            b.append(f'<rect x="{x:.1f}" y="{ty - 18}" width="{pw:.1f}" height="27" rx="6" fill="#4fe3d6" fill-opacity=".08" stroke="#4fe3d6" stroke-opacity=".35"/>'
                     + text(round(x + pw / 2, 1), ty, s, "v", 'text-anchor="middle"'))
            x += pw + 10
    end = h - 18
    b.append(prompt(end, "") + f'<rect class="cur" x="{24 + (len(LOGIN) + 11) * 7.8:.1f}" y="{end - 12}" width="8" height="15" fill="#dbe4f0"/>')
    label = "Skills: " + ", ".join(s for _, items in SKILLS for s in items)
    return frame(w, h, "zsh", "~/skills", "\n".join(b), label)


if __name__ == "__main__":
    today: date = datetime.now(timezone.utc).date()
    (ASSETS / "profile.svg").write_text(profile_card(fetch(), today), encoding="utf-8")
    (ASSETS / "skills.svg").write_text(skills_card(), encoding="utf-8")
