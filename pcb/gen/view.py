"""view.py g.json out.png [layers=F,B] [x0,y0,x1,y1] [drc.json] [labels]  (host python3 + matplotlib)
Draws filled zones, tracks, vias, pads (with ref.pad:net labels) and the DRC unconnected pairs."""
import sys, json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle

D = json.load(open(sys.argv[1]))
out = sys.argv[2]
lays = (sys.argv[3] if len(sys.argv) > 3 else 'F,B').split(',')
win = [float(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] != '-' else [0, 0, 88, 52]
drc = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != '-' else None
labels = len(sys.argv) > 6
COL = {'F': '#d03030', 'I1': '#d0a000', 'I2': '#30a030', 'B': '#3050d0'}
w = win[2] - win[0]; h = win[3] - win[1]
sc = 20 / max(w, h) * (1.0 if not labels else 1.6)
fig, ax = plt.subplots(figsize=(max(4, w * sc), max(3, h * sc)), dpi=110)
ax.set_xlim(win[0], win[2]); ax.set_ylim(win[3], win[1]); ax.set_aspect('equal')
for z in D['zones']:
    if z['layer'] not in lays:
        continue
    for p in z['fill']:
        ax.add_patch(Polygon(p, closed=True, fc=COL[z['layer']], ec='none', alpha=0.22))
for r in D['rules']:
    for p in r['outline']:
        ax.add_patch(Polygon(p, closed=True, fc='none', ec='k', ls='--', lw=0.6))
for t in D['tracks']:
    if t['layer'] not in lays:
        continue
    lw = t['w'] * 72 / 25.4 * sc * 0.9 * (fig.dpi / 72) * 0 + t['w'] * fig.get_size_inches()[0] * 72 / w
    ax.plot([t['a'][0], t['b'][0]], [t['a'][1], t['b'][1]], color=COL[t['layer']], lw=lw, solid_capstyle='round', alpha=0.75)
for p in D['pads']:
    if not set(p['layers']) & set(lays):
        continue
    c = COL['F'] if 'F' in p['layers'] else COL['B']
    if p['tht']:
        c = '#a050a0'
    for q in p['poly']:
        ax.add_patch(Polygon(q, closed=True, fc=c, ec='k', lw=0.3, alpha=0.6))
    if labels and win[0] <= p['x'] <= win[2] and win[1] <= p['y'] <= win[3]:
        ax.text(p['x'], p['y'], f"{p['ref']}.{p['num']}\n{p['net'][:8]}", fontsize=(4.5 if w > 20 else 7), ha='center', va='center')
for v in D['vias']:
    ax.add_patch(Circle((v['x'], v['y']), v['d'] / 2, fc='#808080', ec='k', lw=0.3))
    if labels and win[0] <= v['x'] <= win[2] and win[1] <= v['y'] <= win[3]:
        ax.text(v['x'], v['y'], v['net'][:5], fontsize=3.5, ha='center', va='center', color='w')
if drc:
    for u in json.load(open(drc)).get('unconnected_items', []):
        it = u['items']
        if len(it) == 2:
            a, b = it[0]['pos'], it[1]['pos']
            ax.plot([a['x'] - 100, b['x'] - 100], [a['y'] - 100, b['y'] - 100], 'k-', lw=0.6)
for f in D['fps']:
    if labels:
        continue
    if win[0] <= f['x'] <= win[2] and win[1] <= f['y'] <= win[3]:
        ax.text(f['x'], f['y'], f['ref'], fontsize=5, ha='center', va='center', color='k')
ax.grid(True, lw=0.2); ax.set_xticks(range(int(win[0]), int(win[2]) + 1, 2 if w < 40 else 4))
ax.set_yticks(range(int(win[1]), int(win[3]) + 1, 2 if h < 40 else 4)); ax.tick_params(labelsize=5)
fig.tight_layout(); fig.savefig(out); print(out)
