#!/usr/bin/env python3
"""Generates the corkboard-style SVG assets + README.md for IamAbhinav01.
Run:  python3 generate.py   ->  assets/*.svg  and  README.md
"""
import os, textwrap
from xml.sax.saxutils import escape as E

os.makedirs("assets", exist_ok=True)
W = 900
HEAD = "Epilogue, 'Trebuchet MS', 'Segoe UI', Arial, sans-serif"
BODY = "Karla, 'Segoe UI', Helvetica, Arial, sans-serif"
HAND = "Caveat, 'Segoe Print', 'Bradley Hand', 'Comic Sans MS', cursive"
INK, PENCIL, RED = "#1f1b17", "#5E564C", "#D93A3A"
YEL, SKY, MINT, LILAC, PINK = "#ffe94a", "#A5E3F0", "#BDEBC8", "#CDBBF2", "#F6AECB"

DEFS = f'''<defs>
<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#3c230a" flood-opacity="0.35"/></filter>
<pattern id="c1" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#3c230a" fill-opacity="0.16"/></pattern>
<pattern id="c2" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="11" cy="13" r="1" fill="#fff8f4" fill-opacity="0.16"/></pattern>
<pattern id="lines" width="24" height="24" patternUnits="userSpaceOnUse"><rect width="24" height="24" fill="#FBF8F1"/><rect y="23" width="24" height="1" fill="#E6E1D6"/></pattern>
<radialGradient id="pg" cx="32%" cy="32%" r="70%"><stop offset="0" stop-color="#ff7b7b"/><stop offset="0.55" stop-color="{RED}"/><stop offset="1" stop-color="#8f1d1d"/></radialGradient>
</defs>'''

def svg(w, h, body, name):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{DEFS}'
         f'<rect width="{w}" height="{h}" fill="#C89B6D"/><rect width="{w}" height="{h}" fill="url(#c1)"/>'
         f'<rect width="{w}" height="{h}" fill="url(#c2)"/>{body}</svg>')
    open(f"assets/{name}.svg", "w", encoding="utf-8").write(s)

def t(x, y, s, size=15, weight=400, fill=INK, fam=BODY, anchor="start", tl=None):
    tlx = f' textLength="{tl}" lengthAdjust="spacingAndGlyphs"' if tl else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'font-family="{fam}" text-anchor="{anchor}"{tlx}>{E(s)}</text>')

def para(x, y, s, n, size=15, lh=22, fill=PENCIL, weight=400):
    return "".join(t(x, y + i * lh, ln, size, weight, fill) for i, ln in enumerate(textwrap.wrap(s, n)))

def pin(x, y):
    return (f'<circle cx="{x+2}" cy="{y+3}" r="7" fill="#281405" fill-opacity="0.35"/>'
            f'<circle cx="{x}" cy="{y}" r="7" fill="url(#pg)"/>')

def tape(x, y, w=80, h=20, rot=-3, color="#ffe94a", op=0.6):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{color}" fill-opacity="{op}" '
            f'transform="rotate({rot} {x+w/2} {y+h/2})"/>')

def card(x, y, w, h, inner, rot=0, bottom_torn=False):
    if bottom_torn:
        pts = f"M{x},{y} H{x+w} V{y+h-6}"
        xx, i = x + w, 0
        while xx > x:
            xx -= 12; i += 1
            pts += f" L{max(xx, x)},{y+h-(0 if i % 2 else 6)}"
        pts += " Z"
        shape = (f'<path d="{pts}" fill="#FBF8F1" stroke="#cdc7ad" filter="url(#sh)"/>'
                 f'<path d="{pts}" fill="url(#lines)"/>')
    else:
        shape = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#FBF8F1" stroke="#cdc7ad" filter="url(#sh)"/>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="url(#lines)"/>')
    return f'<g transform="rotate({rot} {x+w/2} {y+h/2})">{shape}{inner}</g>'

def pill(x, y, label, fill, rot=0, stroke="#1f1b17", size=13, weight=700, h=30, cw=0.62, pad=28, tc=INK):
    tw = round(len(label) * size * cw)
    w = tw + pad
    g = (f'<g transform="rotate({rot} {x+w/2} {y+h/2})"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" '
         f'fill="{fill}" stroke="{stroke}" stroke-opacity="0.3" filter="url(#sh)"/>'
         f'{t(x+w/2, y+h/2+size*0.35, label, size, weight, tc, BODY, "middle", tw)}</g>')
    return g, w

def chip(x, y, label, fill="#f0e6e0", size=12, h=22):
    tw = round(len(label) * size * 0.58); w = tw + 16
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="#cdc7ad"/>'
            f'{t(x+w/2, y+h/2+4, label, size, 600, INK, BODY, "middle", tw)}'), w

def flow(items, x0, y0, maxw, make, gap=8, rowh=34):
    out, x, y = "", x0, y0
    for it in items:
        s, w = make(x, y, it)
        if x + w > x0 + maxw and x != x0:
            x, y = x0, y + rowh
            s, w = make(x, y, it)
        out += s; x += w + gap
    return out, y

def num_title(x, y, num, title, chipfill, chiptc):
    return (f'<rect x="{x}" y="{y}" width="38" height="26" rx="4" fill="{chipfill}"/>'
            f'{t(x+19, y+19, num, 17, 700, chiptc, HAND, "middle")}'
            f'{t(x+52, y+24, title, 26, 800, INK, HEAD)}')

# ───────────────────────── headers (tag-style labels) ─────────────────────────
def header(num, title, red):
    tw = round(len(title) * 15.5)
    w = 52 + tw + 26
    inner = (f'<rect x="30" y="12" width="{w}" height="46" rx="8" fill="#FBF8F1" stroke="#cdc7ad" filter="url(#sh)"/>'
             + num_title(44, 22, num, title, RED if red else YEL, "#fff" if red else "#201c00").replace(f'y="{22+24}"', 'y="46"'))
    svg(W, 70, inner, f"header_{num}")

header("01", "System Profile", True)
header("02", "Tech Arsenal", False)
header("03", "Featured Projects", True)
header("04", "Neural Activity Metrics", False)
header("05", "Achievement Nodes", True)
header("06", "Experience & Education", False)
header("07", "Contribution Serpentine", True)
header("08", "Establish Connection", False)

# ───────────────────────────── HERO ─────────────────────────────
b = ""
pills = [("⚡ ONLINE · SHIPPING", "#c9edd2", "#3FB95F", 0), ("🇮🇳 INDIA", "#ffffff", "#cdc7ad", -1),
         ("LPU · B.Tech CSE", SKY, INK, 1), ("ORACLE GEN AI ✅", MINT, INK, -1), ("300+ LEETCODE", YEL, INK, 1)]
inner = pin(450, 36) + tape(50, 14, 80, 20, -3) + tape(770, 14, 80, 20, 2, SKY, 0.7)
inner += f'<rect x="50" y="52" width="140" height="26" rx="4" fill="{YEL}" fill-opacity="0.6"/>' + t(120, 70, "@IamAbhinav01", 17, 600, PENCIL, HAND, "middle")
inner += t(50, 124, "ABHINAV SUNIL —", 40, 800, INK, HEAD, tl=372)
inner += f'<rect x="50" y="136" width="560" height="46" rx="3" fill="{YEL}"/>' + t(66, 169, "Full-Stack Engineer · AI Builder", 28, 800, INK, HEAD, tl=528)
inner += f'<path d="M50 192 C140 184 250 196 340 188 C420 181 480 190 600 184" stroke="{RED}" stroke-width="3" fill="none" stroke-linecap="round"/>'
x = 50
for lab, fill, st, rot in pills:
    s, w = pill(x, 208, lab, fill, rot, stroke=st); inner += s; x += w + 12
inner += '<rect x="50" y="256" width="800" height="34" rx="4" fill="#fff" stroke="#cdc7ad"/><clipPath id="tk"><rect x="52" y="257" width="796" height="32"/></clipPath>'
tick = "Node.js ✦ FastAPI ✦ React ✦ Docker ✦ LangChain ✦ PostgreSQL ✦ Redis ✦ RabbitMQ ✦ BullMQ ✦ PyTorch ✦ Microservices ✦ FAISS ✦"
inner += ('<g clip-path="url(#tk)"><g><animateTransform attributeName="transform" type="translate" from="0 0" to="-1060 0" dur="28s" repeatCount="indefinite"/>'
          + t(60, 278, tick, 14, 600, INK, BODY, tl=1000) + t(1120, 278, tick, 14, 600, INK, BODY, tl=1000) + '</g></g>')
svg(W, 350, card(20, 20, 860, 316, inner, 0, True), "hero")

# ───────────────────────────── 01 PROFILE ─────────────────────────────
txt = ("I'm Abhinav Sunil, a Full-Stack Engineer and AI Builder pursuing B.Tech CSE at Lovely Professional University. "
       "I architect distributed backend systems, event-driven microservices, and production-grade GenAI pipelines. "
       "Whether it's orchestrating high-throughput message queues with RabbitMQ & BullMQ or building RAG-powered "
       "developer tools with LangChain and FAISS, I focus on clean abstractions, resilient infrastructure, and shipping fast.")
inner = pin(830, 40) + num_title(40, 36, "01", "System Profile", RED, "#fff") + para(40, 100, txt, 100, 16, 24, INK)
svg(W, 230, card(20, 20, 860, 190, inner, -1), "profile")

# ───────────────────────────── 02 ARSENAL ─────────────────────────────
notes = [("Backend & APIs", YEL, -2, ["Node.js", "Express", "FastAPI", "Python", "TypeScript", "Microservices"]),
         ("AI / ML & GenAI", SKY, 2, ["LangChain", "PyTorch", "FAISS", "RAG Pipelines", "Oracle GenAI", "OpenCV"]),
         ("Databases & Queues", LILAC, -3, ["PostgreSQL", "Redis", "MongoDB", "RabbitMQ", "BullMQ"]),
         ("DevOps & Frontend", MINT, 3, ["Docker", "React", "Next.js", "GitHub Actions", "Linux"])]
b = ""
for i, (ttl, col, rot, tags) in enumerate(notes):
    x, y, w, h = 20 + i * 220, 30, 200, 200
    inn = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{col}" filter="url(#sh)"/>' + pin(x + w / 2, y + 2)
    inn += t(x + 16, y + 40, ttl, 16, 700, INK, HEAD) + f'<rect x="{x+16}" y="{y+48}" width="{w-32}" height="1" fill="#1f1b17" fill-opacity="0.2"/>'
    s, _ = flow(tags, x + 16, y + 62, w - 32, lambda cx, cy, lab: chip(cx, cy, lab, "#FBF8F1"), 6, 30)
    b += f'<g transform="rotate({rot} {x+w/2} {y+h/2})">{inn}{s}</g>'
svg(W, 260, b, "arsenal")

# ───────────────────────────── 03 PROJECTS ─────────────────────────────
projects = [
 ("AeroMind", "Distributed Systems", YEL, "Distributed Flight Reservation System engineered with microservices, idempotent booking workflows, and asynchronous seat-lock queues.", ["Node.js", "RabbitMQ", "PostgreSQL", "Docker"]),
 ("coderX", "Sandboxed Execution", SKY, "Remote code execution engine with isolated Docker containers, BullMQ job scheduling, and real-time WebSocket output streaming.", ["BullMQ", "Redis", "Docker", "React"]),
 ("RateLimiter", "Infrastructure", MINT, "High-throughput distributed API rate limiter implementing Token Bucket and Sliding Window algorithms backed by atomic Redis Lua scripts.", ["Redis", "Lua", "Node.js", "TypeScript"]),
 ("NimbusCodex", "AI Knowledge Base", LILAC, "Semantic codebase & documentation assistant powered by LangChain, FAISS vector indexing, and FastAPI for instant architectural Q&A.", ["FastAPI", "LangChain", "FAISS", "React"]),
 ("KitchenELITE AI", "GenAI Culinary", PINK, "Intelligent meal-planning and pantry-to-recipe engine generating personalized nutrition-aware recipes with multimodal ingredient detection.", ["Python", "FastAPI", "LangChain", "PostgreSQL"]),
 ("MedVision AI", "Medical Imaging", YEL, "Deep-learning diagnostic assistant using PyTorch CNNs and Grad-CAM heatmaps to highlight anomalies in medical scans with clinical clarity.", ["PyTorch", "FastAPI", "OpenCV", "React"]),
]
for i, (name, cat, col, desc, tags) in enumerate(projects):
    cw = round(len(cat) * 6.6) + 16
    inn = pin(220, 28) + t(24, 64, name, 21, 800, INK, HEAD)
    inn += f'<rect x="{416-cw}" y="46" width="{cw}" height="22" rx="4" fill="{col}"/>' + t(416 - cw / 2, 61, cat, 12, 600, INK, BODY, "middle", cw - 16)
    inn += para(24, 96, desc, 56, 14, 21, PENCIL)
    s, _ = flow(tags, 24, 166, 392, lambda cx, cy, lab: chip(cx, cy, lab), 6, 28)
    svg(440, 215, card(10, 10, 420, 190, inn + s), f"project_{i}")

# ───────────────────────────── 05 ACHIEVEMENTS ─────────────────────────────
ach = [("🏆 5th Place — Code-A-Haunt 3.0 @ LPU", YEL, -1), ("🧩 300+ LeetCode Problems", SKY, 1),
       ("⭐ 5 Star HackerRank Python", MINT, -1), ("🔗 Oracle Gen AI Certified", LILAC, 1), ("🎓 NPTEL — ML + C Programming", PINK, 0)]
inn = pin(40, 36) + num_title(60, 28, "05", "Achievement Nodes", RED, "#fff")
s, _ = flow(ach, 40, 84, 820, lambda cx, cy, a: pill(cx, cy, a[0], a[1], a[2], size=14, h=36, cw=0.6), 14, 52)
svg(W, 220, card(20, 20, 860, 180, inn + s), "achievements")

# ───────────────────────────── 06 EXPERIENCE ─────────────────────────────
inn = pin(830, 40) + num_title(40, 28, "06", "Experience & Education", YEL, "#201c00")
inn += f'<rect x="58" y="90" width="2" height="150" fill="{RED}"/>'
inn += f'<circle cx="59" cy="100" r="7" fill="{RED}"/><circle cx="59" cy="188" r="7" fill="{YEL}" stroke="{INK}"/>'
inn += (t(84, 98, "2023 — Present", 13, 500, PENCIL) + t(84, 120, "B.Tech in Computer Science & Engineering", 17, 700, INK, HEAD)
        + t(84, 142, "Lovely Professional University (LPU) · Focus on Distributed Systems & AI", 14, 400, PENCIL)
        + t(84, 186, "2024 — Present", 13, 500, PENCIL) + t(84, 208, "Full-Stack & AI Builder (Open Source)", 17, 700, INK, HEAD)
        + t(84, 230, "Building production-grade microservices, RAG tools, and developer infrastructure.", 14, 400, PENCIL))
svg(W, 290, card(20, 20, 860, 250, inn), "experience")

# ───────────────────────────── 08 QUOTE / FOOTER ─────────────────────────────
inn = pin(450, 34) + tape(40, 12, 80, 20, -3, SKY, 0.7)
inn += t(450, 90, "“Ship fast. Build to scale. Let the systems do the talking.”", 30, 600, INK, HAND, "middle")
inn += t(450, 124, "— Abhinav Sunil", 24, 700, RED, HAND, "middle")
inn += t(450, 160, "© 2025 Abhinav Sunil (IamAbhinav01). Pinned with care.", 13, 500, PENCIL, BODY, "middle")
svg(W, 210, card(20, 20, 860, 170, inn), "quote")

# ───────────────────────────── README ─────────────────────────────
paper = "FBF8F1"
stats_q = f"hide_border=false&border_color=cdc7ad&bg_color={paper}&title_color=D93A3A&icon_color=D93A3A&text_color=5E564C&ring_color=D93A3A"
def img(n, alt, w="100%"): return f'<img alt="{alt}" src="./assets/{n}.svg" width="{w}">'
def proj(i, repo, alt): return f'<a href="https://github.com/IamAbhinav01/{repo}">{img(f"project_{i}", alt, "49%")}</a>'

readme = f'''<div align="center">

{img("hero", "Abhinav Sunil — Full-Stack Engineer · AI Builder")}

<img src="https://komarev.com/ghpvc/?username=IamAbhinav01&style=for-the-badge&color=C89B6D&labelColor=5E564C&label=PROFILE+VIEWS" alt="Profile views"/>

</div>

<div align="center">

{img("header_01", "01 System Profile")}
{img("profile", "System Profile")}

{img("header_02", "02 Tech Arsenal")}
{img("arsenal", "Tech Arsenal")}

{img("header_03", "03 Featured Projects")}

{proj(0, "AeroMind-Distributed-Flight-Reservation-System", "AeroMind")}
{proj(1, "coderX", "coderX")}
{proj(2, "RateLimiter", "RateLimiter")}
{proj(3, "NimbusCodex", "NimbusCodex")}
{proj(4, "KITCHENELITEAI----cullinary-expertise", "KitchenELITE AI")}
{proj(5, "Med_Vision", "MedVision AI")}

{img("header_04", "04 Neural Activity Metrics")}

<img height="180em" src="https://github-readme-stats-sigma-five.vercel.app/api?username=IamAbhinav01&show_icons=true&include_all_commits=true&count_private=true&{stats_q}" alt="GitHub stats"/>
&nbsp;&nbsp;
<img height="180em" src="https://github-readme-stats-sigma-five.vercel.app/api/top-langs/?username=IamAbhinav01&layout=compact&hide_border=false&border_color=cdc7ad&bg_color={paper}&title_color=D93A3A&text_color=5E564C" alt="Top languages"/>

<br/><br/>

<img src="https://streak-stats.demolab.com/?user=IamAbhinav01&hide_border=false&border=cdc7ad&background={paper}&stroke=cdc7ad&ring=D93A3A&fire=D93A3A&currStreakNum=1f1b17&currStreakLabel=D93A3A&sideNums=1f1b17&sideLabels=5E564C&dates=5E564C" alt="Streak stats"/>

{img("header_05", "05 Achievement Nodes")}
{img("achievements", "Achievements")}

{img("header_06", "06 Experience & Education")}
{img("experience", "Experience and Education")}

{img("header_07", "07 Contribution Serpentine")}

<img alt="snake eating contributions" src="https://raw.githubusercontent.com/IamAbhinav01/IamAbhinav01/output/snake.svg" width="100%"/>

{img("header_08", "08 Establish Connection")}

<a href="https://www.linkedin.com/in/abhinav-sunil-870184279/"><img src="https://img.shields.io/badge/LinkedIn-Abhinav_Sunil-A5E3F0?style=for-the-badge&logo=linkedin&logoColor=1f1b17&labelColor=5E564C" alt="LinkedIn"/></a>
&nbsp;
<a href="https://github.com/IamAbhinav01"><img src="https://img.shields.io/badge/GitHub-IamAbhinav01-ffe94a?style=for-the-badge&logo=github&logoColor=1f1b17&labelColor=5E564C" alt="GitHub"/></a>
&nbsp;
<a href="mailto:abhinavsunil@hotmail.com"><img src="https://img.shields.io/badge/Email-abhinavsunil%40hotmail.com-BDEBC8?style=for-the-badge&logo=microsoftoutlook&logoColor=1f1b17&labelColor=5E564C" alt="Email"/></a>

{img("quote", "Ship fast. Build to scale. Let the systems do the talking.")}

</div>
'''
open("README.md", "w", encoding="utf-8").write(readme)
print("done")
