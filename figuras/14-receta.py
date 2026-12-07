"""Figura del capítulo 14: la receta para planificar un proyecto, como diagrama de flujo.

Columna principal (del enunciado al informe) con cinco preguntas; cada «sí» lleva a la herramienta de su capítulo y
vuelve a la columna. Primero la lógica determinista (desfases, recursos, coste–tiempo) y después la incertidumbre y los
colchones (decisión del autor, 7-12-2026): el orden de la receta no es el de los capítulos. El texto va como texto en el SVG. Uso, desde figuras/: python3 14-receta.py → 14-receta.svg
"""
import matplotlib
matplotlib.use('svg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'pnl-14-receta'
plt.rcParams['font.family'] = 'sans-serif'

AZUL, AZUL_BORDE = '#e7f0fa', '#1f63b0'      # azul del recorrido básico
VIOLETA, VIOLETA_BORDE = '#f6e8f5', '#921b88'  # violeta del libro (portada)
GRIS, GRIS_BORDE = '#f2f2f2', '#555555'

fig, ax = plt.subplots(figsize=(7.6, 10.8))
ax.set_xlim(0, 10)
ax.set_ylim(0, 14.6)
ax.axis('off')

def caja(x, y, w, h, texto, fondo, borde, peso='normal', tam=10):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle='round,pad=0.02,rounding_size=0.18',
                                facecolor=fondo, edgecolor=borde, linewidth=1.4))
    ax.text(x, y, texto, ha='center', va='center', fontsize=tam, fontweight=peso, color='#1a1a1a', linespacing=1.25)

def flecha(x0, y0, x1, y1, texto=None, lado='right'):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle='-|>', color='#333333', lw=1.2, shrinkA=0, shrinkB=0))
    if texto:
        dx = 0.15 if lado == 'right' else -0.15
        ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + 0.12, texto, fontsize=9, color='#333333',
                ha='left' if lado == 'right' else 'right', va='bottom', style='italic')

X, W, H = 2.9, 4.6, 0.78
pasos = [
    (13.9, 'Enunciado', 'cap. 2'),
    (12.75, 'Tabla de precedencias depurada', 'cap. 2'),
    (11.6, 'Red ROY o PERT', 'caps. 3 y 4'),
    (10.45, 'Fechas, holguras y camino crítico', 'caps. 5 y 6'),
]
for y, t, c in pasos:
    caja(X, y, W, H, f'{t}\n({c})', AZUL, AZUL_BORDE)
for (y0, _, _), (y1, _, _) in zip(pasos, pasos[1:]):
    flecha(X, y0 - H / 2, X, y1 + H / 2)

preguntas = [
    (9.05, '¿Hay desfases?', 'Precedencias con\ndesfases (cap. 11)'),
    (7.45, '¿Hay recursos\nlimitados?', 'Nivelar y recursos\nlimitados (cap. 13)'),
    (5.85, '¿Se puede pagar\npor acortar?', 'Coste–tiempo\n(cap. 12)'),
    (4.25, '¿Duraciones inciertas?', 'Tres tiempos, normal\ny simulación (caps. 7–9)'),
    (2.65, '¿Se protege el plazo\ncon colchones?', 'Cadena crítica\ny colchones (cap. 13)'),
]
flecha(X, pasos[-1][0] - H / 2, X, preguntas[0][0] + H / 2)
XR, WR = 7.75, 3.6
for i, (y, q, r) in enumerate(preguntas):
    caja(X, y, W, H, q, GRIS, GRIS_BORDE, peso='bold')
    caja(XR, y, WR, H, r, VIOLETA, VIOLETA_BORDE)
    flecha(X + W / 2, y, XR - WR / 2, y, 'sí')
    # vuelta a la columna, por debajo de la caja de la derecha
    yb = y - 0.8
    ax.plot([XR, XR], [y - H / 2, yb], color='#333333', lw=1.2)
    flecha(XR, yb, X + 0.04, yb)
    siguiente = preguntas[i + 1][0] + H / 2 if i + 1 < len(preguntas) else 0.95 + (H + 0.42) / 2
    flecha(X, y - H / 2, X, siguiente, 'no', lado='left')

caja(X, 0.95, W, H + 0.42, 'Informe: plazo, probabilidad,\nreserva, supuestos y qué vigilar\n(cap. 10)', AZUL, AZUL_BORDE, peso='bold')

fig.savefig('14-receta.svg', bbox_inches='tight', pad_inches=0.05)
