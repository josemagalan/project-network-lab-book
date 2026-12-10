"""Figura del capítulo 1: de las barras a las redes, una línea de tiempo con las fechas de las Ampliaciones.

Cada fecha sale del texto de la sección sec-redes-ampliaciones y lleva allí su cita: Priestley y Playfair (Weaver,
2007), Clark (1922), DuPont y Remington Rand (Kelley y Walker, 1959; Kelley, 1989), la Marina y el PERT (Malcolm et
al., 1959), Roy (Bouyssou, 2019), Fondahl (1962) y el predominio de las redes de nodos (Weaver, 2007). La línea no
está a escala: los intervalos entre fechas son iguales.
Se escribe el SVG a mano para que el texto quede como texto y el archivo no cambie entre ejecuciones.
Uso, desde figuras/: python3 01-historia.py  →  01-historia.svg
(en inglés: PNL_LANG=en python3 01-historia.py  →  ../en/figuras/01-historia.svg)
"""
from idioma import t, salida, LANG

OCRE, ROJO, AZUL, TINTA, SUAVE = '#b9770e', '#a3271d', '#1f5f8b', '#222222', '#6b6862'
FAMILIA = {'barras': (OCRE, t('diagramas de barras', 'bar charts')),
           'flechas': (ROJO, t('redes de flechas: CPM y PERT', 'arrow networks: CPM and PERT')),
           'nodos': (AZUL, t('redes de nodos: ROY, MPM y PDM', 'node networks: ROY, MPM, and PDM'))}
SUCESOS = [
    ('1765', 'barras', t('Joseph Priestley, <tspan font-style="italic">A Chart of Biography</tspan>: cada vida, una barra '
                         'sobre el tiempo',
                         'Joseph Priestley, <tspan font-style="italic">A Chart of Biography</tspan>: each life, a bar over '
                         'time')),
    ('1786', 'barras', t('William Playfair: datos dibujados sobre un eje de tiempo',
                         'William Playfair: data drawn on a time axis')),
    ('1922', 'barras', t('Wallace Clark, <tspan font-style="italic">The Gantt Chart</tspan>: un libro entero sobre el '
                         'diagrama de Henry Gantt',
                         'Wallace Clark, <tspan font-style="italic">The Gantt Chart</tspan>: a whole book on '
                         'Henry Gantt’s chart')),
    ('1956', 'flechas', t('DuPont y Remington Rand UNIVAC empiezan el trabajo que será el CPM',
                          'DuPont and Remington Rand UNIVAC start the work that will become CPM')),
    ('1957', 'flechas', t('Kelley y Walker dan con las ficticias en una pizarra',
                          'Kelley and Walker discover dummies on a blackboard')),
    ('1958', 'flechas', t('La Marina estadounidense implanta el PERT para el programa Polaris',
                          'The U.S. Navy introduces PERT for the Polaris program')),
    ('1958', 'nodos', t('Bernard Roy, en SEMA (París): el método de los potenciales, con las actividades en los nodos',
                        'Bernard Roy, at SEMA (Paris): the Metra potential method (MPM), with the activities on the nodes')),
    ('1959', 'flechas', t('Se publican el CPM (Kelley y Walker) y el PERT (Malcolm y otros)',
                          'CPM (Kelley and Walker) and PERT (Malcolm et al.) are published')),
    ('1961', 'nodos', t('John W. Fondahl propone sus círculos; de ahí sale el método de precedencias',
                        'John W. Fondahl proposes his circles, the origin of the precedence diagramming method')),
    (t('años 90', '1990s'), 'nodos', t('Las redes de nodos ya son las más usadas',
                                      'Node networks are now the most widely used')),
]
FUENTE = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
ANCHO, FILA, Y0, XL = 720, 31, 24, 96
ALTO = Y0 + FILA * (len(SUCESOS) - 1) + 56
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" width="{ANCHO}" height="{ALTO}" '
     f'font-family="{FUENTE}">']


def texto(x, y, txt, tam=14, peso=400, color=TINTA, ancla='middle'):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" font-size="{tam}" font-weight="{peso}" '
             f'fill="{color}">{txt}</text>')


y_fin = Y0 + FILA * (len(SUCESOS) - 1)
s.append(f'<line x1="{XL}" y1="{Y0}" x2="{XL}" y2="{y_fin}" stroke="#cfcac2" stroke-width="2"/>')
# corte entre 1786 y 1922, que van muy separados
yc = Y0 + FILA * 1.5
s.append(f'<rect x="{XL - 7}" y="{yc - 4}" width="14" height="8" fill="#ffffff"/>')
for dy in (-4, 4):
    s.append(f'<line x1="{XL - 8}" y1="{yc + dy + 2}" x2="{XL + 8}" y2="{yc + dy - 2}" stroke="#cfcac2" '
             f'stroke-width="2"/>')
for i, (anyo, fam, txt) in enumerate(SUCESOS):
    y = Y0 + i * FILA
    color = FAMILIA[fam][0]
    s.append(f'<circle cx="{XL}" cy="{y}" r="6.5" fill="{color}"/>')
    texto(XL - 16, y + 5, anyo, 14, 700, TINTA, 'end')
    texto(XL + 18, y + 5, txt, 13.5, 400, TINTA, 'start')
ly = y_fin + 44
x = 30
for fam, (color, nombre) in FAMILIA.items():
    s.append(f'<circle cx="{x}" cy="{ly - 5}" r="6" fill="{color}"/>')
    texto(x + 12, ly, nombre, 13, 400, SUAVE, 'start')
    x += (200 if fam == 'barras' else 250) if LANG == 'es' else (170 if fam == 'barras' else 235)
s.append('</svg>')
with open(salida('01-historia.svg'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(s) + '\n')
print(salida('01-historia.svg'), len(SUCESOS), 'sucesos')
