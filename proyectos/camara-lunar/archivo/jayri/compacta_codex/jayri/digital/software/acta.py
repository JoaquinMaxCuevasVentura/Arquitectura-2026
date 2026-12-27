"""Jayri de litio · el acta: lo que la cámara escribe antes de soñar.

El acta se escribe en castellano, con datos calculados: lugar, hora, hacia dónde mira la cámara,
qué tapa el terreno, dónde están el sol y la luna (aunque estén detrás de un cerro o bajo tus pies)
y dónde quedan la plata y el litio. El modelo que sueña la imagen no lee castellano: recibe una
traducción en inglés (`indicacion`), que también se imprime, para que se vea qué se le pidió.
"""
import math

import numpy as np

import datos as d

CAMPO = (60.0, 45.0)        # campo horizontal y vertical del cuadro, en grados (como un 35 mm normal)
CIUDADES = {                # para nombrar el lugar, aproximado: el acta dice "cerca de"
    "La Paz": (-16.4957, -68.1336), "El Alto": (-16.5047, -68.1633), "Oruro": (-17.9833, -67.15),
    "Potosí": (-19.5836, -65.7531), "Uyuni": (-20.4603, -66.8261), "Sucre": (-19.0475, -65.26),
    "Cochabamba": (-17.3895, -66.1568), "Santa Cruz": (-17.7833, -63.1821),
}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre",
         "octubre", "noviembre", "diciembre"]
RUMBOS_EN = ["north", "north-northeast", "northeast", "east-northeast", "east", "east-southeast",
             "southeast", "south-southeast", "south", "south-southwest", "southwest", "west-southwest",
             "west", "west-northwest", "northwest", "north-northwest"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def num(x, dec=0):
    """Número a la manera de Bolivia: punto de miles y coma decimal."""
    s = f"{x:,.{dec}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def diferencia_acimut(a, b):
    return (a - b + 180) % 360 - 180


def en_el_cuadro(acimut, altura, mira_az, mira_alt, campo=CAMPO):
    dx = diferencia_acimut(acimut, mira_az)*math.cos(math.radians(altura))
    dy = altura - mira_alt
    return abs(dx) <= campo[0]/2 and abs(dy) <= campo[1]/2, dx, dy


def ciudad_cercana(lat, lon):
    nombre, (la, lo) = min(CIUDADES.items(), key=lambda c: d.distancia_y_acimut(lat, lon, *c[1])[0])
    km, _ = d.distancia_y_acimut(lat, lon, la, lo)
    return nombre if km < 40 else None


def tomar_datos(lat, lon, cuando_utc, acimut, inclinacion, alcance_km, terreno, ambiente=None, numero=None,
                campo=CAMPO, centro_alt=None):
    """Todo lo que la cámara sabe en el momento del disparo, sin luz.

    `campo` y `centro_alt` describen el cuadro real (con shift, el centro del cuadro no es la inclinación)."""
    centro = inclinacion if centro_alt is None else centro_alt
    elev = float(terreno.elevacion(lat, lon))
    ojo = elev + 1.5
    cielo = d.cielo(lat, lon, elev, cuando_utc)
    h_ang, h_km = terreno.horizonte(lat, lon, ojo, [acimut], alcance_km)
    cumbres = []
    for nombre, (la, lo) in d.CUMBRES.items():
        cla, clo, cel = terreno.cumbre(la, lo)
        km, az = d.distancia_y_acimut(lat, lon, cla, clo)
        if km > alcance_km:
            continue
        ang = math.degrees(math.atan2(cel - ojo - km**2/(2*d.RADIO_TIERRA)*(1-d.REFRACCION)*1000, km*1000))
        tapa, _ = terreno.horizonte(lat, lon, ojo, [az], km - .5)
        dentro, dx, _ = en_el_cuadro(az, ang, acimut, centro, campo)
        cumbres.append(dict(nombre=nombre, km=km, acimut=az, angulo=ang, cota=cel,
                            visible=bool(ang >= tapa[0]), dentro=dentro, dx=dx))
    astros = {}
    for nombre in ("sol", "luna"):
        a = cielo[nombre]
        horiz, _ = terreno.horizonte(lat, lon, ojo, [a["acimut"]], 60.0)
        dentro, dx, dy = en_el_cuadro(a["acimut"], a["altura"], acimut, centro, campo)
        estado = "bajo tus pies" if a["altura"] < 0 else ("detrás del cerro" if a["altura"] < horiz[0] else "a la vista")
        astros[nombre] = dict(a, dentro=dentro, dx=dx, dy=dy, horizonte_local=float(horiz[0]), estado=estado)
    origenes = {}
    for material, (nombre, (la, lo)) in d.ORIGENES.items():
        km, az = d.distancia_y_acimut(lat, lon, la, lo)
        dentro, dx, _ = en_el_cuadro(az, 0, acimut, centro, campo)
        origenes[material] = dict(nombre=nombre, km=km, acimut=az, dentro=dentro, dx=dx)
    return dict(numero=numero, lat=lat, lon=lon, elevacion=elev, cuando_utc=cuando_utc,
                hora_local=cuando_utc.astimezone(d.HORA_BOLIVIA), ciudad=ciudad_cercana(lat, lon),
                acimut=acimut % 360, inclinacion=inclinacion, alcance_km=alcance_km,
                horizonte=dict(angulo=float(h_ang[0]), km=float(h_km[0])), cumbres=cumbres,
                sol=astros["sol"], luna={**astros["luna"], "limbo": d.limbo_iluminado(astros["luna"], astros["sol"])},
                origenes=origenes, ambiente=ambiente or {})


def _lado(dx):
    return "a la izquierda" if dx < 0 else "a la derecha"


def _astro(nombre, a, femenino):
    art = "La" if femenino else "El"
    alt = a["altura"]
    if a["dentro"]:
        donde = "dentro del cuadro"
    elif abs(a["dx"]) > 90:
        donde = "a tu espalda"
    else:
        donde = f"fuera del cuadro, {num(abs(a['dx']))}° {_lado(a['dx'])}"
    if a["estado"] == "bajo tus pies":
        cola = ": la máquina " + ("la" if femenino else "lo") + " dibuja a través de la tierra." if a["dentro"] else "."
        return f"{art} {nombre} está {num(-alt)}° bajo el horizonte, {donde}{cola}"
    if a["estado"] == "detrás del cerro":
        return f"{art} {nombre} está {num(alt)}° sobre el horizonte pero detrás del cerro, {donde}."
    return f"{art} {nombre} está {num(alt)}° sobre el horizonte, {donde}."


def texto(t):
    """El acta en castellano, línea por línea."""
    h = t["hora_local"]
    lineas = [f"{DIAS[h.weekday()].capitalize()} {h.day} de {MESES[h.month-1]} de {h.year}, "
              f"{h:%H:%M} (hora de Bolivia)."]
    lugar = f"cerca de {t['ciudad']}, " if t["ciudad"] else ""
    lineas.append(f"Lugar: {lugar}{num(t['lat'], 4)}, {num(t['lon'], 4)}, a {num(t['elevacion'])} m.")
    amb = t["ambiente"]
    if amb:
        lineas.append(f"Aire: {num(amb['temperatura'], 1)} °C y {num(amb['presion'])} hPa.")
    inc = t["inclinacion"]
    hacia = "hacia arriba" if inc >= 0 else "hacia abajo"
    lineas.append(f"Miras al {d.rumbo(t['acimut'])} ({num(t['acimut'])}°), {num(abs(inc))}° {hacia}. "
                  f"Alcance: {num(t['alcance_km'])} km.")
    hz = t["horizonte"]
    nombradas = [c for c in t["cumbres"] if c["dentro"] and c["visible"]]
    if nombradas:
        for c in nombradas:
            lineas.append(f"Ves el {c['nombre']} ({num(c['cota'])} m en el terreno), a {num(c['km'])} km, "
                          f"{num(c['angulo'], 1)}° sobre el horizonte.")
    else:
        lineas.append(f"El terreno corta la vista a {num(hz['km'], 1)} km, {num(hz['angulo'], 1)}° sobre el horizonte.")
    for c in t["cumbres"]:
        if c["dentro"] and not c["visible"]:
            lineas.append(f"Detrás del cerro, sin verse, está el {c['nombre']}, a {num(c['km'])} km.")
    if t.get("exposicion_s"):
        m, sg = divmod(round(t["exposicion_s"]), 60)
        lineas.append(f"Exposición de plata: {m} min {sg} s con la tapa quitada desde las {h:%H:%M}.")
    lu = t["luna"]
    lineas.append(f"Luna: {lu['fase']}, {num(lu['iluminacion_pct'])} % iluminada, {num(lu['edad_dias'], 1)} días.")
    lineas.append(_astro("luna", lu, True))
    lineas.append(_astro("sol", t["sol"], False))
    for material, o in t["origenes"].items():
        donde = "dentro del cuadro" if o["dentro"] else (
            "a tu espalda" if abs(o["dx"]) > 90 else f"{num(abs(o['dx']))}° {_lado(o['dx'])}")
        art = "La" if material == "plata" else "El"
        lineas.append(f"{art} {material} ({o['nombre']}) queda a {num(o['km'])} km, al {d.rumbo(o['acimut'])}, "
                      f"{donde}, detrás del horizonte.")
    if t.get("origen"):
        lineas.append("Origen de la toma: " + t["origen"] + ".")
    for fase, medida in t.get("instrumentacion", {}).get("balances", {}).items():
        if medida.get("mAh") is None:
            lineas.append(f"{fase}: sin medir.")
        else:
            lineas.append(f"{fase}: {medida['mAh']:.3f} mAh, {medida['Wh']:.5f} Wh.")
    return lineas


def momento_del_dia(sol_altura):
    if sol_altura > 10:
        return "daylight"
    if sol_altura > -1:
        return "golden hour, low sun"
    if sol_altura > -12:
        return "dusk twilight"
    return "night"


def indicacion(t):
    """Lo que recibe el modelo, en inglés. Literal y corta: se imprime junto al acta."""
    partes = [f"a photograph, {momento_del_dia(t['sol']['altura'])}",
              f"looking {RUMBOS_EN[int((t['acimut'] % 360)/22.5 + .5) % 16]}",
              f"from {t['ciudad'] + ', Bolivia' if t['ciudad'] else 'the Bolivian Andes'}, {t['elevacion']:.0f} m altitude"]
    for c in t["cumbres"]:
        if c["dentro"] and c["visible"]:
            partes.append(f"snow-capped mountain {c['km']:.0f} km away, {c['angulo']:.0f} degrees above the horizon")
    if not any(c["dentro"] and c["visible"] for c in t["cumbres"]):
        partes.append(f"steep hillside {t['horizonte']['km']:.1f} km away")
    lu = t["luna"]
    if lu["dentro"] and lu["estado"] == "a la vista" and lu["iluminacion_pct"] >= 3:
        forma = "full moon" if lu["iluminacion_pct"] > 97 else ("crescent moon" if lu["iluminacion_pct"] < 40 else "moon")
        partes.append(f"{forma} {lu['altura']:.0f} degrees above the horizon")
    if t["inclinacion"] < -30:
        partes.append("camera pointing at the ground")
    amb = t["ambiente"]
    if amb:
        partes.append(f"{amb['temperatura']:.0f} degrees Celsius")
    return ", ".join(partes)


def semilla(t):
    """Misma luna, mismo lugar, misma dirección: misma semilla. El grano lo pone el tiempo."""
    clave = f"{t['lat']:.3f}{t['lon']:.3f}{t['acimut']:.0f}{t['luna']['edad_dias']:.1f}"
    return int.from_bytes(clave.encode(), "little") % 2**31


if __name__ == "__main__":
    import datetime as dt
    ter = d.Terreno()
    t = tomar_datos(-16.4957, -68.1336, dt.datetime(2026, 12, 8, 22, 0, tzinfo=dt.timezone.utc),
                    157.0, 2.0, 60.0, ter, dict(temperatura=11.2, presion=652))
    print("\n".join(texto(t)))
    print(indicacion(t))
    print(np.round(t["horizonte"]["angulo"], 2))
