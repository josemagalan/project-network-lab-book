"""Figura del capítulo 7: las tres curvas que el portal puede dibujar con los mismos tres tiempos, para la actividad A
del proyecto de Klastorin (a 2, m 6, b 14): la beta-PERT, la beta clásica de Malcolm et al. y la triangular.

Debajo, su media, su varianza y la probabilidad de no pasar de m y de la media del PERT, 20/3 ≈ 6,67, como en la
tabla de comparación del apartado «Tres tiempos». Las cifras se comprueban con js/core/threept.js del portal
(8b52f65): beta-PERT 6,67, 4,89, 0,417 y 0,525; beta clásica 6,54, 4,00, 0,427 y 0,548; triangular 7,33, 6,22, 0,333
y 0,440. La beta clásica tiene moda m y varianza (b − a)²/36; sus parámetros se buscan por bisección, como en el
portal. Las distribuciones se integran aquí (regla de Simpson) para no depender de SciPy.
Se escribe el SVG a mano para que el texto quede como texto y el archivo no cambie entre ejecuciones.
Uso, desde figuras/: python3 07-tres-curvas.py  →  07-tres-curvas.svg
(en inglés: PNL_LANG=en python3 07-tres-curvas.py  →  ../en/figuras/07-tres-curvas.svg, con punto decimal)
"""
from math import exp, lgamma, log
from idioma import t, salida, LANG, num

A, M, B = 2, 6, 14
W = B - A
P = (M - A) / W
MEDIA_PERT = (A + 4 * M + B) / 6
bvar = lambda al, be: al * be / ((al + be) ** 2 * (al + be + 1))


def clasica(p):
    ab = lambda t: (1 + p * (t - 2), 1 + (1 - p) * (t - 2))
    lo, hi = 2.0, 1e6
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bvar(*ab(mid)) > 1 / 36 else (lo, mid)
    return ab((lo + hi) / 2)


def beta_pdf(al, be):
    lb = lgamma(al) + lgamma(be) - lgamma(al + be)
    def f(x):
        if x <= A or x >= B:
            return 0.0
        t = (x - A) / W
        return exp((al - 1) * log(t) + (be - 1) * log(1 - t) - lb) / W
    return f


def tri_pdf(x):
    if x <= A or x >= B:
        return 0.0
    return 2 * (x - A) / (W * (M - A)) if x <= M else 2 * (B - x) / (W * (B - M))


def cdf(f, x, n=4000):
    h = (x - A) / n
    return (f(A) + f(x) + sum((4 if k % 2 else 2) * f(A + k * h) for k in range(1, n))) * h / 3


AL_P, BE_P = 1 + 4 * P, 1 + 4 * (1 - P)
AL_C, BE_C = clasica(P)
CURVAS = [  # nombre, densidad, media, varianza
    ('beta-PERT', beta_pdf(AL_P, BE_P), A + W * AL_P / (AL_P + BE_P), W * W * bvar(AL_P, BE_P)),
    (t('beta clásica', 'classic beta'), beta_pdf(AL_C, BE_C), A + W * AL_C / (AL_C + BE_C), W * W * bvar(AL_C, BE_C)),
    ('triangular', tri_pdf, (A + M + B) / 3, (A * A + M * M + B * B - A * M - A * B - M * B) / 18),
]
FILAS = [(n, mu, v, cdf(f, M), cdf(f, MEDIA_PERT)) for n, f, mu, v in CURVAS]
ESPERADO = [(6.67, 4.89, 0.417, 0.525), (6.54, 4.00, 0.427, 0.548), (7.33, 6.22, 0.333, 0.440)]
for (n, mu, v, pm, pmu), (e1, e2, e3, e4) in zip(FILAS, ESPERADO):
    assert (round(mu, 2), round(v, 2), round(pm, 3), round(pmu, 3)) == (e1, e2, e3, e4), (n, mu, v, pm, pmu)

AZUL, GRIS, OCRE, TINTA, SUAVE = '#1f5f8b', '#8a8680', '#b9770e', '#222222', '#6b6862'
ESTILO = {'beta-PERT': (AZUL, '0', 2.6), t('beta clásica', 'classic beta'): (GRIS, '6 4', 2), 'triangular': (OCRE, '0', 2)}
FUENTE = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
ANCHO, ALTO = 720, 430
X0, X1, Y0, Y1 = 60, 690, 270, 40
YMAX = max(f(A + k * W / 1200) for _, f, _, _ in CURVAS for k in range(1, 1200)) * 1.1
sx = lambda x: X0 + (x - A) / W * (X1 - X0)
sy = lambda y: Y0 - y / YMAX * (Y0 - Y1)
c2 = lambda v: num(v, 2)                    # coma decimal en español; punto en inglés
c3 = lambda v: num(v, 3)
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" width="{ANCHO}" height="{ALTO}" '
     f'font-family="{FUENTE}">']


def texto(x, y, txt, tam=14, peso=400, color=TINTA, ancla='middle'):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" font-size="{tam}" font-weight="{peso}" '
             f'fill="{color}">{txt}</text>')


def linea(x1, y1, x2, y2, color=SUAVE, ancho=1, trazo='0'):
    s.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="{ancho}" '
             f'stroke-dasharray="{trazo}"/>')


xs = [A + k * W / 700 for k in range(701)]
for n, f, _, _ in reversed(CURVAS):
    color, trazo, ancho = ESTILO[n]
    s.append(f'<polyline fill="none" stroke="{color}" stroke-width="{ancho}" stroke-dasharray="{trazo}" '
             f'stroke-linejoin="round" points="{" ".join(f"{sx(x):.1f},{sy(f(x)):.1f}" for x in xs)}"/>')
linea(X0, Y0, X1, Y0)
for d in range(A, B + 1):
    linea(sx(d), Y0, sx(d), Y0 + 5)
    texto(sx(d), Y0 + 21, d, 13, 400, SUAVE)
texto((X0 + X1) / 2, Y0 + 42, t('duración de A (semanas)', 'duration of A (weeks)'), 13, 400, SUAVE)
linea(sx(M), Y0, sx(M), Y1 - 4, TINTA, 1.3)
texto(sx(M) - 6, Y1 + 6, 'm = 6', 13, 600, TINTA, 'end')
linea(sx(MEDIA_PERT), Y0, sx(MEDIA_PERT), Y1 + 16, TINTA, 1.3, '5 4')
texto(sx(MEDIA_PERT) + 6, Y1 + 26, t('media del PERT, 6,67', 'PERT mean, 6.67'), 13, 600, TINTA, 'start')
# tabla debajo
TY = Y0 + 70
cols = [(250, t('media', 'mean')), (350, t('varianza', 'variance')), (470, t('P(≤ m)', 'P(A ≤ m)')), (600, t('P(≤ 6,67)', 'P(A ≤ 6.67)'))]
for x, cab in cols:
    texto(x, TY, cab, 13, 600, SUAVE)
for i, (n, mu, v, pm, pmu) in enumerate(FILAS):
    y = TY + 26 + i * 24
    color, trazo, ancho = ESTILO[n]
    linea(70, y - 5, 104, y - 5, color, ancho, trazo)
    texto(112, y, n, 13, 600 if n == 'beta-PERT' else 400, TINTA, 'start')
    for (x, _), val in zip(cols, (c2(mu), c2(v), c3(pm), c3(pmu))):
        texto(x, y, val, 13, 400, TINTA)
s.append('</svg>')
with open(salida('07-tres-curvas.svg'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(s) + '\n')
print(salida('07-tres-curvas.svg'), [(n, c2(mu), c2(v), c3(pm), c3(pmu)) for n, mu, v, pm, pmu in FILAS])
