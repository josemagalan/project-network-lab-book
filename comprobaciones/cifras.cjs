/*
 * Cifras de referencia del libro, recalculadas con el núcleo del portal (js/core). Las direcciones pueden seguir valiendo
 * y el portal dar otras cifras: esta comprobación lo detecta en unos pocos números que el texto da por buenos.
 * Se llama desde comprobar.cjs con la carpeta del portal y la función de anotar. Para añadir una cifra: una entrada más
 * en CIFRAS, con dónde la usa el libro, el valor que da y cómo se calcula.
 */
'use strict';
const path = require('path');

module.exports = function comprobarCifras(dir, anotar) {
  const core = (m) => require(path.join(dir, 'js', 'core', m));
  const P = core('project.js'); const C = core('cpm.js'); const E = core('examples.js');
  const R = core('resource.js'); const RX = core('resex.js'); const B = core('buffers.js');
  const K = core('crash.js'); const KX = core('crashex.js');

  const mecanicas = () => { const ex = E.get('ej6'); const r = P.parse(ex.rows, ex.mode); return C.solve(r.project || r); };
  const operarios = (cap) => {
    const ex = RX.get('mec6'); const r = R.parse(ex.rows, [{ name: 'Operarios', cap: String(cap) }], 'lim');
    return R.optimum(r.project || r).T;
  };
  const colchones = (rule) => {
    const ex = RX.get('ns74'); const r = R.parse(ex.rows, [{ name: 'Técnico', cap: '1' }], 'lim'); const p = r.project || r;
    const s = R.sgs(p, { scheme: 's', dir: 'b', rule: 'slk' });
    return B.place(p, s.S, R.chains(p, s.S, 'b')[0], { rule }).commit;
  };
  const reglaFalla = () => {
    const p = K.parse(KX.get('rf').rows).project; const paso = K.rule(p).find((x) => x.T === 8);
    return `${paso.cost} frente a ${paso.opt}`;
  };

  const CIFRAS = [
    { donde: 'caps. 1, 5 y 6', que: 'duración de Mecánicas', vale: 13, calc: () => mecanicas().duration },
    { donde: 'cap. 5', que: 'ES de H en Mecánicas', vale: 7, calc: () => mecanicas().times.H.ES },
    { donde: 'cap. 12', que: 'la regla frente al óptimo a 8 periodos («Cuando la regla no da el mínimo»)', vale: '85 frente a 83', calc: reglaFalla },
    { donde: 'cap. 13', que: 'duración mínima de Mecánicas con 6 operarios', vale: 14, calc: () => operarios(6) },
    { donde: 'cap. 13', que: 'duración mínima de Mecánicas con 5 operarios', vale: 15, calc: () => operarios(5) },
    { donde: 'cap. 13', que: 'duración mínima de Mecánicas con 7 operarios', vale: 13, calc: () => operarios(7) },
    { donde: 'cap. 13 (13.4)', que: 'fecha comprometida del ejemplo de los colchones con el 50 %', vale: 36, calc: () => colchones('half') },
    { donde: 'cap. 13 (13.4)', que: 'fecha comprometida del ejemplo de los colchones con la raíz', vale: 37, calc: () => colchones('rss') },
  ];

  let buenas = 0;
  for (const c of CIFRAS) {
    let v;
    try { v = c.calc(); } catch (e) { anotar('error', `cifras: no se pudo calcular ${c.que} (${c.donde}): ${e.message}`); continue; }
    if (String(v) === String(c.vale)) buenas++;
    else anotar('error', `cifras: ${c.que} (${c.donde}) es ${v} en el portal; el libro dice ${c.vale}`);
  }
  anotar('notice', `cifras: ${buenas} de ${CIFRAS.length} cifras de referencia coinciden con el portal`);
};
