/*
 * Idioma de las capturas del portal (T3 de la traducción, claude/plan-traduccion.md). Lo comparten los guiones
 * NN-capturas.cjs:
 *   PNL_LANG=en node 05-capturas.cjs   →  ../en/figuras/05-roy.png…, con el portal en inglés
 *   node 05-capturas.cjs               →  05-roy.png…, en español (como siempre)
 * - LANG: 'es' o 'en'.
 * - t(es, en): el texto que se espera en la página (waitFor, hasText), en el idioma de la captura.
 * - salida(nombre): dónde se escribe la captura (figuras/ o en/figuras/).
 * - estado(hash): el estado del laboratorio en el idioma de la captura: en inglés, los nombres de las actividades de
 *   t= y de los recursos de wr= pasan al inglés con la misma tabla que los enlaces del libro (traduccion/en-enlaces.py).
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const LANG = process.env.PNL_LANG === 'en' ? 'en' : 'es';
const t = (es, en) => (LANG === 'en' ? en : es);

function salida(nombre) {
  if (LANG === 'es') return nombre;
  const dir = path.join(__dirname, '..', 'en', 'figuras');
  fs.mkdirSync(dir, { recursive: true });
  return path.join(dir, nombre);
}

const ENLACES = path.join(__dirname, '..', 'traduccion', 'en-enlaces.py');
const PORTAL = 'https://josemagalan.github.io/project-network-lab/cpm.html';
function estado(hash) {
  if (LANG === 'es') return hash;
  const codigo = [
    'import importlib.util, sys',
    `spec = importlib.util.spec_from_file_location("e", ${JSON.stringify(ENLACES)})`,
    'm = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)',
    'def avisar(x): sys.stderr.write("idioma.cjs: " + x + "\\n")',
    'print(m.convertir_url(sys.argv[1], avisar))',
  ].join('\n');
  const url = execFileSync('python3', ['-c', codigo, `${PORTAL}#${hash}`], { encoding: 'utf8' }).trim();
  return url.slice(url.indexOf('#') + 1);
}

module.exports = { LANG, t, salida, estado };
