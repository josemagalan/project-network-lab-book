#!/usr/bin/env node
/*
 * Figuras del capítulo 19, de moodle.html (la página no guarda en la dirección lo que se marca: se marca aquí):
 * - 19-banco.png: «Preguntas por etapas» con lo que viene marcado (etapas 0 a 10, nivel «Media», 10 ejemplares:
 *   120 preguntas en 12 categorías) y el comienzo de la vista previa;
 * - 19-vista.png: la vista previa de la etapa 13 (marcada antes), con «Respuestas que acepta Moodle».
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 19-capturas.cjs  →  19-banco.png y 19-vista.png
 */
'use strict';
const { chromium } = require('playwright');
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1280, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  await pagina.goto(`${BASE}moodle.html?lang=es#v=moodle&lang=es`);
  await pagina.getByText('Se generarán 120 preguntas en 12 categorías.').waitFor();
  await pagina.waitForTimeout(1500);
  await pagina.screenshot({ path: '19-banco.png', clip: { x: 0, y: 70, width: 1280, height: 760 } });
  console.log('19-banco.png');
  await pagina.getByLabel('13 · Probabilidad de un plazo').check();
  await pagina.locator('#mqPvStage').selectOption({ label: '13 · Probabilidad de un plazo' });
  await pagina.getByText('z del plazo de').first().waitFor();
  await pagina.waitForTimeout(1500);
  const vista = pagina.locator('#mqPvStage').locator('xpath=ancestor::*[.//*[contains(., "Respuestas que acepta")]][1]');
  await vista.screenshot({ path: '19-vista.png' });
  console.log('19-vista.png');
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
