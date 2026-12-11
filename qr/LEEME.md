# Códigos QR del PDF

Desde la versión 1.1 (D053), el PDF de las dos ediciones lleva un código QR junto a cada enlace al portal: los
«Abrir» y «Explorar» y los enlaces del texto que abren el portal en un estado concreto. Los enlaces a la portada del
portal sin más no llevan código. El esquema y el código vienen de *Evolución a la vista* (repositorio
`genetic-algorithms-lab-book`, D100 de aquel libro).

Cada código contiene una dirección corta, `base + clave`, y la web la redirige al portal:

- español: `https://josemagalan.github.io/project-network-lab-book/a/<clave>`
- inglés: `https://josemagalan.github.io/project-network-lab-book/en/a/<clave>`

La clave es el número de la sección (o del capítulo, para los enlaces fuera de una sección numerada: la
introducción del capítulo o el resumen) seguido de una letra por enlace distinto: `4.2a`, `4.2b`, `4a`. Se omiten
la i, la l y la o, que en papel se confunden con 1 y 0. Las dos ediciones tienen las mismas claves: `4.2b` es el
mismo ejemplo en los dos libros, en su idioma.

## Registro

`claves.json` guarda, por edición, la base y el destino de cada clave. Es un registro acumulativo:

- **Una clave publicada no se borra ni cambia de destino**, aunque el enlace desaparezca del libro
  o se renumere su sección: puede haber ejemplares impresos con ella.
- Si un enlace sigue en la misma sección, el generador reutiliza su clave.
- Un enlace nuevo, o uno que cambia de destino o de sección, recibe la primera letra libre de su
  sección. `pdf/generar.py` se detiene si encuentra claves sin registrar; con `--registrar-qr` las
  añade a `claves.json`, que después se confirma con un commit antes de generar el PDF definitivo.
  Hay que registrar las dos ediciones (`--edicion en` para la inglesa).
- Si el portal cambia sus direcciones, se corrige aquí el destino de la clave afectada: es la
  única excepción a la regla anterior, porque mantiene el sentido de la clave impresa.

## Redirecciones y comprobaciones

- `filtros/qr.py`, en el `post-render` de los dos proyectos de Quarto, escribe una página por clave en `a/<clave>/`
  y `en/a/<clave>/` del sitio. No son páginas del libro: no salen en la búsqueda ni en el mapa del sitio.
- `comprobaciones/html.cjs` (las dos ediciones) comprueba que están todas, que no sobra ninguna y que llevan a su
  destino, y que las dos ediciones tienen las mismas claves.
- `traduccion/en-enlaces.py --comprobar` comprueba que el destino inglés de cada clave es el español convertido a
  la edición inglesa.
- Antes de publicar un PDF con claves nuevas, la web con sus redirecciones tiene que estar ya publicada: un código
  impreso tiene que funcionar desde el primer día.
