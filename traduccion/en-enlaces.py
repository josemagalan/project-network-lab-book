#!/usr/bin/env python3
"""Enlaces al portal de la edición inglesa (T2 de claude/plan-traduccion.md).

Pasa las direcciones del portal de en/*.qmd a la edición inglesa, sin tocar nada más:

- lang=es → lang=en, en la consulta y en el «#» de todas las direcciones del portal;
- la portada y la página del profesorado sin idioma (…/project-network-lab/) llevan ?lang=en, porque sin él el
  portal abre en el idioma del navegador;
- los nombres de las actividades dentro de t= (la mudanza, Electrona y la jornada) y los de los recursos de wr=
  (Operarios, Máquina), con la tabla NOMBRES; el resto de la dirección queda igual, byte a byte;
- lo que no sabe resolver lo deja como está y lo apunta en en/notas/enlaces.md: los enunciados propios (own=), que hay
  que rehacer en «Prepare a statement» (cap. 16), y los nombres que no están en la tabla.

Es idempotente: se puede pasar otra vez sobre capítulos ya traducidos, y solo cambia lo que sigue en español.

Uso (desde la raíz del libro):
  python3 traduccion/en-enlaces.py              convierte en/*.qmd en su sitio
  python3 traduccion/en-enlaces.py --sembrar    además copia a en/ los .qmd que aún no están (el punto de partida de
                                                la traducción, T4); nunca sobrescribe uno que ya exista
  python3 traduccion/en-enlaces.py --comprobar  no escribe nada; falla si queda algo por convertir o si las claves QR
                                                del PDF (qr/claves.json) no coinciden entre las dos ediciones
  PNL_PORTAL=/ruta/al/portal …                  además comprueba que los nombres ingleses de la tabla que vienen del
                                                portal siguen siendo los del portal (js/core/statements.js, stochex.js, resex.js)
"""
import json
import os
import re
import shutil
import sys
from urllib.parse import quote, unquote, unquote_plus

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EN = os.path.join(RAIZ, 'en')
PORTAL = 'https://josemagalan.github.io/project-network-lab/'
# Generados por filtros/indices.py en cada proyecto: no se copian.
GENERADOS = {'indice.qmd', 'actividades.qmd'}

# Nombres de actividades (t=) y de recursos (wr=). «portal»: el inglés es el del portal y se puede comprobar con
# PNL_PORTAL; «libro»: el ejemplo es solo del libro (la jornada del cap. 16) y el capítulo traducido tiene que usar
# los mismos nombres.
NOMBRES = {
    # La mudanza del laboratorio (statements.js, contexto «lab»)
    'Inventario': ('Inventory', 'portal'),
    'Embalar el vidrio': ('Pack glassware', 'portal'),
    'Embalar equipos': ('Pack equipment', 'portal'),
    'Preparar el laboratorio': ('Prepare the lab', 'portal'),
    'Transporte': ('Move', 'portal'),
    'Instalar equipos': ('Install equipment', 'portal'),
    'Desembalar el vidrio': ('Unpack glassware', 'portal'),
    'Revisar la seguridad': ('Safety check', 'portal'),
    # Electrona (statements.js y stochex.js)
    'Materiales de X e Y': ('Materials for X and Y', 'portal'),
    'Puesta a punto': ('Machinery set-up', 'portal'),
    'Materiales de Z': ('Materials for Z', 'portal'),
    'Fabricar X': ('Make X', 'portal'),
    'Fabricar Y': ('Make Y', 'portal'),
    'Fabricar Z': ('Make Z', 'portal'),
    'Transportar X': ('Carry X', 'portal'),
    'Ensamblar YZ': ('Assemble YZ', 'portal'),
    'Transportar YZ': ('Carry YZ', 'portal'),
    'Ensamblar XYZ': ('Assemble XYZ', 'portal'),
    'Envasar': ('Package', 'portal'),
    # La jornada de puertas abiertas (cap. 16): solo del libro
    'Definir el programa': ('Define the program', 'libro'),
    'Reservar el salón': ('Book the hall', 'libro'),
    'Diseñar el cartel': ('Design the poster', 'libro'),
    'Enviar las invitaciones': ('Send the invitations', 'libro'),
    'Preparar las demostraciones': ('Prepare the demonstrations', 'libro'),
    'Celebrar la jornada': ('Hold the open day', 'libro'),
    # Recursos (wr=): Operarios y Técnico, de resex.js; la máquina de Electrona (cap. 14), solo del libro
    'Operarios': ('Workers', 'portal'),
    'Técnico': ('Technician', 'portal'),
    'Máquina': ('Machine', 'libro'),
}
INGLES = {v[0] for v in NOMBRES.values()}

URL = re.compile(re.escape(PORTAL) + r'[^\s)\]"\'>]*')


def js_component(s):
    """encodeURIComponent de JavaScript."""
    return quote(s, safe="-_.!~*'()")


def js_form(s):
    """Lo que escribe URLSearchParams.toString() para un valor (application/x-www-form-urlencoded)."""
    return quote(s, safe='*-._').replace('~', '%7E').replace('%20', '+')


class Informe:
    def __init__(self):
        self.cambios = 0
        self.archivos = {}
        self.pendientes = []      # (archivo, línea, motivo, dirección)

    def pendiente(self, archivo, linea, motivo, url):
        self.pendientes.append((archivo, linea, motivo, url))


def traducir_t(valor, avisar):
    """t= de la tabla del taller: filas «;», campos «,» con encodeURIComponent; el nombre es el cuarto campo."""
    texto = unquote_plus(valor)
    filas = [[unquote(c) for c in fila.split(',')] for fila in texto.split(';')]

    def codificar(f):
        return js_form(';'.join(','.join(js_component(c) for c in fila) for fila in f))

    if codificar(filas) != valor:
        avisar('t= con una codificación que el guion no reproduce; se deja igual')
        return valor
    cambiado = False
    for fila in filas:
        if len(fila) < 4 or not fila[3] or fila[3] in INGLES:
            continue
        if fila[3] in NOMBRES:
            fila[3] = NOMBRES[fila[3]][0]
            cambiado = True
        else:
            avisar(f'nombre de actividad sin traducción: «{fila[3]}»')
    return codificar(filas) if cambiado else valor


def traducir_wr(valor, avisar):
    """wr= de la pestaña de recursos: «nombre:capacidad;…», con % ; : escapados en el nombre."""
    texto = unquote_plus(valor)
    partes = [p.split(':') for p in texto.split(';')]
    if any(len(p) != 2 for p in partes) or js_form(texto) != valor:
        avisar('wr= con un formato que el guion no reproduce; se deja igual')
        return valor
    cambiado = False
    for p in partes:
        nombre = unquote(p[0])
        if not nombre or nombre in INGLES:
            continue
        if nombre in NOMBRES:
            p[0] = NOMBRES[nombre][0].replace('%', '%25').replace(';', '%3B').replace(':', '%3A')
            cambiado = True
        else:
            avisar(f'recurso sin traducción: «{nombre}»')
    return js_form(';'.join(':'.join(p) for p in partes)) if cambiado else valor


# Los enunciados propios (own=) ya traducidos y subrayados de nuevo: {own español: own inglés}, de en-enunciados.cjs
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'en-enunciados.json'), encoding='utf-8') as _fh:
    ENUNCIADOS = json.load(_fh)


def convertir_url(url, avisar):
    base, sep, hash_ = url.partition('#')
    pagina, _, consulta = base[len(PORTAL):].partition('?')
    # Consulta: lang=es → lang=en; la portada y el profesorado, con ?lang=en si no lo dicen.
    trozos = [x for x in consulta.split('&') if x] if consulta else []
    trozos = ['lang=en' if x == 'lang=es' else x for x in trozos]
    if pagina in ('', 'index.html', 'profesorado.html') and not any(x.startswith('lang=') for x in trozos):
        trozos.insert(0, 'lang=en')
    nueva = PORTAL + pagina + ('?' + '&'.join(trozos) if trozos else '')
    if sep:
        piezas = hash_.split('&')
        for i, x in enumerate(piezas):
            clave, igual, valor = x.partition('=')
            if not igual:
                continue
            if clave == 'lang' and valor == 'es':
                piezas[i] = 'lang=en'
            elif clave == 't':
                piezas[i] = 't=' + traducir_t(valor, avisar)
            elif clave == 'wr':
                piezas[i] = 'wr=' + traducir_wr(valor, avisar)
            elif clave == 'own':
                if valor in ENUNCIADOS:
                    piezas[i] = 'own=' + ENUNCIADOS[valor]
                elif valor not in ENUNCIADOS.values():
                    avisar('enunciado propio (own=) sin versión inglesa: añadirlo a traduccion/en-enunciados.cjs y pasarlo')
        nueva += '#' + '&'.join(piezas)
    return nueva


def convertir_archivo(ruta, informe, escribir=True):
    nombre = os.path.relpath(ruta, RAIZ)
    with open(ruta, encoding='utf-8') as fh:
        lineas = fh.read().split('\n')
    n = 0
    for i, linea in enumerate(lineas):
        def sustituir(m):
            nonlocal n
            def avisar(motivo):
                informe.pendiente(nombre, i + 1, motivo, m.group(0))
            nueva = convertir_url(m.group(0), avisar)
            if nueva != m.group(0):
                n += 1
            return nueva
        lineas[i] = URL.sub(sustituir, linea)
    if n:
        informe.cambios += n
        informe.archivos[nombre] = n
        if escribir:
            with open(ruta, 'w', encoding='utf-8') as fh:
                fh.write('\n'.join(lineas))


def sembrar():
    """Copia a en/ los .qmd del español que aún no están (nunca sobrescribe)."""
    os.makedirs(EN, exist_ok=True)
    copiados = []
    for f in sorted(os.listdir(RAIZ)):
        if f.endswith('.qmd') and f not in GENERADOS and not os.path.exists(os.path.join(EN, f)):
            shutil.copyfile(os.path.join(RAIZ, f), os.path.join(EN, f))
            copiados.append(f)
    return copiados


def comprobar_portal():
    """Los nombres de la tabla marcados «portal» tienen que estar, en inglés, en los ejemplos del portal."""
    dir_ = os.environ.get('PNL_PORTAL')
    if not dir_:
        return []
    texto = ''
    for f in ('statements.js', 'stochex.js', 'resex.js'):
        with open(os.path.join(dir_, 'js', 'core', f), encoding='utf-8') as fh:
            texto += fh.read()
    return [f'«{es}» → «{en}» no está en el portal' for es, (en, origen) in NOMBRES.items()
            if origen == 'portal' and f"'{en}'" not in texto]


def comprobar_qr():
    """Las claves QR del PDF (qr/claves.json, D053): las mismas en las dos ediciones, y el destino inglés de cada una
    es el español pasado por este guion (la misma clave es el mismo ejemplo en los dos libros)."""
    with open(os.path.join(RAIZ, 'qr', 'claves.json'), encoding='utf-8') as fh:
        registro = json.load(fh)
    es, en = registro['es']['claves'], registro['en']['claves']
    errores = [f'clave QR solo en la edición española: {k}' for k in sorted(set(es) - set(en))]
    errores += [f'clave QR solo en la edición inglesa: {k}' for k in sorted(set(en) - set(es))]
    for k in sorted(set(es) & set(en)):
        esperado = convertir_url(es[k], lambda motivo: None) if es[k].startswith(PORTAL) else es[k]
        if en[k] != esperado:
            errores.append(f'clave QR {k}: el destino inglés no es el español convertido ({en[k][:90]}… frente a {esperado[:90]}…)')
    return errores


def notas(informe):
    o = ['# Enlaces al portal pendientes', '',
         '<!-- Generado por traduccion/en-enlaces.py; se reescribe en cada ejecución. -->', '',
         'Lo que `traduccion/en-enlaces.py` no sabe resolver. Los nombres de la jornada (cap. 16) y la máquina de '
         'Electrona son solo del libro: el capítulo traducido tiene que usar los mismos que los enlaces (tabla `NOMBRES` '
         'del guion).', '']
    if not informe.pendientes:
        o.append('Nada pendiente.')
    vistos = set()
    for archivo, linea, motivo, url in informe.pendientes:
        if (archivo, linea, motivo) in vistos:
            continue
        vistos.add((archivo, linea, motivo))
        o.append(f'- `{archivo}:{linea}`: {motivo}. `{url[:110]}…`')
    return '\n'.join(o) + '\n'


def main():
    args = sys.argv[1:]
    solo_comprobar = '--comprobar' in args
    if '--sembrar' in args and not solo_comprobar:
        copiados = sembrar()
        print(f'en-enlaces.py: {len(copiados)} archivo(s) copiado(s) a en/' + (f': {", ".join(copiados)}' if copiados else ''))
    if not os.path.isdir(EN):
        sys.exit('en-enlaces.py: no existe en/ (python3 traduccion/en-enlaces.py --sembrar)')
    informe = Informe()
    for f in sorted(os.listdir(EN)):
        if f.endswith('.qmd'):
            convertir_archivo(os.path.join(EN, f), informe, escribir=not solo_comprobar)
    errores = comprobar_portal() + comprobar_qr()
    for e in errores:
        print(f'en-enlaces.py: {e}')
    if solo_comprobar:
        quedan = informe.cambios
        print(f'en-enlaces.py: {quedan} dirección(es) por convertir'
              + (f' ({", ".join(f"{a}: {n}" for a, n in informe.archivos.items())})' if quedan else ''))
        sys.exit(1 if quedan or errores else 0)
    os.makedirs(os.path.join(EN, 'notas'), exist_ok=True)
    with open(os.path.join(EN, 'notas', 'enlaces.md'), 'w', encoding='utf-8') as fh:
        fh.write(notas(informe))
    print(f'en-enlaces.py: {informe.cambios} dirección(es) convertida(s) en {len(informe.archivos)} archivo(s); '
          f'{len({(a, l, m) for a, l, m, _ in informe.pendientes})} pendiente(s) en en/notas/enlaces.md')
    sys.exit(1 if errores else 0)


if __name__ == '__main__':
    main()
