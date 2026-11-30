"""Dimensiones funcionales de Jayri P1. Longitudes en mm, giro en grados."""
PAPEL_Z = 55.0
AREA = (60.0, 80.0)
ESTENOPO = 0.33
RECORRIDO = 10.0
GIRO = 90.0
PIVOTE = (14, 20)
BOCA_RADIO = 15.0   # P3: boca del cráter-bocina (P1/P2: 17,5)
BOCA_Z = -12.0      # P3: la bocina sobresale 9 mm más (P1/P2: -7,65)
GARGANTA_RADIO = 2.0
JUNTA_FRONTAL = ((34, 39), (30, 35))
JUNTA_TRASERA = ((74, 91), (68, 87))

# --- P2 ---------------------------------------------------------------------
REVISION = "P4"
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

# --- P3: estudio de forma sobre las cuatro referencias -------------------------
# Ref. 4 (estenopeica de metal): el cráter es una bocina que sobresale.
CRATER_RADIO = 16.5                 # radio exterior de la bocina
# Ref. 2 (tapa de montura): la hoja D se reemplaza por una tapa concéntrica.
TAPA_JUEGO = (0.25, 0.5)            # juego radial con la bocina y axial con la boca
TAPA_FALDON = 6.0                   # largo del faldón que abraza la bocina (laberinto)
TAPA_PARED = 2.4                    # espesor del faldón y del techo
TERCIOPELO = (0.6, 4.0)             # ranura interior para terciopelo: hondo y ancho
MOLETEADO = (30, 0.8, 0.5)          # estrías de la tapa: cantidad, ancho y hondo
# Ref. 1 (bloque de aluminio): frente redondeado y aristas blandas.
RADIO_FRENTE = 6.0
CHAFLAN_FRENTE = 0.8
RADIO_CUERPO = 3.0
# Ref. 2 (cuerpo negro): tornillos Allen a ras y estrías en el respaldo.
AVELLANADO = (5.9, 3.0)             # cajera para cabeza M3 DIN 912 (Ø5,5 × 3)
ESTRIAS = (2.0, 1.2, 5.0)           # ancho, alto y paso de las estrías de E
# Ref. 3 (soporte doblado): pieza K separada del cuerpo por una ranura de sombra.
SOPORTE = dict(ranura=3.0, espesor=6.0, quiebre_y=34.0, angulo=40.0, z=(-2.0, 61.0), brazo_z=(8.0, 50.0))

# --- P4: vuelve la plancha, con un lugar propio ---------------------------------
# La plancha D es un óvalo (estadio) que gira 90° sobre un poste fijo en el frente B.
# Cerrada, tapa la boca de la bocina en las dos alturas (por eso mide 10 mm más de largo).
# Abierta, se estaciona abajo a la derecha, fuera del haz, sobre su contorno grabado.
PLANCHA = dict(
    pivote=(28.5, -1.5),        # poste fijo en B, fuera de la ventana de la bocina
    cerrada=(0.0, 5.0),         # centro del óvalo cerrado: entre las dos alturas
    radio=18.5,                 # cubre el borde de la bocina (Ø33) con 2 mm de solape
    largo=10.0,                 # distancia entre los centros de los semicírculos = carrera del shift
    espesor=2.4,
    juego=0.8,                  # entre la plancha y la boca; lo llena un terciopelo de 1 mm
    cubo=9.5,                   # radio del cubo alrededor del pivote
    brazo=12.0,                 # ancho del brazo entre el óvalo y el cubo
    tope=6.0,                   # radio del perno de tope respecto del pivote
    surco=(0.8, 0.5),           # contorno y recorrido grabados en B: ancho y hondo
)
