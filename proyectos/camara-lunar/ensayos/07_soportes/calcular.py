"""Cuánta luz pide cada soporte dentro de Jayri. Uso: python calcular.py

Son cuentas de diseño, no mediciones. La sensibilidad de cada soporte sale de su ficha o de quien lo usó, según
diga la tabla de `investigacion/soportes.md`. No incluyen la falla de reciprocidad: el papel pide más.
"""
import datetime as dt
import math

import ephem
import numpy as np

F, D = 55.0, 0.30                                # la P6: distancia y estenopo, mm
ANCHO, ALTO, SHIFT = 60.0, 80.0, 10.0
LA_PAZ = ("-16.4957", "-68.1336", 3650)
EV = {"pleno sol": 15, "sol velado o fachada clara en sombra": 13, "sombra cerrada": 11}      # a ISO 100

# (soporte, índice bajo, índice alto)
SOPORTES = [
    ("Película radiográfica sensible al verde", 5, 100),
    ("Papel RC multigrado", 3, 6),
    ("Positivo directo Harman", 1, 3),
    ("Emulsión líquida", 1, 2),
    ("Cianotipia, según estimaciones de foro", .0002, .001),
]


def c(x, dec=1):
    """Número con coma decimal y punto de miles."""
    return f"{x:,.{dec}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def segundos(ev100, indice, n=F/D):
    return n*n/2**ev100*100/indice


def legible(s):
    for lim, div, u in ((90, 1, "s"), (5400, 60, "min"), (172800, 3600, "h"), (1e99, 86400, "días sin parar")):
        if s < lim:
            v = s/div
            return f"{c(v, 0 if v >= 10 else 1)} {u}"


def tabla():
    print(f"Estenopo de {c(D, 2)} mm a {F:.0f} mm: f/{F/D:.0f}\n")
    for nombre, bajo, alto in SOPORTES:
        print(nombre, f"(índice {bajo:g} a {alto:g})".replace(".", ","))
        for luz, ev in EV.items():
            print(f"   {luz:<38} {legible(segundos(ev, alto))} a {legible(segundos(ev, bajo))}")


def fachada_en_hierro(minutos_contacto=10, reflectancia=.5):
    """Una copia por contacto recibe el sol de lleno. El estenopo entrega 1/(4N²) de lo que refleja la escena."""
    parte = reflectancia/(4*(F/D)**2)
    dias = minutos_contacto/parte/60/10
    print(f"\nCianotipia de una fachada al sol: llega 1/{c(1/parte, 0)} de la luz de una copia por contacto. "
          f"La misma dosis de {minutos_contacto} min pide {dias/365:.0f} años de días de 10 h de sol.")
    return dias


def pico_del_sol():
    """Luz en el centro de la imagen del sol, en partes de la luz directa. Incluye la difracción."""
    imagen = F*math.radians(.533)                                       # diámetro de la imagen del sol
    geometrico = (D/imagen)**2
    n = 401
    e = np.linspace(-1, 1, n)
    X, Y = np.meshgrid(e, e)
    r = np.hypot(X, Y)
    onda = 370e-6
    # Difracción lejana de un agujero circular a 370 nm, integrada sobre el disco del sol.
    x = np.pi*D*r/(onda*F) + 1e-9
    j1 = np.array([np.mean(np.cos(np.linspace(0, np.pi, 400)-v*np.sin(np.linspace(0, np.pi, 400)))) for v in np.linspace(0, x.max(), 1500)])
    airy = (2*np.interp(x, np.linspace(0, x.max(), 1500), j1)/x)**2
    parte = airy[r <= imagen/2].sum()/airy.sum()                       # cuánta luz del agujero cae en el disco central
    con_difraccion = geometrico*min(1, parte)
    return imagen, con_difraccion


def sol_en_hierro():
    imagen, alto = pico_del_sol()
    paso = F*math.radians(15)                                           # mm por hora en el eje
    dosis = imagen/paso*60*math.pi/4                                     # min de sol directo por pasada, cuerda media
    print(f"\nEl sol mismo: su imagen mide {c(imagen, 2)} mm y tiene cerca de {c(alto, 2)} de la luz directa. "
          f"Corre {c(paso)} mm por hora, así que cada punto recibe unos {c(dosis*alto)} min de sol por día.")
    # Días en que la huella cae sobre la misma línea: mientras la declinación cambia menos que el diámetro del sol.
    for nombre, fecha in (("solsticio de junio", "2027/6/21"), ("equinoccio de septiembre", "2027/9/23")):
        centro = ephem.Date(fecha)

        def dec(k):
            s = ephem.Sun()
            s.compute(ephem.Date(centro+k))
            return math.degrees(s.dec)
        juntos = [k for k in np.arange(-40, 40.5, .5) if abs(dec(k)-dec(0)) < .533]
        dias = juntos[-1]-juntos[0]
        suma = sum(max(0, 1-abs(dec(k)-dec(0))/.533) for k in range(-40, 41))*dosis
        print(f"   {nombre}: la huella se repite unos {dias:.0f} días y junta unos {suma*alto:.0f} min de sol.")
    print("   Una copia por contacto pide 5 a 15 min con la fórmula clásica y 1 a 3 min con la de Ware.")


def hacia_donde(fecha="2027/6/21"):
    """Hacia qué lado se registra el tramo más largo del recorrido del sol, con la cámara a nivel y el shift arriba."""
    o = ephem.Observer()
    o.lat, o.lon, o.elevation = LA_PAZ[0], LA_PAZ[1], LA_PAZ[2]
    puntos = []
    base = ephem.Date(fecha)
    for m in range(0, 1440, 5):
        o.date = ephem.Date(base+4/24+m/1440)                            # medianoche en Bolivia + m
        s = ephem.Sun(o)
        if s.alt > math.radians(4):
            puntos.append((m, float(s.az), float(s.alt)))
    mejor = []
    for az in range(0, 360, 5):
        a = math.radians(az)
        dentro = 0
        for m, saz, alt in puntos:
            z = math.cos(alt)*math.cos(saz-a)
            if z <= 0:
                continue
            x, y = F*math.cos(alt)*math.sin(saz-a)/z, F*math.sin(alt)/z-SHIFT
            dentro += abs(x) < ANCHO/2 and abs(y) < ALTO/2
        mejor.append((dentro*5/60, az))
    h, az = max(mejor)
    print(f"\nEl {ephem.Date(fecha).datetime():%d-%m-%Y} en La Paz, a nivel y con el shift arriba, el mejor rumbo es {az}° "
          f"(norte verdadero): {c(h)} h de sol dentro del cuadro.")


if __name__ == "__main__":
    tabla()
    fachada_en_hierro()
    sol_en_hierro()
    hacia_donde()
