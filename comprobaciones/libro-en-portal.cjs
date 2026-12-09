/*
 * Enlaces del portal al libro (F6n del portal): js/core/booklinks.js guarda, para cada capítulo, su archivo, su número y su
 * título, y para cada sección, su ancla y su título. Esta comprobación los busca en los .qmd del libro y falla si un archivo,
 * un ancla, un título o un número ya no coinciden: así, renombrar una sección no deja enlaces rotos en el portal.
 * Se llama desde comprobar.cjs con la carpeta de los .qmd, la del portal, la función de anotar y el idioma.
 *
 * Edición inglesa (idioma «en», raiz = en/): el mismo mapa, con los títulos de EDITIONS.en (R4f). Mientras sea null, el
 * portal enlaza en inglés la edición española y aquí solo se anota; al rellenarlo (T6), su base tiene que ser la de /en/,
 * y cada título inglés, el del capítulo o la sección de en/ con la misma ancla. Los que falten se quedan en español en
 * el portal: se anotan como aviso.
 */
'use strict';
const fs = require('fs');
const path = require('path');

// Título de un encabezado sin la marca de nivel ([[Básico]{.largo}[B]{.corto}]{.nivel …}) ni los atributos.
const limpio = (s) => s.replace(/\[\[[^\]]*\]\{\.largo\}\[[^\]]*\]\{\.corto\}\]\{[^}]*\}/g, '').replace(/\{[^}]*\}\s*$/, '').trim();

module.exports = function comprobarLibroEnPortal(raiz, dir, anotar, idioma = 'es') {
  const archivo = path.join(dir, 'js', 'core', 'booklinks.js');
  if (!fs.existsSync(archivo)) { anotar('notice', 'el portal aún no tiene js/core/booklinks.js (enlaces al libro): no se comprueba'); return; }
  const B = require(archivo);
  const titulos = new Map();   // archivo → { capitulo: título, anclas: Map(ancla → título) }
  const leer = (base) => {
    if (titulos.has(base)) return titulos.get(base);
    const f = path.join(raiz, `${base}.qmd`);
    if (!fs.existsSync(f)) { titulos.set(base, null); return null; }
    const info = { capitulo: null, anclas: new Map() };
    for (const linea of fs.readFileSync(f, 'utf8').split('\n')) {
      const m = /^(#{1,3}) (.*?)\{#(sec-[^\s}]+)[^}]*\}\s*$/.exec(linea);
      if (!m) continue;
      if (m[1] === '#' && !info.capitulo) info.capitulo = limpio(m[2]);
      info.anclas.set(m[3], limpio(m[2]));
    }
    titulos.set(base, info);
    return info;
  };
  let bien = 0; let total = 0;
  // El portal escribe el apóstrofo tipográfico (’), como lo muestra el libro generado.
  const tipo = (s) => s.replace(/'/g, '’');
  if (idioma === 'en') {
    const E = B.EDITIONS && B.EDITIONS.en;
    if (!E) { anotar('notice', 'enlaces del portal al libro: el portal aún no enlaza la edición inglesa (EDITIONS.en = null en js/core/booklinks.js; se rellena en T6)'); return; }
    if (!/\/en\/$/.test(E.base || '')) anotar('error', `enlaces del portal: la base de EDITIONS.en es «${E.base}», no la de /en/`);
    for (const [n, [base]] of Object.entries(B.CH)) {
      total++;
      const info = leer(base);
      if (!info) { anotar('error', `enlaces del portal: el capítulo ${n} apunta a ${base}.qmd, que no existe en en/`); continue; }
      if (!E.ch || !E.ch[n]) { anotar('warning', `enlaces del portal: el capítulo ${n} no tiene título inglés en EDITIONS.en (sale «${B.CH[n][1]}»)`); continue; }
      if (tipo(info.capitulo) !== E.ch[n]) { anotar('error', `enlaces del portal: el capítulo ${n} se llama «${info.capitulo}», no «${E.ch[n]}»`, `${base}.qmd`); continue; }
      bien++;
    }
    for (const [k, [n, ancla]] of Object.entries(B.S)) {
      total++;
      const base = B.CH[n] && B.CH[n][0];
      const info = base && leer(base);
      const real = info && info.anclas.get(ancla);
      if (!real) { anotar('error', `enlaces del portal: la sección «${k}» apunta a #${ancla}, que no está en en/${base}.qmd`); continue; }
      if (!E.s || !E.s[k]) { anotar('warning', `enlaces del portal: la sección «${k}» no tiene título inglés en EDITIONS.en (sale «${B.S[k][2]}»)`); continue; }
      if (tipo(real) !== E.s[k]) { anotar('error', `enlaces del portal: #${ancla} se llama «${real}», no «${E.s[k]}»`, `${base}.qmd`); continue; }
      bien++;
    }
    anotar(bien === total ? 'notice' : 'warning', `enlaces del portal a la edición inglesa: ${bien} de ${total} capítulos y secciones coinciden con en/`);
    return;
  }
  for (const [n, [base, titulo]] of Object.entries(B.CH)) {
    total++;
    const info = leer(base);
    if (!info) { anotar('error', `enlaces del portal: el capítulo ${n} apunta a ${base}.qmd, que no existe`); continue; }
    if (Number(base.slice(0, 2)) !== Number(n)) { anotar('error', `enlaces del portal: ${base} no es el capítulo ${n}`); continue; }
    if (info.capitulo !== titulo) { anotar('error', `enlaces del portal: el capítulo ${n} se llama «${info.capitulo}», no «${titulo}»`, `${base}.qmd`); continue; }
    bien++;
  }
  for (const [k, [n, ancla, titulo]] of Object.entries(B.S)) {
    total++;
    const base = B.CH[n] && B.CH[n][0];
    const info = base && leer(base);
    const real = info && info.anclas.get(ancla);
    if (!real) { anotar('error', `enlaces del portal: la sección «${k}» apunta a #${ancla}, que no está en ${base}.qmd`); continue; }
    if (real !== titulo) { anotar('error', `enlaces del portal: #${ancla} se llama «${real}», no «${titulo}»`, `${base}.qmd`); continue; }
    bien++;
  }
  anotar(bien === total ? 'notice' : 'error', `enlaces del portal al libro: ${bien} de ${total} capítulos y secciones coinciden con el libro`);
};
