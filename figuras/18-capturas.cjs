#!/usr/bin/env node
/*
 * Figuras del capítulo 18:
 * - 18-examen.png: examen.html con el examen del congreso (nivel medio, semilla 21, las partes del capítulo 10 sin la
 *   holgura de seguridad) en tres modelos: a la izquierda, los controles; a la derecha, la primera hoja del enunciado.
 * - 18-rubrica.png: la segunda hoja de la rúbrica del mismo examen (Tiempos, Holguras y caminos críticos), con los
 *   números de cada criterio y el ejemplo de error consecuente del modelo.
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 18-capturas.cjs  →  18-examen.png y 18-rubrica.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const CONGRESO = `lang=${I.LANG}&nota=en&ep=stmt-roy-pert-times-floats-tcl-read&sd=21&eq=floats.sf&em=3`;

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));

  await pagina.goto(`${BASE}examen.html#${CONGRESO}`);
  await pagina.getByText(I.t('Modelo A · semilla 21 · 9 páginas en A4', 'Form A · seed 21 · 9 pages on A4')).waitFor();
  await pagina.waitForTimeout(800);
  await pagina.screenshot({ path: I.salida('18-examen.png'), clip: { x: 0, y: 0, width: 1440, height: 900 } });
  console.log('18-examen.png');

  await pagina.setViewportSize({ width: 1440, height: 1400 });
  await pagina.goto('about:blank');
  await pagina.goto(`${BASE}examen.html#${CONGRESO}&dv=r`);
  await pagina.getByText(I.t('Modelo A · semilla 21 · 3 páginas en A4', 'Form A · seed 21 · 3 pages on A4')).waitFor();
  await pagina.waitForTimeout(800);
  const hoja = pagina.locator('.xm-pagebox').nth(1);
  await hoja.evaluate((el) => el.scrollIntoView({ block: 'start' }));
  await pagina.waitForTimeout(300);
  const caja = await hoja.boundingBox();
  // Solo la mitad de arriba de la hoja: lo de abajo está en blanco.
  await pagina.screenshot({ path: I.salida('18-rubrica.png'), clip: { x: caja.x, y: caja.y, width: caja.width, height: Math.round(caja.height * 0.58) } });
  console.log('18-rubrica.png');

  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
