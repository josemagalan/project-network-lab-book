#!/usr/bin/env node
/*
 * Figura del capítulo 17:
 * - 17-corregir.png: «Ejercicios», Cálculo, fácil, semilla 7, solo los tiempos de actividad (ask=t), con las respuestas
 *   del ejemplo en el enlace (ES de C = 5 y el resto calculado con ese dato); se pulsa «Comprobar» y se enfoca ES de C,
 *   para que se vea su explicación.
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 17-capturas.cjs  →  17-corregir.png
 */
'use strict';
const { chromium } = require('playwright');
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const CORREGIR = 'v=ex&sd=7&lv=easy&ask=t&ans=LYxFh7ERBEQ6LYiGAiFgiGsMhUQh8NiEVihdhpCg8JhcNG8QFoyiUWEUkEUYERDjcOiA2kcNl0UmUli8NIkrmIiGMTEU5ncmmcnhpFlc8GMdnU5GQxoE0ksoI0rn8NpcQqYiqtBoJdPtUpkDrpbjFiLsA&nota=en&gv=1';

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  await pagina.goto(`${BASE}cpm.html?lang=es#${CORREGIR}`);
  await pagina.getByRole('button', { name: 'Comprobar' }).click();
  await pagina.getByText('Nota: 96 %').first().waitFor();
  await pagina.focus('input[aria-label="ES de C"]');
  await pagina.getByText('Con tus datos esperaba 7').first().waitFor();
  await pagina.waitForTimeout(800);
  await pagina.screenshot({ path: '17-corregir.png', clip: { x: 0, y: 70, width: 1440, height: 530 } });
  console.log('17-corregir.png');
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
