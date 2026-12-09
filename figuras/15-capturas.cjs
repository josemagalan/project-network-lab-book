#!/usr/bin/env node
/*
 * Figuras del capítulo 15 (Un recorrido por el portal):
 * - 15-portada.png: la portada del portal (index.html), lo que se ve al abrirla;
 * - 15-laboratorio.png: el laboratorio (cpm.html) en la ruta guiada de Mecánicas, paso 12 (hacia delante, E), con la
 *   barra de módulos, las pestañas, Ajustes, la red, la explicación del paso y el reproductor;
 * - 15-proyectar.png: el mismo paso en «Proyectar», a 1280 × 720.
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 15-capturas.cjs  →  15-portada.png, 15-laboratorio.png y 15-proyectar.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const PASO = 'v=route&ex=ej6&step=11&rl=1&nota=en';

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const nueva = async (w, h) => {
    const p = await navegador.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2, colorScheme: 'light' });
    p.on('pageerror', (e) => errores.push(e.message));
    return p;
  };

  let pagina = await nueva(1400, 900);
  await pagina.goto(`${BASE}index.html?lang=${I.LANG}`);
  await pagina.waitForTimeout(1200);
  await pagina.screenshot({ path: I.salida('15-portada.png') });
  console.log('15-portada.png');

  await pagina.goto('about:blank');
  await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(PASO)}`);
  await pagina.locator('#netView svg.net').waitFor();
  await pagina.waitForTimeout(1200);
  await pagina.screenshot({ path: I.salida('15-laboratorio.png') });
  console.log('15-laboratorio.png');
  await pagina.close();

  pagina = await nueva(1280, 720);
  await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(PASO)}`);
  await pagina.locator('#netView svg.net').waitFor();
  await pagina.getByRole('button', { name: I.t(/Proyectar/, /Present/) }).first().click();
  await pagina.waitForTimeout(1200);
  await pagina.screenshot({ path: I.salida('15-proyectar.png') });
  console.log('15-proyectar.png');

  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
