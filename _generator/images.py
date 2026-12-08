#!/usr/bin/env python3
"""Renders the site's own images (logo, share cards, diagrams) into <site>/img/.

Called by build.py. Needs Python Playwright with Chromium; if that is missing the
build still works and simply skips any image that has not been rendered yet.
Images are only rendered when the file is missing. Delete a file to redraw it,
or run:  python3 _generator/images.py . --force
"""
import base64
import html
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
NIGHT, CHALK, SOFT, MUTE, VOLT, COURT = "#0c1115", "#f1f5f2", "#cdd7dc", "#9eabb4", "#d2ff3c", "#2463ff"

def _font(name):
    return "data:font/woff2;base64," + base64.b64encode((HERE / name).read_bytes()).decode()

BASE = f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:"Archivo";font-style:normal;font-weight:100 900;font-stretch:62% 125%;src:url({_font('archivo.woff2')}) format("woff2-variations")}}
@font-face{{font-family:"Archivo";font-style:italic;font-weight:100 900;font-stretch:62% 125%;src:url({_font('archivo-italic.woff2')}) format("woff2-variations")}}
*{{box-sizing:border-box;margin:0}}
body{{font-family:"Archivo",sans-serif;background:{NIGHT};color:{CHALK};overflow:hidden;position:relative}}
.caps{{font-style:italic;font-weight:900;text-transform:uppercase;line-height:.95;letter-spacing:-.015em}}
.brand{{display:flex;align-items:center;gap:16px;font-size:34px}}
.dot{{width:34px;height:34px;border-radius:50%;background:{VOLT};flex:none}}
.glow{{position:absolute;inset:0;background:radial-gradient(ellipse 55% 60% at 85% 100%,rgba(36,99,255,.55),rgba(36,99,255,0) 70%)}}
svg text{{font-family:"Archivo",sans-serif}}
</style>"""

COURT_3D = f"""<svg style="position:absolute;right:0;bottom:0" width="460" height="400" viewBox="0 0 460 400">
<polygon points="130,20 350,20 450,400 30,400" fill="{COURT}" stroke="#fff" stroke-width="3"/>
<g stroke="#fff" stroke-width="3" fill="none"><line x1="122" y1="52" x2="358" y2="52"/><line x1="96" y1="150" x2="384" y2="150"/>
<line x1="60" y1="302" x2="424" y2="302"/><line x1="240" y1="52" x2="240" y2="302"/></g>
<circle cx="232" cy="268" r="12" fill="{VOLT}"/></svg>"""

def e(s):
    return html.escape(s)

def card(kicker, headline, foot, size):
    return BASE + f"""<body style="width:1200px;height:630px"><div class="glow"></div>{COURT_3D}
<div style="position:absolute;left:72px;top:64px" class="brand caps"><span class="dot"></span>go2padel.co.uk</div>
<div style="position:absolute;left:72px;top:150px;width:700px">
<p style="font-weight:800;font-size:24px;letter-spacing:.08em;text-transform:uppercase;color:{VOLT};margin-bottom:18px">{e(kicker)}</p>
<h1 id="fit" class="caps" style="font-size:{size}px;text-wrap:balance">{headline}</h1></div>
<p style="position:absolute;left:72px;bottom:60px;font-size:27px;color:{SOFT};width:680px">{e(foot)}</p></body>"""

def town_card(t):
    # Same wording as the page heading ("in" or "near"). The size is shrunk to fit by FIT at render time.
    lead = "Padel<br>courts near" if "near" in t.get("h1", "").lower() else "Padel<br>courts in"
    return card(t["region"], f'{lead}<br><span style="color:{VOLT};white-space:nowrap">{e(t["name"])}</span>',
                "Where to play, who can book and booking links", 104)

def post_card(p):
    return card("Padel blog", e(p["title"]), "", 68)

def logo():
    return BASE + f"""<body style="width:800px;height:800px;display:grid;place-items:center">
<div style="text-align:center"><svg width="300" height="300" viewBox="0 0 32 32"><circle cx="16" cy="16" r="15" fill="{VOLT}"/>
<path d="M5 6.5c5 4 5 15 0 19M27 6.5c-5 4-5 15 0 19" fill="none" stroke="{NIGHT}" stroke-width="2.2" stroke-linecap="round"/></svg>
<p class="caps" style="font-size:128px;margin-top:44px">go2padel</p>
<p style="font-weight:700;font-size:44px;color:{MUTE};letter-spacing:.04em;margin-top:10px">.co.uk</p></div></body>"""

def court_diagram():
    # Top-down court, drawn to scale: 20 m x 10 m at 44 px per metre. Service lines 6.95 m from the net.
    s, x0, y0 = 44, 160, 150
    w, h = 20 * s, 10 * s
    sl = 6.95 * s
    cx, cy = x0 + w / 2, y0 + h / 2
    lab = f'fill="{CHALK}" font-size="26" font-weight="700" text-anchor="middle"'
    sub = f'fill="{SOFT}" font-size="22" text-anchor="middle"'
    return BASE + f"""<body style="width:1200px;height:800px">
<div style="position:absolute;left:60px;top:44px" class="caps"><span style="font-size:46px">Padel court dimensions</span></div>
<div style="position:absolute;right:60px;top:52px" class="brand caps"><span class="dot" style="width:26px;height:26px"></span><span style="font-size:26px">go2padel.co.uk</span></div>
<svg width="1200" height="800" viewBox="0 0 1200 800" style="position:absolute;left:0;top:0">
<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{COURT}"/>
<g stroke="#fff" stroke-width="4" fill="none">
<line x1="{cx - sl}" y1="{y0}" x2="{cx - sl}" y2="{y0 + h}"/><line x1="{cx + sl}" y1="{y0}" x2="{cx + sl}" y2="{y0 + h}"/>
<line x1="{cx - sl}" y1="{cy}" x2="{cx + sl}" y2="{cy}"/></g>
<line x1="{cx}" y1="{y0 - 8}" x2="{cx}" y2="{y0 + h + 8}" stroke="#fff" stroke-width="7" stroke-dasharray="3 5"/>
<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="{MUTE}" stroke-width="5" stroke-dasharray="10 7"/>
<g stroke="{CHALK}" stroke-width="9" fill="none" stroke-linecap="square">
<polyline points="{x0 + 2*s},{y0} {x0},{y0} {x0},{y0 + h} {x0 + 2*s},{y0 + h}"/>
<polyline points="{x0 + w - 2*s},{y0} {x0 + w},{y0} {x0 + w},{y0 + h} {x0 + w - 2*s},{y0 + h}"/></g>
<text x="{cx}" y="{y0 - 22}" {lab}>Net</text>
<text x="{cx - sl/2}" y="{cy - h/4 + 8}" {sub}>Service box</text><text x="{cx - sl/2}" y="{cy + h/4 + 8}" {sub}>Service box</text>
<text x="{cx + sl/2}" y="{cy - h/4 + 8}" {sub}>Service box</text><text x="{cx + sl/2}" y="{cy + h/4 + 8}" {sub}>Service box</text>
<g stroke="{VOLT}" stroke-width="3"><line x1="{x0}" y1="{y0 + h + 46}" x2="{x0 + w}" y2="{y0 + h + 46}"/>
<line x1="{x0}" y1="{y0 + h + 34}" x2="{x0}" y2="{y0 + h + 58}"/><line x1="{x0 + w}" y1="{y0 + h + 34}" x2="{x0 + w}" y2="{y0 + h + 58}"/>
<line x1="{x0 - 46}" y1="{y0}" x2="{x0 - 46}" y2="{y0 + h}"/><line x1="{x0 - 58}" y1="{y0}" x2="{x0 - 34}" y2="{y0}"/><line x1="{x0 - 58}" y1="{y0 + h}" x2="{x0 - 34}" y2="{y0 + h}"/>
<line x1="{cx}" y1="{y0 + h - 60}" x2="{cx + sl}" y2="{y0 + h - 60}"/></g>
<text x="{cx}" y="{y0 + h + 84}" fill="{VOLT}" font-size="30" font-weight="800" text-anchor="middle">20 m long</text>
<text x="{x0 - 70}" y="{cy}" fill="{VOLT}" font-size="30" font-weight="800" text-anchor="middle" transform="rotate(-90 {x0 - 70} {cy})">10 m wide</text>
<text x="{cx + sl/2}" y="{y0 + h - 72}" fill="{VOLT}" font-size="22" font-weight="800" text-anchor="middle">6.95 m net to service line</text>
<g font-size="22" fill="{SOFT}"><rect x="{x0}" y="738" width="44" height="9" fill="{CHALK}"/><text x="{x0 + 58}" y="750">Glass walls at the back and corners</text>
<line x1="{x0 + 520}" y1="742" x2="{x0 + 564}" y2="742" stroke="{MUTE}" stroke-width="5" stroke-dasharray="10 7"/><text x="{x0 + 578}" y="750">Metal mesh along the sides</text></g>
</svg></body>"""

def racket_diagram():
    def racket(x, path, name, line1, line2, by):
        return f"""<g transform="translate({x} 150)"><path d="{path}" fill="{COURT}" stroke="#fff" stroke-width="5"/>
<g fill="{NIGHT}" opacity=".55">{''.join(f'<circle cx="{cx}" cy="{cy}" r="7"/>' for cx in (-48, -16, 16, 48) for cy in (70, 110, 150, 190))}</g>
<circle cx="0" cy="{by}" r="26" fill="none" stroke="{VOLT}" stroke-width="5" stroke-dasharray="6 6"/>
<rect x="-20" y="285" width="40" height="150" rx="10" fill="{CHALK}"/>
<text x="0" y="492" fill="{CHALK}" font-size="40" font-weight="900" font-style="italic" text-anchor="middle">{name}</text>
<text x="0" y="530" fill="{SOFT}" font-size="23" text-anchor="middle">{line1}</text>
<text x="0" y="560" fill="{SOFT}" font-size="23" text-anchor="middle">{line2}</text></g>"""
    rnd = "M0 20 C80 20 115 80 115 135 C115 200 70 245 22 290 L-22 290 C-70 245 -115 200 -115 135 C-115 80 -80 20 0 20Z"
    tear = "M0 10 C85 10 118 60 118 115 C118 185 62 240 22 290 L-22 290 C-62 240 -118 185 -118 115 C-118 60 -85 10 0 10Z"
    dia = "M0 5 C60 5 122 40 122 85 C122 150 50 230 22 290 L-22 290 C-50 230 -122 150 -122 85 C-122 40 -60 5 0 5Z"
    return BASE + f"""<body style="width:1200px;height:800px">
<div style="position:absolute;left:60px;top:44px" class="caps"><span style="font-size:46px">Padel racket shapes</span></div>
<div style="position:absolute;right:60px;top:52px" class="brand caps"><span class="dot" style="width:26px;height:26px"></span><span style="font-size:26px">go2padel.co.uk</span></div>
<svg width="1200" height="800" viewBox="0 0 1200 800" style="position:absolute;left:0;top:0">
{racket(220, rnd, "ROUND", "Sweet spot in the middle", "Control. Best for beginners", 145)}
{racket(600, tear, "TEARDROP", "Sweet spot a little higher", "A mix of control and power", 120)}
{racket(980, dia, "DIAMOND", "Sweet spot near the top", "Power. For advanced players", 92)}
<g font-size="22" fill="{SOFT}"><circle cx="452" cy="752" r="13" fill="none" stroke="{VOLT}" stroke-width="4" stroke-dasharray="5 5"/><text x="476" y="760">Dotted circle: roughly where the sweet spot sits</text></g>
</svg></body>"""

# Shrinks a card headline until no word overflows the text column and it clears the footer line.
# Returns [font size, fits]. A card that still does not fit at the smallest size is reported, not saved.
FIT = """() => {
  const h = document.getElementById('fit');
  if (!h) return [0, true];
  const ok = () => h.scrollWidth <= h.clientWidth && h.getBoundingClientRect().bottom <= 500;
  let s = parseFloat(h.style.fontSize);
  while (!ok() && s > 34) { s -= 2; h.style.fontSize = s + 'px'; }
  return [s, ok()];
}"""

def jobs(towns, posts):
    out = {"logo.png": (logo(), 800, 800),
           "padel-court-dimensions.png": (court_diagram(), 1200, 800),
           "padel-racket-shapes.png": (racket_diagram(), 1200, 800)}
    for t in towns:
        out[f"padel-courts-{t['slug']}.png"] = (town_card(t), 1200, 630)
    for p in posts:
        out[f"blog-{p['slug']}.png"] = (post_card(p), 1200, 630)
    return out

def render(site, towns, posts, force=False):
    d = Path(site) / "img"
    todo = {n: j for n, j in jobs(towns, posts).items() if force or not (d / n).exists()}
    if not todo:
        return 0
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(f"images: Playwright not installed, skipped {len(todo)} image(s)")
        return 0
    d.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch()
            report, failed = [], []
            for name, (doc, w, h) in todo.items():
                pg = b.new_page(viewport={"width": w, "height": h})
                pg.set_content(doc)
                pg.evaluate("document.fonts.ready")
                size, fits = pg.evaluate(FIT)
                # every element must sit inside the canvas too
                inside = pg.evaluate("() => document.documentElement.scrollWidth <= innerWidth && document.documentElement.scrollHeight <= innerHeight")
                if fits and inside:
                    pg.screenshot(path=str(d / name))
                    report.append((name, size))
                else:
                    failed.append(name)
                pg.close()
            b.close()
    except Exception as ex:  # no browser available: the build carries on without the new images
        print(f"images: could not render ({ex.__class__.__name__}), skipped")
        return 0
    for name in failed:
        print(f"images: {name} does not fit and was NOT saved")
    print(f"images: rendered {len(report)}" + (f", {len(failed)} failed" if failed else ""))
    if "-v" in sys.argv:
        for name, size in report:
            print(f"  {name}: headline {size}px")
    return len(report)

if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    import build
    render(sys.argv[1] if len(sys.argv) > 1 else ".", build.TOWNS, build.POSTS, "--force" in sys.argv)
