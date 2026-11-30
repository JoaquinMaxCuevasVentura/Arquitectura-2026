"""Dimensiones funcionales de Jayri P1. Longitudes en mm, giro en grados."""
PAPEL_Z = 55.0
AREA = (60.0, 80.0)
ESTENOPO = 0.33
RECORRIDO = 10.0
GIRO = 90.0
PIVOTE = (14, 20)
BOCA_RADIO = 17.5
BOCA_Z = -7.65
GARGANTA_RADIO = 2.0
JUNTA_FRONTAL = ((34, 39), (30, 35))
JUNTA_TRASERA = ((74, 91), (68, 87))

# --- P2 ---------------------------------------------------------------------
REVISION = "P2"
# Hoja D: juego real con la corona del cráter (en P1 era 0,05, imposible en FDM)
# y un reborde en C que obliga a la luz a dar dos vueltas para llegar a la boca.
JUEGO_HOJA = 0.6
REBORDE = (17.5, 18.3, 0.4)        # radio interior, radio exterior y altura, en C
# Respaldo E: se engancha abajo con una lengüeta y se cierra arriba con dos
# tornillos moleteados M3 a mano. P1 pedía cuatro tornillos por cada hoja.
LENGUETA = (38.0, 1.8, 3.0)        # ancho en X, espesor en Z, largo hacia abajo
RANURA_JUEGO = 0.3                 # juego por lado de la ranura de la base
# Nivel de burbuja circular en la cara superior, fuera de las líneas de mira.
NIVEL = (12.3, 4.0, 0.0, 42.0)     # diámetro, profundidad, centro X, centro Z
# Código de borde: muescas que extienden la ventana del papel y dejan marcas
# en el margen de cada negativo (identifican cámara y orientación).
MUESCAS = [(-24, -22, -41.2, -39.9), (-19, -17, -41.2, -39.9), (-31.2, -29.9, 30, 32)]
# Líneas de mira grabadas: 0,8 de ancho y 0,5 de profundidad.
SURCO = (0.8, 0.5)
