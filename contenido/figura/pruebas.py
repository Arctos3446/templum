"""Las tres pruebas que se mostraron al usuario el 2026-11-28. Escribe los SVG en ./salida/."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
os.makedirs('salida', exist_ok=True)
from figura import *
piso = lambda x0,x1,y: ([], [f"M{x0} {y}L{x1} {y}"])
# Sentadilla libre
pie = Figura((100,92), torso=-88, brazo_cerca=(8,2,2), brazo_lejos=(10,4,4), pierna_cerca=(91,89,0), pierna_lejos=(89,88,-2))
abajo = Figura((70,140), torso=-52, cuello=-58, cabeza=-72, brazo_cerca=(4,0,0), brazo_lejos=(6,2,2), pierna_cerca=(-6,112,0), pierna_lejos=(-8,110,-2))
par([armar(pie, atras=[piso(40,190,193)]), armar(abajo, atras=[piso(40,190,193)])], 'salida/sentadilla-libre')
# Plancha (estática: las dos fases iguales)
pl = Figura((95,150), torso=-4, cuello=-6, cabeza=-8, brazo_cerca=(94,-2,-2), brazo_lejos=(92,-4,-4), pierna_cerca=(176,178,100), pierna_lejos=(175,177,102))
g = armar(pl, atras=[piso(5,230,201)])
par([g,g], 'salida/plancha')
# Bicicleta estática
def bici():
    cont = [catmull([(60,108),(88,104),(90,111),(62,114)])]  # asiento
    lin = ["M76 113L100 170", "M100 170L150 172", "M140 172L150 96", "M150 96L162 92", "M132 98L150 96",
           "M70 186L160 186", "M100 170L92 186", "M150 172L156 186"]
    return [(cont, lin)]
b1 = Figura((76,104), torso=-70, cuello=-60, cabeza=-70, brazo_cerca=(-10,-30,-20), brazo_lejos=(-8,-28,-18), pierna_cerca=(38,105,10), pierna_lejos=(5,60,-15))
b2 = Figura((76,104), torso=-70, cuello=-60, cabeza=-70, brazo_cerca=(-10,-30,-20), brazo_lejos=(-8,-28,-18), pierna_cerca=(5,60,-15), pierna_lejos=(38,105,10))
par([armar(b1, atras=bici()), armar(b2, atras=bici())], 'salida/bicicleta-estatica')
