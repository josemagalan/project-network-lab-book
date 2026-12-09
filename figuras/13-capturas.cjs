#!/usr/bin/env node
/*
 * Figuras del capítulo 13: Mecánicas del Sureste con los operarios del libro como tabla propia de la pestaña
 * Extensiones → Recursos (v=rs, we=own, wt empaquetada con urlstate; un recurso, «Operarios»).
 * - 13-temprano.png: Gantt y perfil del calendario temprano, modo «Nivelar» (pico 9);
 * - 13-burgess.png: Gantt y perfil del calendario de Burgess (pico 7), con las barras retrasadas marcadas;
 * - 13-limitados.png: Gantt y perfil con 6 operarios, esquema paralelo hacia delante y menor holgura total (14 días),
 *   con la línea de los disponibles y la cadena crítica;
 * - 13-colchones.png: el ejemplo de los colchones de la pestaña (Nicholas y Steyn, un técnico), con el colchón del proyecto
 *   y el de alimentación (regla del 50 %) y la fecha comprometida.
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 13-capturas.cjs  →  13-temprano.png, 13-burgess.png, 13-limitados.png y 13-colchones.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const WT = 'LYxFhbLYiIIiFgihAiGULGMLiEJERdgYiIUREQzhcNiUdhUUgpDjEcjMYiEgEREjA4hcaj0nipFhZBFggi8JGkbk0SlBGhc3ksJh8vnkVI8_msihMkocKl8oJELIs1n1Ch07j8VJNSqk1o9Lq9ErMFJULrcJlwipsmlBLhZEmpImtlq1orETLpdgA';
const MEC = `v=rs&step=0&nota=en&we=own&wt=${WT}`;
const FIGS = [
  ['13-temprano.png', `${MEC}&wr=Operarios%3A&wm=lev`, I.t('Gantt y perfil', 'Gantt chart and profile')],
  ['13-burgess.png', `${MEC}&wr=Operarios%3A&wm=lev&wc=bur`, I.t('Gantt y perfil', 'Gantt chart and profile')],
  ['13-limitados.png', `${MEC}&wr=Operarios%3A6&wm=lim&wc=sgs&ws=pf`, I.t('menor holgura total: 14', 'least total float: 14')],
  ['13-colchones.png', 'v=rs&step=0&nota=en&we=ns74', I.t('Fecha comprometida', 'Committed date')],
];

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  for (const [archivo, estado, titulo] of FIGS) {
    await pagina.goto('about:blank');
    await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(estado)}${/(^|&)nota=/.test(estado) ? '' : '&nota=en'}`);
    const tarjeta = pagina.locator('section.rs-card', { hasText: titulo }).first();
    await tarjeta.waitFor();
    await pagina.waitForTimeout(1200);
    await tarjeta.screenshot({ path: I.salida(archivo) });
    console.log(archivo);
  }
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
