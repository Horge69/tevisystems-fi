# Tekee jakokuvan static/img/og-tevi.png (macOS, käyttää sips-komentoa).
# Aja referenssien päivityksen jälkeen:
#   hugo -d /tmp/tevi-build && python3 scripts/og-image.py /tmp/tevi-build/index.html
import html as h, re, subprocess, sys, tempfile, os
page = open(sys.argv[1], encoding="utf-8").read()
land = re.search(r'<path class="?land"? d="([^"]+)"', page).group(1)
num = r'"?([\d.]+)"?'
dots = []  # (x, y, r, pelkkä tilauskanta)
for g in re.finditer(r'<g class=("[^"]*"|[^ >]+)(.*?)</g>', page, re.S):
    if "city" not in g[1]:
        continue
    d = re.search(r'<circle class="?dot"? cx=' + num + ' cy=' + num + ' r=' + num, g[2])
    if d:
        dots.append((*d.groups(), "upcoming" in g[1]))
ring = re.search(r'<circle class="?ring"? cx=' + num + ' cy=' + num + ' r=' + num, page)
summary = h.unescape(re.search(r'data-default="([^"]+)"', page).group(1)).rstrip(".")
logo = open("static/img/tevi-logo.svg", encoding="utf-8").read()
paths = re.findall(r'<path class="cls-2" d="([^"]+)"', logo)
s = 580 / 642
mx = 1200 - 60 - 322 * s
lines = [(290, "LVI-urakointia"), (380, "Saariselältä"), (470, "Helsinkiin")]
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<rect width="1200" height="630" fill="#0f1c24"/>
<g transform="translate({mx:.1f} 25) scale({s:.4f})">
<path d="{land}" fill="none" stroke="#2f4350" stroke-width="3.6" stroke-linecap="round"/>
{"".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#0f1c24" stroke="#e5534f" stroke-width="1.5"/>' if up else f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e5534f"/>' for x, y, r, up in dots)}
<circle cx="{ring.group(1)}" cy="{ring.group(2)}" r="{ring.group(3)}" fill="none" stroke="#e5534f" stroke-width="1.4"/>
</g>
<g transform="translate(80 80) scale(0.36)"><rect width="200" height="200" fill="#c73735" rx="6"/>{"".join(f'<path d="{p}" fill="#fff"/>' for p in paths)}</g>
<text x="170" y="128" font-family="Avenir Next Condensed" font-weight="700" font-size="40" fill="#e6edf0">Tevi Systems Oy</text>
{"".join(f'<text x="76" y="{y}" font-family="Avenir Next Condensed" font-weight="800" font-size="92" fill="#ffffff">{t}</text>' for y, t in lines)}
<text x="80" y="550" font-family="Avenir Next" font-weight="500" font-size="28" fill="#9aabb4">{h.escape(summary)}</text>
</svg>'''
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "og.svg")
    open(p, "w", encoding="utf-8").write(svg)
    subprocess.run(["sips", "-s", "format", "png", p, "--out", "static/img/og-tevi.png"], check=True, capture_output=True)
print("static/img/og-tevi.png päivitetty:", summary)
