# Comprobaciones del libro

Los ejemplos del libro abren el portal [Project Network Lab](https://josemagalan.github.io/project-network-lab/) en un estado fijado, y el portal se actualiza por separado. Aquí están:

- `portal.json`: el commit del portal revisado para el libro (`revisado`) y los archivos cuyos cambios no afectan a los ejemplos (`ignorar`).
- `comprobar.cjs`: comprueba el libro frente al portal (Node 22 y git).
- `html.cjs`: comprueba el libro generado (solo Node 22).

## Frente al portal (`comprobar.cjs`)

1. **Versión.** Clona el portal y lo compara con `revisado`. Si han cambiado archivos que pueden alterar los ejemplos, falla y dice qué capítulos enlazan con el portal. Los cambios en README, pruebas, imágenes o la integración continua solo se anotan, y también los de archivos propios de una pestaña a la que el libro aún no enlaza (`pestanas` en `portal.json`; por ejemplo, los de coste–tiempo mientras ningún capítulo use «Extensiones»).
2. **Direcciones.** Descodifica cada dirección del portal que hay en los capítulos con el propio `js/core/urlstate.js` del portal (las de `examen.html`, con `js/exam-app.js`, que tiene su propio estado). Falla si lleva un parámetro desconocido o un valor que el portal no acepta (el portal abriría su estado por defecto y el resultado no coincidiría con el del libro), o si la página no existe. Las instrucciones del texto que piden un estado sin enlace se comprueban con una anotación invisible junto a ellas:

   ```html
   <!-- comprobar: https://josemagalan.github.io/project-network-lab/cpm.html?lang=es#v=unc&um=m7 -->
   ```

3. **Cifras.** Recalcula con el núcleo del portal unas pocas cifras que el texto da por buenas (`cifras.cjs`: la duración y el ES de H de Mecánicas, la regla frente al óptimo del cap. 12, las duraciones con 5, 6 y 7 operarios y las fechas comprometidas de 13.4) y falla si alguna ha cambiado.

4. **Enlaces del portal al libro.** El portal guarda en `js/core/booklinks.js` el archivo, el número y el título de cada capítulo al que enlaza, y el ancla y el título de cada sección (`libro-en-portal.cjs`). Falla si alguno ya no coincide con los `.qmd`: al renombrar una sección o un capítulo enlazado, hay que cambiar también el mapa del portal.

`.github/workflows/comprobar.yml` lo ejecuta, para las dos ediciones, en cada *push* y *pull request*, cada lunes y a mano. No bloquea la publicación.

En local: `node comprobaciones/comprobar.cjs` (con `--sin-versiones`, solo las direcciones; con `PNL_PORTAL=/ruta/al/portal`, usa esa copia en lugar de clonar).

Al volver a comprobar el portal: repetir los ejemplos afectados, actualizar `revisado` en `portal.json` y explicar en `comentario` qué ha cambiado.

## La edición inglesa (`en/`)

Las dos comprobaciones aceptan el idioma: `node comprobaciones/comprobar.cjs en` y `node comprobaciones/html.cjs en` (después de generar las dos ediciones). En inglés:

- las direcciones del portal llevan `lang=en` (ninguna `lang=es`; la portada y el profesorado, `?lang=en`) y `nota=en`, aunque en inglés ya sea el valor por defecto;
- los apéndices se comprueban sobre `en/a-notaciones.qmd` y `en/c-direcciones.qmd`; el glosario es el mismo `apendices/glosario.txt`, cotejado con el portal en inglés;
- el mapa del portal al libro se comprueba con `EDITIONS.en` de `js/core/booklinks.js` cuando exista (T6);
- el HTML de `_book/en/` tiene las mismas páginas y las mismas anclas que el español y no enlaza páginas de la edición española;
- la versión del portal y las cifras no dependen del idioma: solo se comprueban con la española.

`traduccion/LEEME.md` explica los guiones de la traducción.

## El HTML generado (`html.cjs`)

Comprueba archivos y anclas locales, identificadores duplicados, referencias sin resolver, textos alternativos, títulos de iframe y, en cada capítulo, que el resumen y la continuación cierran el recorrido básico. También que los capítulos generados son los de `_quarto.yml`.

```bash
quarto render
node comprobaciones/html.cjs
quarto render en
node comprobaciones/html.cjs en
```

`.github/workflows/publish.yml` lo ejecuta antes de publicar, en las dos ediciones: si falla, no se publica.
