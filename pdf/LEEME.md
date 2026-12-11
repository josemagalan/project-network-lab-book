# Edición en PDF de «Proyectos a la vista»

Estos guiones generan el PDF del libro a partir de las mismas fuentes que la web. No modifican ningún `.qmd`: Quarto produce el HTML del libro y las adaptaciones de impresión se hacen después, en una copia temporal del DOM.

## Qué hace

1. `preparar.py` ejecuta `quarto render` y registra la versión, el DOI, el commit y los autores leídos de `_quarto.yml`. Calcula además los puntos de corte de palabra con Pyphen (español, tres letras a cada lado).
2. `libro.cjs` y `adaptar.cjs` reúnen los capítulos en un documento único, con portada, créditos, índice con páginas, «Cómo leer» adaptado, índice de actividades y avisos. Abren los desplegables y trasladan las soluciones de los ejercicios al final de cada capítulo, con enlaces de ida y vuelta. Después imprimen el documento en Chromium con `impresion.css` y `textos-impresion.json`; hacen dos pasadas para numerar el índice.
3. `posproceso.py` añade folios, cabeceras, marcadores, etiquetas de página y metadatos.
4. `verificar.py` comprueba:
   - los enlaces internos y externos, los enlaces a las aplicaciones, los pares ida/vuelta y los marcadores;
   - el índice, las fuentes incrustadas y los metadatos, incluido el DOI;
   - que la web conserva las soluciones plegadas y que el commit no tiene cambios.

   Termina con error si algo falla y deja el informe en `TRABAJO/resultado.json`.

`ajustes.json` guarda los parámetros de paginación:

- las fracciones de página por debajo de las cuales una caja no se parte;
- las cajas que se mantienen completas;
- los altos máximos de figuras concretas.

Si cambia el contenido de un capítulo, conviene revisar esos valores con las hojas de contacto (`--contactos`, o `contactos.py` y `huecos.py`).

## Requisitos

- [Quarto](https://quarto.org) 1.10.19, la versión que usa la publicación web.
- Python 3.10 o posterior, con los paquetes de `requisitos.txt` (`pip install -r pdf/requisitos.txt`).
- Node 18 o posterior y Playwright. Si no está en `comprobaciones/node_modules`, `PLAYWRIGHT_MODULE` dice dónde está.
- Chrome o Chromium. Por defecto se usa el de Playwright; `--chrome` indica otro.
- Opcional: Poppler (`pdffonts`, `pdftotext`, `pdftoppm`). Acelera la verificación y hace falta para las hojas de contacto.

La tipografía del PDF, Noto Sans, va incluida en `fuentes/` (SIL Open Font License 1.1, `fuentes/OFL-NotoSans.txt`) y se incrusta en el PDF. Las figuras SVG declaran la fuente del sistema, de modo que en otro sistema operativo su texto puede cambiar ligeramente y, con él, algún salto de página.

## Uso

Desde una copia limpia del commit que se quiere imprimir (por ejemplo, un `git clone` de la etiqueta):

```bash
python pdf/generar.py ../trabajo-pdf ../proyectos-a-la-vista.pdf --contactos
```

En Windows, con un Quarto que no esté en el PATH:

```powershell
python pdf\generar.py ..\trabajo-pdf ..\proyectos-a-la-vista.pdf --quarto C:\ruta\quarto.exe --chrome "C:\Program Files\Google\Chrome\Application\chrome.exe"
```

El guion crea en `TRABAJO/bin` un `python3` que apunta al Python con el que se ejecuta, porque los filtros de Quarto llaman a ese nombre.

Los créditos del PDF indican la versión, la fecha de revisión, el commit de origen y la fecha de generación. Una copia con cambios sin confirmar no supera `verificar.py`.

## Códigos QR (versión 1.1)

Desde la versión 1.1 (D053), `adaptar.cjs` añade un código QR junto a cada enlace al portal y `qr.py` (segno) genera las imágenes. Las claves y sus destinos están en [`qr/claves.json`](../qr/claves.json), que también usa la web para publicar las redirecciones (`filtros/qr.py`); las reglas, en [`qr/LEEME.md`](../qr/LEEME.md). Si el libro tiene enlaces nuevos, el generador se detiene: `--registrar-qr` los añade al registro, que hay que confirmar con un commit antes de generar el PDF definitivo. Hay que hacerlo en las dos ediciones, que tienen las mismas claves. El manifiesto de cada generación queda en `TRABAJO/qr.json`.

## Origen y estado

El generador viene del de *Evolución a la vista* (repositorio `genetic-algorithms-lab-book`, carpeta `pdf/`), adaptado a este libro el 7 de diciembre de 2026: partes y apéndices en `preparar.py`, textos en `edicion.json` y `textos-impresion.json`, los enlaces al portal en `verificar.py` y la primera publicación opcional en los créditos.

La 1.0 (10 de diciembre de 2026) lleva los DOI de `_quarto.yml` y `en/_quarto.yml` (`libro-doi`, `libro-doi-concepto`, `portal-doi`; la inglesa, también `libro-doi-original` y `libro-original-fecha`). Un borrador se imprime con el aviso de `ajustes.json` → `borrador`.

**Edición inglesa.** `--edicion en` imprime el proyecto `en/` (*Projects Made Visible*): `preparar.py` genera las dos ediciones (la inglesa toma de la española los recursos comunes) y lee `en/_quarto.yml`; `libro.cjs` sirve `_book/` y abre las páginas en `_book/en/`; los textos de impresión, en `pdf/en/` (`edicion.json`, `textos-impresion.json`, `ajustes.json`). Los créditos dicen que es una traducción de la española 1.0 y dan los dos DOI.

```bash
python pdf/generar.py ../trabajo-pdf-en ../projects-made-visible.pdf --edicion en
```

Ejemplo en Linux, con Quarto en `/opt/quarto/bin` y el Playwright de otra carpeta:

```bash
PATH=/opt/quarto/bin:$PATH PLAYWRIGHT_MODULE=/ruta/node_modules/playwright python3 pdf/generar.py ../trabajo-pdf ../proyectos-a-la-vista.pdf
```

Primera generación (borrador 0.8, commit c2412a5 con cambios locales): 313 páginas, 89 ejercicios con su solución al final del capítulo y enlaces de ida y vuelta, 155 enlaces al portal conservados y `verificar.py` sin fallos. Versión 1.0: 327 páginas en español y 300 en inglés, `verificar.py` sin fallos en las dos. Versión 1.1, con los códigos QR: 341 y 313 páginas.
