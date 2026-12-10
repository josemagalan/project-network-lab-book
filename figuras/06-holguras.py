"""Figura del capítulo 6: holgura total y holgura libre en el Gantt de Mecánicas del Sureste.

Cada barra va del comienzo temprano al fin temprano; las críticas, en rojo, como en el portal. Detrás de cada
actividad no crítica, un tramo relleno claro marca su holgura libre (lo que puede retrasarse sin retrasar a ninguna
sucesora) y uno de trazos, lo que le queda hasta la holgura total (sin retrasar el proyecto, pero retrasando a
alguna sucesora). En C se ven las dos: 1 día de libre y 3 de total; en G coinciden (2 y 2). Fechas comprobadas
aquí con una pasada hacia delante y otra hacia atrás. Uso, desde figuras/: python3 06-holguras.py → 06-holguras.svg
(en inglés: PNL_LANG=en python3 06-holguras.py  →  ../en/figuras/06-holguras.svg)
"""
import matplotlib
matplotlib.use('svg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from idioma import t, salida, LANG

plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'pnl-06-holguras'
plt.rcParams['font.family'] = 'sans-serif'
# La misma letra y los mismos grises que las demás figuras propias (06-caminos.svg).
plt.rcParams['font.sans-serif'] = ['system-ui', 'Segoe UI', 'Roboto', 'Helvetica', 'Arial', 'DejaVu Sans']
SUAVE = '#6b6862'
for clave in ('axes.edgecolor', 'xtick.color', 'ytick.color', 'axes.labelcolor'):
    plt.rcParams[clave] = SUAVE

TABLA = [('A', 2, ''), ('B', 3, ''), ('C', 2, ''), ('D', 8, ''), ('E', 4, 'AB'), ('F', 3, 'B'), ('G', 2, 'BC'),
         ('H', 1, 'EF'), ('I', 2, 'EFG'), ('J', 3, 'I'), ('K', 1, 'DHJ')]
dur = {a: d for a, d, _ in TABLA}
pred = {a: list(p) for a, _, p in TABLA}
succ = {a: [b for b, _, p in TABLA if a in p] for a in dur}
es = {}
for a, _, _ in TABLA:
    es[a] = max((es[p] + dur[p] for p in pred[a]), default=0)
T = max(es[a] + dur[a] for a in dur)
lf = {}
for a, _, _ in reversed(TABLA):
    lf[a] = min((lf[s] - dur[s] for s in succ[a]), default=T)
tf = {a: lf[a] - es[a] - dur[a] for a in dur}
ff = {a: min((es[s] for s in succ[a]), default=T) - es[a] - dur[a] for a in dur}
assert T == 13
assert tf == {'A': 1, 'B': 0, 'C': 3, 'D': 4, 'E': 0, 'F': 1, 'G': 2, 'H': 4, 'I': 0, 'J': 0, 'K': 0}
assert ff == {'A': 1, 'B': 0, 'C': 1, 'D': 4, 'E': 0, 'F': 1, 'G': 2, 'H': 4, 'I': 0, 'J': 0, 'K': 0}

CRIT, CRIT_BORDE = '#a3271d', '#6e1a13'
NORMAL, NORMAL_BORDE = '#9fb8d6', '#1f4e79'
LIBRE = '#d9e5f2'
fig, ax = plt.subplots(figsize=(7.6, 4.4))
for i, (a, d, _) in enumerate(TABLA):
    critica = tf[a] == 0
    ax.barh(i, d, left=es[a], height=0.6, color=CRIT if critica else NORMAL,
            edgecolor=CRIT_BORDE if critica else NORMAL_BORDE, linewidth=0.8)
    if ff[a]:
        ax.add_patch(Rectangle((es[a] + d, i - 0.3), ff[a], 0.6, facecolor=LIBRE, edgecolor=NORMAL_BORDE, linewidth=0.8))
    if tf[a] > ff[a]:
        ax.add_patch(Rectangle((es[a] + d + ff[a], i - 0.3), tf[a] - ff[a], 0.6, fill=False, edgecolor=NORMAL_BORDE,
                               linewidth=0.8, linestyle=(0, (3, 2))))
    if tf[a]:
        ax.text(es[a] + d + tf[a] + 0.15, i, t(f'libre {ff[a]} · total {tf[a]}', f'free {ff[a]} · total {tf[a]}'), va='center', fontsize=8.5, color='#333333')
ax.set_yticks(range(len(TABLA)), [a for a, _, _ in TABLA])
ax.invert_yaxis()
ax.set_xlim(0, T + 3.2)
ax.set_xticks(range(0, T + 1))
ax.set_xlabel(t('Instante (días desde el comienzo)', 'Time (days from the start)'))
ax.grid(axis='x', color='#dddddd', linewidth=0.6)
ax.set_axisbelow(True)
for lado in ('top', 'right'):
    ax.spines[lado].set_visible(False)
ax.spines['bottom'].set_bounds(0, T)   # el eje acaba con el proyecto; lo de la derecha es sitio para los rótulos
fig.tight_layout()
fig.savefig(salida('06-holguras.svg'), metadata={'Date': None})
print(salida('06-holguras.svg'))
