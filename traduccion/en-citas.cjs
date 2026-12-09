#!/usr/bin/env node
/*
 * Citas literales de la interfaz del portal en la edición inglesa (T2 de claude/plan-traduccion.md; se ejecuta después
 * de traducir, T4 y T5).
 *
 * El libro cita entre comillas los textos del portal: botones, pestañas, mensajes («Preparar un enunciado» en español,
 * “Prepare a statement” en inglés). En inglés tienen que ser los del portal en inglés, copiados y no traducidos de
 * nuevo. Este guion saca de en/*.qmd cada texto entre “ ” (fuera del código y de las direcciones) y lo busca en los
 * textos ingleses del portal:
 *   - dict.en de js/i18n.js y las ramas «en» de js/i18n-*.js, js/learn*.js, js/portal-content.js y de los ejemplos de
 *     js/core (nombres de actividades y de recursos);
 *   - los textos con huecos ({n}, {name}…) valen como patrón: “Step 3 of 12” casa con «Step {n} of {total}».
 * Clasifica cada cita: «exacta» (está tal cual, o como parte de un texto del portal), «mayúsculas» (solo cambian las
 * mayúsculas), «en los ejemplos» (literal de js/core que no está en una rama «en») y «no está». Muchas citas no son
 * de la interfaz (términos, frases de autores, títulos): las que no están se revisan a mano, y las que no son de la
 * interfaz se apuntan en traduccion/citas-ignorar.txt (una por línea) para que no vuelvan a salir.
 *
 * Uso: node traduccion/en-citas.cjs                 edición inglesa: en/*.qmd con “ ” frente al portal en inglés
 *      node traduccion/en-citas.cjs --es            edición española: *.qmd con « » frente al portal en español
 *                                                    (la misma prueba sobre el libro ya revisado, para calibrar)
 *      … --estricto                                 falla si queda alguna cita que no está ni se ignora
 *      PNL_PORTAL=/ruta/al/portal …                 la copia del portal (si no, ../project-network-lab o, en el
 *                                                    equipo del autor, ../Redes de proyectos)
 * Escribe el informe en en/notas/citas.md (o, con --es, en la salida estándar).
 */
'use strict';
const fs = require('fs');
const path = require('path');

const REPO = path.resolve(__dirname, '..');
const ES = process.argv.includes('--es');
const ESTRICTO = process.argv.includes('--estricto');
const LANG = ES ? 'es' : 'en';
const DIR_QMD = ES ? REPO : path.join(REPO, 'en');
const PORTAL = path.resolve(process.env.PNL_PORTAL
  || ['project-network-lab', 'Redes de proyectos'].map((d) => path.join(REPO, '..', d)).find((d) => fs.existsSync(path.join(d, 'js', 'i18n.js')))
  || path.join(REPO, '..', 'project-network-lab'));
const [ABRE, CIERRA] = ES ? ['«', '»'] : ['“', '”'];

if (!fs.existsSync(path.join(PORTAL, 'js', 'i18n.js'))) {
  console.error(`en-citas.cjs: no encuentro el portal en ${PORTAL} (PNL_PORTAL=/ruta/al/portal)`);
  process.exit(2);
}

// ---------- Textos del portal ----------
const sinEtiquetas = (s) => s.replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
function textosPortal() {
  const js = path.join(PORTAL, 'js');
  const deIdioma = []; const literales = [];
  const todo = (o, salida, vistos = new Set()) => {
    if (typeof o === 'string') salida.push(sinEtiquetas(o));
    else if (typeof o === 'function') return;
    else if (o && typeof o === 'object' && !vistos.has(o)) { vistos.add(o); for (const k in o) todo(o[k], salida, vistos); }
  };
  const ramas = (o, vistos = new Set()) => {
    if (!o || typeof o !== 'object' || vistos.has(o)) return;
    vistos.add(o);
    for (const k in o) { if (k === LANG) todo(o[k], deIdioma); else ramas(o[k], vistos); }
  };
  const cargar = (f) => { try { return require(f); } catch { return null; } };
  const I = cargar(path.join(js, 'i18n.js'));
  const modulos = fs.readdirSync(js).filter((f) => /^(?:i18n-.*|learn.*|portal-content)\.js$/.test(f)).map((f) => cargar(path.join(js, f)));
  if (I) todo(I.dict[LANG], deIdioma);
  for (const m of modulos) ramas(m);
  const core = path.join(js, 'core');
  for (const f of ['statements.js', 'stochex.js', 'resex.js', 'examples.js', 'gprex.js', 'crashex.js']) {
    if (!fs.existsSync(path.join(core, f))) continue;
    ramas(cargar(path.join(core, f)));
    // Literales sueltos de los ejemplos (['A', 3, '', 'Inventario', 'Inventory']): segunda fila de búsqueda.
    for (const m of fs.readFileSync(path.join(core, f), 'utf8').matchAll(/'((?:[^'\\]|\\.){2,})'/g)) literales.push(m[1].replace(/\\'/g, "'"));
  }
  return { deIdioma: [...new Set(deIdioma)].filter(Boolean), literales: [...new Set(literales)] };
}

// Un texto del portal con huecos ({n}, {name}) se busca como patrón.
const escapar = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const normal = (s) => s.replace(/[’‘]/g, "'").replace(/[“”«»]/g, '"').replace(/\s+/g, ' ').trim();
function buscador(textos) {
  const planos = textos.map(normal);
  // Solo textos con huecos y con letras fuera de ellos («{n}» solo casaría con cualquier cita); la cita tiene que ser
  // el texto entero con los huecos rellenos.
  const patrones = textos.filter((t) => /\{\w+\}/.test(t) && t.replace(/\{\w+\}/g, '').replace(/[^\p{L}]/gu, '').length >= 3)
    .map((t) => new RegExp('^' + escapar(normal(t)).replace(/\\\{\w+\\\}/g, '.+?') + '$'));
  return (cita, i) => {
    const c = normal(cita);
    const f = i ? (x) => x.toLowerCase().includes(c.toLowerCase()) : (x) => x.includes(c);
    if (planos.some(f)) return true;
    return patrones.some((p) => (i ? new RegExp(p.source, 'i') : p).test(c));
  };
}

// ---------- Citas del libro ----------
function citas() {
  const salida = [];
  const archivos = fs.readdirSync(DIR_QMD).filter((f) => f.endsWith('.qmd')).sort();
  for (const archivo of archivos) {
    let texto = fs.readFileSync(path.join(DIR_QMD, archivo), 'utf8');
    // Fuera: bloques de código, código en línea, comentarios HTML, direcciones y atributos {…}.
    texto = texto.replace(/```[\s\S]*?```/g, (m) => m.replace(/[^\n]/g, ' '))
      .replace(/<!--[\s\S]*?-->/g, (m) => m.replace(/[^\n]/g, ' '))
      .replace(/`[^`\n]*`/g, (m) => ' '.repeat(m.length))
      .replace(/\]\([^)\s]*\)/g, (m) => ' '.repeat(m.length));
    const lineas = texto.split('\n');
    lineas.forEach((l, n) => {
      const re = new RegExp(`${ABRE}([^${ABRE}${CIERRA}\\n]{1,160})${CIERRA}`, 'g');
      for (const m of l.matchAll(re)) {
        // Sin el formato de Markdown y sin la puntuación final que no es del texto («…», “Save.”).
        const cita = m[1].replace(/\*\*?|__?/g, '').replace(/\[([^\]]*)\]/g, '$1').trim();
        if (cita) salida.push({ archivo, linea: n + 1, cita });
      }
    });
  }
  return salida;
}

function ignoradas() {
  const f = path.join(__dirname, 'citas-ignorar.txt');
  if (!fs.existsSync(f)) return new Set();
  return new Set(fs.readFileSync(f, 'utf8').split('\n').map((l) => l.trim()).filter((l) => l && !l.startsWith('#')).map(normal));
}

const { deIdioma, literales } = textosPortal();
const enPortal = buscador(deIdioma);
const enEjemplos = buscador(literales);
const ignorar = ignoradas();
const grupos = { exacta: [], mayusculas: [], ejemplos: [], ignorada: [], falta: [] };
for (const c of citas()) {
  const sinPunto = c.cita.replace(/[.,;:]$/, '');
  if (enPortal(c.cita) || enPortal(sinPunto)) grupos.exacta.push(c);
  else if (enPortal(sinPunto, true)) grupos.mayusculas.push(c);
  else if (enEjemplos(sinPunto)) grupos.ejemplos.push(c);
  else if (ignorar.has(normal(c.cita)) || ignorar.has(normal(sinPunto))) grupos.ignorada.push(c);
  else grupos.falta.push(c);
}

const total = Object.values(grupos).reduce((n, g) => n + g.length, 0);
const linea = (c) => `- \`${ES ? '' : 'en/'}${c.archivo}:${c.linea}\` ${ABRE}${c.cita}${CIERRA}`;
const informe = [
  `# Citas de la interfaz frente al portal (${LANG})`, '',
  '<!-- Generado por traduccion/en-citas.cjs; se reescribe en cada ejecución. -->', '',
  `${total} citas entre ${ABRE} ${CIERRA}: ${grupos.exacta.length} exactas, ${grupos.mayusculas.length} con otras mayúsculas, ` +
  `${grupos.ejemplos.length} en los ejemplos de js/core, ${grupos.ignorada.length} ignoradas (traduccion/citas-ignorar.txt) y ` +
  `${grupos.falta.length} que no están en el portal (${deIdioma.length} textos del portal en «${LANG}»).`, '',
  '## Con otras mayúsculas', '', 'Si es un texto de la interfaz, copiarlo como está en el portal.', '',
  ...(grupos.mayusculas.length ? grupos.mayusculas.map(linea) : ['Ninguna.']), '',
  '## No están en el portal', '',
  'Si es un texto de la interfaz, copiarlo del portal; si no lo es (un término, una frase de un autor, un título), ' +
  'apuntarlo en traduccion/citas-ignorar.txt.', '',
  ...(grupos.falta.length ? grupos.falta.map(linea) : ['Ninguna.']), '',
];
if (ES) console.log(informe.join('\n'));
else {
  fs.mkdirSync(path.join(DIR_QMD, 'notas'), { recursive: true });
  fs.writeFileSync(path.join(DIR_QMD, 'notas', 'citas.md'), informe.join('\n'));
}
console.error(`en-citas.cjs (${LANG}): ${total} citas; ${grupos.exacta.length} exactas, ${grupos.mayusculas.length} mayúsculas, ` +
  `${grupos.ejemplos.length} en ejemplos, ${grupos.ignorada.length} ignoradas, ${grupos.falta.length} no están` +
  (ES ? '' : ' (en/notas/citas.md)'));
process.exit(ESTRICTO && (grupos.falta.length || grupos.mayusculas.length) ? 1 : 0);
