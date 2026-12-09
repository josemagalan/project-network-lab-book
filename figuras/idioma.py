"""Idioma de las figuras propias (T3 de la traducción, claude/plan-traduccion.md). Lo comparten los guiones .py de figuras/:

    python3 06-holguras.py                 →  06-holguras.svg (español, como siempre)
    PNL_LANG=en python3 06-holguras.py     →  ../en/figuras/06-holguras.svg (inglés)

- LANG: 'es' o 'en'.
- t(es, en): el texto en el idioma de la figura. Con LANG = 'es' devuelve exactamente el español, así que la figura
  española sale igual que antes, byte a byte.
- salida(nombre): dónde se escribe la figura (figuras/, o en/figuras/ en inglés), como ruta absoluta.
- num(x, decimales): una cifra con la coma decimal en español y el punto en inglés (y la coma de millares en inglés).
"""
import os

LANG = 'en' if os.environ.get('PNL_LANG') == 'en' else 'es'
AQUI = os.path.dirname(os.path.abspath(__file__))


def t(es, en):
    return en if LANG == 'en' else es


def salida(nombre):
    if LANG == 'es':
        return os.path.join(AQUI, nombre)
    destino = os.path.join(AQUI, '..', 'en', 'figuras')
    os.makedirs(destino, exist_ok=True)
    return os.path.normpath(os.path.join(destino, nombre))


def num(x, decimales=None):
    """«1 000,5» en español; «1,000.5» en inglés. Ojo: en español, solo si el guion ya escribía así sus cifras."""
    texto = f'{x:,.{decimales}f}' if decimales is not None else f'{x:,}'
    if LANG == 'en':
        return texto
    return texto.replace(',', '#').replace('.', ',').replace('#', ' ')
