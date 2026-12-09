#!/usr/bin/env node
/*
 * Figura del capítulo 2 (L4 de la revisión detallada, 7-12-2026): la mudanza en la ruta de «Del enunciado a la
 * tabla», en el paso 13 de 26 (step=12): la frase de dependencia «El transporte empieza cuando acaban B, C y D»
 * subrayada en el texto, lo que da (B → E, C → E y D → E) y la tabla hasta ese paso.
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 02-capturas.cjs  →  02-ruta.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1280, height: 760 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#v=m0&st=mudanza&mm=route&step=12&nota=en`);
  const fig = pagina.locator('#m0View');
  await fig.waitFor();
  await pagina.waitForTimeout(800);
  // Solo el texto, el paso y la tabla: la rejilla de abajo, sin la barra del enunciado y sin el hueco que deja debajo.
  const caja = await pagina.evaluate(() => {
    const g = document.querySelector('#m0View .m0-grid').getBoundingClientRect();
    const fondo = Math.max(...[...document.querySelectorAll('#m0View .m0-grid > *')].map((e) => e.getBoundingClientRect().bottom));
    return { x: g.x, y: g.y, width: g.width, height: fondo - g.y + 2 };
  });
  await pagina.screenshot({ path: I.salida('02-ruta.png'), clip: caja });
  console.log('02-ruta.png');
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
