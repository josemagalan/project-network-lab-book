#!/usr/bin/env node
/*
 * Pares español–inglés de los textos del portal, para traducir el libro (T4 de claude/plan-traduccion.md): el texto de
 * la interfaz se copia del portal en inglés, nunca se traduce de nuevo.
 *
 * Recorre en paralelo dict.es y dict.en de js/i18n.js (con los js/i18n-*.js) y cualquier objeto { es, en } de
 * js/i18n-*.js, js/learn*.js, js/portal-content.js y los ejemplos de js/core (títulos y nombres de actividades), y
 * escribe una línea por par: «clave<TAB>español<TAB>inglés», sin etiquetas HTML. Los textos con huecos ({n}) salen tal cual.
 *
 * Uso: PNL_PORTAL=/ruta/al/portal node traduccion/portal-textos.cjs > portal-es-en.tsv
 *      … --buscar «texto»   solo los pares cuyo español o inglés contienen el texto (sin distinguir mayúsculas)
 */
'use strict';
const fs = require('fs');
const path = require('path');

const REPO = path.resolve(__dirname, '..');
const PORTAL = path.resolve(process.env.PNL_PORTAL
  || ['project-network-lab', 'Redes de proyectos'].map((d) => path.join(REPO, '..', d)).find((d) => fs.existsSync(path.join(d, 'js', 'i18n.js')))
  || path.join(REPO, '..', 'project-network-lab'));
const js = path.join(PORTAL, 'js');
const limpio = (s) => String(s).replace(/<[^>]+>/g, '').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();
const cargar = (f) => { try { return require(f); } catch { return null; } };

const pares = new Map();
function par(clave, es, en) {
  if (typeof es !== 'string' || typeof en !== 'string') return;
  const a = limpio(es); const b = limpio(en);
  if (!a || !b || a === b) return;
  const k = `${a}\t${b}`;
  if (!pares.has(k)) pares.set(k, clave);
}
function paralelo(clave, es, en, vistos = new Set()) {
  if (typeof es === 'string') { par(clave, es, en); return; }
  if (!es || !en || typeof es !== 'object' || typeof en !== 'object' || vistos.has(es)) return;
  vistos.add(es);
  for (const k of Object.keys(es)) if (k in en) paralelo(clave ? `${clave}.${k}` : k, es[k], en[k], vistos);
}
function bilingues(clave, o, vistos = new Set()) {
  if (!o || typeof o !== 'object' || vistos.has(o)) return;
  vistos.add(o);
  if ('es' in o && 'en' in o) { paralelo(clave, o.es, o.en); return; }
  for (const k of Object.keys(o)) bilingues(clave ? `${clave}.${k}` : k, o[k], vistos);
}

const I = cargar(path.join(js, 'i18n.js'));
for (const f of fs.readdirSync(js).filter((f) => /^(?:i18n-.*|learn.*|portal-content)\.js$/.test(f))) {
  const m = cargar(path.join(js, f));
  bilingues(f.replace(/\.js$/, ''), m);
}
if (I) paralelo('dict', I.dict.es, I.dict.en);
for (const f of fs.readdirSync(path.join(js, 'core')).filter((f) => f.endsWith('.js'))) {
  const m = cargar(path.join(js, 'core', f));
  bilingues(`core/${f.replace(/\.js$/, '')}`, m);
  // Nombres en tuplas: tp('A', 2, 3, 6, '', 'Materiales de X e Y', 'Materials for X and Y'), ['A', 3, '', 'Inventario', 'Inventory']
  const src = fs.readFileSync(path.join(js, 'core', f), 'utf8');
  for (const t of src.matchAll(/'([^'\n]{2,})',\s*'([^'\n]{2,})'\s*[\])]/g)) par(`core/${f.replace(/\.js$/, '')}`, t[1], t[2]);
}

const i = process.argv.indexOf('--buscar');
const filtro = i > 0 ? String(process.argv[i + 1] || '').toLowerCase() : '';
for (const [k, clave] of pares) {
  if (filtro && !k.toLowerCase().includes(filtro)) continue;
  console.log(`${clave}\t${k}`);
}
