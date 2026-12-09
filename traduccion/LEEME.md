# La edición inglesa: guiones de la traducción

*Projects Made Visible* es la traducción de *Proyectos a la vista*. El plan, por fases (T1–T6), está en el proyecto de Claude (`claude/plan-traduccion.md`); la terminología, en `claude/glosario-edicion-inglesa.md`. Aquí están los guiones mecánicos (T2) y cómo encajan con el proyecto inglés (T1).

## El proyecto inglés (`en/`)

- `en/_quarto.yml`: el libro inglés, con los mismos archivos y las mismas anclas `sec-…` que el español. Comparte con él `filtros/`, `comprobaciones/`, `vendor/`, `estilos.css`, `plantillas/` y los guiones de la página (`comentarios.js`, `imprimir.js`, `contador.js`), que eligen los textos por el idioma de la página.
- Sale en `_book/en/`, detrás del español: `quarto render` (vacía `_book/`) y después `quarto render en`.
- En el pre-render de `en/`:
  - `filtros/figuras-en.py` copia de `figuras/` las figuras que aún no tienen versión inglesa y las apunta en `en/figuras/.gitignore` (T3 las irá sustituyendo; `python3 ../filtros/figuras-en.py --lista` dice cuáles quedan);
  - `filtros/bib-en.py` genera `en/referencias-en.bib` a partir de `referencias.bib` (no se edita a mano);
  - `filtros/indices.py` y `filtros/glosario.py` generan el índice, el índice de actividades y el glosario inglés–español, con los textos fijos de `filtros/textos.json`.
- El estilo de citas es el APA original (`vendor/csl/apa-en.csl`).
- `edicion-publicada: false` en `en/_quarto.yml`: el flujo de publicación la genera y la comprueba, pero no la publica en `/en/` hasta T6; mientras tanto la deja como artefacto («edicion-inglesa») para revisarla.

## `en-enlaces.py` (T2)

Pasa las direcciones del portal de `en/*.qmd` al inglés: `lang=es` → `lang=en`, `?lang=en` en la portada y el profesorado, y los nombres de las actividades de `t=` y de los recursos de `wr=` con su tabla `NOMBRES` (los del portal, comprobables con `PNL_PORTAL`, y los de la jornada del cap. 16 y la máquina de Electrona, que son solo del libro). El resto de la dirección queda igual, byte a byte. Lo que no sabe resolver lo apunta en `en/notas/enlaces.md`: hoy, los dos enlaces `own=` del cap. 16, que se rehacen a mano en «Prepare a statement» con el enunciado traducido (después de T4).

```bash
python3 traduccion/en-enlaces.py --sembrar    # copia a en/ los .qmd que falten y convierte los enlaces
python3 traduccion/en-enlaces.py              # solo convierte (idempotente; se puede pasar tras cada tanda)
python3 traduccion/en-enlaces.py --comprobar  # falla si queda alguna dirección por convertir
PNL_PORTAL=../project-network-lab python3 traduccion/en-enlaces.py   # comprueba también los nombres con el portal
```

`--sembrar` no sobrescribe nunca un archivo de `en/`. Los capítulos de `en/` empiezan siendo copias del español con los enlaces ya en inglés, y la traducción (T4) los reescribe en su sitio, sin tocar los enlaces.

## `en-citas.cjs` (T2, se ejecuta después de traducir)

Coteja las citas literales de la interfaz (“…” en el libro inglés) con los textos del portal en inglés (`dict.en` y las ramas «en» de los demás textos). Clasifica cada cita en exacta, con otras mayúsculas, en los ejemplos o ausente, y escribe el informe en `en/notas/citas.md`. Las citas que no son de la interfaz (términos, frases de autores, títulos) se apuntan en `traduccion/citas-ignorar.txt` para que no vuelvan a salir.

```bash
PNL_PORTAL=../project-network-lab node traduccion/en-citas.cjs              # edición inglesa
PNL_PORTAL=../project-network-lab node traduccion/en-citas.cjs --es         # la misma prueba sobre el español (« »)
PNL_PORTAL=../project-network-lab node traduccion/en-citas.cjs --estricto   # falla si queda alguna sin resolver
```

Sobre el español ya revisado (9-12-2026) da 664 citas: 446 exactas, 14 con otras mayúsculas (casi todas, citas a media frase), 2 en los ejemplos y 202 que no son textos de la interfaz (frases de los enunciados, términos). Es la referencia para leer el informe inglés.

## Comprobaciones por idioma

- `node comprobaciones/html.cjs en`: el HTML de `_book/en/`, como el español, y además que tiene las mismas páginas y anclas que la edición española y que no enlaza páginas de la española. Mientras se traduce, lista en `untranslated` las páginas que siguen en español; con `--estricto`, falla si queda alguna.
- `node comprobaciones/comprobar.cjs en`: las direcciones del portal de `en/` (todas con `lang=en` y `nota=en`), los apéndices y, cuando el portal la enlace (`EDITIONS.en`, T6), los títulos ingleses de su mapa del libro.

## Las figuras en inglés (T3)

Los mismos guiones de `figuras/`, con `PNL_LANG=en`, escriben la versión inglesa en `en/figuras/` con el mismo nombre; sin él, la española, igual que antes (byte a byte). Lo comparten `figuras/idioma.py` (`t(es, en)`, `salida()`, `num()`) y `figuras/idioma.cjs` (además, `estado()`: los nombres de `t=` y `wr=` en inglés, con la tabla de `en-enlaces.py`).

```bash
cd figuras
PNL_LANG=en python3 06-holguras.py      # → ../en/figuras/06-holguras.svg
PNL_LANG=en python3 portada.py          # → ../en/figuras/portada.svg (solo la vertical)
PNL_LANG=en NODE_PATH=… PLAYWRIGHT_BROWSERS_PATH=… node 05-capturas.cjs   # → ../en/figuras/05-roy.png… (portal en inglés)
python3 ../filtros/figuras-en.py en --lista   # las que siguen siendo copias del español
```

Siguen siendo copias, a propósito, las seis imágenes de archivo (Clark, Polaris, Priestley, el casino, Metropolis, Ulam y von Neumann), `09-boleto.svg` y `11-gantt.png`, que no tienen texto, y `16-preparar.png`, que espera a los dos enlaces `own=` del cap. 16: cuando estén, `PNL_PREP_EN=<estado de «Prepare a statement»> PNL_LANG=en node 16-capturas.cjs`. `15-portada.png` muestra hoy «Read the book (in Spanish)»: se repite en T6, cuando el portal enlace la edición inglesa.
