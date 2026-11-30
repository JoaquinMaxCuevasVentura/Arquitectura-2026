"""Geometría de una lata solarigráfica en La Paz.

Calcula, para varias latas y orientaciones, qué parte del recorrido diario del
sol cae sobre el papel, y dibuja las trayectorias del sol con el campo de la lata.
También da las fechas de luna nueva para empezar y terminar una exposición de
un ciclo lunar (un *phaxsi*).

Uso:  python geometria_lata.py        (requiere numpy, matplotlib y ephem)

Modelo de la lata: cilindro vertical de diámetro D y alto H. El estenopo está en
la pared, a una altura hp sobre el fondo; el papel cubre la pared opuesta, del
fondo al borde, en un arco de 300° (campo horizontal de ±75°). Un rayo que llega
con desvío horizontal d respecto del eje de la lata recorre L = D·cos(d) hasta el
papel y cae a la altura hp − L·tan(altura del sol). Si esa altura queda entre 0 y
H, el sol marca el papel.
"""

import datetime as dt
import math
import os

import ephem
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
LAT, LON, ELEV = "-16.4955", "-68.1336", 3640  # La Paz, plaza Murillo aprox.
UTC_BOLIVIA = -4
CAMPO_H = 75  # grados a cada lado del eje

LATAS = {
    "A. Lata 10 × 12 cm, agujero al medio": dict(D=10.0, H=12.0, hp=6.0),
    "B. Lata 10 × 12 cm, agujero arriba (shift)": dict(D=10.0, H=12.0, hp=11.0),
    "C. Tubo PVC 110 mm × 25 cm, agujero arriba (shift)": dict(D=10.4, H=25.0, hp=23.0),
}
ORIENTACIONES = {"norte": 0, "este": 90, "sur": 180, "oeste": 270}
FECHAS = {
    "21 dic (solsticio)": dt.date(2026, 12, 21),
    "20 mar (equinoccio)": dt.date(2027, 3, 20),
    "21 jun (solsticio)": dt.date(2027, 6, 21),
}


def recorrido_sol(fecha, paso_min=5):
    """Lista de (azimut, altura) en grados, de sol a sol, para una fecha local."""
    obs = ephem.Observer()
    obs.lat, obs.lon, obs.elevation = LAT, LON, ELEV
    obs.pressure = 0
    sol = ephem.Sun()
    pts = []
    inicio = dt.datetime.combine(fecha, dt.time(0, 0)) - dt.timedelta(hours=UTC_BOLIVIA)
    for k in range(0, 24 * 60, paso_min):
        obs.date = inicio + dt.timedelta(minutes=k)
        sol.compute(obs)
        alt = math.degrees(sol.alt)
        if alt > 0:
            pts.append((math.degrees(sol.az), alt))
    return np.array(pts)


def en_papel(az, alt, eje, D, H, hp):
    d = (az - eje + 180) % 360 - 180
    if abs(d) > CAMPO_H:
        return False
    L = D * math.cos(math.radians(d))
    y = hp - L * math.tan(math.radians(alt))
    return 0 <= y <= H


def estenopo_optimo_mm(f_mm, lam_nm=550):
    return 1.844 * math.sqrt(f_mm * lam_nm * 1e-6)


def main():
    recorridos = {k: recorrido_sol(f) for k, f in FECHAS.items()}

    print("Estenopo óptimo (Mielenz, 550 nm):")
    for nombre, l in LATAS.items():
        d = estenopo_optimo_mm(l["D"] * 10)
        print(f"  {nombre}: {d:.2f} mm, f/{l['D'] * 10 / d:.0f}")

    print("\nAltura máxima del sol que entra en el papel (eje / a 60° del eje):")
    for nombre, l in LATAS.items():
        a0 = math.degrees(math.atan(l["hp"] / l["D"]))
        a60 = math.degrees(math.atan(l["hp"] / (l["D"] * math.cos(math.radians(60)))))
        amin = math.degrees(math.atan((l["hp"] - l["H"]) / l["D"]))
        print(f"  {nombre}: {a0:.0f}° / {a60:.0f}°   (mínima {amin:.0f}°)")

    print("\nAltura del sol al mediodía en La Paz:")
    for k, r in recorridos.items():
        i = r[:, 1].argmax()
        print(f"  {k}: {r[i, 1]:.1f}° hacia el {'sur' if 90 < r[i, 0] < 270 else 'norte'}")

    print("\n% del recorrido diario del sol que marca el papel:")
    filas = []
    for nombre, l in LATAS.items():
        for o, eje in ORIENTACIONES.items():
            cob = [100 * np.mean([en_papel(a, h, eje, **l) for a, h in r]) for r in recorridos.values()]
            filas.append((nombre, o, cob))
            print(f"  {nombre[:2]} mirando al {o:5s}: " + "  ".join(
                f"{k.split(' (')[0]} {c:3.0f}%" for k, c in zip(FECHAS, cob)))

    print("\nLunas nuevas (hora de Bolivia), para exposiciones de un ciclo lunar:")
    d = ephem.Date(dt.datetime(2026, 11, 29))
    for _ in range(5):
        d = ephem.next_new_moon(d)
        local = ephem.Date(d + UTC_BOLIVIA * ephem.hour).datetime()
        print(f"  {local:%d-%m-%Y %H:%M}")
        d = ephem.Date(d + 1)

    # Figura: trayectorias del sol y campo de las latas A y C mirando al norte y al sur
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.2), sharey=True)
    colores = {"21 dic (solsticio)": "#c0392b", "20 mar (equinoccio)": "#b7950b", "21 jun (solsticio)": "#2471a3"}
    for ax, (o, eje) in zip(axes, (("norte", 0), ("sur", 180))):
        for nombre, l, estilo in ((list(LATAS)[0], LATAS[list(LATAS)[0]], ":"),
                                  (list(LATAS)[2], LATAS[list(LATAS)[2]], "-")):
            ds = np.linspace(-CAMPO_H, CAMPO_H, 151)
            L = l["D"] * np.cos(np.radians(ds))
            alto = np.degrees(np.arctan(l["hp"] / L))
            bajo = np.degrees(np.arctan((l["hp"] - l["H"]) / L))
            ax.plot(ds, alto, estilo, color="0.25", lw=1.4)
            ax.plot(ds, np.maximum(bajo, 0), estilo, color="0.25", lw=1.4)
            ax.plot([ds[0]] * 2, [max(bajo[0], 0), alto[0]], estilo, color="0.25", lw=1.4)
            ax.plot([ds[-1]] * 2, [max(bajo[-1], 0), alto[-1]], estilo, color="0.25", lw=1.4,
                    label=nombre.split(",")[0] + (", con shift" if estilo == "-" else ", sin shift"))
        for k, r in recorridos.items():
            dd = (r[:, 0] - eje + 180) % 360 - 180
            corte = np.where(np.abs(np.diff(dd)) > 180)[0]
            for seg in np.split(np.column_stack([dd, r[:, 1]]), corte + 1):
                ax.plot(seg[:, 0], seg[:, 1], color=colores[k], lw=2.2,
                        label=k if seg is not None and k not in ax.get_legend_handles_labels()[1] else None)
        ax.set_xlim(-180, 180)
        ax.set_ylim(0, 90)
        ax.set_xticks(range(-180, 181, 45))
        nombres_az = {0: "N", 90: "E", 180: "S", 270: "O"}
        ax.set_xticklabels([nombres_az.get((eje + t) % 360, f"{(eje + t) % 360}°") for t in range(-180, 181, 45)])
        ax.set_title(f"Lata mirando al {o}")
        ax.set_xlabel("Dirección (azimut)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("Altura del sol sobre el horizonte (°)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=5, fontsize=9, frameon=False)
    fig.suptitle("La Paz (16,5° S): recorrido del sol y lo que alcanza a ver cada lata", fontsize=12)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(os.path.join(AQUI, "sol_la_paz_y_campo_de_lata.png"), dpi=110)


if __name__ == "__main__":
    main()
