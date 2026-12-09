"""Genera la tabla del glosario (apéndice B) a partir de apendices/glosario.txt. Se ejecuta en el pre-render.

glosario.txt tiene una línea por término, con seis campos separados por «|»: término, inglés, texto que se busca en
el portal en inglés (lo usa comprobaciones/comprobar.cjs), fuente del inglés si no es el portal, otras formas en
español con su fuente, y capítulo. Escribe apendices/_glosario.md, ordenado alfabéticamente por el término (sin tener
en cuenta tildes ni mayúsculas). Solo reescribe el archivo si cambia.

Sirve a las dos ediciones (filtros/proyecto.py). glosario.txt es uno solo, el de la raíz; la tabla se escribe en el
apendices/ del proyecto que ejecuta el guion. En la edición inglesa (en/) el glosario va del inglés al español
(decisión 3 de claude/plan-traduccion.md): ordenado por el término inglés, con su fuente si no es el portal, el
término español y las otras formas en español, con «(capítulo N)» como «(chapter N)».
"""
import os
import re
import unicodedata

from proyecto import RAIZ as RAIZ_REPO, idioma, proyecto

PROYECTO = proyecto()
IDIOMA = idioma(PROYECTO)
ORIGEN = os.path.join(RAIZ_REPO, 'apendices', 'glosario.txt')
DESTINO = os.path.join(PROYECTO, 'apendices', '_glosario.md')
AVISO = ('<!-- Archivo generado por filtros/glosario.py a partir de apendices/glosario.txt. '
         'No lo edites a mano: cambia glosario.txt. -->')


def clave(texto):
    sin = ''.join(c for c in unicodedata.normalize('NFD', texto.lower()) if unicodedata.category(c) != 'Mn')
    return sin.replace('–', ' ')


def leer():
    filas = []
    with open(ORIGEN, encoding='utf-8') as fh:
        for n, linea in enumerate(fh, 1):
            linea = linea.rstrip('\n')
            if not linea.strip() or linea.startswith('#'):
                continue
            campos = [c.strip() for c in linea.split('|')]
            if len(campos) != 6:
                raise SystemExit(f'glosario.py: la línea {n} de glosario.txt tiene {len(campos)} campos, no 6')
            filas.append(dict(zip(('es', 'en', 'buscar', 'fuente', 'otras', 'cap'), campos)))
    return sorted(filas, key=lambda f: clave(f['en' if IDIOMA == 'en' else 'es']))


def cita_en(texto):
    """Los localizadores de las citas, en inglés: «guía» → «guide», «estándar» → «standard»; «pp. 169 y 207» →
    «pp. 169, 207» (con «y» o «and», el estilo toma solo la primera página y escribe «p.»)."""
    def loc(m):
        c = m.group(0).replace('guía', 'guide').replace('estándar', 'standard')
        return re.sub(r'(pp?\. [\d–-]+) y ([\d–-]+)', r'\1, \2', c)
    return re.sub(r'\[@[^\]]*\]', loc, texto)


def tabla_en(filas):
    o = [AVISO, '', '| Term | Spanish | Other Spanish forms | Ch. |', '|:--|:--|:--|:-:|']
    for f in filas:
        es, en = f['es'], f['en']
        # La sigla o el símbolo que el término español lleva entre paréntesis va con el inglés si este no tiene la suya:
        # «comienzo temprano (ES)» | early start → *early start (ES)* | comienzo temprano.
        m = re.match(r'^(.*\S) \(([^()\s]{1,4})\)$', es)
        if m and '(' not in en:
            es, en = m.group(1), f'{en} ({m.group(2)})'
        ingles = f"*{en}*" + (f" {cita_en(f['fuente'])}" if f['fuente'] else '')
        otras = re.sub(r'\(capítulo(s?) ([^)]*)\)', lambda m: f"(Chapter{m.group(1)} {m.group(2).replace(' y ', ' and ')})",
                       cita_en(f['otras']))
        o.append(f"| {ingles} | {es} | {otras or '—'} | {f['cap']} |")
    o += ['', f': English–Spanish glossary ({len(filas)} terms). {{#tbl-glosario}}']
    return '\n'.join(o) + '\n'


def tabla(filas):
    o = [AVISO, '', '| Término | Inglés | Otras formas en español | Cap. |', '|:--|:--|:--|:-:|']
    for f in filas:
        ingles = f"*{f['en']}*" + (f" {f['fuente']}" if f['fuente'] else '')
        o.append(f"| {f['es']} | {ingles} | {f['otras'] or '—'} | {f['cap']} |")
    o += ['', f': Glosario español–inglés ({len(filas)} términos). {{#tbl-glosario}}']
    return '\n'.join(o) + '\n'


def main():
    texto = (tabla_en if IDIOMA == 'en' else tabla)(leer())
    try:
        with open(DESTINO, encoding='utf-8') as fh:
            if fh.read() == texto:
                return
    except FileNotFoundError:
        pass
    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    with open(DESTINO, 'w', encoding='utf-8') as fh:
        fh.write(texto)
    print(f'glosario.py: {os.path.relpath(DESTINO, RAIZ_REPO)} actualizado')


if __name__ == '__main__':
    main()
