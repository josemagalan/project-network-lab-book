#!/usr/bin/env node
/*
 * Comprobaciones del libro frente al portal Project Network Lab.
 *
 * 1. Versión: compara la versión actual del portal con la última revisada para el libro
 *    (portal.json, «revisado»). Si han cambiado archivos que pueden alterar los ejemplos, falla,
 *    los enumera y dice qué capítulos enlazan con el portal. Los cambios en README, pruebas,
 *    imágenes o la integración continua solo se anotan, y también los de archivos propios de una
 *    pestaña a la que el libro aún no enlaza (portal.json, «pestanas»).
 * 2. Enlaces: lee las direcciones del portal que hay en los capítulos, y las que se anotan con
 *    <!-- comprobar: URL -->, y las descodifica con el propio core/urlstate.js del portal. Falla si
 *    una dirección lleva un parámetro desconocido o un valor que el portal no acepta (en ese caso
 *    el portal abriría su estado por defecto y el ejemplo no coincidiría con el libro). Comprueba
 *    también que la página enlazada existe en el portal. Las de examen.html se descodifican con
 *    js/exam-app.js, que tiene su propio estado.
 * 3. Apéndices y cifras de referencia (apendices.cjs, cifras.cjs), y los enlaces del portal al libro
 *    (libro-en-portal.cjs): que las anclas, los títulos y los números de js/core/booklinks.js existan en el libro.
 *
 * Uso: node comprobaciones/comprobar.cjs                 (necesita git y conexión)
 *      node comprobaciones/comprobar.cjs --sin-versiones  (solo los enlaces)
 *      PNL_PORTAL=/ruta/al/portal node comprobaciones/comprobar.cjs   (usa una copia local)
 *      node comprobaciones/comprobar.cjs en               (la edición inglesa, en/)
 *
 * Edición inglesa (en): los mismos enlaces, apéndices y mapa del portal, sobre los .qmd de en/. Las direcciones llevan
 * lang=en (ninguna lang=es; la portada y el profesorado, ?lang=en) y nota=en, aunque en inglés ya sea el valor por
 * defecto: así no dependen de él. La versión del portal y las cifras no dependen del idioma y se comprueban solo con
 * la española.
 * Salida: anotaciones de GitHub Actions (::error:: / ::warning:: / ::notice::) y un resumen.
 */
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');
const { execFileSync } = require('child_process');

const REPO = path.resolve(__dirname, '..');
const IDIOMA = process.argv.slice(2).includes('en') ? 'en' : 'es';
const RAIZ = IDIOMA === 'en' ? path.join(REPO, 'en') : REPO;     // carpeta de los .qmd de la edición
const MANIFIESTO = JSON.parse(fs.readFileSync(path.join(__dirname, 'portal.json'), 'utf8'));
const SIN_VERSIONES = process.argv.includes('--sin-versiones') || IDIOMA === 'en';
const resumen = [];
let errores = 0;

function anotar(nivel, texto, archivo, linea) {
  if (archivo && IDIOMA === 'en' && !archivo.startsWith('en/') && !archivo.startsWith('apendices/')) archivo = `en/${archivo}`;
  const donde = archivo ? ` file=${archivo}${linea ? ',line=' + linea : ''}` : '';
  console.log(`::${nivel}${donde}::${texto}`);
  resumen.push(`- **${nivel}**: ${texto}${archivo ? ` (${archivo}${linea ? ':' + linea : ''})` : ''}`);
  if (nivel === 'error') errores++;
}

function git(args, cwd) {
  return execFileSync('git', args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
}

// Copia del portal: la indicada en PNL_PORTAL o un clon temporal.
function portal() {
  if (process.env.PNL_PORTAL) return path.resolve(process.env.PNL_PORTAL);
  const destino = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'portal-')), 'portal');
  git(['clone', '--quiet', '--filter=blob:none', `https://github.com/${MANIFIESTO.repositorio}.git`, destino]);
  return destino;
}

// Capítulos del libro (los .qmd que empiezan por dos cifras) y sus direcciones del portal.
const capitulos = fs.readdirSync(RAIZ).filter((f) => /^\d\d-.*\.qmd$/.test(f)).sort();
const URL_PORTAL = new RegExp(`${MANIFIESTO.url.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')}[^\\s)\\]"'>]*`, 'g');

function enlaces() {
  const lista = [];
  for (const archivo of capitulos) {
    const lineas = fs.readFileSync(path.join(RAIZ, archivo), 'utf8').split('\n');
    lineas.forEach((texto, i) => {
      for (const m of texto.matchAll(URL_PORTAL)) lista.push({ url: m[0], archivo, linea: i + 1 });
    });
  }
  return lista;
}

function ignorado(archivo) {
  return MANIFIESTO.ignorar.some((p) => (p.endsWith('/') ? archivo.startsWith(p) : archivo === p));
}

// Pestaña o página del portal de una dirección, como en filtros/indices.py: la página (examen.html,
// moodle.html) o el parámetro v= de cpm.html; desfases (gpr) y coste–tiempo (ct) son «Extensiones».
const PESTANA_DE_V = { route: 'route', work: 'work', m0: 'm0', ex: 'ex', unc: 'unc', gpr: 'ext', ct: 'ext', rs: 'ext', moodle: 'moodle' };
function pestana(url) {
  let u;
  try { u = new URL(url); } catch { return null; }
  const pagina = u.pathname.slice(new URL(MANIFIESTO.url).pathname.length) || 'index.html';
  if (pagina === 'index.html') return 'portada';
  if (pagina === 'examen.html') return 'examen';
  if (pagina === 'moodle.html') return 'moodle';
  if (pagina === 'profesorado.html') return 'profesorado';
  if (pagina === 'cpm.html') return PESTANA_DE_V[new URLSearchParams(u.hash.slice(1)).get('v') || 'route'] || null;
  return null;
}
function pestanaDeArchivo(archivo) {
  for (const [p, lista] of Object.entries(MANIFIESTO.pestanas || {})) if (lista.includes(archivo)) return p;
  return null;   // común a todas las pestañas
}

// ---------- 1. Versión ----------
function comprobarVersion(dir, usan, usadas) {
  const actual = git(['rev-parse', '--short', 'HEAD'], dir);
  const revisado = MANIFIESTO.revisado;
  if (git(['rev-parse', 'HEAD'], dir).startsWith(git(['rev-parse', revisado], dir))) {
    anotar('notice', `portal en ${actual}, el revisado para el libro`);
    return;
  }
  const cambiados = git(['diff', '--name-only', revisado, 'HEAD'], dir).split('\n').filter(Boolean);
  const relevantes = cambiados.filter((f) => !ignorado(f));
  // Archivos propios de una pestaña a la que el libro aún no enlaza: solo se anotan.
  const ajenos = relevantes.filter((f) => { const p = pestanaDeArchivo(f); return p && !usadas.has(p); });
  const afectan = relevantes.filter((f) => !ajenos.includes(f));
  if (!afectan.length) {
    const nota = ajenos.length ? `; cambian ${ajenos.length} archivo(s) de pestañas que el libro aún no usa (${[...new Set(ajenos.map(pestanaDeArchivo))].join(', ')})` : '';
    anotar('notice', `portal en ${actual}: desde ${revisado} no cambia nada que afecte a los ejemplos del libro (${cambiados.length} archivo(s)${nota})`);
    return;
  }
  const muestra = afectan.slice(0, 15).join(', ') + (afectan.length > 15 ? `… (${afectan.length} en total)` : '');
  anotar('error', `el portal ha cambiado desde ${revisado} (ahora ${actual}): ${muestra}. ` +
    `Hay que volver a comprobar los ejemplos de ${usan.join(', ') || 'ningún capítulo'} y actualizar comprobaciones/portal.json`);
}

// ---------- 2. Enlaces ----------
function comprobarEnlaces(dir, lista) {
  const urlstate = require(path.join(dir, 'js', 'core', 'urlstate.js'));
  let buenos = 0;
  for (const { url, archivo, linea } of lista) {
    let u;
    try { u = new URL(url); } catch { anotar('error', `dirección mal formada: ${url}`, archivo, linea); continue; }
    const pagina = u.pathname.slice(new URL(MANIFIESTO.url).pathname.length) || 'index.html';
    if (!fs.existsSync(path.join(dir, pagina))) { anotar('error', `el portal no tiene ${pagina}: ${url}`, archivo, linea); continue; }
    const lang = u.searchParams.get('lang');
    if (lang && !['es', 'en'].includes(lang)) anotar('error', `idioma desconocido (${lang}): ${url}`, archivo, linea);
    if (IDIOMA === 'en') {
      // En la edición inglesa, todas en inglés y con la notación escrita.
      const h = new URLSearchParams(u.hash.slice(1));
      const idioma = h.get('lang') || lang;
      if (idioma !== 'en') { anotar('error', `la edición inglesa enlaza el portal ${idioma ? `con lang=${idioma}` : 'sin idioma'} (lang=en; traduccion/en-enlaces.py): ${url}`, archivo, linea); continue; }
      if (['cpm.html', 'moodle.html', 'examen.html'].includes(pagina) && !h.has('nota')) {
        anotar('error', `sin nota: aunque en inglés el portal ya abre ES · EF · LS · LF, el libro la escribe (añadir nota=en): ${url}`, archivo, linea);
        continue;
      }
    }
    // Sin «#», la página decide sola la notación (y el examen, la semilla): en español, la de los apuntes.
    if (!u.hash && ['cpm.html', 'moodle.html', 'examen.html'].includes(pagina) && (lang || 'es') !== 'en') {
      anotar('error', `sin nota: en español el portal abre la notación de los apuntes, no ES · EF · LS · LF (añadir #lang=es&nota=en): ${url}`, archivo, linea);
      continue;
    }
    if (u.hash && pagina === 'examen.html') {
      // examen.html tiene su propio estado (js/exam-app.js): decode avisa de cualquier clave o valor que no vale.
      const { warning } = require(path.join(dir, 'js', 'exam-app.js')).decode(u.hash);
      if (warning) { anotar('error', `el examen no acepta este estado: ${url}`, archivo, linea); continue; }
      // Sin nota, el examen en español abre la notación de los apuntes (exam-app.js, F6d E8): el libro la escribe.
      const h = new URLSearchParams(u.hash.slice(1));
      if ((h.get('lang') || lang || 'es') !== 'en' && !h.has('nota')) {
        anotar('error', `sin nota: en español el portal abre la notación de los apuntes, no ES · EF · LS · LF (añadir nota=en): ${url}`, archivo, linea);
        continue;
      }
    } else if (u.hash && pagina !== 'index.html') {
      const { warning } = urlstate.decode(u.hash);
      if (warning === 'malformed' || warning === 'unknownParam') {
        anotar('error', `el portal no acepta este estado (${warning === 'malformed' ? 'valor no válido' : 'parámetro desconocido'}): ${url}`, archivo, linea);
        continue;
      }
      // Lo que el portal decide cuando el enlace no lo dice ha cambiado con el tiempo (F6c, F6d, D2): el libro lo escribe.
      // (examen.html va por la rama de arriba, que hace la misma comprobación.)
      if (pagina === 'moodle.html') {
        const h = new URLSearchParams(u.hash.slice(1));
        if ((h.get('lang') || lang || 'es') !== 'en' && !h.has('nota')) {
          anotar('error', `sin nota: en español el portal abre la notación de los apuntes, no ES · EF · LS · LF (añadir nota=en): ${url}`, archivo, linea);
          continue;
        }
      }
      if (pagina === 'cpm.html') {
        const h = new URLSearchParams(u.hash.slice(1));
        const idioma = h.get('lang') || lang || 'es';
        if (idioma !== 'en' && !h.has('nota')) {
          anotar('error', `sin nota: en español el portal abre la notación de los apuntes, no ES · EF · LS · LF (añadir nota=en): ${url}`, archivo, linea);
          continue;
        }
        const v = h.get('v') || 'route';
        if ((v === 'route' || v === 'work') && h.has('step') && !h.has('rl')) {
          anotar('error', `paso sin rl: el portal renumera los pasos de los enlaces antiguos (rl=1 en la red ROY, rl=2 en la PERT): ${url}`, archivo, linea);
          continue;
        }
        // «Desfases» (xk=lag) tiene su propio generador y su versión, lgv (T056).
        const gen = h.get('xk') === 'lag' ? 'lgv' : 'gv';
        if (v === 'ex' && h.has('sd') && !h.has(gen)) {
          anotar('error', `ejercicio con semilla sin ${gen}: si el generador cambia, el portal abriría otro ejercicio sin avisar (añadir ${gen}=1): ${url}`, archivo, linea);
          continue;
        }
        if (v === 'unc' && !h.has('ue')) anotar('notice', `«Duraciones inciertas» sin ue: abre Mecánicas con tres tiempos`, archivo, linea);
      }
    }
    buenos++;
  }
  anotar('notice', `${buenos} de ${lista.length} direcciones del portal válidas`);
}

const lista = enlaces();
const usan = [...new Set(lista.map((e) => e.archivo))];
const usadas = new Set(lista.map((e) => pestana(e.url)).filter(Boolean));
let dir;
try {
  dir = portal();
} catch (e) {
  anotar('error', `no se pudo obtener el portal: ${e.message}`);
}
if (dir) {
  if (IDIOMA === 'en') anotar('notice', 'edición inglesa (en/): la versión del portal y las cifras se comprueban con la española');
  if (!SIN_VERSIONES && !process.env.PNL_PORTAL) comprobarVersion(dir, usan, usadas);
  comprobarEnlaces(dir, lista);
  require('./apendices.cjs')(RAIZ, dir, anotar, REPO);
  if (IDIOMA === 'es') require('./cifras.cjs')(dir, anotar);
  require('./libro-en-portal.cjs')(RAIZ, dir, anotar, IDIOMA);
}

if (process.env.GITHUB_STEP_SUMMARY) {
  fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, `## Comprobaciones frente al portal${IDIOMA === 'en' ? ' (edición inglesa)' : ''}\n\n${resumen.join('\n')}\n`);
}
console.log(`\n${errores ? `${errores} error(es)` : 'Sin errores'}.`);
process.exit(errores ? 1 : 0);
