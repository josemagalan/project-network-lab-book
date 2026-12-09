#!/usr/bin/env node
/*
 * Figuras del capítulo 5 (L4 de la revisión detallada, 7-12-2026): Mecánicas del Sureste ya calculada, para leer el
 * capítulo sin conexión o en papel.
 * - 05-roy.png: la red ROY con las cuatro fechas de cada actividad (ruta guiada, paso 31 del contador: la última
 *   actividad de la pasada hacia atrás; step=30, rl=1);
 * - 05-pert.png: la red PERT con los tiempos temprano y tardío de cada suceso (ruta PERT, step=24, rl=2);
 * - 05-matriz.png: la matriz de encadenamiento en el mismo paso que 05-roy.png.
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 05-capturas.cjs  →  05-roy.png, 05-pert.png y 05-matriz.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const FIGS = [
  ['05-roy.png', 'v=route&ex=ej6&step=30&rl=1', '#netView svg.net'],
  ['05-pert.png', 'v=route&ex=ej6&graph=aoa&step=24&rl=2', '#netView svg.net'],
  ['05-matriz.png', 'v=route&ex=ej6&step=30&view=matrix&rl=1', '#matrixView table'],
];

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  for (const [archivo, estado, sel] of FIGS) {
    await pagina.goto('about:blank');
    await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(estado)}&nota=en`);
    const fig = pagina.locator(sel).first();
    await fig.waitFor();
    await pagina.waitForTimeout(600);
    // Sin el resaltado del paso (la actividad o el suceso que se acaba de calcular): la red, ya resuelta, sin más.
    await pagina.evaluate(() => {
      for (const c of ['chosen', 'active', 'compared', 'on', 'rowon', 'cellchosen']) {
        document.querySelectorAll('#netView .' + c + ', #matrixView .' + c).forEach((e) => e.classList.remove(c));
      }
      document.querySelectorAll('#netView [marker-end]').forEach((e) => {
        e.setAttribute('marker-end', e.getAttribute('marker-end').replace(/-[ac]\)$/, ')'));
      });
    });
    await fig.screenshot({ path: I.salida(archivo) });
    console.log(archivo);
  }
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
