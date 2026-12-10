"""Bibliografía de la edición inglesa (pre-render de en/_quarto.yml; claude/plan-traduccion.md, T1).

Genera en/referencias-en.bib a partir de referencias.bib, para que haya una sola bibliografía que mantener a mano:

- CAMPOS: los campos que referencias.bib da en español (la nota del principio del archivo los lista) pasan al inglés.
  Cada cambio dice el valor español que espera; si referencias.bib ya no lo tiene, el guion falla y hay que poner al
  día la tabla.
- TITULOS: las obras que no están en inglés llevan, como pide APA 7, el título traducido entre corchetes y sin cursiva
  («Investigación de operaciones [Operations research]»). El corchete va como {\\textup{[…]}}: las llaves conservan las
  mayúsculas y estilos.css lo pone en redonda (.csl-entry .upright).
- NUEVAS: entradas que solo usa la edición inglesa (la página inglesa de la ayuda de Microsoft Project, cap. 11).
- Las anotaciones (annote) no salen en la lista de referencias y se quedan en español.

Además, falla si una entrada nueva de referencias.bib tiene un campo con texto en español que la tabla no cubre
(tildes, eñes, «edición», «Tesis»…), para que no se cuele en la lista inglesa sin traducir.

Solo reescribe el archivo si cambia. A mano: python3 filtros/bib-en.py en
"""
import os
import re
import sys

from proyecto import RAIZ, proyecto

ORIGEN = os.path.join(RAIZ, 'referencias.bib')

# clave → campo → (valor en referencias.bib, valor en inglés)
CAMPOS = {
    'pmi2025': {'note': ('El estándar y la guía tienen paginación independiente: las citas indican cuál',
                         'The standard and the guide are paginated separately; citations say which')},
    'fondahl1962': {'note': ('Primera edición: noviembre de 1961', 'First edition: November 1961')},
    'hillier2010': {'note': ('Traducción de Jesús Elmer Murrieta Murrieta y Carlos Roberto Cordero Pedraza',
                             'Translated by Jesús Elmer Murrieta Murrieta and Carlos Roberto Cordero Pedraza'),
                    'address': ('México', 'Mexico City')},
    'taha2012': {'address': ('México', 'Mexico City')},
    'microsoft-retardo': {'howpublished': ('Soporte de Microsoft (Project)', 'Microsoft Support (Project)')},
    'lee1975': {'type': ('Tesis de máster', "Master's thesis")},
    'anderson2001': {'edition': ('edición abreviada', 'Abridged ed.'), 'address': ('Nueva York', 'New York')},
    'pmi2015curriculum': {'howpublished': ('Elaboradas por la Task Force on PM Curricula',
                                           'Prepared by the Task Force on PM Curricula')},
    'pmisp': {'howpublished': ('Página de la certificación', 'Certification page')},
    'aacepsp': {'howpublished': ('Página de la certificación', 'Certification page')},
    'ects2015': {'author': ('{Comisión Europea}', '{European Commission}'),
                 'publisher': ('Oficina de Publicaciones de la Unión Europea',
                               'Publications Office of the European Union'),
                 'address': ('Luxemburgo', 'Luxembourg')},
}

# Ciudades de la editorial (campo address) que referencias.bib da en español: en cualquier entrada que no esté en CAMPOS.
CIUDADES = {'Nueva York': 'New York', 'Londres': 'London', 'Bruselas': 'Brussels', 'Ginebra': 'Geneva',
            'Luxemburgo': 'Luxembourg', 'México': 'Mexico City', 'Filadelfia': 'Philadelphia', 'París': 'Paris'}

# Obras que no están en inglés: título traducido (APA 7, 9.38), en minúscula salvo nombres propios, como el título.
TITULOS = {
    'hillier2010': 'Introduction to operations research',
    'taha2012': 'Operations research',
    'machuca1995': 'Operations management: Tactical and operational aspects in production and services',
    'microsoft-retardo': 'Add lead or lag time to a task',
    'roy1959': 'Contribution of graph theory to the study of certain linear problems',
    'roy1959b': 'Transitivity and connectedness',
    'roy1962': 'Graphs and scheduling',
    'carlier2019': 'Bernard Roy: A pioneer of scheduling and combinatorial optimization',
}

NUEVAS = r"""
% ---------- Solo en la edición inglesa ----------

@misc{microsoft-lag,
  author       = {{Microsoft}},
  title        = {Add lead or lag time to a task},
  howpublished = {Microsoft Support (Project)},
  url          = {https://support.microsoft.com/en-us/project/add-lead-or-lag-time-to-a-task},
  urldate      = {2026-12-09},
  annote       = {Página inglesa de microsoft-retardo (la misma dirección con en-us), para el cap. 11 (comentario EN).
                  Vista el 9-12-2026: título «Add lead or lag time to a task»; admite el desfase como porcentaje.}
}
"""

# Señales de texto en español en un campo que sale en la lista (los nombres propios con tilde se aceptan).
ESPANOL = re.compile(r'\b(?:edición|Tesis|Traducción|Página|Elaborad[oa]s?|Comisión|Oficina|Primera|citas?|'
                     r'capítulo|págs?\.|de la|del|y)\b')
CAMPOS_VISIBLES = ('title', 'booktitle', 'journal', 'publisher', 'howpublished', 'note', 'type', 'edition',
                   'institution', 'school', 'organization', 'series', 'address', 'author', 'editor')
AVISO = ('% Generado por filtros/bib-en.py a partir de ../referencias.bib en cada render de la edición inglesa.\n'
         '% No se edita a mano: los cambios van en referencias.bib o en las tablas del guion.\n')


def entradas(texto):
    """Trozos de referencias.bib: (clave o None, texto). Las entradas van de «@tipo{clave,» a la «}» de cierre."""
    trozos, pos = [], 0
    for m in re.finditer(r'^@(\w+)\{([^,\s]+),', texto, re.M):
        if m.start() > pos:
            trozos.append((None, texto[pos:m.start()]))
        nivel, i = 0, m.start() + len(m.group(1)) + 1   # la «{» de «@tipo{»
        while i < len(texto):
            if texto[i] == '{':
                nivel += 1
            elif texto[i] == '}':
                nivel -= 1
                if nivel == 0:
                    break
            i += 1
        trozos.append((m.group(2), texto[m.start():i + 1]))
        pos = i + 1
    trozos.append((None, texto[pos:]))
    return trozos


def campo(entrada, nombre):
    """(inicio, fin) del valor de un campo entre llaves, sin las llaves exteriores."""
    m = re.search(r'^\s*' + nombre + r'\s*=\s*\{', entrada, re.M)
    if not m:
        return None
    nivel, i = 1, m.end()
    while i < len(entrada) and nivel:
        nivel += {'{': 1, '}': -1}.get(entrada[i], 0)
        i += 1
    return m.end(), i - 1


def proteger_mayusculas(valor):
    """Las palabras con mayúscula inicial de un título, salvo la primera, entre llaves. El APA inglés pasa los títulos a
    minúscula («Bernard roy», «The gantt chart»); referencias.bib los escribe ya como deben salir, y el estilo español
    no los toca. Solo fuera de las llaves que ya haya."""
    salida, nivel, primera = [], 0, True
    for trozo in re.split(r'([{}]|[^\W\d_][\w\'’-]*)', valor):
        if trozo == '{':
            nivel += 1
        elif trozo == '}':
            nivel -= 1
        elif trozo and re.match(r'[^\W\d_]', trozo):
            if nivel == 0 and not primera and trozo[0].isupper() and not (salida and salida[-1].endswith('\\')):
                trozo = '{' + trozo + '}'
            primera = False
        salida.append(trozo)
    return ''.join(salida)


def traducir(clave, entrada, errores):
    for nombre, (es, en) in CAMPOS.get(clave, {}).items():
        span = campo(entrada, nombre)
        if not span or entrada[span[0]:span[1]] != es:
            errores.append(f'{clave}.{nombre}: se esperaba «{es}» en referencias.bib')
            continue
        entrada = entrada[:span[0]] + en + entrada[span[1]:]
    span = campo(entrada, 'address')
    if span and entrada[span[0]:span[1]] in CIUDADES:
        entrada = entrada[:span[0]] + CIUDADES[entrada[span[0]:span[1]]] + entrada[span[1]:]
    for nombre in ('title', 'booktitle'):
        span = campo(entrada, nombre)
        if span:
            # El espacio fino francés ante «:» (Bernard {Roy}~: …) no se usa en inglés.
            titulo = re.sub(r'~(?=[:;!?])', '', entrada[span[0]:span[1]])
            entrada = entrada[:span[0]] + proteger_mayusculas(titulo) + entrada[span[1]:]
    # Revistas en otra lengua: el APA inglés les pondría mayúsculas de título («Académie Des Sciences»).
    span = campo(entrada, 'journal')
    if span and (re.search(r'^\s*language\s*=', entrada, re.M) or re.search(r"\b(?:de|des|du|la|le|l')\b|[àâçéèêëîïôûù]", entrada[span[0]:span[1]])) \
            and not entrada[span[0]:span[1]].startswith('{'):
        entrada = entrada[:span[0]] + '{' + entrada[span[0]:span[1]] + '}' + entrada[span[1]:]
    if clave in TITULOS:
        span = campo(entrada, 'title')
        entrada = entrada[:span[1]] + ' {\\textup{[' + TITULOS[clave] + ']}}' + entrada[span[1]:]
    for nombre in CAMPOS_VISIBLES:
        span = campo(entrada, nombre)
        if not span or (nombre == 'title' and clave in TITULOS) or nombre in ('author', 'editor') and clave != 'ects2015':
            continue
        valor = entrada[span[0]:span[1]]
        if ESPANOL.search(valor) and not (nombre == 'journal' or clave in TITULOS):
            errores.append(f'{clave}.{nombre}: «{valor}» parece español; añádelo a CAMPOS o a TITULOS de filtros/bib-en.py')
    return entrada


def main():
    destino = os.path.join(proyecto(), 'referencias-en.bib')
    with open(ORIGEN, encoding='utf-8') as fh:
        texto = fh.read()
    errores, salida, claves = [], [AVISO], set()
    for clave, trozo in entradas(texto):
        if clave is None:
            # La cabecera de referencias.bib habla del archivo español: se omite; los separadores se quedan.
            if not claves:
                continue
            salida.append(trozo)
            continue
        claves.add(clave)
        salida.append(traducir(clave, trozo, errores))
    for tabla in (CAMPOS, TITULOS):
        for clave in tabla:
            if clave not in claves:
                errores.append(f'{clave}: está en las tablas de filtros/bib-en.py pero no en referencias.bib')
    salida.append(NUEVAS)
    if errores:
        sys.exit('bib-en.py:\n  ' + '\n  '.join(errores))
    resultado = ''.join(salida).rstrip('\n') + '\n'
    try:
        with open(destino, encoding='utf-8') as fh:
            if fh.read() == resultado:
                return
    except FileNotFoundError:
        pass
    with open(destino, 'w', encoding='utf-8') as fh:
        fh.write(resultado)
    print(f'bib-en.py: {os.path.relpath(destino, RAIZ)} actualizado ({len(claves) + 1} entradas)')


if __name__ == '__main__':
    main()
