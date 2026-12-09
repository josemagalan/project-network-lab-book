'use strict';
/*
 * Comprobación de los apéndices frente al portal (D037). La usa comprobar.cjs con la misma copia del portal, para la
 * edición española (raiz = la raíz del repositorio) o la inglesa (raiz = en/). glosario.txt es uno para las dos (repo).
 * - Notaciones (a-notaciones.qmd): cada sigla de NOTATION y EVENT_NOTATION (js/i18n.js) y de ES_NAME (js/core/gpr.js)
 *   tiene que estar en una fila «| anglosajona | española |» de las tablas del apéndice.
 * - Glosario (apendices/glosario.txt): el texto del tercer campo de cada término (una expresión regular) tiene que
 *   aparecer en los textos del portal en inglés: dict.en de js/i18n*.js y las ramas «en» de js/learn*.js.
 */
const fs = require('fs');
const path = require('path');

function textosIngles(dir) {
  const js = path.join(dir, 'js');
  const I = require(path.join(js, 'i18n.js'));
  for (const f of fs.readdirSync(js).filter((f) => /^i18n-.*\.js$/.test(f))) require(path.join(js, f));
  const salida = [];
  const todo = (o) => { if (typeof o === 'string') salida.push(o); else if (o && typeof o === 'object') for (const k in o) todo(o[k]); };
  const ramasEn = (o) => { if (o && typeof o === 'object') for (const k in o) { if (k === 'en') todo(o[k]); else ramasEn(o[k]); } };
  todo(I.dict.en);
  for (const f of fs.readdirSync(js).filter((f) => /^learn.*\.js$/.test(f))) ramasEn(require(path.join(js, f)));
  return { I, texto: salida.join('\n') };
}

module.exports = function comprobarApendices(raiz, dir, anotar, repo = raiz) {
  let I; let texto;
  try { ({ I, texto } = textosIngles(dir)); } catch (e) { anotar('error', `no se pudieron leer los textos del portal: ${e.message}`); return; }
  // Notaciones
  const archivo = 'a-notaciones.qmd';
  const qmd = fs.readFileSync(path.join(raiz, archivo), 'utf8');
  const pares = [];
  const src = fs.readFileSync(path.join(dir, 'js', 'i18n.js'), 'utf8');
  const sacar = (nombre) => {
    const m = src.match(new RegExp(`const ${nombre} = (\\{[\\s\\S]*?\\n  \\});`));
    return m ? Function(`return ${m[1]}`)() : null;
  };
  const NOT = sacar('NOTATION'); const EV = sacar('EVENT_NOTATION');
  if (!NOT || !EV) { anotar('error', 'no se encontraron NOTATION o EVENT_NOTATION en js/i18n.js del portal'); return; }
  for (const k of Object.keys(NOT.en)) pares.push([NOT.en[k], NOT.es[k]]);
  for (const k of Object.keys(EV.en)) pares.push([EV.en[k], EV.es[k]]);
  const gpr = fs.readFileSync(path.join(dir, 'js', 'core', 'gpr.js'), 'utf8').match(/const ES_NAME = (\{[^}]*\});/);
  if (gpr) for (const [en, es] of Object.entries(Function(`return ${gpr[1]}`)())) pares.push([en, es]);
  else anotar('error', 'no se encontró ES_NAME en js/core/gpr.js del portal');
  let malas = 0;
  for (const [en, es] of pares) {
    if (!qmd.includes(`| ${en} | ${es} |`)) { anotar('error', `la notación ${en} ↔ ${es} del portal no está en el apéndice`, archivo); malas++; }
  }
  // Glosario
  const glos = 'apendices/glosario.txt';
  const lineas = fs.readFileSync(path.join(repo, glos), 'utf8').split('\n');
  let buscados = 0; let faltan = 0;
  lineas.forEach((l, i) => {
    if (!l.trim() || l.startsWith('#')) return;
    const c = l.split('|').map((x) => x.trim());
    if (!c[2]) return;
    buscados++;
    if (!new RegExp(c[2], 'i').test(texto)) { anotar('error', `«${c[1]}» (${c[0]}) no aparece en el portal en inglés`, glos, i + 1); faltan++; }
  });
  // Direcciones (c-direcciones.qmd, L7): cada parámetro de las tablas existe en el portal: en KEYS de js/core/urlstate.js
  // (laboratorio) o, en la sección del examen, en KEYS de js/exam-app.js. Y al revés: los que el libro usa en sus enlaces
  // están en el apéndice (lo comprueba comprobar.cjs con la lista de direcciones).
  const dirArch = 'c-direcciones.qmd';
  const claves = (f) => {
    const m = fs.readFileSync(path.join(dir, 'js', ...f), 'utf8').match(/const KEYS = (\[[^\]]*\]);/);
    return m ? new Set(Function(`return ${m[1]}`)()) : null;
  };
  const LAB = claves(['core', 'urlstate.js']); const EXA = claves(['exam-app.js']);
  let params = 0; let noHay = 0;
  if (!LAB || !EXA) anotar('error', 'no se encontraron las KEYS de urlstate.js o de exam-app.js del portal');
  else {
    let examen = false;
    fs.readFileSync(path.join(raiz, dirArch), 'utf8').split('\n').forEach((l, i) => {
      if (/^## /.test(l)) examen = /\{#sec-direcciones-examen\}/.test(l);
      const m = l.match(/^\| ((?:`[a-z]+`(?:, )?)+) \|/);
      if (!m) return;
      for (const k of m[1].match(/`([a-z]+)`/g).map((x) => x.slice(1, -1))) {
        params++;
        if (!(examen ? EXA : LAB).has(k)) { anotar('error', `el parámetro ${k} del apéndice no existe en el portal`, dirArch, i + 1); noHay++; }
      }
    });
  }
  // Al revés: lo que usan los enlaces del libro está en el apéndice (salvo lo que guarda el portal solo: ans y own).
  const enApendice = { lab: new Set(['ans', 'own']), exa: new Set(['eh', 'ea', 'pp', 'es', 'pt']) };
  {
    let examen = false;
    for (const l of fs.readFileSync(path.join(raiz, dirArch), 'utf8').split('\n')) {
      if (/^## /.test(l)) examen = /\{#sec-direcciones-examen\}/.test(l);
      const m = l.match(/^\| ((?:`[a-z]+`(?:, )?)+) \|/);
      if (m) for (const k of m[1].match(/`([a-z]+)`/g)) (examen ? enApendice.exa : enApendice.lab).add(k.slice(1, -1));
    }
  }
  const sinDoc = new Set();
  for (const f of fs.readdirSync(raiz).filter((x) => x.endsWith('.qmd'))) {
    const t = fs.readFileSync(path.join(raiz, f), 'utf8');
    for (const m of t.matchAll(/project-network-lab\/(cpm|examen|moodle)\.html[^#)\s]*#([^)\s"]*)/g)) {
      const conjunto = m[1] === 'examen' ? enApendice.exa : enApendice.lab;
      for (const par of m[2].split('&')) { const k = par.split('=')[0]; if (k && !conjunto.has(k)) sinDoc.add(`${m[1]}.html: ${k}`); }
    }
  }
  for (const k of sinDoc) anotar('error', `el libro usa el parámetro ${k}, que no está en el apéndice de las direcciones`, dirArch);
  anotar('notice', `apéndices: ${pares.length - malas} de ${pares.length} siglas, ${buscados - faltan} de ${buscados} términos del glosario y ${params - noHay} de ${params} parámetros de las direcciones coinciden con el portal`);
};
