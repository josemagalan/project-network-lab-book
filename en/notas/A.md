# Nota del bloque A · `index`, `01-redes`, `02-enunciado`, `03-roy`, `a-notaciones`, `b-glosario`

Los seis archivos, traducidos en su sitio. `en-comparar.py`: «bien» en los seis, sin avisos; `en-enlaces.py --comprobar`: 0 por convertir. Las direcciones del portal se repusieron byte a byte desde la copia de partida (se tradujo con marcadores y se sustituyeron al final). No queda ningún comentario EN.

## Convenciones (alineadas con B1 y B2)

- «Datos» / «Predice» = **Data.** / **Predict.**; «Puedes seguir cuando» = **You can move on when**; «Ampliaciones» = *Extensions* (como B1 y B2; choca un poco con «las extensiones», caps. 11–13, en `index`: conviene decidirlo para todo el libro); «Figura propia» = *Original figure*; «Captura del portal» = *Portal screenshot*.
- Citas del PMI: `[@pmi2025, guide, p. 47]`, `[@pmi2025, standard, p. 5]` (en minúscula, como B2). La obra citada ya es la edición inglesa, así que las páginas no cambian; conviene cotejar con ella los términos que ahora van en inglés: *temporary endeavor … to create value* (st., p. 5, en paráfrasis), los siete dominios (st., p. 37) y *path convergence* / *path divergence* (guía, p. 127).
- La mudanza: *Moving a laboratory* (título del portal) y, en el texto, *the lab move*. Cocina: *kitchen refit*; lanzamiento: *product launch*; congreso: *conference*.
- **Pseudocódigo y `\text{}`:** el encargo dice que los bloques de código no se tocan, pero el pseudocódigo de Roy–Warshall (cap. 2) y el de Kahn (cap. 3) estaba en español, igual que la fórmula de las flechas del cap. 3 (`\text{flechas} = …`). Los he traducido (solo las palabras; estructura igual). Si el coordinador prefiere dejarlos en español, es revertir esos tres bloques.

## index

- «Una red, dos lenguajes» (EN reescribir): la notación del libro es la habitual en inglés (la del PMI y los programas); la española se presenta como la de muchos manuales en español, *the Spanish notation*, que se elige en **Settings**. El portal no tiene una etiqueta «Spanish notation»: el selector **Notation** de Settings muestra «ES · EF · LS · LF» y «tᵢ · fᵢ · tᵢ* · fᵢ*»; por eso va sin comillas. El segundo párrafo presenta el apéndice A para quien lee manuales en español y el glosario como inglés–español (da el término español).
- «organización o dirección de proyectos» → *industrial management or project management*; «autocorregidos» → *auto-graded*; «corrección por error consecuente» → *marked with errors carried forward*; **Proyectar** → **Present** (`dict.proj.button`); «En esta página» → “On this page” (`toc-title` de `en/_quarto.yml`).

## 01-redes

- **ROY, MPM y *PERT network*** solo en la nota histórica: el párrafo «Los nombres» se ha reescrito con AON/AOA (sigue remitiendo a la sección de ampliaciones), y en «Node networks: Roy and Fondahl» he añadido una frase: *This is why many Spanish textbooks call the activity-on-node network the ROY network (red ROY), and the activity-on-arrow network the PERT network (red PERT); in English, PERT network has been used for any project network.* No había comentario EN; es la consecuencia directa del glosario. El objetivo y el resumen que hablaban de «red ROY / red PERT / PERT / CPM» dicen ahora *activity-on-node network*, *activity-on-arrow network*, *PERT* y *CPM*.
- «lo que tradicionalmente se llama en español **gestión del plazo**» → *what has traditionally been called **time management*** (el nombre de las ediciones antiguas del PMBOK); en el objetivo, *schedule management*.
- «(*ruta crítica* en muchos manuales de América Latina)» se ha traducido tal cual; para el lector inglés aporta poco y está en el glosario: candidato a quitar.
- **Kelley, «cadena principal»:** no tengo el original (Kelley, 1989). He puesto *main chain* en cursiva, sin comillas, como término, y en el título del párrafo «CPM: from the *main chain* to the critical path». **Cotejar** que es la expresión de Kelley; si lo es, puede ir entre comillas.
- Textos del portal: *Guided tour*; nodos **Start** y **End** (`i18n-gpr.walk.start/end`, `node.start/end`); el paso 36, “Critical path” (`steps.critical` de `js/i18n-lab.js`; no está en el TSV); **⏮** (o la tecla *Home*, `keys` del reproductor); **Load an example**, **Workshop**, **Settings**.

## 02-enunciado

- **Sección 2.2 (EN reescribir), con el ejercicio y su solución.** Lista de once maneras inglesas de decir A → B: *precedes, follows, is followed by, is preceded by, cannot start until … has finished, starts when … finishes, must be done before, as soon as, once … is finished, depends on, cannot start without knowing the result of*. Trampas de sentido propias: *B follows A* y *B is preceded by A* nombran primero a B; la pasiva *A is followed by B* vuelve a darle la vuelta; *until* y *before* dicen lo mismo con el orden de las letras cambiado. El ejercicio conserva sus ocho frases y su solución (las mismas letras y precedencias), pero cada frase es ahora el texto inglés del portal (`statements.js`, `text.en` de *Product launch* y *Kitchen refit*); también la frase de la cocina del párrafo «Otras precedencias…».
- **Sinónimos (EN reescribir):** el párrafo de *precedentes / posteriores / prelaciones / signo <* pasa a *immediate predecessors*, *immediate successors* y *precedence relationship*. Se quitan el signo < (convención de manuales en español) y «posteriores, como las llama el portal» (el portal inglés dice *Successors*).
- Los enunciados (mudanza, congreso, Electrona) y todas las frases citadas son el texto inglés de `statements.js`, sin traducir de nuevo; por eso conservan su puntuación (sin coma de serie: “A, B and C”, “B, C and D”). Las fases de Electrona van en minúscula dentro de la frase, como en el español.
- Mensajes de la validación copiados del portal con su punto final dentro (son textos exactos): “Start: A, B, C, D · End: K.”, “No cycles and no redundant precedences.”, “A → E is redundant: A → B → E already implies it.”.
- Interfaz: **Underline**, **Check**, “Practice”, “Step by step” (la ruta paso a paso), selector **Statement**, **List**, **Show the cleaned table**, **Random statement**, **Prepare a statement**, botón **AON network (M1)**, recuadro “Dependency phrase”; los cuatro contextos del generador, con sus títulos del portal en minúscula (*refurbishing an apartment, launching a product, organizing a conference, moving a laboratory*).
- El pie y el `fig-alt` de la figura 2.1 describen ya la captura inglesa (frase, recuadro y filas *Inventory, Pack glassware, Pack equipment, Prepare the lab, Move*), para T3. Lo mismo en la figura 2.2 (“superfluous, but not an error”, “none can start: it is an error”).

## 03-roy

- El comentario EN del enlace de la mudanza (`t=`) pedía traducir los nombres, pero `en-enlaces.py` ya lo había hecho: se ha borrado el comentario sin tocar la dirección.
- **«Tipos de prelación» (EN reescribir):** sección *The building blocks of a network*, sin atribuir el nombre a los manuales; adjetivos *linear, convergent, divergent, convergent-divergent*. Es lo que usa B1 en el cap. 4 (“the building blocks of Chapter 3”), así que los dos capítulos coinciden. Los términos del PMI, *path convergence* y *path divergence*, se mantienen.
- *Red PERT* fuera de la nota histórica: en el párrafo de Kahn → *activity-on-arrow networks* (Kahn numeraba sucesos, así que lo son); en Sugiyama et al., que ponían de ejemplo las «redes PERT», → *project networks*. Cotejar con los originales si se quiere afinar.
- Mensajes del corrector, copiados de `i18n-build.issue.*` y `i18n-build.diag.ok`: “the table puts A before B, but your arc goes from B to A”, “the arc A → B makes B wait for A, which the table does not ask for”, “activity A comes before B, but no path joins them”, “C, D and E end up waiting for themselves”, “Activity A has no predecessors: it starts from Start”, “Activity A has predecessors: it does not start from Start”, “The arc A → C is already implied by A → B → C: it is redundant, but costs nothing”, “Your network is correct”, “Activity D has successors: it does not lead to End.”. `en-citas.cjs` da la del arco redundante como «con otras mayúsculas», pero es el texto del portal (sin su punto final): no es un error.
- Interfaz: **Workshop**, **Guided tour** (*AON challenge*), **Exercises** (*Build the AON*, *Detective*), **Arrange by levels**, **See the correct network**, **See the errors**, *Exam mode*, “Building by levels” (título de la caja «En el portal»; el paso del portal es “Building by levels · level {k}”), tipos de errores del detective *in the network, in the calculations, or all*.
- Cifras: 30,000 (Kahn).

## a-notaciones

- **Reescrito (EN):** el apéndice se presenta para quien lee manuales en español o usa la notación española del portal. Las cabeceras de las dos tablas son *This book* y *Spanish*; las filas siguen siendo `| ES | tᵢ |`, `| FS | FC |`…, con la sigla inglesa primero, como pedía el encargo. En el pie de la tabla de relaciones he añadido una frase: las iniciales españolas son las de *fin* y *comienzo*. «Valor tipificado» → *standardized value*; «función de distribución» → *cumulative distribution function*.

## b-glosario

- Título “English–Spanish glossary”. **Reescrito (EN):** va ordenado por el término inglés, da el equivalente español y sirve a quien lee manuales en español o usa el portal en español; se mantiene la nota sobre los nombres propios del portal (*chain matrix, set rules, cleaned table, progressive drawing*, *safety float* frente al *safety slack* de Klastorin, *error carried forward*) y la de las otras formas en español (*ruta crítica*, *evento*). La frase final dice qué usa el portal inglés: *total float* para las actividades y *slack* para los sucesos.
