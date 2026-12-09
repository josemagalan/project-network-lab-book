#!/usr/bin/env node
/*
 * Figuras del capítulo 11: Mecánicas del Sureste con los tres desfases del libro (A → E FS+2; I → J SS+1 y FF+1;
 * D → K FS−2) como tabla propia de la pestaña Extensiones → Desfases (v=gpr, qe=own, qt empaquetada con urlstate).
 * - 11-roy.png: la red ROY con las etiquetas de las relaciones (qn=roy);
 * - 11-pert.png: la red PERT con actividades partidas, esperas y ficticias (qn=pert);
 * - 11-gantt.png: el Gantt a fechas tempranas con una flecha por relación (qg=1).
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 11-capturas.cjs  →  11-roy.png, 11-pert.png y 11-gantt.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const QT = 'LYxFhbLYiIIiFgiGUIEUMERdgYiIUMGcOhMPiJDhkLi8XiEFIkMHEWhsfERFhg0hhBEBGKYrGQsEETj0RI0Uhk0ksRI8bnMyjU1gpIhgxhhFmU3oQiJM-hNIlsyntLJU4hJJEBTl8CEFYIxGFdGpZLosMIktKYtmIgJEyqseLpdgA';
const FIGS = [
  ['11-roy.png', `v=gpr&step=0&nota=en&qe=own&qt=${QT}&qn=roy`, '#gprRoy svg.net'],
  ['11-pert.png', `v=gpr&step=0&nota=en&qe=own&qt=${QT}&qn=pert`, '#gprPert svg.net'],
  ['11-gantt.png', `v=gpr&step=0&nota=en&qe=own&qt=${QT}&qn=roy&qg=1`, '#gprGanttSvg'],
];

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  for (const [archivo, estado, sel] of FIGS) {
    await pagina.goto('about:blank');
    await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(estado)}${/(^|&)nota=/.test(estado) ? '' : '&nota=en'}`);
    const fig = pagina.locator(sel);
    await fig.waitFor();
    await pagina.waitForTimeout(800);
    await fig.screenshot({ path: I.salida(archivo) });
    console.log(archivo);
  }
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
