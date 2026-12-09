#!/usr/bin/env node
/*
 * Los enunciados propios (own=) de la edición inglesa: la jornada de puertas abiertas del cap. 16.
 * Lee los dos enlaces own= de 16-taller.qmd (español), cambia el texto por el de en/16-taller.qmd (el bloque «> The
 * school is organizing…»), subraya de nuevo los 18 fragmentos sobre las palabras inglesas y pone los nombres ingleses
 * en las tablas; lo empaqueta con el urlstate del portal, lo valida con statement.validate y escribe
 * traduccion/en-enunciados.json ({own español: own inglés}), que en-enlaces.py usa al convertir las direcciones.
 * Si cambia el enunciado inglés (o el español), se vuelve a pasar este guion y después en-enlaces.py.
 * Uso: PNL_PORTAL=../project-network-lab node traduccion/en-enunciados.cjs
 */
'use strict';
const fs = require('fs');
const path = require('path');
const RAIZ = path.join(__dirname, '..');
const PORTAL = path.resolve(process.env.PNL_PORTAL || path.join(RAIZ, '..', 'project-network-lab'));
const U = require(path.join(PORTAL, 'js/core/urlstate.js'));
const S = require(path.join(PORTAL, 'js/core/statement.js'));

const es = fs.readFileSync(path.join(RAIZ, '16-taller.qmd'), 'utf8');
const en = fs.readFileSync(path.join(RAIZ, 'en/16-taller.qmd'), 'utf8');
const texto = en.match(/^> (The school is organizing[^\n]*)$/m)[1];
const palabras = S.tokenize(texto).words.map((w) => w.t);

// Los fragmentos, en el orden del texto: [frase inglesa, lo que marca]
const FRAGMENTOS = [
  ['define the program', { kind: 'activity', act: 'A' }],
  ['2 days', { kind: 'duration', act: 'A', value: 2 }],
  ['With the program defined', { kind: 'precedence', gives: [['A', 'B'], ['A', 'C']] }],
  ['book the hall', { kind: 'activity', act: 'B' }],
  ['1 day', { kind: 'duration', act: 'B', value: 1 }],
  ['design the poster', { kind: 'activity', act: 'C' }],
  ['3 days', { kind: 'duration', act: 'C', value: 3 }],
  ['send the invitations to the high schools', { kind: 'activity', act: 'D' }],
  ['2 days', { kind: 'duration', act: 'D', value: 2 }],
  ['when the poster is ready and the hall is booked', { kind: 'precedence', gives: [['C', 'D'], ['B', 'D']] }],
  ['As soon as the program is known', { kind: 'precedence', gives: [['A', 'E']] }],
  ['prepare the demonstrations', { kind: 'activity', act: 'E' }],
  ['4 days', { kind: 'duration', act: 'E', value: 4 }],
  ['The poster and the demonstrations are prepared by different people, so they can go on at the same time', { kind: 'none' }],
  ['hold the open day', { kind: 'activity', act: 'F' }],
  ['1 day', { kind: 'duration', act: 'F', value: 1 }],
  ['once the invitations have been sent and the demonstrations are ready', { kind: 'precedence', gives: [['D', 'F'], ['E', 'F']] }],
  ['Of course, it cannot be held without a program', { kind: 'precedence', gives: [['A', 'F']] }],
];
const NOMBRES = { A: 'Define the program', B: 'Book the hall', C: 'Design the poster', D: 'Send the invitations',
  E: 'Prepare the demonstrations', F: 'Hold the open day' };

let pos = 0;
const frags = FRAGMENTOS.map(([frase, marca]) => {
  const f = S.tokenize(frase).words.map((w) => w.t);
  for (let i = pos; i <= palabras.length - f.length; i++) {
    if (f.every((t, k) => palabras[i + k] === t)) { pos = i + f.length; return Object.assign({ from: i, to: i + f.length - 1 }, marca); }
  }
  throw new Error(`en-enunciados: no encuentro «${frase}» en el enunciado inglés`);
});

const tabla = {};
const enlaces = [...es.matchAll(/cpm\.html\?lang=es#([^)\s]*own=[^)\s]*)/g)].map((m) => m[1]);
if (enlaces.length !== 2) throw new Error(`en-enunciados: esperaba 2 enlaces own= en 16-taller.qmd y hay ${enlaces.length}`);
for (const h of enlaces) {
  const s = U.decode(h).state;
  s.lang = 'en';
  s.own.lang = 'en';
  s.own.text = texto;
  if (s.own.frags && s.own.frags.length) s.own.frags = frags.map((f) => Object.assign({}, f));
  if (s.own.ref) s.own.ref.rows = s.own.ref.rows.map((r) => Object.assign({}, r, { name: NOMBRES[r.id] }));
  if (s.t) s.t = s.t.map((r) => Object.assign({}, r, { name: NOMBRES[r.id] }));
  if (s.mk) s.mk = frags.map((f) => Object.assign({}, f));
  const nuevo = new URLSearchParams(U.encode(s).replace(/^#/, '')).get('own');
  const v = U.decode('v=m0&st=own&own=' + nuevo).state;
  const filas = (v.own.ref && v.own.ref.rows) || v.t;
  const problemas = S.validate({ lang: 'en', text: texto, frags, ref: { mode: 'pred', rows: filas } }, { strict: true });
  if (problemas.length) throw new Error('en-enunciados: ' + JSON.stringify(problemas));
  if (filas.some((r) => r.name !== NOMBRES[r.id]) || v.own.text !== texto) throw new Error('en-enunciados: no vuelve igual');
  tabla[new URLSearchParams(h).get('own')] = nuevo;
}
fs.writeFileSync(path.join(__dirname, 'en-enunciados.json'), JSON.stringify(tabla, null, 1) + '\n');
console.log(`en-enunciados.cjs: ${Object.keys(tabla).length} enunciados, ${frags.length} subrayados`);
