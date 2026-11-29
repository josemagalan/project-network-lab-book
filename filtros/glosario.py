"""Genera la tabla del glosario (apéndice B) a partir de apendices/glosario.txt. Se ejecuta en el pre-render.

glosario.txt tiene una línea por término, con seis campos separados por «|»: término, inglés, texto que se busca en
el portal en inglés (lo usa comprobaciones/comprobar.cjs), fuente del inglés si no es el portal, otras formas en
español con su fuente, y capítulo. Escribe apendices/_glosario.md, ordenado alfabéticamente por el término (sin tener
en cuenta tildes ni mayúsculas). Solo reescribe el archivo si cambia.
"""
import os
import unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORIGEN = os.path.join(RAIZ, 'apendices', 'glosario.txt')
DESTINO = os.path.join(RAIZ, 'apendices', '_glosario.md')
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
    return sorted(filas, key=lambda f: clave(f['es']))


def tabla(filas):
    o = [AVISO, '', '| Término | Inglés | Otras formas en español | Cap. |', '|:--|:--|:--|:-:|']
    for f in filas:
        ingles = f"*{f['en']}*" + (f" {f['fuente']}" if f['fuente'] else '')
        o.append(f"| {f['es']} | {ingles} | {f['otras'] or '—'} | {f['cap']} |")
    o += ['', f': Glosario español–inglés ({len(filas)} términos). {{#tbl-glosario}}']
    return '\n'.join(o) + '\n'


def main():
    texto = tabla(leer())
    try:
        with open(DESTINO, encoding='utf-8') as fh:
            if fh.read() == texto:
                return
    except FileNotFoundError:
        pass
    with open(DESTINO, 'w', encoding='utf-8') as fh:
        fh.write(texto)
    print('glosario.py: apendices/_glosario.md actualizado')


if __name__ == '__main__':
    main()
