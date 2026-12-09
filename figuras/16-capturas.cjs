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
const PREP_ES = 'v=m0&st=own&own=LYxFgiMpzEUDJhhEEFMZ1MpshRvORnMJuNJ6hR1N0KNUSjZkhRkMogOEOOR0MJzEBhMRpMsnlIuEBMN8kORpNsvmsFEEiMxpixyhZsmxvM5yMJthQoIIsEAynrDVspFMyIZvN1DotHpMhMs_ixkN9ONBhPIgOMOEBygsvOxhoUPEBzMJsYazrMilZjOhvlQoIVOGNRqYpEFnMhpOZlYaxuFaMdwOlyFBDpwzwlUmUJlVAOxplBjNNYnkKNl-EFAOZ00B1vt_IlOqBkqVUucjMpuO21rMNitiyGSuUFOjDUIgNmKvuHrV0u14tdtOVvsUyIu9OsV5eLEBjrBvMe4ohwOVGpFKp2nlUQMUSMN9m-o8hlOFwitzOsqkRtvx0pGiaRfxFU4NGZHNVQgEVRGRSdclnRB-hlfxq3_aMbk8epNn0fZWRwS8c1YSlPXKUBKBzU5KVSWhaklGVIlZGlQmmQodhlHpm0cR4YUgCAKBGYJmWGdx4RsGUYlId12RucB3FlVluWfjtNYQalumgGGAIXSqD4ift_YVgFC2rcaHVsfVSEgHNMhQRJ-ItatYwgG5NYtXqRJGUgcncHNQAgRpW3nGELkHCJBxuHUbBsCyh6JCwWxbCIQaEDKhKEERX1AjFWnkeZXQiF2jgiEKhAxoSkkDFJ0lvXFRHOXcbqfqEQ6EDOpqWYpjGOqx3XCGysaQESk6EEIIKzQN15RUKVGeleWUFr8IhFoQNK2QMUJmfaypdhKX5Yhaz6gpARqkpaCaEEND54Y9EAgR0ckfGGn6gCJ8xkqQMQtDEMw6GEOlNDENb5DYOhkv4OgyCwMQ3C0MgwDocA6xEQQ8EIK8TZYMgzwwN78DpgQyDkLQzw7BRCDpAgzDLIg0x1lgzDbIscwUQw6DMLAzDgLQ0DLHWxDQNM6DXBA6ETBwsDTMA1wPEMREMPBECsQtPCwNcLDbPNMv4PIDDbAQ2xy_dcyEN8kDoRQ6DQLA3vgOMDG4LA4wsOA4x2Pw5DALQ5DHQxGycLA5yoMQwyzWREDwRgrEXh8JDDAQxDHWMR1q4xdQA&mm=prepare';
// La misma página en inglés: el enunciado traducido y subrayado de nuevo (como el primer enlace own= de en/16-taller.qmd)
const PREP_EN = 'v=m0&st=own&own=LYxFgiMpuEUDKhoMogOZjNBvN5sEBpOYgN5yM5hNxpPRpNxnEEaixwgogMhhPIuEEJhZmNJyOZ0EB0NEekEUmZvkxllxuhc0hZwORvM5yMJtEAoIIsEAyk0oOYplRXNM0mcKEFColGpBknkeMpkplAPIgNBhO0_nRiiBrq8Ls5siQoIVMGNPPIpkJuMk7OZpM5ut9ZN8xMpypJDpgzvFRlUsspzgt9oETNx2qphOhpN5uip0nWVmpnNEMh0QNkVFBEplOk55qIgO8KwWVOGFOmHicVORlMJkssaylYuMSnFsN5rsMqIMVOcQwRhz9YrVFo-7EBrNxvO5usdYNhhMUVoRlOBh3uDrxtzsxo2b9tJItMGmNqUr6m43XC9Rl9meHR72cZ5IXpeV529X0YllGQaRmGZh0FTJJBvHAbBlUxz1vWUY0iGdOmdSFMmVHNR0_GkbRlY9CllQ8bHDQuFUla9SRGXZeF6Z0Y0_VhHmYHRmoDRVZ1pCAYhlSVkhuTJ_GVet7YBkF8XoQtvW_SkIBPGYIBjG8dUwhhE0yh0bnbTKR1mGWL2yVVDx1kxWVDdYbQuQcIkHG4dVyCyeZ7FsWwiEGdgynadhEV9PmDdVXAiF0LKAEKdgxnagkDEJbWDcWjaPCIQ52DOlKGGVf2Bop-hypugBEoOdhCCCnkDFNk2Dj5mXwZ6qQiEWdg0qFAxQb2CI8QuT4AgJ7a5EakqGCCu0DEhEYwSOM0oo2jgieUZKSDILQxDQOhhDpSwxDa3Q3DoZLiDoMgsDEOAtDIMQ6HAOr1EEPBCCu92KDINbwue4V1DIOQtDMMLoDoQg6QIM7cDO37hYoM7lDO57pEMOgzCwM8EDQNbgDprA0DcLQ0DjCBEusLA0wQNcnvS9RDDwRArELMwsDXBA2x_MLiDx8w2u8N8HuF8w3twNwzwgRQ6DQLA3DQLQ5DIOneDnUQ5wAOo2DnBAxDDB7pEbC7tDAMbdDG8s9EQPBGCsRdtu0Mbc3PB89veyhdQA&mm=prepare';
const PREP = I.LANG === 'en' ? PREP_EN : PREP_ES;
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
