"""Redirecciones de los códigos QR del PDF (edición 1.1, D053; véase qr/LEEME.md).

Cada código del PDF lleva una dirección corta, base + clave (…/project-network-lab-book/a/4.2b, o …/en/a/4.2b en la
edición inglesa), y la web la redirige al portal. Este guion se ejecuta como «post-render» de los dos proyectos y
escribe una página por clave de qr/claves.json en a/<clave>/index.html de la edición que se acaba de generar.
Las páginas no son del proyecto de Quarto: no salen en la búsqueda ni en el mapa del sitio. comprobaciones/html.cjs
comprueba que están todas y que llevan a su destino.
"""
import html
import json
import os
import re

from proyecto import RAIZ, idioma, proyecto

SITIO = 'https://josemagalan.github.io/project-network-lab-book/'
PORTAL = 'https://josemagalan.github.io/project-network-lab/'

PLANTILLA = '''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{url}">
<title>{clave}</title>
<script>location.replace({js});</script>
</head>
<body><p>{texto} <a href="{url}">{url}</a></p></body>
</html>
'''


def main():
    dir_proyecto = proyecto()
    lang = idioma(dir_proyecto)
    with open(os.path.join(RAIZ, 'qr', 'claves.json'), encoding='utf-8') as fh:
        registro = json.load(fh)[lang]
    base = SITIO + ('en/' if lang == 'en' else '') + 'a/'
    if registro['base'] != base:
        raise SystemExit(f'qr/claves.json: base inesperada para «{lang}»: {registro["base"]} (debería ser {base})')
    salida = os.path.join(dir_proyecto, os.environ.get('QUARTO_PROJECT_OUTPUT_DIR', '_book'), 'a')
    texto = 'Opening:' if lang == 'en' else 'Abriendo:'
    for clave, destino in registro['claves'].items():
        if not re.fullmatch(r'\d+(\.\d+)?[a-hj-km-np-z]', clave) or not destino.startswith(PORTAL):
            raise SystemExit(f'qr/claves.json: clave o destino no válidos ({lang}): {clave} → {destino}')
        carpeta = os.path.join(salida, clave)
        os.makedirs(carpeta, exist_ok=True)
        with open(os.path.join(carpeta, 'index.html'), 'w', encoding='utf-8', newline='\n') as fh:
            fh.write(PLANTILLA.format(lang=lang, clave=html.escape(clave), texto=texto, url=html.escape(destino, quote=True),
                                      js=json.dumps(destino).replace('</', '<\\/')))
    print(f'qr.py: {len(registro["claves"])} redirecciones QR en {os.path.relpath(salida, dir_proyecto)}')


if __name__ == '__main__':
    main()
