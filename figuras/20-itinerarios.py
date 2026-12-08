"""Figura del capítulo 20: los itinerarios por familia de asignaturas como una matriz de capítulos.

Lee la tabla tbl-asignatura-itinerarios de 20-asignatura.qmd, para que la figura no se separe de ella, y marca para
cada familia y cada capítulo de teoría (1 a 14):

- círculo lleno: el recorrido básico entero del capítulo es imprescindible («3 [B]», o un intervalo «1 [B] a 10 [B]»);
- medio círculo: solo algunas secciones son imprescindibles («5.1–5.3», «13.4»);
- círculo vacío: el capítulo, o parte de él, es recomendable u opcional.

Las dos filas de máster se construyen sobre la de su familia o sobre las secciones avanzadas, y no se dibujan.
Se escribe el SVG a mano para que el texto quede como texto y el archivo no cambie entre ejecuciones.
Uso, desde figuras/: python3 20-itinerarios.py  →  20-itinerarios.svg
"""
import re

CAPS = range(1, 15)
CORTO = {  # nombre en la figura
    'Organización (bloque corto)': 'Organización (bloque corto)',
    'Investigación operativa': 'Investigación operativa',
    'Gestión de proyectos en ingeniería': 'Gestión de proyectos en ingeniería',
    'Sistemas y desarrollo de producto': 'Sistemas y desarrollo de producto',
    'Software': 'Software',
    'Construcción e infraestructuras': 'Construcción e infraestructuras',
    'Empresa y MBA': 'Empresa y MBA',
    'Preparación de certificaciones (PMI, IPMA, PRINCE2)': 'Certificaciones (PMI, IPMA, PRINCE2)',
}

texto_qmd = open('../20-asignatura.qmd', encoding='utf-8').read()
filas = {}
for linea in texto_qmd.splitlines():
    if not linea.startswith('| ') or linea.startswith('| Itinerario'):
        continue
    celdas = [c.strip() for c in linea.strip('|').split('|')]
    if celdas[0] in CORTO:
        filas[celdas[0]] = celdas
assert list(filas) == list(CORTO), list(filas)


def marcas(celda):
    llenos, medios = set(), set()
    for a, b in re.findall(r'\b(\d+) \[B\] a (\d+) \[B\]', celda):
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
assert MATRIZ['Gestión de proyectos en ingeniería'][0][10] == 'lleno'
assert MATRIZ['Gestión de proyectos en ingeniería'][0][11] == 'lleno'
assert MATRIZ['Organización (bloque corto)'][0][4] == 'vacio' and MATRIZ['Organización (bloque corto)'][0][1] == 'lleno'
assert MATRIZ['Investigación operativa'][0][14] == 'medio' and MATRIZ['Investigación operativa'][0][11] == 'vacio'
assert MATRIZ['Construcción e infraestructuras'][0][8] == 'vacio' and MATRIZ['Software'][0][13] == 'medio'
assert all(MATRIZ['Construcción e infraestructuras'][0][k] == '' for k in (1, 2, 10, 14))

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


texto(X0 + PASO * len(CAPS) / 2, 18, 'capítulo', 13, 600, SUAVE)
for k in CAPS:
    texto(cx(k), 40, k, 13, 600, TINTA)
texto(XH + 34, 40, 'horas', 13, 600, SUAVE)
for i, (nombre, (fila, horas)) in enumerate(MATRIZ.items()):
    y = Y0 + i * FILA + FILA / 2
    if i % 2 == 0:
        s.append(f'<rect x="10" y="{y - FILA / 2:.1f}" width="{ANCHO - 20}" height="{FILA}" fill="#f6f4f0"/>')
    texto(X0 - 12, y + 5, CORTO[nombre], 13, 400, TINTA, 'end')
    for k in CAPS:
        circulo(cx(k), y, fila[k])
    texto(XH + 34, y + 5, horas.replace('Estudio personal', 'por libre'), 13, 400, TINTA)
# leyenda
ly = Y0 + FILA * len(MATRIZ) + 34
x = 40
for tipo, t in (('lleno', 'recorrido básico entero'), ('medio', 'algunas secciones'),
                ('vacio', 'recomendable u opcional')):
    circulo(x, ly - 5, tipo)
    texto(x + 16, ly, t, 13, 400, TINTA, 'start')
    x += 210
s.append('</svg>')
with open('20-itinerarios.svg', 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(s) + '\n')
print('20-itinerarios.svg', {CORTO[n]: ''.join({'lleno': '●', 'medio': '◐', 'vacio': '○', '': '·'}[f[k]] for k in CAPS)
                             for n, (f, _) in MATRIZ.items()})
