"""Jayri, capa de litio · el acta: lo que se sabe de una toma, escrito antes de dibujar nada.

Distingue tres clases de dato: lo que anotó la mano en la ficha, lo que se calculó y lo que no se pudo saber.
"""
import math

import numpy as np

import datos as d

CIUDADES = {"La Paz": (-16.4957, -68.1336), "El Alto": (-16.5047, -68.1633), "Oruro": (-17.9833, -67.15),
            "Potosí": (-19.5836, -65.7531), "Uyuni": (-20.4603, -66.8261), "Sucre": (-19.0475, -65.26),
            "Cochabamba": (-17.3895, -66.1568), "Santa Cruz": (-17.7833, -63.1821)}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]


def num(x, dec=0):
    """Número a la manera de Bolivia: punto de miles y coma decimal."""
    s = f"{x:,.{dec}f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return "0" + s[2:] if s.startswith("-0") and not s.strip("-0,.") else s


def coordenadas(lat, lon):
    return f"{num(abs(lat), 4)}° {'S' if lat < 0 else 'N'}, {num(abs(lon), 4)}° {'O' if lon < 0 else 'E'}"


def lado(acimut, mira):
    return (acimut-mira+180) % 360-180


def tomar_datos(ficha, terreno):
    """Todo lo que se sabe del momento de la toma, sin luz. `ficha` viene de jayri_litio.leer_ficha."""
    lat, lon, cuando, alcance = ficha["latitud"], ficha["longitud"], ficha["cuando"], ficha["alcance"]
    elev = float(terreno.elevacion(lat, lon))
    if math.isnan(elev):
        raise ValueError(f"no hay terreno guardado para {coordenadas(lat, lon)}. "
                         f"Con red: python datos.py descargar {lat} {lon} {alcance:.0f}")
    ojo = elev+1.5
    if ficha["norte"] == "verdadero":
        decl, acimut = None, ficha["rumbo"] % 360
    else:
        decl = ficha["declinacion"] if ficha["declinacion"] is not None else d.declinacion(lat, lon, elev, cuando)
        acimut = (ficha["rumbo"]+decl) % 360
    cumbres = []
    for nombre, (la, lo) in d.CUMBRES.items():
        c = terreno.cumbre(la, lo)
        if c is None:
            continue
        km, az = d.distancia_y_acimut(lat, lon, c[0], c[1])
        if km > alcance or km < .5:
            continue
        ang = math.degrees(math.atan2(c[2]-ojo-float(d.caida(km)), km*1000))
        tapa, _, hasta = terreno.horizonte(lat, lon, ojo, [az], km-.5)
        cumbres.append(dict(nombre=nombre, km=km, acimut=az, altura=ang, cota=c[2], sabido=bool(hasta[0] >= km-.8),
                            visible=bool(ang >= tapa[0])))
    cielo = d.cielo(lat, lon, elev, cuando)
    for a in cielo.values():
        tapado = None if a["altura"] < 0 else terreno.tapado(lat, lon, ojo, a["acimut"], a["altura"], alcance)
        a["estado"] = ("bajo tierra" if a["altura"] < 0 else
                       {True: "detrás del cerro", False: "a la vista", None: "sin saber"}[tapado])
    cielo["luna"]["limbo"] = d.limbo_iluminado(cielo["luna"], cielo["sol"])
    origenes = {}
    for material, (nombre, (la, lo)) in d.ORIGENES.items():
        km, az = d.distancia_y_acimut(lat, lon, la, lo)
        origenes[material] = dict(nombre=nombre, km=km, acimut=az)
    cerca, (la, lo) = min(CIUDADES.items(), key=lambda c: d.distancia_y_acimut(lat, lon, *c[1])[0])
    ciudad = cerca if d.distancia_y_acimut(lat, lon, la, lo)[0] < 40 else None
    return dict(ficha=ficha, lat=lat, lon=lon, elevacion=elev, ojo=ojo, ciudad=ciudad, cuando_utc=cuando,
                hora_local=cuando.astimezone(d.HORA_BOLIVIA), acimut=acimut, declinacion=decl,
                inclinacion=ficha["inclinacion"], shift=ficha["shift"], alcance_km=alcance,
                cumbres=cumbres, origenes=origenes, **cielo)


def _donde(dentro, acimut, mira):
    if dentro:
        return "dentro del cuadro"
    x = lado(acimut, mira)
    return "a tu espalda" if abs(x) > 90 else f"fuera del cuadro, {num(abs(x))}° a la {'izquierda' if x < 0 else 'derecha'}"


def _astro(nombre, a, donde):
    art, la = ("La luna", "la") if nombre == "luna" else ("El sol", "lo")
    alto = num(abs(a["altura"]))
    if a["estado"] == "bajo tierra":
        cola = f", {donde}. Se {la} dibuja a través de la tierra." if donde.startswith("dentro") else f", {donde}."
        return f"{art} está {alto}° bajo el horizonte{cola}"
    extra = {"a la vista": "", "detrás del cerro": " pero detrás de un cerro",
             "sin saber": ". Falta terreno para saber si un cerro " + la + " tapa"}[a["estado"]]
    return f"{art} está {alto}° sobre el horizonte{extra}, {donde}." if a["estado"] != "sin saber" else \
        f"{art} está {alto}° sobre el horizonte, {donde}{extra}."


def texto(t, placa, terreno, huecos=()):
    """El acta, línea por línea. `placa` sabe qué cae dentro del cuadro; `huecos` son tramos sin terreno."""
    f, h = t["ficha"], t["hora_local"]
    dentro = lambda az, al: (lambda p: p is not None and placa.dentro(*p))(placa.proyectar(az, al))
    L = [f"Placa {f['placa']}. {DIAS[h.weekday()].capitalize()} {h.day} de {MESES[h.month-1]} de {h.year}, {h:%H:%M}, hora de Bolivia."]
    if f["simulacion"]:
        L.append("SIMULACIÓN: esta toma no se hizo.")
    lugar = f["lugar"] or (f"cerca de {t['ciudad']}" if t["ciudad"] else "")
    L.append(f"Lugar: {lugar+', ' if lugar else ''}{coordenadas(t['lat'], t['lon'])}, a {num(t['elevacion'])} m.")
    if t["declinacion"] is None:
        L.append(f"Miras al {d.rumbo(t['acimut'])}, a {num(t['acimut'])}° del norte verdadero.")
    else:
        L.append(f"La brújula marcó {num(f['rumbo'])}°. Aquí se desvía {num(abs(t['declinacion']), 1)}° al "
                 f"{'oeste' if t['declinacion'] < 0 else 'este'}, así que miras a {num(t['acimut'])}°: al {d.rumbo(t['acimut'])}.")
    abajo, arriba = placa.campo_vertical()
    inc = t["inclinacion"]
    pose = "a nivel" if abs(inc) < .5 else f"inclinada {num(abs(inc))}° hacia {'arriba' if inc > 0 else 'abajo'}"
    sube = f", con el estenopo subido {num(t['shift'], 1 if t['shift'] % 1 else 0)} mm" if t["shift"] else ""
    alto = lambda g: f"{num(abs(g))}° {'sobre' if g >= 0 else 'bajo'} el horizonte"
    L.append(f"Cámara {pose}{sube}: el cuadro va de {alto(abajo)} a {num(abs(arriba))}° {'sobre él' if arriba >= 0 else 'bajo él'}.")
    if f["exposicion"]:
        m, s = divmod(round(f["exposicion"]), 60)
        dura = " ".join(p for p in (f"{m//60} h" if m >= 60 else "", f"{m % 60} min" if m % 60 or not m else "", f"{s} s" if s else "") if p)
        L.append(f"Luz: {dura} desde las {h:%H:%M}" + (f", sobre {f['soporte']}" if f["soporte"] else "") + ".")
    elif f["soporte"]:
        L.append(f"Soporte: {f['soporte']}.")
    vistas = [c for c in t["cumbres"] if dentro(c["acimut"], c["altura"])]
    for c in vistas:
        if c["visible"] and c["sabido"]:
            L.append(f"Tendrías que ver el {c['nombre']}, a {num(c['km'])} km y {num(c['altura'], 1)}° sobre el horizonte. "
                     f"El terreno que usé le da {num(c['cota'])} m.")
        else:
            L.append(f"El {c['nombre']} está a {num(c['km'])} km, detrás de otro cerro.")
    if not any(c["visible"] for c in vistas):
        ang, km, hasta = (float(v[0]) for v in terreno.horizonte(t["lat"], t["lon"], t["ojo"], [t["acimut"]],
                                                                   t["alcance_km"]))
        if hasta >= t["alcance_km"]-.2 and dentro(t["acimut"], ang):
            L.append(f"Al centro del cuadro, el terreno corta la vista a {num(km, 1)} km, {num(ang, 1)}° sobre el horizonte.")
    for a, b in huecos:
        L.append(f"Falta terreno entre {num(a % 360)}° y {num(b % 360)}°. Ese tramo del horizonte no se dibuja.")
    lu, so = t["luna"], t["sol"]
    L.append(f"Luna: {lu['fase']}, iluminada al {num(lu['iluminacion_pct'])} %.")
    L.append(_astro("luna", lu, _donde(dentro(lu["acimut"], lu["altura"]), lu["acimut"], t["acimut"])))
    L.append(_astro("sol", so, _donde(dentro(so["acimut"], so["altura"]), so["acimut"], t["acimut"])))
    for material, art in (("plata", "La plata"), ("litio", "El litio")):
        o = t["origenes"][material]
        L.append(f"{art}: {o['nombre']}, a {num(o['km'])} km al {d.rumbo(o['acimut'])}, "
                 f"{_donde(dentro(o['acimut'], 0), o['acimut'], t['acimut'])}, detrás del horizonte.")
    L.append(linea_litio(t.get("bateria"), f["bateria"]))
    if f["notas"]:
        L.append("Notas: " + f["notas"])
    return L


def linea_litio(medida, anotada):
    """Con qué batería se calculó la capa violeta."""
    if medida:
        gasto = f", que entregaba {num(medida['w'], 1)} W: unos {num(medida['w']*medida['s']/3.6)} mWh" if medida.get("w") else ""
        return f"Litio: la capa violeta se calculó en {num(medida['s'], 1)} s con una batería {medida['tipo']}{gasto}."
    if anotada:
        return f"Litio: la capa violeta se calculó con {anotada}."
    return "Litio: falta anotar con qué batería se calculó la capa violeta."


def tramos(mascara, valores):
    """Intervalos [(inicio, fin)] donde la máscara es cierta."""
    m = np.concatenate([[False], mascara, [False]]).astype(int)
    a, b = np.where(np.diff(m) == 1)[0], np.where(np.diff(m) == -1)[0]-1
    return [(float(valores[i]), float(valores[j])) for i, j in zip(a, b)]
