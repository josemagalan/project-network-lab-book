#!/usr/bin/env node
'use strict';
// Comprueba el libro ya generado. Solo usa Node; no necesita conexión ni Playwright.
// Uso: node comprobaciones/html.cjs        edición española (_book/, de _quarto.yml)
//      node comprobaciones/html.cjs en     edición inglesa (_book/en/, de en/_quarto.yml); necesita también la española
//                                          generada, porque comparte sus recursos (../estilos.css, ../vendor/…) y
//                                          sus anclas tienen que ser las mismas
//      node comprobaciones/html.cjs en --estricto   además falla si queda algún capítulo sin traducir
// Mientras se traduce (T4), una página de en/ cuyo texto es aún mayoritariamente español (por las palabras más
// frecuentes de cada idioma) se cuenta como «sin traducir» y no se le piden los textos fijos ingleses (la frase que
// cierra el recorrido básico): la salida la lista en «untranslated».
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const repo = path.resolve(__dirname, '..');
const idioma = process.argv[2] === 'en' ? 'en' : 'es';
const root = idioma === 'en' ? path.join(repo, 'en') : repo;      // carpeta del proyecto de Quarto
const site = path.join(repo, '_book');                            // el sitio publicado, con las dos ediciones
const book = idioma === 'en' ? path.join(site, 'en') : site;     // la edición que se comprueba
const TEXTOS = JSON.parse(fs.readFileSync(path.join(repo, 'filtros', 'textos.json'), 'utf8'));
const T = TEXTOS[idioma];
const ESTRICTO = process.argv.includes('--estricto');
const sinTraducir = [];
function enEspanol(main) {
  const texto = main.replace(/<[^>]+>/g, ' ').toLowerCase();
  const cuenta = (palabras) => palabras.reduce((n, p) => n + (texto.match(new RegExp(`\\s${p}\\s`, 'g')) || []).length, 0);
  return cuenta(['de', 'la', 'que', 'el', 'los', 'las', 'en', 'y']) > cuenta(['the', 'of', 'and', 'to', 'is', 'in', 'that']);
}
const continuacion = (t) => new RegExp(`<p>(?:${t.continuacion.map(x=>x.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')})[\\s\\S]*?<\\/p>`);
const pages = fs.readdirSync(root).filter(n => n.endsWith('.qmd')).map(n => n.replace(/\.qmd$/, '.html'));
// Capítulos que declara _quarto.yml (los archivos que empiezan por dos cifras)
const declared = [...fs.readFileSync(path.join(root, '_quarto.yml'), 'utf8').matchAll(/^\s+-\s+(\d\d-[\w-]+)\.qmd/gm)].map(m => m[1] + '.html');
const cache = new Map();
function read(file) {
  if (!cache.has(file)) {
    const name = path.relative(site, file);
    const html = fs.readFileSync(file, 'utf8');
    const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map(m => m[1]);
    assert.equal(new Set(ids).size, ids.length, `${name}: identificadores duplicados`);
    assert.ok(!/quarto-unresolved-ref|katex-error|\?@(?:sec|fig)-/.test(html), `${name}: referencia sin resolver`);
    assert.ok(!/<!--\s*(?:Seguimiento interno|BORRADOR|PENDIENTE)/.test(html), `${name}: seguimiento interno en la página (va en memoria/seguimiento/)`);
    assert.ok(!/(?:<!--|&lt;!--)\s*EN:/.test(html), `${name}: un comentario <!-- EN: … --> en la página (lo quita filtros/sin-en.lua)`);
    const lang = (html.match(/<html[^>]*\blang="([a-z]+)/) || [])[1];
    if (file.startsWith(book + path.sep) && file.endsWith('.html')) assert.equal(lang, idioma, `${name}: <html lang="${lang}">, y la edición es «${idioma}»`);
    cache.set(file, {html, ids: new Set(ids)});
  }
  return cache.get(file);
}
// En la edición inglesa, los recursos compartidos (estilos, guiones, KaTeX, el icono) están en la raíz del sitio; un
// enlace <a> que sale de en/ iría a la edición española, y eso es un error.
const COMPARTIDOS = /^(?:estilos\.css|comentarios\.js|contador\.js|imprimir\.js|edicion\.js|favicon\.svg|vendor\/)/;
let links=0, resources=0, chapters=0, figures=0;
for (const name of pages) {
  const file = path.join(book, name);
  const {html}=read(file);
  for (const match of html.matchAll(/<(a|img|script|link|iframe)\b[^>]*?\b(href|src)="([^"]+)"[^>]*>/g)) {
    const [,tag,,raw]=match;
    if (/^(?:[a-z]+:|\/\/|\/)/i.test(raw)) continue;
    const url=new URL(raw.replace(/&amp;/g,'&'),'https://libro.invalid/'+path.relative(site, file).split(path.sep).join('/'));
    let filename=decodeURIComponent(url.pathname.slice(1));
    if (!filename || filename.endsWith('/')) filename+='index.html';
    const dest=path.resolve(site,filename);
    assert.ok(dest.startsWith(site+path.sep), `${name}: ruta fuera del libro: ${raw}`);
    if (idioma === 'en' && !dest.startsWith(book+path.sep)) {
      assert.ok(tag !== 'a' && COMPARTIDOS.test(path.relative(site, dest).split(path.sep).join('/')),
        `${name}: enlace a la edición española o recurso no compartido: ${raw}`);
    }
    assert.ok(fs.existsSync(dest),`${name}: falta ${raw}`);
    if (url.hash && filename.endsWith('.html')) assert.ok(read(dest).ids.has(decodeURIComponent(url.hash.slice(1))),`${name}: ancla ausente ${raw}`);
    if(tag==='a') links++; else resources++;
  }
  const main=(html.match(/<main\b[\s\S]*?<\/main>/)||[''])[0];
  const pendiente = idioma === 'en' && enEspanol(main);
  if (pendiente) { assert.ok(!ESTRICTO, `${name}: sin traducir`); sinTraducir.push(name); }
  for(const img of main.matchAll(/<img\b[^>]*>/g)) {
    if(/\balt="[^"]+"/.test(img[0])) continue;
    // Quarto usa alt="" en el icono ORCID: el nombre accesible está en su enlace.
    const anchor=(main.slice(0,img.index).match(/<a\b[^>]*>\s*$/)||[''])[0];
    const namedLinkIcon=/\balt=""/.test(img[0]) && /\baria-label="[^"]+"/.test(anchor)
      && /^\s*<\/a>/.test(main.slice(img.index+img[0].length));
    assert.ok(namedLinkIcon,`${name}: imagen sin texto alternativo`);
  }
  for(const frame of main.matchAll(/<iframe\b[^>]*>/g)) assert.ok(/\btitle="[^"]+"/.test(frame[0]),`${name}: iframe sin título`);
  for(const link of main.matchAll(/<a\b[^>]*class="[^"]*ampliar-figura[^>]*>/g)) {
    assert.ok(/href="figuras\/[^"#]+\.svg"/.test(link[0]),`${name}: ampliación sin SVG`);
    figures++;
  }
  if(!/^\d\d-/.test(name)) continue;
  chapters++;
  // Sin secciones de nivel básico: la Parte II (D034, sin niveles) y los capítulos «en preparación».
  if(main.lastIndexOf('class="nivel basico"')<0) continue;
  const summary=main.indexOf('id="resumen"');
  const optional=main.search(/class="nivel (?:avanzado|saber-mas)"/);
  assert.ok(summary>main.lastIndexOf('class="nivel basico"') && summary<optional,`${name}: resumen fuera del recorrido básico`);
  // La frase que cierra el recorrido básico de cada capítulo (filtros/textos.json, «continuacion»).
  const continuation=main.match(continuacion(pendiente ? TEXTOS.es : T));
  assert.ok(continuation,`${name}: falta la continuación («${T.continuacion[0]} …»)`);
  assert.ok(main.indexOf(continuation[0])>summary && main.indexOf(continuation[0])<optional,`${name}: continuación fuera del resumen básico`);
  assert.ok(!/href="[^"#]+#/.test(continuation[0]),`${name}: la continuación omite los objetivos`);
}
assert.equal(chapters,declared.length,'Hay capítulos que no están en _quarto.yml, o al revés');
for(const name of declared) assert.ok(pages.includes(name),`Falta ${name}`);
// Edición inglesa: las mismas páginas y las mismas anclas que la española (secciones, figuras, tablas, ecuaciones,
// ejemplos y ejercicios, y las anclas antiguas que deja numeracion.lua), para que una dirección valga en las dos
// cambiando solo /en/ (R4f) y para que el portal enlace las dos ediciones con el mismo mapa (booklinks.js).
let anchors=0;
if (idioma === 'en') {
  const esPages = fs.readdirSync(repo).filter(n => n.endsWith('.qmd')).map(n => n.replace(/\.qmd$/, '.html'));
  assert.deepEqual([...pages].sort(), [...esPages].sort(), 'la edición inglesa no tiene las mismas páginas que la española');
  const propias = (ids) => [...ids].filter(id => /^(?:sec|fig|tbl|eq|ejemplo|ejercicio|cap|a-cap|h)-/.test(id)
    || /^(?:resumen|vistazo|por-pestana|por-capitulo|contacto|como-citar)$/.test(id)).sort();
  const viejas = (html) => [...html.matchAll(/<span id="([^"]+)" class="ancla-antigua">/g)].map(m => m[1]).sort();
  for (const name of pages) {
    const en = read(path.join(book, name)); const es = read(path.join(site, name));
    const a = propias(es.ids); const b = propias(en.ids);
    const faltan = a.filter(id => !en.ids.has(id)); const sobran = b.filter(id => !es.ids.has(id));
    assert.ok(!faltan.length && !sobran.length,
      `${name}: anclas distintas de la edición española${faltan.length ? `; faltan ${faltan.slice(0, 8).join(', ')}` : ''}${sobran.length ? `; sobran ${sobran.slice(0, 8).join(', ')}` : ''}`);
    assert.deepEqual(viejas(en.html), viejas(es.html), `${name}: anclas antiguas distintas de la edición española`);
    anchors += a.length;
  }
}
// Redirecciones de los códigos QR del PDF (D053, qr/LEEME.md): una página por clave de qr/claves.json en a/<clave>/
// (filtros/qr.py, en el post-render), que lleva a su destino, y ninguna más. Las dos ediciones tienen las mismas
// claves: una clave es el mismo ejemplo en los dos libros.
const QR = JSON.parse(fs.readFileSync(path.join(repo, 'qr', 'claves.json'), 'utf8'));
assert.deepEqual(Object.keys(QR.en.claves).sort(), Object.keys(QR.es.claves).sort(), 'qr/claves.json: las dos ediciones no tienen las mismas claves');
const qrDir = path.join(book, 'a');
const publicadas = fs.existsSync(qrDir) ? fs.readdirSync(qrDir).sort() : [];
assert.deepEqual(publicadas, Object.keys(QR[idioma].claves).sort(),
  `${path.relative(site, qrDir) || 'a'}/: las redirecciones QR no son las de qr/claves.json (¿falta filtros/qr.py en el post-render?)`);
for (const [clave, destino] of Object.entries(QR[idioma].claves)) {
  const html = fs.readFileSync(path.join(qrDir, clave, 'index.html'), 'utf8');
  const js = html.match(/location\.replace\((".*?")\);/);
  const refresh = html.match(/<meta http-equiv="refresh" content="0; url=([^"]+)">/);
  assert.ok(js && JSON.parse(js[1].replace(/<\\\//g, '</')) === destino, `a/${clave}: la redirección no lleva a ${destino}`);
  assert.ok(refresh && refresh[1].replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>') === destino,
    `a/${clave}: el meta refresh no lleva a ${destino}`);
}
console.log(JSON.stringify({edition:idioma,pages:pages.length,links,resources,chapters,expandableFigures:figures,
  ...(idioma === 'en' ? {anchorsMatchingSpanish:anchors,untranslated:sinTraducir} : {}),qrRedirects:publicadas.length,errors:0},null,2));
