"""Figura del capítulo 8: el sesgo de la fusión, en dos paneles.

Arriba, el ejemplo de Klastorin con dos rutas independientes y normales (2004, pp. 139-140), el de «¿Una sola ruta
crítica?» en el portal: B → D, N(15; 5), y A → C, N(14; 7), con plazo de 17. Se dibujan las dos densidades y la del
proyecto, que es el máximo de las dos: f(t) = f1(t)·F2(t) + f2(t)·F1(t). P(B → D ≤ 17) = 0,81, P(A → C ≤ 17) = 0,87 y
P(las dos) = 0,71 (el portal: cuenta exacta 0,710). La media del máximo sale de la fórmula de Clark (1961), la de la
sección «El máximo de varios caminos»: 15,94.

Abajo, el caso «Fusión de caminos» del portal con holgura 0: k caminos independientes N(20; 4), plazo 22. La normal
del crítico dice siempre 0,841; los k caminos a la vez, 0,841^k, que con 8 caminos es 0,25 (el capítulo: 0,25).

Todo es exacto, sin simular y sin depender de SciPy. Se escribe el SVG a mano para que el texto quede como texto y el
archivo no cambie entre ejecuciones.
Uso, desde figuras/: python3 08-fusion.py  →  08-fusion.svg
En inglés: PNL_LANG=en python3 08-fusion.py  →  ../en/figuras/08-fusion.svg
"""
from math import erf, exp, pi, sqrt

from idioma import t, salida, LANG


def Phi(z):
    return 0.5 * (1 + erf(z / sqrt(2)))


def phi(z):
    return exp(-z * z / 2) / sqrt(2 * pi)


M1, V1, M2, V2, PLAZO = 15, 5, 14, 7, 17          # B → D y A → C
S1, S2 = sqrt(V1), sqrt(V2)
f1 = lambda t: phi((t - M1) / S1) / S1
f2 = lambda t: phi((t - M2) / S2) / S2
F1 = lambda t: Phi((t - M1) / S1)
F2 = lambda t: Phi((t - M2) / S2)
fmax = lambda t: f1(t) * F2(t) + f2(t) * F1(t)
P1, P2 = F1(PLAZO), F2(PLAZO)
PB = P1 * P2
a = sqrt(V1 + V2)
al = (M1 - M2) / a
MEDIA_MAX = M1 * Phi(al) + M2 * Phi(-al) + a * phi(al)          # Clark (1961), independientes
assert round(P1, 2) == 0.81 and round(P2, 3) == 0.872 and round(PB, 3) == 0.710 and round(MEDIA_MAX, 2) == 15.94, \
    (P1, P2, PB, MEDIA_MAX)

PC = Phi(1)                                                       # N(20; 4), plazo 22: z = 1
KS = range(1, 9)
PK = [PC ** k for k in KS]
assert round(PC, 3) == 0.841 and round(PK[-1], 2) == 0.25, (PC, PK)

AZUL, ROJO, GRIS, TINTA, SUAVE, SOMBRA = '#1f5f8b', '#b03a2e', '#8a8680', '#222222', '#6b6862', '#d6e4ee'
FUENTE = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
ANCHO, ALTO = 720, 640
f2c = lambda v: t(f'{v:.2f}'.replace('.', ','), f'{v:.2f}')
f3c = lambda v: t(f'{v:.3f}'.replace('.', ','), f'{v:.3f}')

s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" width="{ANCHO}" height="{ALTO}" '
     f'font-family="{FUENTE}">']


def texto(x, y, t, tam=14, peso=400, color=TINTA, ancla='middle'):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" font-size="{tam}" font-weight="{peso}" '
             f'fill="{color}">{t}</text>')


def linea(x1, y1, x2, y2, color=SUAVE, ancho=1, trazo='0'):
    s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{ancho}" '
             f'stroke-dasharray="{trazo}"/>')


# ---------- panel de arriba: dos rutas y su máximo ----------
texto(20, 24, t('Dos rutas en paralelo: el proyecto acaba cuando acaba la última',
                 'Two paths in parallel: the project finishes when the last one finishes'), 15, 700, TINTA, 'start')
T0, T1 = 6, 24
X0, X1, Y0, Y1 = 60, 690, 270, 60
YMAX = max(fmax(T0 + k * (T1 - T0) / 1000) for k in range(1001)) * 1.55
sx = lambda t: X0 + (t - T0) / (T1 - T0) * (X1 - X0)
sy = lambda y: Y0 - y / YMAX * (Y0 - Y1)
ts = [T0 + k * (T1 - T0) / 600 for k in range(601)]
pts = lambda f, lim=T1: ' '.join(f'{sx(t):.1f},{sy(f(t)):.1f}' for t in ts if t <= lim + 1e-9)
# área del proyecto hasta el plazo
s.append(f'<polygon points="{sx(T0):.1f},{Y0} {pts(fmax, PLAZO)} {sx(PLAZO):.1f},{Y0}" fill="{SOMBRA}"/>')
s.append(f'<polyline fill="none" stroke="{GRIS}" stroke-width="1.8" stroke-dasharray="6 4" points="{pts(f2)}"/>')
s.append(f'<polyline fill="none" stroke="{ROJO}" stroke-width="1.8" stroke-dasharray="2 3" points="{pts(f1)}"/>')
s.append(f'<polyline fill="none" stroke="{AZUL}" stroke-width="2.6" points="{pts(fmax)}"/>')
linea(X0, Y0, X1, Y0)
for d in range(T0, T1 + 1, 2):
    linea(sx(d), Y0, sx(d), Y0 + 5)
    texto(sx(d), Y0 + 21, d, 13, 400, SUAVE)
texto((X0 + X1) / 2, Y0 + 42, t('duración (días)', 'duration (days)'), 13, 400, SUAVE)
linea(sx(PLAZO), Y0, sx(PLAZO), sy(fmax(PLAZO)) - 56, TINTA, 1.4)
texto(sx(PLAZO) + 6, sy(fmax(PLAZO)) - 40, t('plazo, 17', 'deadline, 17'), 13, 600, TINTA, 'start')
linea(sx(M1), sy(f1(M1)), sx(M1), Y0, ROJO, 1, '3 3')
linea(sx(MEDIA_MAX), sy(fmax(MEDIA_MAX)), sx(MEDIA_MAX), Y0, AZUL, 1, '3 3')
# leyenda, a la izquierda
ly = 62
for color, trazo, ancho, nombre in ((ROJO, '2 3', 1.8, t(f'B → D, N(15; 5): P = {f2c(P1)} (lo que mira el PERT)',
                                                     f'B → D, N(15, 5): P = {f2c(P1)} (what PERT looks at)')),
                                    (GRIS, '6 4', 1.8, t(f'A → C, N(14; 7): P = {f2c(P2)}', f'A → C, N(14, 7): P = {f2c(P2)}')),
                                    (AZUL, '0', 2.6, t(f'el proyecto, el máximo de las dos: P = {f2c(PB)}',
                                                         f'the project, the maximum of the two: P = {f2c(PB)}'))):
    linea(72, ly - 4, 104, ly - 4, color, ancho, trazo)
    texto(112, ly, nombre, 13, 600 if color == AZUL else 400, TINTA, 'start')
    ly += 22
texto(sx(M1) - 4, Y0 - 8, t('media 15', 'mean 15'), 12, 400, ROJO, 'end')
# En dos líneas: en una sola, el rótulo cruza la línea del plazo.
texto(sx(MEDIA_MAX) + 4, Y0 - 24, t('media', 'mean'), 12, 600, AZUL, 'start')
texto(sx(MEDIA_MAX) + 4, Y0 - 8, f2c(MEDIA_MAX), 12, 600, AZUL, 'start')

# ---------- panel de abajo: k caminos iguales ----------
OY = 340
texto(20, OY + 24, t('Caminos iguales en paralelo, N(20; 4), plazo 22: probabilidad de cumplirlo',
                      'Identical paths in parallel, N(20, 4), deadline 22: probability of meeting it'), 15, 700, TINTA, 'start')
X0, X1, Y0, Y1 = 90, 690, OY + 250, OY + 60
sy2 = lambda p: Y0 - p * (Y0 - Y1)
paso = (X1 - X0) / len(PK)
linea(X0, Y0, X1, Y0)
for p in (0, 0.25, 0.5, 0.75, 1):
    linea(X0 - 5, sy2(p), X0, sy2(p))
    texto(X0 - 9, sy2(p) + 4, f2c(p), 12, 400, SUAVE, 'end')
    if p:
        linea(X0, sy2(p), X1, sy2(p), '#e4e1db', 1)
for i, (k, p) in enumerate(zip(KS, PK)):
    x = X0 + i * paso + paso * 0.18
    w = paso * 0.64
    s.append(f'<rect x="{x:.1f}" y="{sy2(p):.1f}" width="{w:.1f}" height="{Y0 - sy2(p):.1f}" fill="{AZUL}"/>')
    texto(x + w / 2, sy2(p) + 18, f2c(p), 13, 700 if k in (1, 8) else 400, '#ffffff')
    texto(x + w / 2, Y0 + 18, k, 13, 400, SUAVE)
texto((X0 + X1) / 2, Y0 + 40, t('número de caminos', 'number of paths'), 13, 400, SUAVE)
linea(X0, sy2(PC), X1, sy2(PC), ROJO, 1.6, '6 4')
texto(X1, sy2(PC) - 22, t(f'la normal del crítico: {f3c(PC)} con cualquier número de caminos',
                                 f'the normal of the critical path: {f3c(PC)} with any number of paths'), 13, 400, ROJO, 'end')
s.append('</svg>')
with open(salida('08-fusion.svg'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(s) + '\n')
print('08-fusion.svg', f3c(P1), f3c(P2), f3c(PB), f2c(MEDIA_MAX), [f2c(p) for p in PK])
