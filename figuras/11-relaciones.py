"""Figura del capítulo 11: las cuatro relaciones con desfase, cada una como dos barras de Gantt.

Para cada relación, la predecesora i (arriba) y la sucesora j (abajo) en su calendario más temprano, con el desfase
l marcado entre el punto de salida (comienzo o fin de i) y el punto donde actúa (comienzo o fin de j). Duraciones y
desfases inventados para que se vea bien: d(i) = 6, d(j) = 4, l = 2; i empieza en 3. Uso, desde figuras/: python3 11-relaciones.py
→ 11-relaciones.svg. En inglés: PNL_LANG=en python3 11-relaciones.py → ../en/figuras/11-relaciones.svg
"""
import matplotlib
matplotlib.use('svg')
import matplotlib.pyplot as plt

from idioma import t, salida, LANG

plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'pnl-11-relaciones'
plt.rcParams['font.family'] = 'sans-serif'

DI, DJ, L = 6, 4, 2
I0 = 3   # comienzo de i, para que en la comienzo–fin j no empiece antes de 0
# (sigla, nombre, punto de salida en i, punto donde actúa en j)
RELS = [('FS', t('fin–comienzo', 'finish-to-start'), 'F', 'S'), ('SS', t('comienzo–comienzo', 'start-to-start'), 'S', 'S'),
        ('FF', t('fin–fin', 'finish-to-finish'), 'F', 'F'), ('SF', t('comienzo–fin', 'start-to-finish'), 'S', 'F')]
I_COL, I_BORDE = '#9fb8d6', '#1f4e79'
J_COL, J_BORDE = '#e3c48f', '#7a5410'
FLECHA = '#921b88'

fig, axes = plt.subplots(2, 2, figsize=(7.6, 3.9))
for ax, (sig, nombre, p, q) in zip(axes.flat, RELS):
    sale = I0 if p == 'S' else I0 + DI
    actua = sale + L                       # fecha mínima del punto de j donde actúa la relación
    ej = actua if q == 'S' else actua - DJ  # comienzo temprano de j
    assert ej >= 0
    ax.barh(1, DI, left=I0, height=0.5, color=I_COL, edgecolor=I_BORDE, linewidth=0.8)
    ax.barh(0, DJ, left=ej, height=0.5, color=J_COL, edgecolor=J_BORDE, linewidth=0.8)
    ax.text(I0 + DI / 2, 1, 'i', ha='center', va='center', fontsize=10)
    ax.text(ej + DJ / 2, 0, 'j', ha='center', va='center', fontsize=10)
    ax.plot([sale, sale], [0.75, 1.25], color=FLECHA, linewidth=1)
    ax.annotate('', xy=(actua, 0.25), xytext=(sale, 0.75),
                arrowprops=dict(arrowstyle='->', color=FLECHA, linewidth=1.3))
    ax.annotate('', xy=(sale + L, 0.84), xytext=(sale, 0.84),
                arrowprops=dict(arrowstyle='<->', color=FLECHA, linewidth=0.8, shrinkA=0, shrinkB=0))
    ax.text(sale + L / 2, 0.93, 'l', ha='center', va='bottom', color=FLECHA, fontsize=9, style='italic')
    ax.set_title(f'{sig} · {nombre}', fontsize=10, loc='left')
    ax.set_xlim(-0.5, 15.5)
    ax.set_ylim(-0.5, 1.5)
    ax.set_yticks([])
    ax.set_xticks(range(0, 16, 3))
    ax.tick_params(labelsize=8)
    ax.grid(axis='x', color='#e5e5e5', linewidth=0.6)
    ax.set_axisbelow(True)
    for lado in ('top', 'right', 'left'):
        ax.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig(salida('11-relaciones.svg'), metadata={'Date': None})
print('11-relaciones.svg')
