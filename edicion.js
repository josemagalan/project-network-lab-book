/*
 * edicion.js — el enlace del pie a la otra edición («English edition» / «Edición en español») lleva a la misma página
 * y a la misma sección: las dos ediciones tienen los mismos archivos y las mismas anclas (sec-…). Al pulsarlo se toma
 * el ancla de la dirección o, si no la hay, la de la última sección cuyo título ya ha pasado por arriba de la pantalla.
 * Sin JavaScript, el enlace sigue llevando a la portada de la otra edición. El archivo es uno para las dos ediciones.
 * Todos los títulos llevan su {#ancla} (traduccion/en-comparar.py lo exige): las que Quarto inventa cambian con el idioma.
 */
(function () {
  'use strict';
  var RAIZ = /\/project-network-lab-book\/(en\/)?$/;

  function enlaces() {
    return Array.prototype.filter.call(document.querySelectorAll('.nav-footer a[href]'), function (a) {
      return RAIZ.test(a.getAttribute('href'));
    });
  }

  function pagina() {
    var nombre = location.pathname.split('/').pop();
    return /\.html$/.test(nombre) ? nombre : '';
  }

  function seccion() {
    if (location.hash.length > 1) return location.hash;
    var ultima = '';
    var secciones = document.querySelectorAll('main section[id]');
    for (var i = 0; i < secciones.length; i++) {
      if (secciones[i].getBoundingClientRect().top > 90) break;
      ultima = '#' + secciones[i].id;
    }
    return ultima;
  }

  function destino(a) {
    var base = a.getAttribute('data-raiz') || a.getAttribute('href');
    a.setAttribute('data-raiz', base);
    var p = pagina();
    if (!p) return base + location.hash;   // la portada sin index.html (…/#niveles)
    return base + p + (p === 'index.html' && !location.hash ? '' : seccion());
  }

  enlaces().forEach(function (a) {
    var actualizar = function () { a.href = destino(a); };
    a.addEventListener('click', actualizar);
    a.addEventListener('focus', actualizar);
    a.addEventListener('mouseenter', actualizar);
    actualizar();
  });
})();
