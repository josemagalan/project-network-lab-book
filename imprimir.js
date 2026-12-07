// Al imprimir (o guardar como PDF desde el navegador), se abren todos los desplegables («Ver la solución», «Ver el
// resultado») para que salgan en el papel, y al terminar se cierran los que estaban cerrados. Fase L3 de la revisión
// detallada (7-12-2026); las reglas de impresión están en estilos.css (@media print).
(function () {
  'use strict';
  var abiertos = [];
  window.addEventListener('beforeprint', function () {
    abiertos = [];
    var lista = document.querySelectorAll('details:not([open])');
    for (var i = 0; i < lista.length; i++) { lista[i].setAttribute('open', ''); abiertos.push(lista[i]); }
  });
  window.addEventListener('afterprint', function () {
    for (var i = 0; i < abiertos.length; i++) abiertos[i].removeAttribute('open');
    abiertos = [];
  });
})();
