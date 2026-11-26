"""plot.py g.json out.png LAYER x0 y0 x1 y1 [labels]  -- net-coloured copper view (board mm, origin top-left)."""
import sys, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle, Circle

g = json.load(open(sys.argv[1]))
out, layer = sys.argv[2], sys.argv[3]
x0, y0, x1, y1 = map(float, sys.argv[4:8])
labels = len(sys.argv) > 8
COL = {'SW': '#e377c2', 'CLAMP': '#ff00ff', 'CSP': '#8c564b', 'VIN': '#d62728', 'VIN_P': '#ff7f0e', 'VIN_F': '#9467bd',
       'VIN_RAW': '#e6ab02', 'PGND': '#7f7f7f', 'SGND': '#5a8f5a', 'SEC': '#17becf', 'SNB_S': '#1f9fbf', 'VO1': '#1f77b4',
       'VOUT': '#08306b', 'GATE': '#bcbd22', 'GATE_Q': '#a0a000', 'CS': '#00cc66', 'COMP': '#00ff00', 'UVLO': '#33aa33',
       'FB_REF': '#00ffcc', 'FB_K': '#66ffcc', 'VCC': '#00bfff', 'BIAS': '#4682b4', 'RAIL12': '#aa66ff', '': '#000000'}
fig_w = 14
fig, ax = plt.subplots(figsize=(fig_w, fig_w * (y1 - y0) / (x1 - x0)))
for net, d in g['layers'][layer].items():
    c = COL.get(net, '#c8a000')
    for poly in d['polys']:
        verts, codes = [], []
        for ring in poly:
            verts += ring + [ring[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(ring) - 1) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=c, ec='k', lw=0.2, alpha=0.85))
for v in g['vias']:
    if x0 <= v['x'] <= x1 and y0 <= v['y'] <= y1:
        ax.add_patch(Circle((v['x'], v['y']), v['drill'] / 2, fc='white', ec='none'))
for p in g['pads']:
    if p['drill'] > 0 and x0 <= p['x'] <= x1 and y0 <= p['y'] <= y1:
        ax.add_patch(Circle((p['x'], p['y']), p['drill'] / 2, fc='white', ec='k', lw=0.3))
# isolation strip
ax.add_patch(Rectangle((33.18, -1), 3.0, 60, fc='yellow', alpha=0.15, ec='orange', lw=0.5, ls='--'))
for f in g['fps']:
    bx, by, bw, bh = f['bb']
    if bx + bw < x0 or bx > x1 or by + bh < y0 or by > y1:
        continue
    ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, ec='#444', lw=0.4, ls=':'))
    ax.text(f['x'], f['y'], f['ref'], fontsize=7, ha='center', va='center', color='k', weight='bold')
if labels:
    for p in g['pads']:
        if x0 <= p['x'] <= x1 and y0 <= p['y'] <= y1 and p['net']:
            ax.text(p['x'], p['y'] + 0.35, f"{p['num']}:{p['net'][:7]}", fontsize=4.5, ha='center', color='k')
ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal')
ax.set_xticks(range(int(x0), int(x1) + 1, 1 if x1 - x0 < 30 else 2)); ax.tick_params(labelsize=6)
ax.set_yticks(range(int(y0), int(y1) + 1, 1 if y1 - y0 < 30 else 2))
ax.grid(alpha=0.25, lw=0.3)
ax.set_title(f'{layer}  x {x0}-{x1}  y {y0}-{y1}  (board mm from top-left; yellow = 3 mm isolation strip)', fontsize=8)
handles = [Rectangle((0, 0), 1, 1, fc=c) for n, c in COL.items() if n]
ax.legend(handles, [n for n in COL if n], fontsize=5, loc='upper right', ncol=2, framealpha=0.7)
fig.savefig(out, dpi=130, bbox_inches='tight')
