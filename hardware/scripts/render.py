import sys
sys.path.insert(0, '/home/claude/fc')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import cadquery as cq
from params import P, MOD

bandeja = cq.importers.importStep('/home/claude/fc/out/FB_N06_bandeja.step')
tapa = cq.importers.importStep('/home/claude/fc/out/FB_N06_tapa.step')
E = P['espesor']

def tris(shape, tol=0.4):
    v, t = shape.val().tessellate(tol)
    v = np.array([(p.x, p.y, p.z) for p in v])
    return v[np.array(t)]

def subdiv(tr, maxe=5.0):
    out=[]; stack=list(tr)
    while stack:
        t=stack.pop()
        e=[np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[1]),np.linalg.norm(t[0]-t[2])]
        if max(e)<=maxe: out.append(t); continue
        i=int(np.argmax(e)); a,b,c=t[i],t[(i+1)%3],t[(i+2)%3]; m=(a+b)/2
        stack.append(np.array([a,m,c])); stack.append(np.array([m,b,c]))
    return np.array(out)

def shade(tr, base):
    n = np.cross(tr[:, 1] - tr[:, 0], tr[:, 2] - tr[:, 0])
    n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-9)
    light = np.array([0.35, -0.5, 0.8]); light /= np.linalg.norm(light)
    k = 0.45 + 0.55 * np.clip(np.abs(n @ light), 0, 1)
    return np.clip(np.array(base)[None, :] * k[:, None], 0, 1)

def scene(ax, with_lid=False, elev=32, azim=-58):
    items = [(bandeja, (0.80, 0.80, 0.78), 1.0)]
    for name, m in MOD.items():
        z = E + (P['sep_alto'] if m['holes'] else 0)
        w = cq.Workplane('XY').box(m['l'], m['a'], m['h'], centered=False).translate((m['x'], m['y'], z))
        items.append((w, m['color'], 1.0))
    if with_lid:
        items.append((tapa, (0.85, 0.85, 0.85), 1.0))
    T=[]; C=[]
    for shp, col, a in items:
        tr = subdiv(tris(shp))
        T.append(tr); C.append(shade(tr, col))
    pc = Poly3DCollection(np.concatenate(T), facecolors=np.concatenate(C), edgecolors='none')
    ax.add_collection3d(pc)
    ax.set_xlim(0, 220); ax.set_ylim(-35, 185); ax.set_zlim(-60, 160)
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()

fig = plt.figure(figsize=(16, 7.5), dpi=130)
ax1 = fig.add_subplot(1, 2, 1, projection='3d'); scene(ax1)
ax1.set_title('Bandeja con módulos (sin tapa)', fontsize=13, color='#176A79')
ax2 = fig.add_subplot(1, 2, 2, projection='3d'); scene(ax2, with_lid=True)
ax2.set_title('Con tapa ventilada', fontsize=13, color='#176A79')
plt.tight_layout()
plt.savefig('/home/claude/fc/out/FB_N06_vista3D.png', facecolor='white')

# top view, 2D, with labels
fig, ax = plt.subplots(figsize=(12, 8.6), dpi=130)
tr = tris(bandeja, 0.3)
top = tr[np.all(tr[:, :, 2] > E - 0.01, axis=1)]
for t in top:
    zc = t[:, 2].mean()
    c=(0.6, 0.6, 0.58) if zc > E + 0.5 else (0.88, 0.88, 0.86); ax.fill(t[:, 0], t[:, 1], fc=c, ec=c, lw=0.6)
for name, m in MOD.items():
    ax.add_patch(plt.Rectangle((m['x'], m['y']), m['l'], m['a'], fc=m['color'], ec='black', alpha=0.55, lw=1))
    ax.text(m['x'] + m['l'] / 2, m['y'] + m['a'] / 2, name.replace('_', '\n', 1), ha='center', va='center',
            fontsize=8.5, color='white', weight='bold')
for (x, y) in __import__('params').FIJ:
    ax.add_patch(plt.Circle((x, y), P['fij_d'] / 2, fc='white', ec='black'))
ax.annotate('Zona de POTENCIA', (33, 145), ha='center', fontsize=11, color='#B71C1C', weight='bold')
ax.annotate('Zona de SEÑAL', (150, 145), ha='center', fontsize=11, color='#1565C0', weight='bold')
ax.annotate('canal de cables', (70.8, 80), rotation=90, ha='center', va='center', fontsize=8.5)
ax.annotate('canal de cables', (142, 18.8), ha='center', va='center', fontsize=8.5)
ax.annotate('← batería / motores', (2, 40), fontsize=8.5, ha='left', color='#B71C1C')
ax.annotate('← +12V', (2, 120), fontsize=8.5, ha='left', color='#B71C1C')
ax.annotate('sensores →', (218, 72), fontsize=8.5, ha='right', color='#2E7D32')
ax.annotate('pulsadores ↓', (150, 3), fontsize=8.5, ha='center', color='#2E7D32')
ax.set_xlim(-5, 225); ax.set_ylim(-8, 158); ax.set_aspect('equal')
ax.set_xlabel('mm'); ax.set_ylabel('mm'); ax.grid(alpha=0.25)
ax.set_title('FB_N06 · bandeja 220 × 150 mm · vista superior (medidas nominales, a verificar)', color='#176A79')
plt.tight_layout()
plt.savefig('/home/claude/fc/out/FB_N06_planta.png', facecolor='white')
print('ok')
