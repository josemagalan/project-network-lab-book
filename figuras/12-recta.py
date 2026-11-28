"""Figura del capítulo 12: la recta coste–duración de una actividad, con su punto normal y su punto urgente.

Actividad I de Mecánicas del Sureste con los costes del libro: punto normal (2 días, 6 mil euros) y punto urgente
(1 día, 13 mil euros); pendiente 7 por día, con su triángulo (1 día menos, 7 mil euros más). Por debajo del punto urgente no se puede bajar. Uso, desde figuras/:
python3 12-recta.py → 12-recta.svg
"""
import matplotlib
matplotlib.use('svg')
import matplotlib.pyplot as plt

plt.rcParams['svg.fonttype'] = 'none'
plt.rcParams['svg.hashsalt'] = 'pnl-12-recta'
plt.rcParams['font.family'] = 'sans-serif'

DN, CN, DC, CC = 2, 6, 1, 13
pend = (CC - CN) / (DN - DC)
assert pend == 7
LINEA, PUNTO = '#1f4e79', '#921b88'
fig, ax = plt.subplots(figsize=(5.2, 3.4))
ax.plot([DC, DN], [CC, CN], color=LINEA, linewidth=2)
ax.plot([DC], [CC], 'o', color=PUNTO, markersize=7)
ax.plot([DN], [CN], 'o', color=LINEA, markersize=7)
ax.annotate('punto urgente\n(1 día, 13)', (DC, CC), xytext=(DC + 0.08, CC + 0.6), fontsize=9, color=PUNTO)
ax.annotate('punto normal\n(2 días, 6)', (DN, CN), xytext=(DN + 0.06, CN + 0.8), fontsize=9, color=LINEA)
ax.text(1.62, 11.6, 'pendiente = (13 − 6) / (2 − 1)\n= 7 por día', fontsize=9)
ax.axvspan(0, DC, color='#eeeeee')
# Triángulo de la pendiente: 1 día menos (←) y 7 mil euros más (↑).
TRI = '#555555'
ax.annotate('', xy=(DC, CN), xytext=(DN, CN), arrowprops=dict(arrowstyle='->', color=TRI, linestyle='--', linewidth=1))
ax.annotate('', xy=(DC, CC), xytext=(DC, CN), arrowprops=dict(arrowstyle='->', color=TRI, linestyle='--', linewidth=1))
ax.text((DC + DN) / 2, CN - 1.1, '1 día menos', ha='center', fontsize=8, color=TRI)
ax.text(DC + 0.05, 8.3, '7 mil € más', ha='left', va='center', fontsize=8, color=TRI)
ax.text(DC / 2, 3, 'no se puede\nbajar de aquí', ha='center', fontsize=8, color='#555555')
ax.set_xlim(0, 2.8)
ax.set_ylim(0, 16)
ax.set_xticks([0, 1, 2])
ax.set_xlabel('Duración de I (días)')
ax.set_ylabel('Coste directo de I (miles de euros)')
for lado in ('top', 'right'):
    ax.spines[lado].set_visible(False)
fig.tight_layout()
fig.savefig('12-recta.svg', metadata={'Date': None})
print('12-recta.svg')
