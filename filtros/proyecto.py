"""Proyecto de Quarto e idioma en los que se ejecuta un guion de filtros/ (edición española o inglesa).

Los guiones del pre-render y del post-render sirven a los dos proyectos del libro: el español, en la raíz del
repositorio, y el inglés, en en/ (claude/plan-traduccion.md, T1). Quarto los ejecuta con el directorio del proyecto
como directorio actual y en QUARTO_PROJECT_DIR; a mano, se le puede dar la carpeta del proyecto como primer argumento
(python3 filtros/indices.py en). El idioma es el «lang:» de su _quarto.yml.
"""
import json
import os
import re
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # raíz del repositorio (proyecto español)
FILTROS = os.path.join(RAIZ, 'filtros')


def proyecto():
    candidatos = []
    if len(sys.argv) > 1 and not sys.argv[1].startswith('-'):
        candidatos.append(sys.argv[1])
    candidatos += [os.environ.get('QUARTO_PROJECT_DIR', ''), os.getcwd()]
    for c in candidatos:
        if c and os.path.isfile(os.path.join(c, '_quarto.yml')):
            return os.path.abspath(c)
    return RAIZ


def idioma(dir_proyecto):
    with open(os.path.join(dir_proyecto, '_quarto.yml'), encoding='utf-8') as fh:
        m = re.search(r'^lang:\s*"?([a-z]{2})', fh.read(), re.M)
    return m.group(1) if m else 'es'


def textos(lengua):
    with open(os.path.join(FILTROS, 'textos.json'), encoding='utf-8') as fh:
        return json.load(fh)[lengua]
