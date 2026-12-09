#!/usr/bin/env node
/*
 * Figuras del capítulo 16, con la jornada de puertas abiertas (enunciado y tabla escritos para el libro):
 * - 16-taller.png: la tabla en el taller (v=work, t=…), con la columna de posteriores calculada y «Tabla correcta»;
 * - 16-preparar.png: «Preparar un enunciado» (v=m0, st=own, mm=prepare) con el texto subrayado, la tabla de
 *   referencia, la validación y «Compartir».
 * Usa Playwright (Chromium). Por defecto captura el portal publicado; con PNL_PORTAL_URL, una copia local.
 * Uso, desde figuras/: node 16-capturas.cjs  →  16-taller.png y 16-preparar.png
 */
'use strict';
const { chromium } = require('playwright');
const I = require('./idioma.cjs');   // PNL_LANG=en: portal en inglés y salida en ../en/figuras/
const BASE = process.env.PNL_PORTAL_URL || 'https://josemagalan.github.io/project-network-lab/';
const WORK = 'v=work&t=A%2C2%2C%2CDefinir%2520el%2520programa%3BB%2C1%2CA%2CReservar%2520el%2520sal%25C3%25B3n%3BC%2C3%2CA%2CDise%25C3%25B1ar%2520el%2520cartel%3BD%2C2%2CB%2520C%2CEnviar%2520las%2520invitaciones%3BE%2C4%2CA%2CPreparar%2520las%2520demostraciones%3BF%2C1%2CD%2520E%2CCelebrar%2520la%2520jornada&mode=pred';
// «Preparar un enunciado» con el texto, los subrayados y la tabla de referencia (empaquetados con urlstate), como en el capítulo
const PREP = 'v=m0&st=own&own=LYxFgiMpzEUDJhhEEFMZ1MpshRvORnMJuNJ6hR1N0KNUSjZkhRkMogOEOOR0MJzEBhMRpMsnlIuEBMN8kORpNsvmsFEEiMxpixyhZsmxvM5yMJthQoIIsEAynrDVspFMyIZvN1DotHpMhMs_ixkN9ONBhPIgOMOEBygsvOxhoUPEBzMJsYazrMilZjOhvlQoIVOGNRqYpEFnMhpOZlYaxuFaMdwOlyFBDpwzwlUmUJlVAOxplBjNNYnkKNl-EFAOZ00B1vt_IlOqBkqVUucjMpuO21rMNitiyGSuUFOjDUIgNmKvuHrV0u14tdtOVvsUyIu9OsV5eLEBjrBvMe4ohwOVGpFKp2nlUQMUSMN9m-o8hlOFwitzOsqkRtvx0pGiaRfxFU4NGZHNVQgEVRGRSdclnRB-hlfxq3_aMbk8epNn0fZWRwS8c1YSlPXKUBKBzU5KVSWhaklGVIlZGlQmmQodhlHpm0cR4YUgCAKBGYJmWGdx4RsGUYlId12RucB3FlVluWfjtNYQalumgGGAIXSqD4ift_YVgFC2rcaHVsfVSEgHNMhQRJ-ItatYwgG5NYtXqRJGUgcncHNQAgRpW3nGELkHCJBxuHUbBsCyh6JCwWxbCIQaEDKhKEERX1AjFWnkeZXQiF2jgiEKhAxoSkkDFJ0lvXFRHOXcbqfqEQ6EDOpqWYpjGOqx3XCGysaQESk6EEIIKzQN15RUKVGeleWUFr8IhFoQNK2QMUJmfaypdhKX5Yhaz6gpARqkpaCaEEND54Y9EAgR0ckfGGn6gCJ8xkqQMQtDEMw6GEOlNDENb5DYOhkv4OgyCwMQ3C0MgwDocA6xEQQ8EIK8TZYMgzwwN78DpgQyDkLQzw7BRCDpAgzDLIg0x1lgzDbIscwUQw6DMLAzDgLQ0DLHWxDQNM6DXBA6ETBwsDTMA1wPEMREMPBECsQtPCwNcLDbPNMv4PIDDbAQ2xy_dcyEN8kDoRQ6DQLA3vgOMDG4LA4wsOA4x2Pw5DALQ5DHQxGycLA5yoMQwyzWREDwRgrEXh8JDDAQxDHWMR1q4xdQA&mm=prepare';
const FIGS = [
  ['16-taller.png', WORK, I.t('Tabla correcta: 6 actividades', 'The table is correct: 6 activities'), 640],
  ['16-preparar.png', PREP, I.t('Listo para compartir', 'Ready to share'), 790],
];

(async () => {
  const navegador = await chromium.launch();
  const errores = [];
  const pagina = await navegador.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2, colorScheme: 'light' });
  pagina.on('pageerror', (e) => errores.push(e.message));
  for (let [archivo, estado, texto, alto] of FIGS) {
    // En inglés, «Prepare a statement» necesita el enunciado de la jornada traducido y subrayado de nuevo (los dos
    // enlaces own= del cap. 16, a mano): hasta entonces, PREP es el español y no se captura.
    if (I.LANG === 'en' && archivo === '16-preparar.png' && !process.env.PNL_PREP_EN) {
      console.log('16-preparar.png: pendiente (rehacer el enunciado en inglés; PNL_PREP_EN=<estado> para capturarlo)');
      continue;
    }
    if (I.LANG === 'en' && archivo === '16-preparar.png') estado = process.env.PNL_PREP_EN;
    await pagina.goto('about:blank');
    await pagina.goto(`${BASE}cpm.html?lang=${I.LANG}#${I.estado(estado)}${/(^|&)nota=/.test(estado) ? '' : '&nota=en'}`);
    await pagina.getByText(texto).first().waitFor();
    await pagina.waitForTimeout(1000);
    await pagina.screenshot({ path: I.salida(archivo), clip: { x: 0, y: 70, width: 1440, height: alto } });
    console.log(archivo);
  }
  await navegador.close();
  if (errores.length) { console.error(errores.join('\n')); process.exit(1); }
})();
