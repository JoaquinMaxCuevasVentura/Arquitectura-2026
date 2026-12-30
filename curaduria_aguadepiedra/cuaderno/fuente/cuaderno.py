#!/usr/bin/env python3
"""Compone cuaderno.html. Después, `node imprimir.js` genera los PDF."""
import html, json, sys
sys.dont_write_bytecode = True
from motor import *

E = [  # el poema, estrofa por estrofa
["Cansada de todas nuestras miserias,", "la luna aparece entre cables, más cerca y cruel.", "Desde allí debemos parecer felices."],
["Entre errores, llevamos años hablándole,", "contándole nuestros muertos, rupturas y regresos;", "la piel queda y no revela quién está debajo."],
["Una imagen en conflicto, mito de muchas explicaciones.", "Una acumulación de personificaciones poco transparentes.", "Una piedra en el cielo que se acerca y aleja eternamente."],
["¿Cuántas cosas se habrán prometido usando tu nombre,", "luna de distancias, transformaciones, espectáculo y memoria?", "Pero no me debes luz, a nadie le debes nada."],
["Para su cuerpo y tiempo, todos los ríos son de piedra.", "Ante un destino imaginado y la decepción de lo que fuimos y seremos,", "la vergüenza de la fe me libera de pedirle agua a la piedra."],
["No comprendo a la luna, ni a mi ciudad, ni a ella por haberlas observado;", "las palabras raras quedan cortas, sin cuerpo, sin peso ni deseo.", "¿Cuánto perdemos de nosotros en el enredo de ser el deseo del otro?"],
["La proximidad de cuerpos no disuelve desencuentros.", "El universo cambia, pero cuidarse es poner el cuerpo.", "¿La luna solo acompaña a los que no quedaron enteros?"],
["Acompaña el cansancio, la tristeza sin rencor;", "el erotismo puede quedarse, también el enojo, el humor y el error.", "Podría amar lo que se mueve eternamente, y aun así le diría que se quede."],
]
ROM = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII"]
V = lambda k: "".join(f"<p>{html.escape(x)}</p>" for x in E[k - 1])

ENSAYO = {
0: ["En el derecho medieval inglés, quien era declarado fuera de la ley llevaba desde ese día <i>caput lupinum</i>, cabeza de lobo. Cualquiera podía matarlo y no respondía por ello.",
    "No era un insulto. Era un estado: dejar de contar como persona. El poema se pone esa cabeza antes de empezar, y todo lo que dice después lo dice alguien sin amparo."],
1: ["El poema empieza con la luna cansada. Lo que se cansa es lo mirado. Aparece entre cables, como cualquier cosa en una ciudad, y acercarse no la vuelve más amable.",
    "Después la mirada se da vuelta: desde allí debemos parecer felices. El verso mide a qué distancia una vida se ve bien: unos 384\u202f000 kilómetros.",
    "En esta sección falta la luna. Hay cables, cielo y gente que espera."],
2: ["Hablarle a la luna es usar una línea sin retorno. Se le contaron muertos, rupturas y regresos, y nada vuelve. Aquí las conversaciones fallan por el medio: una calle de un solo sentido, un telegrama en blanco, un cable roto en el océano.",
    "Al final la estrofa baja a la piel, que sobrevive al vínculo y no da testimonio de nadie."],
3: ["Tres definiciones, y ninguna la define. La estrofa avanza quitando: primero los mitos, después los rostros, y al final queda una piedra en movimiento.",
    "El archivo hace el camino al revés. En el Titicaca, una roca concreta dio origen a la luna. En Inglaterra, un ingeniero la hizo de yeso porque la verdadera no se dejaba fotografiar de cerca. Cada explicación agrega una capa y la vuelve menos transparente."],
4: ["Aquí la luna recibe por fin su <i>tú</i>. El poema hace el inventario de lo que se juró en su nombre y enseguida le perdona la deuda. «No me debes luz» es generoso y es exacto: la luz nunca fue suya.",
    "Por eso esta sección está casi a oscuras. En un eclipse la luna no da nada."],
5: ["El centro del poema es geológico. En la luna los ríos son cauces de lava que nadie bebió. De ahí viene el título, una palabra que pega lo que no se mezcla.",
    "«La vergüenza de la fe me libera» es el verso más difícil. La vergüenza suele atar, y aquí suelta: alguien deja de golpear la roca."],
6: ["Luna, ciudad y <i>ella</i> comparten método: haberlas observado. No alcanza. Las palabras raras llegan sin cuerpo, y esta sección contesta con cuerpos sin palabras: una boca sin rostro, un ojo sin dueño, un hilo que dibuja la luna mientras dos manos lo tensan."],
7: ["La estrofa corrige el romanticismo con una frase práctica: cuidarse es poner el cuerpo. Estar cerca no basta. Dos figuras talladas en un mismo bloque se abrazan sin mirarse. Dos soldados se abrazan a un árbol roto para que otros puedan hablar.",
    "La última pregunta queda abierta en el poema. El archivo ofrece una respuesta de vidrio."],
8: ["El final enumera lo que puede quedarse: el erotismo, el enojo, el humor, el error. Es una moral sin pureza, y por eso aquí conviven un lobo flaco, un zorro enamorado y un carro lunar a vela.",
    "Después viene el último verso y contradice lo anterior. Quien ya no pide luz ni agua pide una cosa más. Sabe que la luna no puede quedarse. Se lo dice igual."],
}
ens = lambda k: parrafos(*ENSAYO[k])
folio = iter(range(2, 200, 2))
cab = lambda der="Caput lupinum", clase="", izq="Aguadepiedra": cabeza(next(folio), izq, der, clase)
fol = lambda n, der=0: caja("cab", 330 if der else 16, 9, 14, f"<span>{n}</span>", estilo="display:block;text-align:" + ("right" if der else "left"), z=9)
P = []

# ---------------------------------------------------------------- cubierta (contra + frente)
P.append(pliego(
    img(15, 0, 0, 360, 235, (.09, .19, .915, .80), dpi=230, lo=.13, hi=.86, gamma=1.05, curva=4.5, halo=.35, grano=.8),
    caja("verso xg claro", 251, 192, 104, "<p style='padding:0;text-indent:0'>Aguadepiedra</p>", estilo="font-size:44pt;line-height:44pt"),
    caja("dato claro", 252, 216, 90, "Joaquin Max Cuevas Ventura<br>Cuaderno de investigación visual"),
    caja("dato claro", 12, 216, 90, "32 piezas de archivo abierto<br>para leer junto a un poema"),
    clase="negro", ident="cubierta"))

# portadilla
P.append(pliego(cab(),
    mano(28, 196, "leer primero sin imágenes", 14, -3), trazo([(88.5, 196.9), (98, 196.2)], [(95.4, 194.3), (98, 196.2)], [(98, 196.2), (95.9, 198.4)], grosor=.36, amp=.1),
    caja("num", 194, 40, 150, "*"),
    caja("tit", 194, 52, 150, "Aguadepiedra"),
    caja("num", 194, 63, 150, "<i>Caput lupinum</i>"),
    caja("num", 194, 72, 150, "Joaquin Max Cuevas Ventura"),
    img(9, 212, 84, 114, 104, (.12, .06, .93, .62), lo=.28, hi=.8, curva=4, grano=.5),
    caja("cuerpo", 212, 194, 114, parrafos("Este cuaderno acompaña un poema con piezas de museos, bibliotecas y archivos públicos. Las imágenes tapan páginas ajenas, cruzan el lomo y se anotan a lápiz, como en un libro prestado que alguien no devolvió.")),
    ident="portadilla"))

# poema
def nums(linea):
    return " ".join(str(p["n"]) for p in CAT.values() if p["verso"].strip("¿?") in linea)
partes = [cab(), caja("verso m", 28, 21, 90, "<p>Aguadepiedra <i>/ Caput lupinum</i></p>"), mano(6, 22, nums("Caput lupinum"), 12, -2, w=22)]
for lado, ks in ((0, (1, 2, 3, 4)), (180, (5, 6, 7, 8))):
    partes.append(caja("poema", 28 + lado, 38, 148, "".join(f"<div>{V(k)}</div>" for k in ks)))
    for i, k in enumerate(ks):
        for j, linea in enumerate(E[k - 1]):
            partes.append(mano(6 + lado, 38.4 + i * 32.1 + j * 7.06, nums(linea), 12, -2, w=22))
partes += [mano(28, 190, "los números son las piezas", 13, -2), trazo([(27, 193), (19, 189), (13, 176), (11, 160)], [(7.6, 164), (11, 160), (13.6, 164.6)])]
P.append(pliego(*partes, ident="poema"))

# epígrafe
P.append(pliego(cab("La cabeza de lobo"),
    img(1, 74, 20, 286, 215, (0, .03, 1, .97), foco=(.4, .5), lo="4", hi="99.6", gamma=1.5, curva=7, halo=.15, grano=.75),
    caja("cuerpo", 16, 24, 50, ens(0)),
    ficha(1, 16, 142, 50, nota="Según el museo, se parece mucho a los bronces de una nave de recreo del lago Nemi, consagrado a Diana. Es una cabeza de lobo hecha para flotar sobre el agua de una diosa lunar."),
    clase="iz", ident="epigrafe"))

# ---------------------------------------------------------------- I
cables = [[(150, 14.5), (100, -1.5)], [(150, 24.1), (54, -2)], [(150, 66.3), (0, 28.8)], [(150, 73.2), (0, 36.5)], [(150, 81.8), (0, 45.8)], [(150, 87.1), (0, 54.1)], [(150, 92.5), (0, 61)]]
P.append(pliego(
    img(3, 150, 0, 210, 235, (.060, .080, .945, .950), foco=(.5, 0), dpi=210, lo="1", hi="97", gamma=1.35, curva=6, halo=.1, grano=.6),
    trazo(*cables, clase="tinta", grosor=.32, amp=.05, paso=60),
    fol(next(folio)),
    caja("num", 16, 105, 118, "I", estilo="text-align:left"),
    caja("verso", 16, 113, 132, V(1), estilo="font-size:17.6pt;line-height:25pt"),
    caja("cuerpo", 16, 158, 60, ens(1)),
    ficha(3, 82, 158, 56, nota="Un poste visto desde abajo, en el ángulo de quien busca la luna y encuentra infraestructura. El tendido promete comunicación en todas direcciones y no muestra a nadie en el otro extremo."),
    mano(262, 126, "aquí tendría que estar", 16, -5, "tinta"), circulo(286, 149, 13, 13, clase="tinta", grosor=.5),
    ident="I"))

# ---------------------------------------------------------------- II
P.append(pliego(
    img(4, 100, 0, 260, 235, (.055, .045, .915, .955), foco=(.5, .62), dpi=200, lo="1", hi="98.5", gamma=1.2, curva=6, grano=.65),
    fol(next(folio)),
    caja("num", 16, 24, 70, "II", estilo="text-align:left"),
    caja("verso m", 16, 32, 78, V(2)),
    caja("cuerpo", 16, 92, 74, ens(2)),
    ficha(4, 16, 166, 74),
    marco(131, 36, 72, 27, clase="tiza", grosor=.7),
    ident="II"))

tel = lambda k: 87 + 9.27 * k
P.append(pliego(
    facsimil("6b", 0, 0, 360, 235, (.012, .028, .985, .945), lo=.38, hi=.9, dpi=200),
    mano(62, tel(-2) - 7.6, "Luna", 19, -1, "tinta"),
    mano(62, tel(-1) - 9.0, "entre cables, más cerca y cruel", 19, -.6, "tinta"),
    mano(42, tel(1) - 9.6, "Entre errores, llevamos años hablándole,", 25, -.4, "tinta"),
    mano(42, tel(3) - 9.6, "contándole nuestros muertos, rupturas y regresos;", 25, -.3, "tinta"),
    mano(42, tel(5) - 9.6, "la piel queda", 25, -.6, "tinta"),
    mano(309, 47.5, "no", 18, -6, "tinta"),
    ficha(6, 206, 143, 128, "tira"),
    ident="telegrama")); next(folio)

P.append(pliego(cab("Años hablándole"),
    img(5, 0, 20, 172, 215, (.0, .125, 1, .895), foco=(.5, 1), lo=.05, hi=.8, gamma=1.1, curva=7, grano=.6),
    facsimil("6a", 178, 20, 182, 88, (.05, .17, .97, .74), lo=.45, hi=.93, curva=2, dpi=190),
    ficha(5, 194, 122, 70),
    caja("cuerpo", 276, 122, 68, parrafos("Arriba, el reverso del telegrama. Holmes dibujó Tiahuanaco a lápiz y anotó «From the Symbolic Stone».", "Las dos caras de la hoja nunca se ven a la vez. De un lado está la piedra. Del otro, el mensaje.")),
    trazo([(237, 103), (276, 101.4), (317, 101)], grosor=.6),
    ident="cable"))

nx, ny = (lambda p: 12 + (p - 40) / 15.6), (lambda p: 10 + (p - 380) / 15.6)
P.append(pliego(
    facsimil("fac:nasmyth", 12, 10, 148.7, 218, (.016, .0894, .9455, .8894)),
    img(7, 118, 18, 242, 152, (.622, .553, .889, .842), dpi=190, lo="2", hi="99.4", gamma=1.15, curva=7, halo=.12, grano=.7, z=3),
    trazo([(nx(192), ny(3238)), (nx(2199), ny(3235))], [(nx(192), ny(3331)), (nx(2199), ny(3329))], [(nx(192), ny(3424)), (nx(655), ny(3423))], grosor=.6),
    trazo([(152.5, 186), (155.4, 195), (152.5, 204)], grosor=.6), mano(158, 191, "la piel queda", 16, -3),
    ficha(7, 204, 180, 88),
    img(7, 300, 180, 60, 55, (.625, .165, .875, .445), lo="2", hi="99.5", gamma=1.2, curva=7, grano=.7),
    fol(next(folio) + 1, 1),
    ident="mano"))

P.append(pliego(
    img(8, 0, 0, 176, 235, (.035, .025, .965, .955), foco=(.5, .45), lo="2", hi="96", gamma=1.15, curva=5, grano=.45, dpi=200),
    img(9, 180, 84, 180, 151, (.045, .04, .955, .93), foco=(.5, .3), plano=True, lo=.40, hi=.80, curva=2, grano=.2, dpi=220),
    ficha(8, 194, 20, 68), ficha(9, 274, 20, 70),
    fol(next(folio) + 1, 1),
    ident="piel"))

# ---------------------------------------------------------------- III
P.append(pliego(
    img(10, 142, 0, 218, 235, (.095, .06, .915, .815), foco=(.52, .5), lo="1", hi="98", gamma=1.2, curva=6, grano=.7, dpi=190),
    fol(next(folio)),
    caja("num", 16, 24, 70, "III", estilo="text-align:left"),
    caja("verso", 16, 32, 118, V(3)),
    caja("cuerpo", 16, 112, 74, ens(3)),
    ident="III"))

bx, by = (lambda p: 14 + (p - 230) / 15.45), (lambda p: 8 + (p - 200) / 15.45)
P.append(pliego(
    facsimil("fac:bandelier", 14, 8, 143.7, 221.4, (.0921, .0509, .9816, .921)),
    trazo([(bx(384), by(1890)), (bx(2453), by(1886))], [(bx(384), by(1980)), (bx(1022), by(1979))], [(bx(384), by(3150)), (bx(2443), by(3146))], [(bx(384), by(3240)), (bx(1800), by(3237))], grosor=.6),
    trazo([(160, 108), (163, 116), (160, 124)], [(160, 190), (163, 197), (160, 205)], grosor=.6),
    mano(166, 112, "la luna nace de una roca", 15, -2), mano(166, 193, "agua de piedra", 17, -2),
    fol(next(folio) + 1, 1),
    ficha(10, 194, 24, 70), ficha(11, 276, 24, 68),
    caja("cita", 194, 128, 150, parrafos("Huirakhocha llegó a Tiahuanaco, «redujo a piedras a los culpables» y solo después mandó que salieran el sol, la luna y las estrellas.")),
    caja("dato", 194, 164, 150, "M. Rigoberto Paredes, <i>Mitos, supersticiones y supervivencias populares de Bolivia</i>, La Paz, 1920, pp. 28–29. Entre comillas, el texto de Paredes."),
    ident="roca"))

P.append(pliego(img(11, 0, 0, 360, 235, (.03, .045, .97, .955), foco=(.5, .5), lo="1", hi="97", gamma=1.5, curva=7, halo=.1, grano=.7, dpi=200),
    clase="negro", ident="monolitos")); next(folio)

P.append(pliego(
    img(12, 0, 0, 180, 178, (.5925, .212, .8625, .757), foco=(.5, .1), lo="1", hi="99", gamma=1.2, curva=6, grano=.5, dpi=210),
    img(13, 180, 0, 180, 178, (.095, .17, .908, .814), foco=(.5, .5), lo="2", hi="99.3", gamma=1.05, curva=6, grano=.5, dpi=210),
    circulo(68, 72, 22, 26, clase="tiza", grosor=.7), circulo(111, 64, 17, 21, clase="tiza", grosor=.7),
    circulo(284, 96, 21, 21, clase="tiza", grosor=.7), circulo(236, 111, 17, 17, clase="tiza", grosor=.7),
    mano(130, 216, "esto es yeso", 17, -3), mano(306, 216, "esto es piedra", 17, -3),
    mano(186, 24, "río de lava", 18, -4, "tiza"),
    ficha(12, 16, 186, 148), ficha(13, 194, 186, 150),
    ident="aristarco")); next(folio)

ax, ay = (lambda p: 12 + (p - 61) / 15.41), (lambda p: 5 + (p - 20) / 15.41)
P.append(pliego(
    facsimil("fac:barba", 12, 5, 149.7, 226, (.024, .0054, .93, .9495), lo=.42, hi=.8),
    trazo([(ax(700), ay(2362)), (ax(1880), ay(2358))], grosor=.6),
    img(31, 180, 0, 180, 235, (.03, .02, .96, .975), foco=(.2, .2), lo="2", hi="99", gamma=1.2, curva=6.5, grano=.65, dpi=200),
    ficha(31, 268, 158, 78, "tira"),
    caja("ficha tira", 102, 172, 78, '<div class="meta">Álvaro Alonso Barba, cura en Potosí. <b>Arte de los metales</b>, 1640; edición de 1729, p. 41. Internet Archive / Wellcome. Public Domain Mark 1.0.</div>'
         + parrafos("Los alquimistas llamaban Sol al oro y Luna a la plata. En Potosí, la luna se sacaba de la montaña."), z=8),
    ident="plata")); next(folio)

# ---------------------------------------------------------------- IV
ox = [(215, 345, 172), (546, 370, 178), (819, 366, 84), (1002, 366, 82), (1190, 360, 82), None, (1468, 358, 180), (1804, 340, 178)]
cel, gx, gy = [], 89.4, 85.4
for i, o in enumerate(ox):
    x, y = (i % 4) * 90.2 + (0 if i % 4 < 2 else .0), 64 + (i // 4) * 86
    if o:
        cx, cy, w = o; w /= 2000; h = w * gy / gx * 3893 / 1349
        cel.append(img(14, x, y, gx, gy, (cx / 2000 - w / 2, cy / 693 - h / 2, cx / 2000 + w / 2, cy / 693 + h / 2), lo=.03, hi=.62, gamma=.95, curva=6, blur=2.2, halo=.55, grano=.85, dpi=150))
    else:
        cel.append(caja("negra", x, y, gx, "", h=gy, z=1))
P.append(pliego(cab("A nadie le debes nada"), *cel,
    caja("num", 16, 20, 10, "IV", estilo="text-align:left"),
    caja("verso m", 28, 19.2, 146, V(4)),
    caja("cuerpo", 194, 19.5, 150, ens(4), estilo="columns:2;column-gap:6mm;font-size:9.7pt;line-height:13.2pt"),
    marco(95, 156, 78, 73, clase="tiza", grosor=.6), mano(103, 186, "falta la octava", 19, -4, "tiza"),
    ident="IV"))

P.append(pliego(cab("El eclipse incompleto"),
    ficha(14, 16, 24, 70), ficha(15, 98, 24, 66),
    img(15, 180, 0, 180, 235, (.05, .05, .95, .95), foco=(.52, .5), lo=.13, hi=.9, gamma=1.1, curva=5, halo=.3, grano=.7, dpi=200, z=9),
    caja("verso g", 16, 150, 150, "<p>Pero no me debes luz,<br>a nadie le debes nada.</p>"),
    ident="deuda"))

P.append(pliego(
    img(16, 0, 0, 360, 235, (.13, .11, .865, .866), foco=(.5, .25), lo="1", hi="99.4", gamma=1.15, curva=6, halo=.1, grano=.6, dpi=195),
    circulo(278, 43, 21, 17, clase="tiza", grosor=.8), mano(303, 32, "un retoque", 20, -4, "tiza"),
    ficha(16, 16, 164, 104, "tira"),
    ident="nocturno")); next(folio)

# ---------------------------------------------------------------- V
P.append(pliego(
    img(13, 0, 0, 360, 235, (.095, .17, .56, .56), foco=(0, .3), lo="3", hi="99.5", gamma=1.1, curva=6, blur=.6, halo=.12, grano=.8, dpi=170),
    caja("num claro", 16, 16, 10, "V", estilo="text-align:left"),
    caja("verso claro", 16, 24, 150, V(5), estilo="font-size:19pt;line-height:25pt"),
    caja("cuerpo tira", 226, 170, 118, ens(5)),
    clase="negro", ident="V")); next(folio)

P.append(pliego(cab("Agua a la piedra"),
    img(18, 40, 14, 262, 221, (.0, .0, 1, .945), foco=(.5, 0), lo=.06, hi=.82, gamma=1.0, curva=3.5, grano=.4, dpi=200),
    ficha(18, 300, 22, 46, nota="Agua que al caer se vuelve piedra. El grabado invierte el milagro: no hay que golpear la roca para que mane, basta esperar para que el agua se detenga."),
    mano(20, 214, "aguadepiedra", 20, -3),
    ident="manantial"))

P.append(pliego(
    img(20, 0, 0, 180, 174, (.02, .01, .98, .97), foco=(.5, .3), lo="4", hi="99.5", gamma=1.3, curva=7, grano=.65, dpi=200),
    img(19, 180, 0, 180, 174, (.10, .03, .78, .918), foco=(.5, 0), lo="2", hi="99.6", gamma=.72, curva=6, grano=.6, dpi=200),
    circulo(225.5, 70, 13, 21, clase="tiza", grosor=.8), caja("papel", 194, 16, 58, "", h=11, z=16, estilo="transform:rotate(-3deg)"), mano(198, 18, "Moisés está aquí", 16, -3), trazo([(218, 28), (222, 46)], [(217.8, 42.8), (222, 46), (223.6, 41.2)], clase="tiza", grosor=.8),
    ficha(20, 16, 182, 148), ficha(19, 194, 182, 150),
    ident="dioses")); next(folio)

# ---------------------------------------------------------------- VI
P.append(pliego(
    facsimil("fac:conway", 14, 8, 150.4, 219.1, (.0805, .0619, .951, .8421), lo=.4, hi=.86),
    img(21, 104, 18, 256, 112, (.142, .16, .860, .882), foco=(.5, 1), lo="1", hi="98", gamma=1.15, curva=6, grano=.65, dpi=190, z=3),
    trazo([(93, 146.9), (154, 146.7)], [(24.4, 153.5), (117, 153.2)], [(127, 173.1), (154, 173)], [(24.4, 179.6), (154, 179.3)], grosor=.6),
    trazo([(157, 141), (160, 148), (157, 155)], grosor=.6), mano(163, 143.5, "¿mi ciudad?", 16, -4),
    caja("num", 208, 142, 10, "VI", estilo="text-align:left"),
    caja("verso m", 218, 141.2, 128, V(6), estilo="font-size:13.6pt;line-height:18.4pt"),
    caja("cuerpo", 208, 184, 62, ens(6), estilo="font-size:9.7pt;line-height:13.2pt"),
    ficha(21, 282, 184, 62, nota="Conway baja por Obrajes y cruza «el lecho casi seco del propio río de La Paz». El poema no nombra su ciudad; esta es una hipótesis de lectura."),
    fol(next(folio) + 1, 1),
    ident="VI"))

P.append(pliego(
    img(17, 0, 0, 180, 128, (.348, .41, .652, .59), foco=(.5, .5), lo="1", hi="99.5", gamma=1.35, curva=6, blur=.8, halo=.12, grano=.8, dpi=170),
    img(22, 180, 0, 180, 235, (.04, .18, .90, .96), foco=(.62, .4), lo="8", hi="99.7", gamma=1.5, curva=7, halo=.08, grano=.7, dpi=190),
    ficha(17, 16, 140, 70), ficha(22, 98, 140, 66),
    caja("verso m", 16, 213, 150, "<p style='padding:0;text-indent:0;font-size:13pt;line-height:16pt'><i>¿Cuánto perdemos de nosotros en el enredo de ser el deseo del otro?</i></p>"),
    ident="fragmentos")); next(folio)

P.append(pliego(cab("El enredo"),
    img(23, 0, 26, 360, 128, (.598, .623, .901, .803), rot=-90, plano=True, lo=.45, hi=.8, gamma=1.3, curva=5, grano=.35, blur=.7, dpi=150),
    ficha(23, 16, 172, 92),
    mano(228, 176, "si alguien baja los brazos,", 18, -2), mano(228, 187, "no hay luna", 18, -2),
    ident="hilo"))

P.append(pliego(
    facsimil(24, 204, 6, 136, 224, (.0128, .0404, .8478, .9208), lo=.3, hi=.8, dpi=240),
    caja("cita", 16, 24, 146, "".join(f"<p>{a}</p>" for a in ("Mirar arriba.", "Mirar abaxo.", "Mirar de passo.", "Mirar tanteando lo que pesa.", "Mirar cõ enojo, o a soslayo.", "Mirar sin pestañear.", "Mirarse cara a cara."))),
    trazo([(17, 85), (70, 84.4)], grosor=.6), mano(78, 77.5, "¿cuál usamos?", 18, -3),
    circulo(306, 45, 35, 6.4, grosor=.6), circulo(306, 209.6, 35, 7, grosor=.6),
    ficha(24, 16, 168, 104),
    fol(next(folio)),
    ident="mirar"))

# ---------------------------------------------------------------- VII
P.append(pliego(
    img(26, 156, 0, 204, 235, (.076, .06, .93, .945), foco=(.5, .25), lo="1", hi="97.5", gamma=1.35, curva=6, grano=.6, dpi=200),
    fol(next(folio)),
    caja("num", 16, 24, 70, "VII", estilo="text-align:left"),
    caja("verso", 16, 32, 128, V(7), estilo="font-size:19pt;line-height:25pt"),
    caja("cuerpo", 16, 128, 60, ens(7)),
    ficha(26, 84, 128, 60),
    ident="VII"))

P.append(pliego(img("25a", 0, 0, 360, 235, (0, .055, .955, .64), foco=(.5, 0), lo="4", hi="99.7", gamma=1.35, curva=6, halo=.08, grano=.6, dpi=195),
    clase="negro", ident="abrazo")); next(folio)

P.append(pliego(cab("Los que no quedaron enteros"),
    *[img(r, x, y, 89.5, 107, c, foco=(.5, f), lo="4", hi="99.7", gamma=1.35, curva=6, grano=.6, dpi=180) for r, x, y, c, f in
      (("25b", 0, 20, (0, .08, 1, .92), .1), ("25c", 90.2, 20, (0, .04, 1, .96), .08), ("25d", 0, 127.7, (0, .1, 1, .95), .1), ("25a", 90.2, 127.7, (.1, .38, .9, .95), .1))],
    img(27, 230, 20, 130, 215, (.6235, .285, .845, .708), foco=(.5, .4), lo="2", hi="99.7", gamma=1.0, curva=7, halo=.15, grano=.75, dpi=190),
    ficha(25, 186, 24, 38, nota="Dos cuerpos en un mismo bloque, los brazos cruzados sobre la espalda ajena y las caras al frente. No pueden separarse ni encontrarse."),
    ficha(27, 186, 128, 38, nota="Nasmyth llenó de agua un globo de vidrio, lo selló y lo calentó. El agua lo agrietó desde dentro. Ella tampoco quedó entera."),
    clase="iz", ident="enteros"))

# ---------------------------------------------------------------- VIII
P.append(pliego(
    img(2, 152, 0, 208, 172, (.03, .02, .97, .715), foco=(.6, .7), lo="1", hi="97", gamma=1.05, curva=5, grano=.45, dpi=200),
    img(2, 152, 174, 208, 61, (.05, .755, .95, .925), foco=(.5, .5), plano=True, lo=.3, hi=.85, curva=2, grano=.2, dpi=200),
    fol(next(folio)),
    caja("num", 16, 24, 70, "VIII", estilo="text-align:left"),
    caja("verso", 16, 32, 128, V(8), estilo="font-size:17.5pt;line-height:23pt"),
    caja("cuerpo", 16, 128, 60, ens(8)),
    ficha(2, 84, 128, 58),
    ident="VIII"))

P.append(pliego(
    img(28, 0, 0, 180, 235, (.14, .36, .86, .95), foco=(.5, .3), lo="3", hi="99.7", gamma=1.35, curva=6, grano=.65, dpi=190),
    caja("cita", 194, 24, 150, parrafos("«Cuentan de él, que una vez, se enamoró de la Luna y con objeto de verla de cerca, logró subir al cielo y la abrazó y besó tanto, que dejó estampadas las manchas que hasta ahora se notan en su brillante faz.»"), estilo="font-size:24pt;line-height:31pt"),
    caja("dato", 194, 112, 120, "M. Rigoberto Paredes, <i>Mitos, supersticiones y supervivencias populares de Bolivia</i>, La Paz, 1920, pp. 81–82. «Él» es el zorro."),
    ficha(28, 194, 146, 82, nota="La luna tiene la cara marcada por un canino enamorado. Esta botella, mitad persona y mitad zorro, sigue con la boca abierta. El cruce es mío: la botella viene de la costa norte del Perú y es siglos anterior al relato."),
    mano(290, 156, "caput lupinum,", 16, -3), mano(290, 166, "versión enamorada", 16, -3),
    fol(next(folio) + 1, 1),
    ident="zorro"))

P.append(pliego(cab("El humor y el error"),
    img(29, 24, 20, 312, 178, (.03, .06, .97, .86), foco=(.5, .4), plano=True, lo=.25, hi=.9, curva=2, grano=.25, dpi=200),
    ficha(29, 194, 200, 150),
    mano(40, 206, "el transporte público de allá", 17, -2),
    ident="carro"))

P.append(pliego(
    img(30, 0, 0, 360, 235, (.045, .05, .955, .95), foco=(.5, .5), lo="2", hi="99.2", gamma=.92, curva=5.5, grano=.6, dpi=195),
    ficha(30, 244, 176, 100, "tira"),
    ident="melancolia")); next(folio)

P.append(pliego(
    img(32, 0, 0, 360, 235, (.012, .02, .988, .975), foco=(.5, .4), plano=True, lo=.2, hi=.9, curva=2, grano=.2, dpi=200),
    ident="fuga")); next(folio)

P.append(pliego(
    caja("verso g", 194, 82, 152, "<p>Podría amar lo que se mueve eternamente, y aun así le diría que se quede.</p>"),
    ficha(32, 194, 170, 92, nota="Alguien se queda sentado entre piedras con la cara en la mano. Alguien se va nadando hacia la columna de luz de la luna. Munch dibuja la orilla con trazo grueso y la fuga con una línea que apenas pesa."),
    fol(next(folio) + 1, 1),
    ident="ultimo"))

# ---------------------------------------------------------------- final
def entrada(p):
    L = p["licencia"]
    return (f'<div><span class="n">{p["n"]}</span><b>{html.escape(p["titulo"])}</b><br>{punto(p["autoria"])} {punto(p["fecha"])} {punto(p["repositorio"])}<br>'
            f'<a href="{p["url"]}">Obra original</a> · {html.escape(L["nombre"])}, nivel {L["nivel"]}</div>')
T = list(CAT.values())
P.append(pliego(cab("Índice de piezas", izq="Índice de piezas"),
    caja("indice", 16, 22, 150, "".join(map(entrada, T[:16])), h=204, estilo="column-fill:balance"),
    caja("indice", 194, 22, 150, "".join(map(entrada, T[16:])), h=204, estilo="column-fill:balance"), ident="indice"))

lib = json.loads((RAIZ / "libros_bolivia.json").read_text(encoding="utf-8"))["libros"]
nA = sum(p["licencia"]["nivel"] == "A" for p in T)
P.append(pliego(cab("Método y derechos", izq="Biblioteca boliviana"),
    caja("biblio", 16, 24, 150, "".join(f'<div><i>{html.escape(l["titulo"])}</i>. {punto(l["autoria"])} {punto(l["edicion"])}<span class="dato"><a href="{l["enlace"]}">{l["identificador"]}</a></span></div>' for l in lib)),
    caja("cuerpo", 194, 24, 70, '<div class="sub">Cómo se hizo</div>' + parrafos(
        "Las piezas salieron de búsquedas en las API de los museos, bibliotecas y archivos citados, y de la lectura de libros sobre Bolivia en Internet Archive. Se descartó todo lo que no declaraba sus derechos.",
        "En estas páginas las imágenes están recortadas, pasadas a una tinta, contrastadas y granuladas. Los archivos sin intervenir están en la carpeta <i>imagenes</i>.")),
    caja("cuerpo", 274, 24, 70, '<div class="sub">Derechos</div>' + parrafos(
        f"Nivel A, {nA} piezas: licencia o marca explícita. Nivel B, {len(T) - nA} piezas: la institución declara dominio público o que no conoce restricciones; no es una licencia.",
        "La pieza 25 es de Wellcome Collection, CC BY 4.0, y aquí aparece modificada. Las demás no lo exigen, pero se cita la fuente.")),
    caja("cuerpo", 194, 118, 70, '<div class="sub">Páginas ajenas</div>' + parrafos(
        "Se reproducen páginas de Nasmyth y Carpenter (1885, p. 33), Bandelier (1910, p. 294), Barba (1729, p. 41), Conway (1901, p. 92) y Bertonio (1879, p. 317). El libro de Paredes no declara derechos en Internet Archive: se cita y no se reproduce.")),
    caja("cuerpo", 274, 118, 70, '<div class="sub">Colofón</div>' + parrafos(
        "Poema: <i>Aguadepiedra / Caput lupinum</i>, de Joaquin Max Cuevas Ventura. Notas y selección hechas para este cuaderno.",
        "Compuesto en Old Standard, Archivo y Nothing You Could Do. Las anotaciones a lápiz son tipográficas; la raya junto a «of man», en la página de Bandelier, parece de un lector anterior.")),
    ident="colofon"))

revelar()
(AQUI / "cuaderno.html").write_text('<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Aguadepiedra / Caput lupinum. Cuaderno de investigación visual</title>'
    '<link rel="stylesheet" href="estilo.css"><body>' + "\n".join(P) + "</body></html>", encoding="utf-8")
print(len(P), "pliegos")
