"""Figura del capítulo 14: la receta para planificar un proyecto, como diagrama de flujo.

Columna principal (del enunciado al informe) con cinco preguntas; cada «sí» lleva a la herramienta de su capítulo y
vuelve a la columna. Primero la lógica determinista (desfases, recursos, coste–tiempo) y después la incertidumbre y los
colchones (decisión del autor, 7-12-2026): el orden de la receta no es el de los capítulos. El texto va como texto en el SVG. Uso, desde figuras/: python3 14-receta.py → 14-receta.svg
En inglés: PNL_LANG=en python3 14-receta.py → ../en/figuras/14-receta.svg
"""
import matplotlib
matplotlib.use('svg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from idioma import t, salida, LANG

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
        dx = t(0.15, -0.12) if lado == 'right' else -0.15     # en inglés, «yes» es más largo que «sí»
        ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + 0.12, texto, fontsize=9, color='#333333',
                ha='left' if lado == 'right' else 'right', va='bottom', style='italic')

X, W, H = 2.9, 4.6, 0.78
pasos = [
    (13.9, t('Enunciado', 'Statement'), t('cap. 2', 'Ch. 2')),
    (12.75, t('Tabla de precedencias depurada', 'Cleaned precedence table'), t('cap. 2', 'Ch. 2')),
    (11.6, t('Red ROY o PERT', 'AON or AOA network'), t('caps. 3 y 4', 'Chs. 3 and 4')),
    (10.45, t('Fechas, holguras y camino crítico', 'Dates, floats, and critical path'), t('caps. 5 y 6', 'Chs. 5 and 6')),
]
for y, paso, c in pasos:
    caja(X, y, W, H, f'{paso}\n({c})', AZUL, AZUL_BORDE)
for (y0, _, _), (y1, _, _) in zip(pasos, pasos[1:]):
    flecha(X, y0 - H / 2, X, y1 + H / 2)

preguntas = [
    (9.05, t('¿Hay desfases?', 'Are there lags?'),
     t('Precedencias con\ndesfases (cap. 11)', 'Precedences with\nlags (Ch. 11)')),
    (7.45, t('¿Hay recursos\nlimitados?', 'Are resources\nlimited?'),
     t('Nivelar y recursos\nlimitados (cap. 13)', 'Smoothing and limited\nresources (Ch. 13)')),
    (5.85, t('¿Se puede pagar\npor acortar?', 'Can shortening\nbe paid for?'), t('Coste–tiempo\n(cap. 12)', 'Time–cost\n(Ch. 12)')),
    (4.25, t('¿Duraciones inciertas?', 'Uncertain durations?'),
     t('Tres tiempos, normal\ny simulación (caps. 7–9)', 'Three-point estimates, normal,\nand simulation (Chs. 7–9)')),
    (2.65, t('¿Se protege el plazo\ncon colchones?', 'Is the deadline protected\nwith buffers?'),
     t('Cadena crítica\ny colchones (cap. 13)', 'Critical chain\nand buffers (Ch. 13)')),
]
flecha(X, pasos[-1][0] - H / 2, X, preguntas[0][0] + H / 2)
XR, WR = t((7.75, 3.6), (7.95, 4.0))     # en inglés, la columna violeta es más ancha (textos más largos)
for i, (y, q, r) in enumerate(preguntas):
    caja(X, y, W, H, q, GRIS, GRIS_BORDE, peso='bold')
    caja(XR, y, WR, H, r, VIOLETA, VIOLETA_BORDE)
    flecha(X + W / 2, y, XR - WR / 2, y, t('sí', 'yes'))
    # vuelta a la columna, por debajo de la caja de la derecha
    yb = y - 0.8
    ax.plot([XR, XR], [y - H / 2, yb], color='#333333', lw=1.2)
    flecha(XR, yb, X + 0.04, yb)
    siguiente = preguntas[i + 1][0] + H / 2 if i + 1 < len(preguntas) else 0.95 + (H + 0.42) / 2
    flecha(X, y - H / 2, X, siguiente, t('no', 'no'), lado='left')

caja(X, 0.95, W, H + 0.42, t('Informe: plazo, probabilidad,\nreserva, supuestos y qué vigilar\n(cap. 10)',
               'Report: deadline, probability,\nreserve, assumptions, and what\nto monitor (Ch. 10)'), AZUL, AZUL_BORDE, peso='bold')

fig.savefig(salida('14-receta.svg'), bbox_inches='tight', pad_inches=0.05, metadata={'Date': None})
