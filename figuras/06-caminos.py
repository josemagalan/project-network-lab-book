"""Figura del capítulo 6: los 9 caminos de Mecánicas del Sureste, de Inicio a Fin, como barras.

Cada camino es una fila con sus actividades seguidas, cada una tan larga como su duración, y un tramo de trazos hasta
los 13 días del proyecto: la holgura del camino. Las actividades críticas (holgura total 0) van en rojo, como en el
portal. Se ve en un golpe de vista que G está en dos caminos, con 2 y 3 días de holgura (su holgura total es 2), y que
C y G comparten los 3 días de C → G → I → J → K.

Los caminos se enumeran aquí desde la tabla del capítulo 1 y se comprueban contra la tabla tbl-holguras-caminos (mismo
orden). Se escribe el SVG a mano para que el texto quede como texto y el archivo no cambie entre ejecuciones.
Uso, desde figuras/: python3 06-caminos.py  →  06-caminos.svg
(en inglés: PNL_LANG=en python3 06-caminos.py  →  ../en/figuras/06-caminos.svg)
"""
from idioma import t, salida, LANG

TABLA = [('A', 2, ''), ('B', 3, ''), ('C', 2, ''), ('D', 8, ''), ('E', 4, 'AB'), ('F', 3, 'B'), ('G', 2, 'BC'),
         ('H', 1, 'EF'), ('I', 2, 'EFG'), ('J', 3, 'I'), ('K', 1, 'DHJ')]
dur = {a: d for a, d, _ in TABLA}
succ = {a: [b for b, _, p in TABLA if a in p] for a in dur}
inicio = [a for a, _, p in TABLA if not p]


def caminos(a):
    if not succ[a]:
        return [[a]]
    return [[a] + c for s in succ[a] for c in caminos(s)]


TODOS = [c for a in inicio for c in caminos(a)]
T = max(sum(dur[x] for x in c) for c in TODOS)
CRIT = {x for c in TODOS if sum(dur[y] for y in c) == T for x in c}
# el orden de la tabla del capítulo
ORDEN = ['BEIJK', 'AEIJK', 'BFIJK', 'BGIJK', 'CGIJK', 'BEHK', 'DK', 'AEHK', 'BFHK']
assert sorted(''.join(c) for c in TODOS) == sorted(ORDEN) and T == 13 and CRIT == set('BEIJK'), (TODOS, T, CRIT)
assert [T - sum(dur[x] for x in c) for c in ORDEN] == [0, 1, 1, 2, 3, 4, 4, 5, 5]

ROJO, ROJO_B, AZUL, AZUL_B, TINTA, SUAVE = '#a3271d', '#6e1a13', '#9fb8d6', '#1f4e79', '#222222', '#6b6862'
FUENTE = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
ANCHO = 720
FILA, X0, X1, Y0 = 30, 190, 640, 34
ALTO = Y0 + FILA * len(ORDEN) + 52
sx = lambda t: X0 + t / T * (X1 - X0)
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" width="{ANCHO}" height="{ALTO}" '
     f'font-family="{FUENTE}">']


def texto(x, y, txt, tam=14, peso=400, color=TINTA, ancla='middle'):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" font-size="{tam}" font-weight="{peso}" '
             f'fill="{color}">{txt}</text>')


texto(X0 - 14, 20, t('camino', 'path'), 13, 600, SUAVE, 'end')
texto(sx(T) + 34, 20, t('holgura', 'float'), 13, 600, SUAVE)
for d in range(0, T + 1):
    s.append(f'<line x1="{sx(d):.1f}" y1="{Y0 - 6}" x2="{sx(d):.1f}" y2="{Y0 + FILA * len(ORDEN):.1f}" '
             f'stroke="#ebe8e2" stroke-width="1"/>')
for i, c in enumerate(ORDEN):
    y = Y0 + i * FILA + 4
    h = FILA - 8
    texto(X0 - 14, y + h / 2 + 5, ' → '.join(c), 13, 600 if i == 0 else 400, TINTA, 'end')
    tt = 0
    for x in c:
        crit = x in CRIT
        s.append(f'<rect x="{sx(tt):.1f}" y="{y:.1f}" width="{sx(tt + dur[x]) - sx(tt):.1f}" height="{h}" '
                 f'fill="{ROJO if crit else AZUL}" stroke="{ROJO_B if crit else AZUL_B}" stroke-width="1"/>')
        texto((sx(tt) + sx(tt + dur[x])) / 2, y + h / 2 + 5, x, 13, 700, '#ffffff' if crit else TINTA)
        tt += dur[x]
    if tt < T:
        s.append(f'<rect x="{sx(tt):.1f}" y="{y:.1f}" width="{sx(T) - sx(tt):.1f}" height="{h}" fill="none" '
                 f'stroke="{SUAVE}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    texto(sx(T) + 34, y + h / 2 + 5, T - tt, 14, 700 if T - tt == 0 else 400, TINTA)
yb = Y0 + FILA * len(ORDEN)
s.append(f'<line x1="{X0}" y1="{yb}" x2="{X1}" y2="{yb}" stroke="{SUAVE}" stroke-width="1"/>')
for d in range(0, T + 1):
    texto(sx(d), yb + 18, d, 12, 400, SUAVE)
texto((X0 + X1) / 2, yb + 40, t('días: la suma de las duraciones del camino', 'days: the sum of the durations on the path'), 13, 400, SUAVE)
s.append('</svg>')
with open(salida('06-caminos.svg'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(s) + '\n')
print(salida('06-caminos.svg'), len(ORDEN), 'caminos, T =', T)
