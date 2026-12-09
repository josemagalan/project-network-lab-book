#!/usr/bin/env node
/*
 * Figura del capítulo 6 (L4 de la revisión detallada, 7-12-2026): la red de cuatro actividades de la sección
 * «Actividades y caminos críticos» (A 5 y B 3, sin predecesoras; C 2, que espera a A y B; D 4, que espera a B) en el
 * taller, en el paso del camino crítico (step=18, rl=1): las cuatro son críticas, pero B → C no es un camino crítico
 * (B acaba en 3 y C empieza en 5).
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 06-capturas.cjs  →  06-cuatro.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const T = 'A%2C5%2C%2C%3BB%2C3%2C%2C%3BC%2C2%2CA%252C%2520B%2C%3BD%2C4%2CB%2C';

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(`v=work&t=${T}&step=18&rl=1&nota=en`)}`);
  const fig = pagina.locator('#netView svg.net');
  await fig.waitFor();
  await pagina.waitForTimeout(600);
  await fig.screenshot({ path: I.salida('06-cuatro.png') });
  console.log('06-cuatro.png');
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
