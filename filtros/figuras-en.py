"""Figuras de la edición inglesa que aún no tienen versión en inglés (pre-render de en/_quarto.yml).

Los capítulos de en/ enlazan sus figuras como el español, figuras/<nombre>, pero relativo a en/. Las versiones inglesas
las escriben en en/figuras/ los guiones de T3 (claude/plan-traduccion.md). Mientras falte alguna, este guion la copia
de ../figuras/ para que el libro inglés se genere entero, y la apunta en en/figuras/.gitignore: las copias no se
versionan. Las 6 imágenes de archivo (retratos, Polaris, el casino) se quedan así, como copias.

Una figura es copia si es idéntica a la española o a la que se copió la última vez (en/figuras/.copias, que guarda la
huella de cada copia). Si un guion de T3 la sobrescribe con la versión inglesa, deja de serlo: sale del .gitignore y
hay que añadirla a git. Si cambia la española, la copia se renueva.

Uso: python3 ../filtros/figuras-en.py (desde en/; Quarto lo hace en el pre-render). Con --lista, dice qué figuras son
aún copias del español.
"""
import hashlib
import json
import os
import re
import shutil
import sys

from proyecto import RAIZ, proyecto

EXTENSIONES = ('png', 'svg', 'jpg', 'jpeg', 'gif', 'webp', 'pdf')
REF = re.compile(r'figuras/([\w.-]+\.(?:' + '|'.join(EXTENSIONES) + r'))\b')
AVISO = ('# Generado por filtros/figuras-en.py: figuras que aún no tienen versión inglesa y se copian de ../figuras/ '
         'en cada render.\n# No se versionan. Las que escriban los guiones de T3 salen solas de esta lista.\n')


def huella(ruta):
    with open(ruta, 'rb') as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def referencias(dir_en):
    nombres = set()
    for f in os.listdir(dir_en):
        if f.endswith('.qmd') or f == '_quarto.yml':
            with open(os.path.join(dir_en, f), encoding='utf-8') as fh:
                nombres.update(REF.findall(fh.read()))
    return nombres


def main():
    dir_en = proyecto()
    if os.path.abspath(dir_en) == os.path.abspath(RAIZ):
        sys.exit('figuras-en.py: es para la edición inglesa (en/); ejecútalo desde en/ o con «en» como argumento')
    origen = os.path.join(RAIZ, 'figuras')
    destino = os.path.join(dir_en, 'figuras')
    os.makedirs(destino, exist_ok=True)
    registro = os.path.join(destino, '.copias')
    try:
        with open(registro, encoding='utf-8') as fh:
            copias = json.load(fh)
    except (FileNotFoundError, ValueError):
        copias = {}
    nuevas, faltan, inglesas = {}, [], []
    for nombre in sorted(referencias(dir_en)):
        es = os.path.join(origen, nombre)
        en = os.path.join(destino, nombre)
        if os.path.exists(en):
            h = huella(en)
            es_copia = (os.path.exists(es) and h == huella(es)) or copias.get(nombre) == h
            if not es_copia:
                inglesas.append(nombre)
                continue
        if not os.path.exists(es):
            if not os.path.exists(en):
                faltan.append(nombre)
            continue
        if not os.path.exists(en) or huella(en) != huella(es):
            shutil.copyfile(es, en)
        nuevas[nombre] = huella(en)
    with open(registro, 'w', encoding='utf-8') as fh:
        json.dump(nuevas, fh, indent=1, sort_keys=True)
    texto = AVISO + '.copias\n' + ''.join(f'{n}\n' for n in sorted(nuevas))
    ruta_ignorar = os.path.join(destino, '.gitignore')
    try:
        with open(ruta_ignorar, encoding='utf-8') as fh:
            igual = fh.read() == texto
    except FileNotFoundError:
        igual = False
    if not igual:
        with open(ruta_ignorar, 'w', encoding='utf-8') as fh:
            fh.write(texto)
    if '--lista' in sys.argv:
        print('\n'.join(sorted(nuevas)))
    print(f'figuras-en.py: {len(inglesas)} figura(s) en inglés, {len(nuevas)} copiada(s) del español')
    if faltan:
        sys.exit(f'figuras-en.py: no existen ni en en/figuras ni en figuras: {", ".join(faltan)}')


if __name__ == '__main__':
    main()
