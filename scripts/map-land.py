# Tekee tiedoston layouts/partials/map-land.html (Suomi rasteripisteinä):
#   python3 scripts/map-land.py > layouts/partials/map-land.html
import sys
K, LS, LON0, LAT0, PAD = 60, 0.438, 20.0, 70.2, 6
def xy(lon, lat): return ((lon-LON0)*LS*K+PAD, (LAT0-lat)*K+PAD)
poly = [(22.95,59.82),(23.6,59.95),(24.9,60.15),(25.9,60.3),(26.9,60.45),(27.8,60.55),
(28.77,61.17),(29.7,61.7),(30.5,62.2),(31.2,62.5),(31.58,62.92),(31.0,63.3),(30.5,63.6),(30.0,63.8),
(30.5,64.0),(30.0,64.6),(29.8,64.9),(29.7,65.3),(30.0,65.7),(29.7,66.2),(29.4,66.9),(29.9,67.6),
(29.3,68.1),(28.5,68.5),(28.7,68.9),(28.93,69.05),(28.4,69.5),(28.9,69.75),(27.98,70.08),(27.0,69.9),
(25.85,69.4),(25.7,68.9),(24.9,68.6),(23.9,68.8),(22.4,68.7),(21.0,69.2),(20.55,69.06),(21.4,68.7),
(22.4,68.45),(23.6,67.95),(23.5,67.2),(23.7,66.5),(24.15,65.82),(24.55,65.73),(25.2,65.5),(25.4,65.0),
(24.9,64.85),(24.4,64.7),(23.9,64.25),(23.1,63.85),(22.7,63.67),(22.2,63.45),(21.5,63.25),(21.6,62.95),
(21.2,62.6),(21.2,62.38),(21.45,61.9),(21.5,61.5),(21.45,61.13),(21.4,60.8),(21.8,60.6),(22.2,60.45),(22.0,60.2),(22.5,60.0)]
P = [xy(*p) for p in poly]
def inside(x, y):
    c, j = False, len(P)-1
    for i in range(len(P)):
        xi, yi = P[i]; xj, yj = P[j]
        if (yi > y) != (yj > y) and x < (xj-xi)*(y-yi)/(yj-yi)+xi: c = not c
        j = i
    return c
W, H = round(xy(31.8,0)[0]+PAD), round(xy(0,59.7)[1]+PAD)
step = 9
dots = []
for row, y in enumerate(range(PAD, H, step)):
    off = step/2 if row % 2 else 0
    x = PAD + off
    while x < W:
        if inside(x, y): dots.append(f'M{x:g} {y}h0')
        x += step
sys.stdout.write(f'<path class="land" d="{"".join(dots)}"/>\n')
print(W, H, len(dots), file=sys.stderr)
