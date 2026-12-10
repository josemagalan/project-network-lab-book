"""Numeración de las cajas e índices del libro. Se ejecuta como «pre-render» (_quarto.yml).

Quarto numera los capítulos, las secciones y las figuras (number-sections). Este
guion calcula lo que Quarto no sabe numerar y genera tres archivos:

- _numeracion.json (no se versiona): número de cada sección, ejemplo y ejercicio, y
  archivo en el que está. Lo lee filtros/numeracion.lua para escribir el número en
  el título de cada caja y en las referencias [](#ejemplo-…), [](#ejercicio-…) y
  [](#sec-…){.capitulo}.
- indice.qmd: índice general detallado (capítulos y secciones, con su nivel).
- actividades.qmd: ejemplos reproducibles, cajas «En el portal» y ejercicios,
  por pestaña del portal y por capítulo.

Regla de las cajas: un ejemplo o ejercicio lleva el número de su sección (el
ejemplo 5.3 está en la sección 5.3), así que solo puede haber uno de cada tipo por
sección. Un capítulo con «numeracion-cajas: correlativa» en su cabecera YAML los
numera seguidos (1.1, 1.2, 1.3…) en todo el capítulo.

Sirve a las dos ediciones (filtros/proyecto.py): escribe los archivos en la carpeta del proyecto que lo ejecuta
(la raíz o en/) y los textos en su idioma (TEXTOS y filtros/textos.json).

Solo reescribe un archivo si su contenido cambia. También puede lanzarse a mano:
python3 filtros/indices.py        (edición española)
python3 filtros/indices.py en     (edición inglesa)

Lee lo que ya marca cada capítulo:
  ## Título [[…]{.largo}[…]{.corto}]{.nivel .basico|.avanzado|.saber-mas} {#sec-…}
  ## Resumen {.unnumbered #resumen}
  ::: {.callout-tip .ejemplo #ejemplo-… title="Ejemplo reproducible · …"}
  ::: {.callout-note .en-app title="En el portal · pestaña, «…»"}
  :::: {.callout-note .ejercicio #ejercicio-… title="Ejercicio · …"}
"""
import json
import os
import re
import sys
from collections import OrderedDict

from proyecto import idioma, proyecto, textos

RAIZ = proyecto()
IDIOMA = idioma(RAIZ)
COMUNES = textos(IDIOMA)

NIVELES = {k: tuple(v) for k, v in COMUNES['niveles'].items()}
# Pestañas y páginas del portal, en el orden de su barra. Las claves salen de la dirección de
# cada botón: la página (examen.html, moodle.html) o el parámetro v= de cpm.html (sin v, la ruta guiada).
# Desfases (v=gpr) y coste–tiempo (v=ct) van juntos en «Extensiones», como en el portal (F5b, opción A).
# Los nombres ingleses son los del portal en inglés (js/i18n-lab.js, portal-content.js).
HERRAMIENTAS = OrderedDict([
    ('portada', {'es': 'Portada del portal', 'en': 'Portal home page'}),
    ('m0', {'es': 'Del enunciado a la tabla', 'en': 'From statement to table'}),
    ('route', {'es': 'Ruta guiada', 'en': 'Guided tour'}),
    ('work', {'es': 'Taller', 'en': 'Workshop'}),
    ('ext', {'es': 'Extensiones', 'en': 'Extensions'}),
    ('unc', {'es': 'Duraciones inciertas', 'en': 'Uncertain durations'}),
    ('ex', {'es': 'Ejercicios', 'en': 'Exercises'}),
    ('examen', {'es': 'Examen imprimible', 'en': 'Printable exam'}),
    ('moodle', {'es': 'Bancos de preguntas para Moodle', 'en': 'Question banks for Moodle'}),
    ('profesorado', {'es': 'Para el profesorado', 'en': 'For teachers'}),
])
HERRAMIENTAS = OrderedDict((k, v[IDIOMA]) for k, v in HERRAMIENTAS.items())
PESTANA_DE_V = {'route': 'route', 'work': 'work', 'm0': 'm0', 'ex': 'ex', 'unc': 'unc',
                'gpr': 'ext', 'ct': 'ext', 'rs': 'ext', 'moodle': 'moodle'}
# Parte del libro cuyas secciones no llevan nivel (D034): «## Título {#sec-…}» se numera igual.
PARTE_SIN_NIVELES = COMUNES['parte_sin_niveles']
TIPOS = {
    'ejemplo': {'es': 'Ejemplo reproducible', 'en': 'Reproducible example'}[IDIOMA],
    'en-app': {'es': 'En el portal', 'en': 'In the portal'}[IDIOMA],
    'ejercicio': {'es': 'Ejercicio', 'en': 'Exercise'}[IDIOMA],
}

# Textos de los dos índices generados, por idioma. {…} se rellena con str.format.
TEXTOS = {
    'es': {
        'indice_titulo': '# Índice general {.unnumbered #sec-indice}',
        'resumen': ('El libro tiene {caps} capítulos y {secs} secciones. En la primera parte, {b} son de nivel {ib}, '
                    '{a} de nivel {ia} y {m} de nivel {im}. El **recorrido básico** son las secciones azules: se leen '
                    'seguidas, capítulo a capítulo, sin las demás. Las avanzadas amplían el recorrido básico y suelen '
                    'apoyarse en él; «Para saber más» cierra cada capítulo con lecturas y temas que el libro no desarrolla.'),
        'resumen_ii': ' La segunda parte, «{parte}», es para el profesorado: sus {n} secciones no llevan nivel.',
        'actividades': ('Las actividades —{e} ejemplos reproducibles, {p} cajas «En el portal» y {x} ejercicios— están '
                        'listadas en el [índice de actividades](actividades.qmd), por capítulo y por pestaña del portal.'),
        'vistazo': '## El libro de un vistazo {.unnumbered #vistazo}',
        'cabecera': '| Capítulo | B | A | + | Ejemplos | En el portal | Ejercicios |',
        'preparacion': 'En preparación.',
        'act_titulo': '# Índice de actividades {.unnumbered #sec-actividades}',
        'act_intro': ('Aquí están todas las cajas de trabajo del libro. Los **ejemplos reproducibles** abren '
                      'el portal en un estado fijado, de modo que el resultado coincide con el del libro; '
                      'las cajas **En el portal** proponen explorar sin resultados fijados; los **ejercicios** '
                      'se resuelven con papel y lápiz. La primera parte las ordena por pestaña del portal, para preparar '
                      'una sesión con una pestaña concreta; la segunda, por capítulo. La columna de nivel es '
                      'la de la sección en la que está la caja.'),
        'por_pestana': '## Por pestaña del portal {.unnumbered #por-pestana}',
        'por_capitulo': '## Por capítulo {.unnumbered #por-capitulo}',
        'cab_pestana': '| Actividad | Título | Sección | Nivel |',
        'cab_capitulo': '| Actividad | Título | Sección | Pestaña | Nivel |',
        'cuentas': (('ejemplo reproducible', 'ejemplos reproducibles'), ('caja «En el portal»', 'cajas «En el portal»'),
                    ('ejercicio', 'ejercicios')),
        'y': ' y ',
        'y_serie': ' y ',
        'ejemplo': 'Ejemplo', 'ejercicio': 'Ejercicio',
        'libre': 'Exploración libre',
    },
    'en': {
        'indice_titulo': '# Contents {.unnumbered #sec-indice}',
        'resumen': ('The book has {caps} chapters and {secs} sections. In Part I, {b} are {ib}, {a} are {ia}, and '
                    '{m} are {im}. The **basic track** is the blue sections: they can be read in order, chapter by '
                    'chapter, without the others. The advanced sections extend the basic track and usually build on it; '
                    '“Further reading” closes each chapter with readings and topics that the book does not develop.'),
        'resumen_ii': ' Part II, “{parte},” is for instructors: its {n} sections have no level.',
        'actividades': ('The activities—{e} reproducible examples, {p} “In the portal” boxes, and {x} exercises—are '
                        'listed in the [index of activities](actividades.qmd), by chapter and by portal tab.'),
        'vistazo': '## The book at a glance {.unnumbered #vistazo}',
        'cabecera': '| Chapter | B | A | + | Examples | In the portal | Exercises |',
        'preparacion': 'In preparation.',
        'act_titulo': '# Index of activities {.unnumbered #sec-actividades}',
        'act_intro': ('Here are all the activity boxes in the book. The **reproducible examples** open the portal in '
                      'a fixed state, so that the result matches the one in the book; the **In the portal** boxes '
                      'suggest exploring without fixed results; the **exercises** are solved with pencil and paper. '
                      'The first list is organized by portal tab, to prepare a session with a particular tab; the '
                      'second, by chapter. The level column gives the level of the section the box is in.'),
        'por_pestana': '## By portal tab {.unnumbered #por-pestana}',
        'por_capitulo': '## By chapter {.unnumbered #por-capitulo}',
        'cab_pestana': '| Activity | Title | Section | Level |',
        'cab_capitulo': '| Activity | Title | Section | Tab | Level |',
        'cuentas': (('reproducible example', 'reproducible examples'), ('“In the portal” box', '“In the portal” boxes'),
                    ('exercise', 'exercises')),
        'y': ' and ',
        'y_serie': ', and ',
        'ejemplo': 'Example', 'ejercicio': 'Exercise',
        'libre': 'Free exploration',
    },
}
T = TEXTOS[IDIOMA]

CAPITULO = re.compile(r'^# (.+?)\s*\{#([\w-]+)[^}]*\}\s*$')
SECCION = re.compile(
    r'^## (.+?) \[\[[^\]]*\]\{\.largo\}\[[^\]]*\]\{\.corto\}\]'
    r'\{\.nivel \.([\w-]+)\}\s*\{#([\w-]+)\}\s*$')
SECCION_SIN_NIVEL = re.compile(r'^## (.+?)\s*\{([^}]*)\}\s*$')
CAJA = re.compile(r'^(:{3,}) \{\.callout-\w+ \.(ejemplo|en-app|ejercicio)(?: #([\w-]+))? title="([^"]*)"\}\s*$')
URL = re.compile(r'https?://[^\s)\]"\'>]+')


def herramientas_de(texto):
    """Pestañas del portal a las que enlaza una caja (por las direcciones de sus botones)."""
    vistas = []
    for u in URL.findall(texto):
        m = re.match(r'https://josemagalan\.github\.io/project-network-lab/([\w.-]*)(?:\?[^#]*)?(?:#(.*))?$', u)
        if not m:
            continue
        pagina, hash_ = m.group(1), m.group(2) or ''
        if pagina in ('', 'index.html'):
            clave = 'portada'
        elif pagina == 'examen.html':
            clave = 'examen'
        elif pagina == 'moodle.html':
            clave = 'moodle'
        elif pagina == 'profesorado.html':
            clave = 'profesorado'
        elif pagina == 'cpm.html':
            v = re.search(r'(?:^|&)v=([\w-]+)', hash_)
            clave = PESTANA_DE_V.get(v.group(1) if v else 'route')
        else:
            clave = None
        if clave and clave not in vistas:
            vistas.append(clave)
    return vistas


def capitulos():
    """Archivos de capítulo en el orden de _quarto.yml (los que empiezan por número), cada uno con
    True si está en la parte sin niveles (PARTE_SIN_NIVELES)."""
    with open(os.path.join(RAIZ, '_quarto.yml'), encoding='utf-8') as fh:
        yml = fh.read()
    bloque = yml.split('chapters:', 1)[1]
    salida, sin_niveles = [], False
    for linea in bloque.split('\n'):
        parte = re.match(r'^\s+-\s+part:\s*"([^"]*)"', linea)
        if parte:
            sin_niveles = parte.group(1) == PARTE_SIN_NIVELES
            continue
        m = re.match(r'^\s+-\s+([\w-]+\.qmd)', linea)
        if m and re.match(r'\d\d-', m.group(1)):
            salida.append((m.group(1), sin_niveles))
    return salida


class ErrorNumeracion(Exception):
    pass


def leer(archivo, numero, sin_niveles=False):
    with open(os.path.join(RAIZ, archivo), encoding='utf-8') as fh:
        texto = fh.read()
    cabecera = re.match(r'^---\n(.*?)\n---\n', texto, re.S)
    correlativa = bool(cabecera and re.search(r'^numeracion-cajas:\s*correlativa\b', cabecera.group(1), re.M))
    lineas = texto.split('\n')
    cap = {'archivo': archivo, 'numero': numero, 'titulo': None, 'id': None, 'secciones': [], 'cajas': [],
           'sin_niveles': sin_niveles}
    seccion = None
    n_seccion = 0
    usados = {}                 # (tipo, sección) -> id de la caja, para detectar repeticiones
    seguidos = {'ejemplo': 0, 'ejercicio': 0}
    i = 0
    while i < len(lineas):
        linea = lineas[i]
        if cap['titulo'] is None:
            m = CAPITULO.match(linea)
            if m:
                cap['titulo'], cap['id'] = m.group(1).strip(), m.group(2)
        if linea.startswith('## '):
            m = SECCION.match(linea)
            if m:
                n_seccion += 1
                seccion = {'num': f'{numero}.{n_seccion}', 'titulo': m.group(1).strip(),
                           'nivel': m.group(2), 'ancla': m.group(3)}
                cap['secciones'].append(seccion)
            else:
                m = SECCION_SIN_NIVEL.match(linea)
                if m and '.unnumbered' in m.group(2):
                    seccion = None          # Resumen, Referencias…
                elif m and sin_niveles and re.fullmatch(r'#[\w-]+', m.group(2).strip()):
                    n_seccion += 1
                    seccion = {'num': f'{numero}.{n_seccion}', 'titulo': m.group(1).strip(),
                               'nivel': None, 'ancla': m.group(2).strip()[1:]}
                    cap['secciones'].append(seccion)
                else:
                    raise ErrorNumeracion(f'{archivo}: la sección «{linea[3:]}» no lleva etiqueta de nivel '
                                          'ni {.unnumbered}; Quarto la numeraría y los índices no la verían.')
        m = CAJA.match(linea)
        if m:
            cierre = m.group(1)
            j = i + 1
            while j < len(lineas) and lineas[j].strip() != cierre:
                j += 1
            contenido = '\n'.join(lineas[i + 1:j])
            tipo, ancla, titulo = m.group(2), m.group(3), m.group(4)
            partes = titulo.split(' · ', 1)
            nombre = partes[1] if len(partes) > 1 else ''
            num = None
            if tipo in seguidos:
                if re.search(r'\d+\.\d+', partes[0]):
                    raise ErrorNumeracion(f'{archivo}: la caja #{ancla} lleva el número escrito en el título '
                                          f'(«{titulo}»); quítalo, lo pone el filtro.')
                if not ancla:
                    raise ErrorNumeracion(f'{archivo}: una caja «{titulo}» no tiene identificador (#{tipo}-…).')
                if correlativa:
                    seguidos[tipo] += 1
                    num = f'{numero}.{seguidos[tipo]}'
                else:
                    if seccion is None:
                        raise ErrorNumeracion(f'{archivo}: la caja #{ancla} está fuera de una sección numerada.')
                    if (tipo, seccion['num']) in usados:
                        raise ErrorNumeracion(
                            f'{archivo}: la sección {seccion["num"]} tiene dos cajas de tipo {tipo} '
                            f'(#{usados[(tipo, seccion["num"])]} y #{ancla}). Con la numeración por sección solo '
                            'cabe una; muévela o pon «numeracion-cajas: correlativa» en la cabecera del capítulo.')
                    usados[(tipo, seccion['num'])] = ancla
                    num = seccion['num']
            cap['cajas'].append({
                'tipo': tipo, 'ancla': ancla, 'numero': num,
                'nombre': nombre, 'seccion': seccion,
                'herramientas': herramientas_de(contenido),
            })
            i = j
        i += 1
    return cap


def insignia(nivel, larga=False):
    if nivel is None:               # Parte II: sin nivel
        return ''
    largo, corto = NIVELES[nivel]
    if larga:
        return f'[[{largo}]{{.largo}}[{corto}]{{.corto}}]{{.nivel .{nivel}}}'
    return f'[[{corto}]{{.corto}}]{{.nivel .{nivel} .solo-corto}}'


def celda(texto):
    return texto.replace('|', '\\|')


def enlace_caja(cap, caja):
    destino = caja['ancla'] or (caja['seccion']['ancla'] if caja['seccion'] else None)
    if caja['tipo'] == 'en-app':
        texto = TIPOS['en-app']
    else:
        texto = f"{T['ejemplo'] if caja['tipo'] == 'ejemplo' else T['ejercicio']} {caja['numero']}"
    return f"[{texto}]({cap['archivo']}#{destino})" if destino else texto


def nombre_caja(caja):
    nombre = caja['nombre']
    if caja['tipo'] == 'en-app':
        # «Taller, «Tu propia red»» → «Tu propia red» (en inglés, Workshop, “Your own network”); sin subtítulo,
        # la caja explora la sección
        m = re.match(r'^[^,«“]+(?:,\s*(.*))?$', nombre)
        nombre = (m.group(1) or '').strip() if m else nombre
        if not nombre:
            nombre = T['libre']
    return nombre


def enlace_seccion(cap, s):
    return f"[{s['num']}]({cap['archivo']}#{s['ancla']})" if s else '—'


def nombres_herramientas(claves):
    return ', '.join(HERRAMIENTAS.get(c, c) for c in claves) or '—'


AVISO = ('<!-- Archivo generado por filtros/indices.py en cada «quarto render» (pre-render). '
         'No lo edites a mano: los cambios se perderían. Para cambiar el contenido, '
         'cambia los capítulos; para cambiar el formato, cambia el script. -->') if IDIOMA == 'es' else (
    '<!-- Generated by filtros/indices.py on every "quarto render" (pre-render). Do not edit it by hand: changes '
    'would be lost. To change the content, change the chapters; to change the format, change the script. -->')


def indice_general(caps):
    total = {k: 0 for k in NIVELES}
    cajas = {k: 0 for k in TIPOS}
    for c in caps:
        for s in c['secciones']:
            if s['nivel']:
                total[s['nivel']] += 1
        for b in c['cajas']:
            cajas[b['tipo']] += 1
    sin_nivel = sum(1 for c in caps for s in c['secciones'] if not s['nivel'])
    caps_ii = [c for c in caps if c['sin_niveles']]
    o = [T['indice_titulo'], '', AVISO, '',
         T['resumen'].format(caps=len(caps), secs=sum(total.values()) + sin_nivel,
                             b=total['basico'], ib=insignia('basico', True), a=total['avanzado'],
                             ia=insignia('avanzado', True), m=total['saber-mas'], im=insignia('saber-mas', True))
         + (T['resumen_ii'].format(parte=PARTE_SIN_NIVELES, n=sin_nivel) if caps_ii else ''), '',
         T['actividades'].format(e=cajas['ejemplo'], p=cajas['en-app'], x=cajas['ejercicio']), '',
         T['vistazo'], '',
         T['cabecera'],
         '|---|:-:|:-:|:-:|:-:|:-:|:-:|']
    for c in caps:
        n = {k: sum(1 for s in c['secciones'] if s['nivel'] == k) for k in NIVELES}
        b = {k: sum(1 for x in c['cajas'] if x['tipo'] == k) for k in TIPOS}
        if c['sin_niveles']:
            niveles = '— | — | — '
            o.append(f"| [{c['numero']}. {celda(c['titulo'])}]({c['archivo']}) | {niveles}| {b['ejemplo']} | "
                     f"{b['en-app']} | {b['ejercicio']} |")
            continue
        o.append(f"| [{c['numero']}. {celda(c['titulo'])}]({c['archivo']}) | {n['basico']} | {n['avanzado']} | "
                 f"{n['saber-mas']} | {b['ejemplo']} | {b['en-app']} | {b['ejercicio']} |")
    o.append(f"| **Total** | **{total['basico']}** | **{total['avanzado']}** | **{total['saber-mas']}** | "
             f"**{cajas['ejemplo']}** | **{cajas['en-app']}** | **{cajas['ejercicio']}** |")
    o.append('')
    for c in caps:
        o += [f"## {c['numero']}. {c['titulo']} {{.unnumbered #cap-{c['numero']}}}", '']
        for s in c['secciones']:
            o.append(f"- [{s['num']} {s['titulo']}]({c['archivo']}#{s['ancla']}) {insignia(s['nivel'])}".rstrip())
        if not c['secciones']:
            o.append(T['preparacion'])
        o.append('')
    return '\n'.join(o)


def indice_actividades(caps):
    o = [T['act_titulo'], '', AVISO, '', T['act_intro'], '']
    # --- Por pestaña
    o += [T['por_pestana'], '']
    for clave, nombre in HERRAMIENTAS.items():
        filas = [(c, b) for c in caps for b in c['cajas'] if clave in b['herramientas']]
        if not filas:
            continue
        n_ej = sum(1 for _, b in filas if b['tipo'] == 'ejemplo')
        n_app = sum(1 for _, b in filas if b['tipo'] == 'en-app')
        n_ejer = sum(1 for _, b in filas if b['tipo'] == 'ejercicio')
        resumen = [texto for n, (uno, varios) in zip((n_ej, n_app, n_ejer), T['cuentas'])
                   if n for texto in [f'{n} {uno if n == 1 else varios}']]
        if len(resumen) == 1:
            frase = resumen[0]
        else:   # «1 ejemplo, 2 cajas y 3 ejercicios»; en inglés, con la coma de serie («…, and 3 exercises»)
            frase = ', '.join(resumen[:-1]) + (T['y_serie'] if len(resumen) > 2 else T['y']) + resumen[-1]
        o += [f"### {nombre} {{.unnumbered #h-{clave}}}", '', frase[0].upper() + frase[1:] + '.', '',
              T['cab_pestana'], '|---|---|:-:|:-:|']
        for c, b in filas:
            nivel = insignia(b['seccion']['nivel']) if b['seccion'] else ''
            o.append(f"| {enlace_caja(c, b)} | {celda(nombre_caja(b))} | {enlace_seccion(c, b['seccion'])} | {nivel} |")
        o.append('')
    # --- Por capítulo
    o += [T['por_capitulo'], '']
    for c in caps:
        if not c['cajas']:
            continue
        o += [f"### {c['numero']}. {c['titulo']} {{.unnumbered #a-cap-{c['numero']}}}", '',
              T['cab_capitulo'], '|---|---|:-:|---|:-:|']
        for b in c['cajas']:
            nivel = insignia(b['seccion']['nivel']) if b['seccion'] else ''
            o.append(f"| {enlace_caja(c, b)} | {celda(nombre_caja(b))} | {enlace_seccion(c, b['seccion'])} | "
                     f"{nombres_herramientas(b['herramientas'])} | {nivel} |")
        o.append('')
    return '\n'.join(o)


def escribir(nombre, texto):
    ruta = os.path.join(RAIZ, nombre)
    texto = texto.rstrip('\n') + '\n'
    try:
        with open(ruta, encoding='utf-8') as fh:
            if fh.read() == texto:
                return
    except FileNotFoundError:
        pass
    with open(ruta, 'w', encoding='utf-8') as fh:
        fh.write(texto)
    print(f'indices.py: {nombre} actualizado')


def numeracion(caps):
    datos = {'capitulos': {}, 'secciones': {}, 'cajas': {}}
    for c in caps:
        datos['capitulos'][c['id']] = {'archivo': c['archivo'], 'numero': str(c['numero'])}
        for s in c['secciones']:
            datos['secciones'][s['ancla']] = {'archivo': c['archivo'], 'numero': s['num'],
                                              'capitulo': str(c['numero'])}
        for b in c['cajas']:
            if b['numero']:
                if b['ancla'] in datos['cajas']:
                    raise ErrorNumeracion(f'identificador repetido: #{b["ancla"]}')
                datos['cajas'][b['ancla']] = {'archivo': c['archivo'], 'numero': b['numero'], 'tipo': b['tipo']}
    return json.dumps(datos, ensure_ascii=False, indent=1, sort_keys=True)


def main():
    try:
        caps = [leer(a, n, sn) for n, (a, sn) in enumerate(capitulos(), 1)]
    except ErrorNumeracion as e:
        sys.exit(f'indices.py: {e}')
    escribir('_numeracion.json', numeracion(caps))
    escribir('indice.qmd', indice_general(caps))
    escribir('actividades.qmd', indice_actividades(caps))


if __name__ == '__main__':
    main()
