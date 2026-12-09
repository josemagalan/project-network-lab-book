"""Figura del capítulo 20: los itinerarios por familia de asignaturas como una matriz de capítulos.

Lee la tabla tbl-asignatura-itinerarios de 20-asignatura.qmd, para que la figura no se separe de ella, y marca para
cada familia y cada capítulo de teoría (1 a 14):

- círculo lleno: el recorrido básico entero del capítulo es imprescindible («3 [B]», o un intervalo «1 [B] a 13 [B]»);
- medio círculo: solo algunas secciones son imprescindibles («5.1–5.3», «13.4»);
- círculo vacío: el capítulo, o parte de él, es recomendable u opcional.

Las dos filas de máster se construyen sobre la de su familia o sobre las secciones avanzadas, y no se dibujan.
Se escribe el SVG a mano para que el texto quede como texto y el archivo no cambie entre ejecuciones.
Uso, desde figuras/: python3 20-itinerarios.py  →  20-itinerarios.svg
En inglés: PNL_LANG=en python3 20-itinerarios.py  →  ../en/figuras/20-itinerarios.svg (lee la tabla de
en/20-asignatura.qmd, con las filas en inglés y «to» en lugar de «a»)
"""
import re

from idioma import t, salida, LANG

CAPS = range(1, 15)
FAMILIAS = [  # (fila de la tabla en español, en inglés; nombre en la figura en español, en inglés)
    ('Organización (bloque corto)', 'Production and operations management (short block)',
     'Organización (bloque corto)', 'Production and operations (short block)'),
    ('Investigación operativa', 'Operations research', 'Investigación operativa', 'Operations research'),
    ('Gestión de proyectos en ingeniería', 'Project management in engineering',
     'Gestión de proyectos en ingeniería', 'Project management in engineering'),
    ('Sistemas y desarrollo de producto', 'Systems and product development',
     'Sistemas y desarrollo de producto', 'Systems and product development'),
    ('Software', 'Software', 'Software', 'Software'),
    ('Construcción e infraestructuras', 'Construction and infrastructure',
     'Construcción e infraestructuras', 'Construction and infrastructure'),
    ('Empresa y MBA', 'Business and MBA', 'Empresa y MBA', 'Business and MBA'),
    ('Preparación de certificaciones (PMI, IPMA, PRINCE2)', 'Certification preparation (PMI, IPMA, PRINCE2)',
     'Certificaciones (PMI, IPMA, PRINCE2)', 'Certifications (PMI, IPMA, PRINCE2)'),
]
CORTO = {t(es, en): t(ces, cen) for es, en, ces, cen in FAMILIAS}   # nombre en la figura
FAM = {es: t(es, en) for es, en, _, _ in FAMILIAS}                  # para las comprobaciones, con el nombre español

texto_qmd = open(t('../20-asignatura.qmd', '../en/20-asignatura.qmd'), encoding='utf-8').read()
filas = {}
for linea in texto_qmd.splitlines():
    if not linea.startswith('| ') or linea.startswith(t('| Itinerario', '| Track')):
        continue
    celdas = [c.strip() for c in linea.strip('|').split('|')]
    if celdas[0] in CORTO:
        filas[celdas[0]] = celdas
assert list(filas) == list(CORTO), list(filas)


def marcas(celda):
    llenos, medios = set(), set()
    for a, b in re.findall(r'\b(\d+) \[B\] ' + t('a', 'to') + r' (\d+) \[B\]', celda):
        llenos |= set(range(int(a), int(b) + 1))
    llenos |= {int(n) for n in re.findall(r'\b(\d+) \[B\]', celda)}
    medios |= {int(n) for n in re.findall(r'\b(\d+)\.\d+', celda)}
    return llenos, medios - llenos


MATRIZ = {}
for nombre, c in filas.items():
    imp_llenos, imp_medios = marcas(c[1])
    rec_llenos, rec_medios = marcas(c[2])
    fila = {}
    for k in CAPS:
        fila[k] = 'lleno' if k in imp_llenos else 'medio' if k in imp_medios else \
            'vacio' if k in rec_llenos | rec_medios else ''
    MATRIZ[nombre] = (fila, c[4])
# comprobaciones a mano de unas cuantas celdas
M = {es: MATRIZ[FAM[es]][0] for es in FAM}
assert M['Gestión de proyectos en ingeniería'][10] == 'lleno'
assert M['Gestión de proyectos en ingeniería'][11] == 'lleno'
assert M['Organización (bloque corto)'][4] == 'vacio' and M['Organización (bloque corto)'][1] == 'lleno'
assert M['Investigación operativa'][14] == 'medio' and M['Investigación operativa'][11] == 'vacio'
assert M['Construcción e infraestructuras'][8] == 'vacio' and M['Software'][13] == 'medio'
assert all(M['Construcción e infraestructuras'][k] == '' for k in (1, 2, 10, 14))

AZUL, AZUL_B, TINTA, SUAVE, RAYA = '#1f5f8b', '#1f5f8b', '#222222', '#6b6862', '#ebe8e2'
FUENTE = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
ANCHO = 720
X0, PASO, Y0, FILA, R = 252, 26, 56, 32, 9
XH = X0 + PASO * len(CAPS) + 10
ALTO = Y0 + FILA * len(MATRIZ) + 58
cx = lambda k: X0 + (k - 0.5) * PASO
s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {ANCHO} {ALTO}" width="{ANCHO}" height="{ALTO}" '
     f'font-family="{FUENTE}">']


def texto(x, y, t, tam=14, peso=400, color=TINTA, ancla='middle'):
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{ancla}" font-size="{tam}" font-weight="{peso}" '
             f'fill="{color}">{t}</text>')


def circulo(x, y, tipo):
    if tipo == 'lleno':
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="{AZUL}"/>')
    elif tipo == 'medio':
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R}" fill="#ffffff" stroke="{AZUL_B}" stroke-width="1.6"/>')
        s.append(f'<path d="M {x:.1f} {y - R:.1f} A {R} {R} 0 0 0 {x:.1f} {y + R:.1f} Z" fill="{AZUL}"/>')
    elif tipo == 'vacio':
        s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{R - 1}" fill="#ffffff" stroke="{AZUL_B}" stroke-width="1.6"/>')


texto(X0 + PASO * len(CAPS) / 2, 18, t('capítulo', 'chapter'), 13, 600, SUAVE)
for k in CAPS:
    texto(cx(k), 40, k, 13, 600, TINTA)
texto(XH + 34, 40, t('horas', 'hours'), 13, 600, SUAVE)
for i, (nombre, (fila, horas)) in enumerate(MATRIZ.items()):
    y = Y0 + i * FILA + FILA / 2
    if i % 2 == 0:
        s.append(f'<rect x="10" y="{y - FILA / 2:.1f}" width="{ANCHO - 20}" height="{FILA}" fill="#f6f4f0"/>')
    texto(X0 - 12, y + 5, CORTO[nombre], 13, 400, TINTA, 'end')
    for k in CAPS:
        circulo(cx(k), y, fila[k])
    texto(XH + 34, y + 5, t(horas.replace('Estudio personal', 'por libre'), horas.replace('Self-study', 'self-study')), 13, 400, TINTA)
# leyenda
ly = Y0 + FILA * len(MATRIZ) + 34
x = 40
for tipo, etiqueta in (('lleno', t('recorrido básico entero', 'whole basic track')),
                       ('medio', t('algunas secciones', 'some sections')),
                       ('vacio', t('recomendable u opcional', 'recommended or optional'))):
    circulo(x, ly - 5, tipo)
    texto(x + 16, ly, etiqueta, 13, 400, TINTA, 'start')
    x += 210
s.append('</svg>')
with open(salida('20-itinerarios.svg'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(s) + '\n')
print('20-itinerarios.svg', {CORTO[n]: ''.join({'lleno': '●', 'medio': '◐', 'vacio': '○', '': '·'}[f[k]] for k in CAPS)
                             for n, (f, _) in MATRIZ.items()})
