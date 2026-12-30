#!/usr/bin/env python3
"""Lee en Internet Archive el estado de derechos de cada libro y escribe libros_bolivia.md y libros_bolivia.json."""
import datetime, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
from curaduria import get

RAIZ = Path(__file__).resolve().parent.parent
# (sección, identificador, título, autoría, edición, por qué leerlo, [(página, cita, comentario)])
LIBROS = [
("Mito: la luna, la piedra, el agua", "islandsoftiticac00band_0", "The Islands of Titicaca and Koati", "Adolph F. Bandelier", "Nueva York, 1910",
 "La fuente más cercana al título del poema. De aquí sale la pieza n.º 10.",
 [("294", "one of whom, an aged blind man, also stated that the moon was created there", "Un anciano ciego le cuenta que la luna fue creada en la Roca Sagrada."),
  ("294", "the children were deposited in caves, where they were kept alive by water dripping from the rock of the ceiling", "Agua de piedra, literalmente: niños que sobreviven con lo que gotea del techo de una cueva."),
  ("277", "did not worship the sun as sun, nor the moon as moon. They considered both to be material and created objects", "Una luna sin culto, casi la de «no me debes luz».")]),
("Mito: la luna, la piedra, el agua", "mitossupersticio00pareuoft", "Mitos, supersticiones y supervivencias populares de Bolivia", "M. Rigoberto Paredes", "La Paz, 1920",
 "El libro boliviano que más dialoga con el poema.",
 [("81–82", "Cuentan de él [el zorro], que una vez, se enamoró de la Luna y con objeto de verla de cerca, logró subir al cielo y la abrazó y besó tanto, que dejó estampadas las manchas que hasta ahora se notan en su brillante faz.", "El cánido, la luna y el deseo que deja marca."),
  ("28–29", "redujo a piedras a los culpables", "Huirakhocha petrifica a los desobedientes y solo después hace salir el sol, la luna y las estrellas."),
  ("107–108", "", "En los eclipses se golpeaba a los perros para que sus aullidos espantaran al espíritu que devoraba la luna.")]),
("Mito: la luna, la piedra, el agua", "b24883566", "Peru: Incidents of Travel and Exploration in the Land of the Incas", "E. George Squier", "Nueva York, 1877",
 "El capítulo XIX visita Coati, la isla «consagrada a la Luna», y recorre Tiahuanaco con planos y grabados.", []),
("Lengua: maneras de mirar y de llamar", "vocabulariodela02bertgoog", "Vocabulario de la lengua aymara", "Ludovico Bertonio", "Juli, 1612; facsímil de Leipzig, 1879",
 "La p. 317 es la pieza n.º 24: una columna de verbos para mirar.",
 [("317", "Mirar arriba: Vllutatha. Mirar abaxo: Vllintatha. Mirarse cara a cara: Vllcchuquisitha.", "Tres distancias posibles entre dos cuerpos.")]),
("Lengua: maneras de mirar y de llamar", "b30524738", "Arte de los metales", "Álvaro Alonso Barba, cura en Potosí", "Madrid, 1640; edición de 1729",
 "Metalurgia y alquimia escritas desde Potosí.",
 [("41", "llamando Sol al Oro; á la Plata Luna", "En Potosí la luna se sacaba de la montaña: plata, piedra y deuda.")]),
("La ciudad y su río", "bolivianandesrec1901conw", "The Bolivian Andes", "Sir Martin Conway", "Nueva York y Londres, 1901",
 "De aquí sale la pieza n.º 21.",
 [("92", "crossing the almost dry bed of La Paz River itself", "Un río de piedra que da nombre a la ciudad.")]),
("La ciudad y su río", "estudiosobrelac00agrigoog", "Estudio sobre la climatología de La Paz", "Víctor E. Marchant Y.", "La Paz, 1906",
 "Tablas de lluvia, cielo y temperatura: el clima concreto bajo el que alguien mira la luna desde La Paz.", []),
("La ciudad y su río", "tiahuanacoboliv00holm", "Tiahuanaco, Bolivia, 1909", "William Henry Holmes", "Manuscrito de campo, 1909",
 "Dibujos arqueológicos sobre formularios de telegrama. Es la pieza n.º 6.", []),
("La ciudad y su río", "postcardsfrombo00hell", "Postcards from Bolivia", "Colección de Edmund Heller", "Ca. 1915",
 "Un juego breve de postales; la primera es la pieza n.º 11.", []),
("Viajes ilustrados", "bub_gb_-vUcgZThgSIC", "Voyage dans le nord de la Bolivie", "Hugues Algernon Weddell", "París, 1853",
 "Un botánico camino a los lavaderos de oro de Tipuani.", []),
("Viajes ilustrados", "prouetbolivierc00wiengoog", "Pérou et Bolivie", "Charles Wiener", "París, 1880",
 "Viaje arqueológico y etnográfico con muchos grabados. Conviene mirarlo sabiendo que la mirada del viajero también es un espectáculo.", []),
("Viajes ilustrados", "boliviaseptann00bres", "Bolivia. Sept années d'explorations", "André Bresson", "París, 1886",
 "Siete años de exploraciones, según el título. No lo revisé por dentro.", []),
("Poesía boliviana", "odas00tamagoog", "Odas", "Franz Tamayo", "La Paz, 1898",
 "Un libro temprano de Tamayo. En una de las odas la luna entra a la celda del último Inca.",
 [("", "Y el primer rayo de la luna entraba / Por la ventana á la mazmorra fria", "La luna vuelve a acompañar a quien no quedó entero. Localicé los versos en el texto digitalizado, que no conserva el número de página.")]),
("Poesía boliviana", "castaliabrbara00jaim", "Castalia bárbara", "Ricardo Jaimes Freyre", "Buenos Aires, 1899",
 "Modernismo de nieve y dioses vencidos. No pude abrir el texto (el servidor dio error), así que lo recomiendo por su lugar en la tradición y no por una lectura directa.", []),
]


def derechos(ident):
    m = get(f"https://archive.org/metadata/{ident}/metadata").json()["result"]
    v = m.get("licenseurl") or m.get("rights") or m.get("possible-copyright-status")
    if isinstance(v, list):
        v = " ".join(v)
    if not v:
        return "Sin declarar: consúltalo antes de reproducirlo", False
    if "publicdomain/mark" in v or "Public Domain Mark" in v:
        return "Public Domain Mark 1.0", True
    return {"NOT_IN_COPYRIGHT": "Sin copyright vigente (NOT_IN_COPYRIGHT)"}.get(v, f"«{v}»"), True


with ThreadPoolExecutor(4) as ex:
    D = dict(zip((l[1] for l in LIBROS), ex.map(derechos, (l[1] for l in LIBROS))))

hoy = datetime.date.today().isoformat()
o = ["# Libros de Bolivia en Internet Archive", "",
     "Biblioteca de trabajo reunida durante la curaduría. El estado de derechos es el que declara Internet Archive "
     f"en los metadatos de cada ejemplar, leído el {hoy}. Las citas proceden de esos ejemplares.", ""]
J, sec = [], None
for s, i, t, a, e, por, citas in LIBROS:
    if s != sec:
        o += [f"## {s}", ""]; sec = s
    o += [f"### [{t}](https://archive.org/details/{i})", "", f"{a.rstrip('.')}. {e.rstrip('.')}.", "", por, ""]
    for p, c, k in citas:
        o.append((f"- P. {p}: " if p else "- ") + (f"«{c}». " if c else "") + k)
    if citas:
        o.append("")
    o += [f"**Derechos:** {D[i][0]}. **Identificador:** `{i}`", ""]
    J.append(dict(seccion=s, identificador=i, titulo=t, autoria=a, edicion=e, enlace=f"https://archive.org/details/{i}", derechos=D[i][0],
                  derechos_declarados=D[i][1], nota=por, citas=[dict(pagina=p, cita=c or None, comentario=k) for p, c, k in citas]))
o += ["## Dos avisos", "",
      "- **Paredes (1920)** no declara derechos en Internet Archive. Por eso el cuaderno cita el texto y no reproduce sus páginas.",
      "- **«La Lengua de Adán», de Emeterio Villamil de Rada**, aparece en Internet Archive fechada en 1888, pero el archivo es la edición de 2016 de la "
      "Biblioteca del Bicentenario, con licencia no comercial. Vale la pena leerla: propone que Endimión, el amante dormido de la Luna, viene del aymara "
      "*kala iqui*, «dormido como una piedra». La etimología es fantasiosa y la imagen es perfecta. No la usé como pieza libre.", ""]
(RAIZ / "libros_bolivia.md").write_text("\n".join(o), encoding="utf-8")
(RAIZ / "libros_bolivia.json").write_text(json.dumps(dict(consultado=hoy, libros=J), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for i, (d, _) in D.items():
    print(f"{i:32} {d}")
