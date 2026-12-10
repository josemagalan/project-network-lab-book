#!/usr/bin/env python3
"""Compara un capítulo traducido de en/ con su original español (T4 de claude/plan-traduccion.md).

Lo que la traducción no puede cambiar, y lo que no puede quedar del español. Para cada archivo:

Errores (hay que corregirlos):
- las direcciones del portal: las del español, en el mismo orden, pasadas al inglés con traduccion/en-enlaces.py
  (convertir_url, con sus tablas de nombres y de enunciados propios); se compara la lista entera, carácter a carácter;
- los identificadores ({#sec-…}, #ejemplo-…, #fig-…, #tbl-…, #eq-…) y las referencias cruzadas (@fig-…, @sec-…,
  [](#…), [](archivo.qmd#…)): los mismos que en el español;
- la estructura: los encabezados por nivel, los bloques ::: con sus clases e identificadores (sin el título), los
  desplegables <details>, las imágenes y las fórmulas $$ … $$, en el mismo número;
- las etiquetas de nivel de los encabezados, con los textos de filtros/textos.json;
- comentarios <!-- EN: … -->, comillas « » y comas decimales (0,5) que queden.

Avisos (revisar):
- las claves de cita que cambian respecto al español (lo normal: @taha2012 → @taha2007, las que añade un comentario EN);
- un párrafo que parece seguir en español;
- cifras con espacio de millares («1 000»).

Uso (desde la raíz del libro): python3 traduccion/en-comparar.py en/05-tiempos.qmd [en/06-holguras.qmd …]
                                python3 traduccion/en-comparar.py --todos   (todos los de en/; los no traducidos, aparte)
Sale con 1 si hay errores.
"""
import json
import os
import re
import sys
from collections import Counter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib  # noqa: E402
enlaces = importlib.import_module('en-enlaces')
PORTAL = re.compile(r'https://josemagalan\.github\.io/project-network-lab/[^\s)\]"\'>]*')
with open(os.path.join(RAIZ, 'filtros', 'textos.json'), encoding='utf-8') as fh:
    TEXTOS = json.load(fh)


def sin_codigo(texto):
    """El texto sin bloques de código ni código en línea (para no buscar comillas o cifras dentro)."""
    texto = re.sub(r'```.*?```', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), texto, flags=re.S)
    return re.sub(r'`[^`\n]*`', lambda m: ' ' * len(m.group(0)), texto)


def ids(texto):
    s = set(re.findall(r'\{[^}\n]*?#([\w-]+)', texto))
    s |= set(re.findall(r'^#+ .*?\{#([\w-]+)', texto, re.M))
    return s


def refs(texto):
    r = Counter(re.findall(r'-?@((?:fig|tbl|sec|eq)-[\w-]+)', texto))
    r.update(re.findall(r'\]\(([\w-]*\.qmd)?#([\w-]+)\)', texto))
    return r


def claves_cita(texto):
    t = PORTAL.sub(' ', texto)
    return Counter(k for k in re.findall(r'(?<![\w.])-?@([a-z][\w-]*\d{4}[\w-]*|[a-z]+-[a-z-]+)', t)
                   if not re.match(r'(?:fig|tbl|sec|eq)-', k))


def estructura(texto):
    t = sin_codigo(texto)
    bloques = []
    for m in re.finditer(r'^(:{3,}) *(\{[^}\n]*\})?\s*$', t, re.M):
        attrs = m.group(2) or ''
        attrs = re.sub(r'\b(?:title|fig-alt|alt)="[^"]*"', '', attrs)
        bloques.append(m.group(1) + ' '.join(sorted(attrs.strip('{} ').split())))
    encabezados = Counter(len(m.group(1)) for m in re.finditer(r'^(#{1,6}) ', t, re.M))
    return {
        'bloques ::: (clases e identificadores)': bloques,
        'encabezados por nivel': sorted(encabezados.items()),
        'desplegables <details>': len(re.findall(r'<details\b', t)),
        'imágenes (archivos)': re.findall(r'!\[[^\]]*\]\(([^)\s]+)', t),
        'fórmulas $$': len(re.findall(r'\$\$', t)),
        'tablas (filas |)': len(re.findall(r'^\|', t, re.M)),
    }


def niveles(texto, lengua):
    largos = {k: v[0] for k, v in TEXTOS[lengua]['niveles'].items()}
    malas = []
    for m in re.finditer(r'\[\[([^\]]*)\]\{\.largo\}\[([^\]]*)\]\{\.corto\}\]\{\.nivel \.([\w-]+)', texto):
        largo, corto, nivel = m.groups()
        if nivel in largos and (largo != largos[nivel] or corto != TEXTOS[lengua]['niveles'][nivel][1]):
            malas.append(f'[{largo}][{corto}] .{nivel}')
    return malas


def parece_espanol(parrafo):
    p = ' ' + re.sub(r'[^\wáéíóúñü ]', ' ', parrafo.lower()) + ' '
    es = sum(p.count(f' {w} ') for w in ('de', 'la', 'que', 'el', 'los', 'las', 'y', 'en', 'con', 'una', 'por', 'se'))
    en = sum(p.count(f' {w} ') for w in ('the', 'of', 'and', 'to', 'is', 'in', 'that', 'with', 'a', 'for', 'by', 'it'))
    return es >= 4 and es > 2 * en


# Secciones que solo tiene la edición inglesa, a propósito: la nota de traducción de los avisos (1.0, D052).
# Se quitan del inglés antes de comparar, y también los enlaces que llevan a ellas desde cualquier capítulo.
SOLO_EN = {'avisos.qmd': ['traduccion']}


def sin_solo_en(nombre, texto):
    for ancla in SOLO_EN.get(nombre, []):
        texto = re.sub(r'^## [^\n]*\{#' + ancla + r'\}.*?(?=^## |\Z)', '', texto, flags=re.S | re.M)
    for archivo, anclas in SOLO_EN.items():
        for ancla in anclas:
            texto = texto.replace(f']({archivo}#{ancla})', '](SOLO-EN)')
    return texto


def comparar(rel):
    nombre = os.path.basename(rel)
    with open(os.path.join(RAIZ, nombre), encoding='utf-8') as fh:
        es = fh.read()
    with open(os.path.join(RAIZ, rel), encoding='utf-8') as fh:
        en = sin_solo_en(nombre, fh.read())
    errores, avisos = [], []
    # Direcciones del portal
    base = [enlaces.convertir_url(u, lambda m: None) for u in PORTAL.findall(es)]
    ahora = PORTAL.findall(en)
    if base != ahora:
        if len(base) != len(ahora):
            errores.append(f'direcciones del portal: {len(ahora)} en lugar de {len(base)}')
        for i, (a, b) in enumerate(zip(base, ahora)):
            if a != b:
                errores.append(f'dirección del portal n.º {i + 1} distinta de la de en-enlaces.py: «{b[:90]}…» (era «{a[:90]}…»)')
                break
    # Títulos sin ancla propia: Quarto les da una distinta en cada idioma y edicion.js (el enlace a la otra edición) no la encuentra.
    for lengua, texto in (('español', es), ('inglés', en)):
        sueltos = [t.strip()[:60] for t in re.findall(r'^#{2,6} [^\n]*$', sin_codigo(texto), re.M) if '{#' not in t and '.unnumbered' not in t]
        if sueltos:
            errores.append(f'títulos sin {{#ancla}} en {lengua}: {sueltos[:4]}')
    # Identificadores y referencias
    a, b = ids(es), ids(en)
    if a != b:
        errores.append(f'identificadores: faltan {sorted(a - b)[:8]}, sobran {sorted(b - a)[:8]}')
    ra, rb = refs(es), refs(en)
    if ra != rb:
        faltan = list((ra - rb).elements())[:8]
        sobran = list((rb - ra).elements())[:8]
        errores.append(f'referencias cruzadas distintas: faltan {faltan}, sobran {sobran}')
    # Estructura
    ea, eb = estructura(es), estructura(en)
    for k in ea:
        if ea[k] != eb[k]:
            if isinstance(ea[k], list) and isinstance(eb[k], list):
                i = next((i for i, (x, y) in enumerate(zip(ea[k], eb[k])) if x != y), min(len(ea[k]), len(eb[k])))
                errores.append(f'{k}: distinto a partir del n.º {i + 1} '
                               f'(español: {ea[k][i] if i < len(ea[k]) else "—"}; inglés: {eb[k][i] if i < len(eb[k]) else "—"})')
            else:
                errores.append(f'{k}: {eb[k]} en lugar de {ea[k]}')
    malas = niveles(en, 'en')
    if malas:
        errores.append(f'etiquetas de nivel que no son las de filtros/textos.json: {malas[:4]}')
    # Restos del español
    t = sin_codigo(en)
    t_sin_url = PORTAL.sub(' ', t)
    if re.search(r'<!--\s*EN:', en):
        errores.append(f'quedan {len(re.findall(r"<!--\s*EN:", en))} comentario(s) <!-- EN: … -->')
    if '«' in t or '»' in t:
        n = t.count('«')
        errores.append(f'quedan {n} comilla(s) « » (en inglés, “ ”)')
    dec = [m.group(0) for m in re.finditer(r'(?<![\d,])\d+,\d{1,2}(?!\d)|(?<![\d,])0,\d+', t_sin_url)
           if not re.search(r'\d,\d{3}(?!\d)', m.group(0))]
    dec += re.findall(r'\d\{,\}\d', t)
    if dec:
        errores.append(f'comas decimales: {sorted(set(dec))[:8]}')
    miles = re.findall(r'\b\d{1,3}(?:[  ]\d{3})+\b', t_sin_url)
    if miles:
        avisos.append(f'cifras con espacio de millares (en inglés, 10,000): {sorted(set(miles))[:6]}')
    # Citas
    ca, cb = claves_cita(es), claves_cita(en)
    if ca != cb:
        avisos.append(f'claves de cita: quitadas {sorted(set(ca) - set(cb))}, añadidas {sorted(set(cb) - set(ca))}')
    # Párrafos en español
    esp = [p.strip()[:70] for p in re.split(r'\n\s*\n', PORTAL.sub(' ', re.sub(r'<!--.*?-->', ' ', t, flags=re.S)))
           if parece_espanol(p)]
    if esp:
        (errores if len(esp) > 3 else avisos).append(f'{len(esp)} párrafo(s) que parecen en español: «{esp[0]}…»')
    return errores, avisos


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--todos' in sys.argv:
        args = sorted(os.path.join('en', f) for f in os.listdir(os.path.join(RAIZ, 'en'))
                      if f.endswith('.qmd') and f not in ('indice.qmd', 'actividades.qmd'))
    if not args:
        sys.exit(__doc__)
    hay = False
    sin_traducir = []
    for rel in args:
        rel = os.path.relpath(os.path.join(RAIZ, rel) if not os.path.isabs(rel) else rel, RAIZ)
        errores, avisos = comparar(rel)
        if '--todos' in sys.argv and any('parecen en español' in e for e in errores) and len(errores) <= 3:
            sin_traducir.append(rel)
            continue
        estado = 'ERRORES' if errores else 'bien'
        print(f'{rel}: {estado}')
        for e in errores:
            print(f'  error: {e}')
        for a in avisos:
            print(f'  aviso: {a}')
        hay = hay or bool(errores)
    if sin_traducir:
        print(f'sin traducir aún: {", ".join(sin_traducir)}')
    sys.exit(1 if hay else 0)


if __name__ == '__main__':
    main()
