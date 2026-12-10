#!/usr/bin/env node
/*
 * Figuras del capítulo 12: Mecánicas del Sureste con los puntos urgentes y los costes del libro como tabla propia de la
 * pestaña Extensiones → Coste–tiempo (v=ct, ke=own, kt empaquetada con urlstate).
 * - 12-compresion.png: la tabla «Compresión: la regla y el óptimo», con indirectos de 5 por día (kc=,5,,,);
 * - 12-curva.png: la curva de costes con los mismos indirectos (mínimo a 10 días);
 * - 12-gantt.png: el Gantt a 9 días (kd=9, kg=1), con las actividades acortadas marcadas.
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 12-capturas.cjs  →  12-compresion.png, 12-curva.png y 12-gantt.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const KT = 'LYxFhbLYiIIiFgihAiGULGMLGkLHELERdgYiIUUhIzh0LG0OGEUi0FIcahkdjcQkUXIkmicJj8JGMhmUNhMVi5FhZBFggjMJiMphMvEQxm0KkYiI0Ln4ijkJo41iUrgpHpk9ktQhdHoIirs4gpIhZFntLmUok9am9JJNjss9q1qoseh1PpEXJULttCtIiG8gqgiJcLIk9JE9vNnxVOhd2ipdLsA';
const FIGS = [
  ['12-compresion.png', `v=ct&step=0&nota=en&ke=own&kt=${KT}&kc=%2C5%2C%2C%2C`, I.t('Compresión: la regla y el óptimo', 'Crashing: the rule and the optimum')],
  ['12-curva.png', `v=ct&step=0&nota=en&ke=own&kt=${KT}&kc=%2C5%2C%2C%2C`, I.t('Curva de costes', 'Cost curve')],
  ['12-gantt.png', `v=ct&step=0&nota=en&ke=own&kt=${KT}&kd=9&kn=roy&kg=1`, I.t('Gantt a 9', 'Gantt at 9')],
];

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  for (const [archivo, estado, titulo] of FIGS) {
    await pagina.goto('about:blank');
    await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(estado)}${/(^|&)nota=/.test(estado) ? '' : '&nota=en'}`);
    const tarjeta = pagina.locator('section.ct-card', { hasText: titulo }).first();
    await tarjeta.waitFor();
    await pagina.waitForTimeout(1200);
    if (archivo === '12-compresion.png') {
      // La tabla es más ancha que la tarjeta y se cortaba por la derecha (P/b y Total): la tarjeta se ensancha a la tabla.
      await tarjeta.evaluate((e) => { e.style.width = 'max-content'; e.style.maxWidth = 'none'; e.style.position = 'relative'; e.style.zIndex = '10'; });
      await pagina.waitForTimeout(300);
    }
    if (archivo === '12-gantt.png') {
      // El Gantt ocupa solo la parte izquierda de su tarjeta: se recorta al ancho del dibujo.
      await tarjeta.scrollIntoViewIfNeeded();
      const caja = await tarjeta.boundingBox();
      const dibujo = await tarjeta.locator('svg').first().boundingBox();
      const ancho = Math.min(caja.width, dibujo.x + dibujo.width - caja.x + 24);
      await pagina.screenshot({ path: I.salida(archivo), clip: { x: caja.x, y: caja.y, width: ancho, height: caja.height } });
    } else {
      await tarjeta.screenshot({ path: I.salida(archivo) });
    }
    console.log(archivo);
  }
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
