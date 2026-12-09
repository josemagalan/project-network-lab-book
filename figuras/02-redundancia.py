"""Figura del capítulo 2: una precedencia redundante frente a un ciclo.

A la izquierda, A → B y B → E ya implican A → E, que sobra (de trazos): no es un error, pero conviene quitarla. A
la derecha, A → C, C → B y B → A vuelven al punto de partida: ninguna de las tres puede empezar, y es un error.
Son los dos ejemplos de la sección «Validar y depurar la tabla». Cajas y flechas del estilo de 03-prelaciones.py;
el SVG se escribe a mano para que el texto quede como texto. Uso, desde figuras/: python3 02-redundancia.py
→  02-redundancia.svg (en inglés: PNL_LANG=en python3 02-redundancia.py  →  ../en/figuras/02-redundancia.svg)
"""
import math
from idioma import t, salida, LANG

GRIS = '#8a8781'
TINTA = '#222222'
SUAVE = '#6b6862'
ROJO = '#a3271d'      # rojo del portal
W, H = 50, 34
PANEL = 330

def caja(s, x, y, letra, borde=GRIS):
    s.append(f'<rect x="{x - W / 2}" y="{y - H / 2}" width="{W}" height="{H}" rx="5" fill="#ffffff" stroke="{borde}" stroke-width="1.6"/>')
    s.append(f'<text x="{x}" y="{y + 6}" text-anchor="middle" font-size="17" font-weight="700" fill="{TINTA}">{letra}</text>')

def borde_hacia(x, y, x2, y2):
    """Punto del borde de la caja centrada en (x, y) en la dirección de (x2, y2)."""
    dx, dy = x2 - x, y2 - y
    t = min((W / 2) / abs(dx) if dx else math.inf, (H / 2) / abs(dy) if dy else math.inf)
    return x + dx * t, y + dy * t

def flecha(s, a, b, color=GRIS, trazos=False, curva=0):
    (xa, ya), (xb, yb) = a, b
    x1, y1 = borde_hacia(xa, ya, xb, yb)
    x2, y2 = borde_hacia(xb, yb, xa, ya)
    dash = ' stroke-dasharray="6 4"' if trazos else ''
    marca = 'punta-roja' if color == ROJO else 'punta'
    if curva:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + curva
        s.append(f'<path d="M{x1:.1f},{y1:.1f} Q{mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{color}" stroke-width="1.6"{dash} marker-end="url(#{marca})"/>')
    else:
        s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="1.6"{dash} marker-end="url(#{marca})"/>')

ancho, alto = 2 * PANEL, 250
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ancho} {alto}" width="{ancho}" height="{alto}" '
     'font-family="system-ui, -apple-system, \'Segoe UI\', Roboto, Helvetica, Arial, sans-serif">',
     '<defs>'
     f'<marker id="punta" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{GRIS}"/></marker>'
     f'<marker id="punta-roja" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ROJO}"/></marker>'
     '</defs>']
# Redundancia
cx = PANEL / 2
s.append(f'<text x="{cx}" y="28" text-anchor="middle" font-size="15" font-weight="600" fill="{TINTA}">{t('Precedencia redundante', 'Redundant precedence')}</text>')
s.append(f'<text x="{cx}" y="48" text-anchor="middle" font-size="12.5" fill="{SUAVE}">{t('A → B y B → E ya implican A → E', 'A → B and B → E already imply A → E')}</text>')
A, B, E = (60, 150), (165, 105), (270, 150)
flecha(s, A, B); flecha(s, B, E)
flecha(s, A, E, trazos=True, curva=55)
s.append(f'<text x="{cx}" y="226" text-anchor="middle" font-size="12.5" fill="{SUAVE}">{t('sobra, pero no es un error', 'superfluous, but not an error')}</text>')
for p, l in ((A, 'A'), (B, 'B'), (E, 'E')): caja(s, *p, l)
# Ciclo
x0 = PANEL
s.append(f'<line x1="{x0}" y1="14" x2="{x0}" y2="{alto - 14}" stroke="#e2e0da" stroke-width="1"/>')
cx = x0 + PANEL / 2
s.append(f'<text x="{cx}" y="28" text-anchor="middle" font-size="15" font-weight="600" fill="{TINTA}">{t('Ciclo', 'Cycle')}</text>')
s.append(f'<text x="{cx}" y="48" text-anchor="middle" font-size="12.5" fill="{SUAVE}">{t('A → C, C → B y B → A', 'A → C, C → B, and B → A')}</text>')
A2, C2, B2 = (x0 + 165, 92), (x0 + 255, 178), (x0 + 75, 178)
flecha(s, A2, C2, ROJO); flecha(s, C2, B2, ROJO); flecha(s, B2, A2, ROJO)
s.append(f'<text x="{cx}" y="226" text-anchor="middle" font-size="12.5" fill="{ROJO}">{t('ninguna puede empezar: es un error', 'none can start: it is an error')}</text>')
for p, l in ((A2, 'A'), (C2, 'C'), (B2, 'B')): caja(s, *p, l, ROJO)
s.append('</svg>')
with open(salida('02-redundancia.svg'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(s) + '\n')
print(salida('02-redundancia.svg'))
