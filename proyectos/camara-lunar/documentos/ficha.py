"""La ficha: Jayri en una hoja A4."""
from lienzo import Lienzo, punto

MUESTRA = "../jayri/litio/muestras/illimani"


def paginas():
    s = Lienzo(210, 297)
    for texto, y, peso in (("Jayri", 289, 560), ("2026", 146, 300)):               # el título corre por el lomo
        s.texto(43, y, texto, 57, giro=-90, tipo="Hanken", peso=peso)
        s.o[-1] = s.o[-1].replace('style="', 'style="letter-spacing:-.05em;')
    P = s.dibujo("axo", 127, 101, .98, fino=.13, grueso=.38)
    c = lambda x, y, z: P(*punto("axo", x, y, z))
    s.llamada(*c(-15, 52, 30), 84, 25, "rayas para encuadrar", ancla="end")
    s.llamada(*c(35, 62.5, 17), 158, 25, "pomo: sube el\nestenopo 10 mm")
    s.llamada(*c(62, 49.5, 32), 183, 40, "ojal para\ncolgarla")
    s.llamada(*c(-12, -12, -14), 82, 172, "bocina: deja pasar", ancla="end")
    s.texto(82, 175, "el campo completo", 2.3, "end")
    s.llamada(*c(0, 0, -.6), 106, 178, "estenopo de 0,30 mm\nen chapa de lata")
    s.llamada(*c(21, 1, -5), 143, 172, "regla del shift")
    s.llamada(*c(54, -56, 30), 176, 172, "base: tuerca\nde trípode")
    datos = [("Estenopo", "Ø0,30 mm a 55 mm, f/183"), ("Campo", "57° × 72°. Con el shift arriba ve hasta 42°"), ("Imagen", "60 × 80 mm, negativo en papel RC"),
             ("Toma", "Cerca de 1 min con sol velado"), ("Encuadre", "Rayas grabadas y nivel. Sin visor"), ("Cuerpo", "110 × 122 × 84 mm, PETG impreso"),
             ("Peso", "Menos de 500 g, sin herrajes"), ("Electrónica", "Ninguna"), ("Hecha de", "Plata, aluminio, acero, latón, petróleo.<br>Origen conocido: ninguno")]
    filas = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in datos)
    return [f'''<section class="pagina a4">
<div style="position:absolute;left:0;top:0">{s}</div>
<div style="position:absolute;left:62mm;top:9mm;right:10mm;display:flex;justify-content:space-between;font:400 7.4pt/1.3 Mono">
  <span>Cámara estenopeica de papel</span><span>Revisión P6.1</span><span>La Paz, 27-12-2026</span></div>
<div style="position:absolute;left:62mm;top:188.5mm;width:70mm">
  <p style="font-size:11.4pt;line-height:1.3;letter-spacing:-.01em"><b>Jayri es la luna nueva en aymara.</b> Está en el cielo, de día, y no se ve.</p>
  <p style="font-size:9.1pt;line-height:1.38;margin-top:2.4mm">La cámara recibe luz en una hoja de plata. Después, con la hora, el lugar y el rumbo, una máquina que no vio nada calcula lo que
  <span class="v">supone</span> que había delante y lo escribe en puntos violetas. Alguien los pasa a la placa y raspa lo que no les cree.</p>
</div>
<div style="position:absolute;left:62mm;top:236mm;width:70mm;display:grid;grid-template-columns:1fr 1fr;gap:2mm">
  <img src="{MUESTRA}/abajo.jpg" style="width:100%"><img src="{MUESTRA}/encima.png" style="width:100%">
</div>
<div style="position:absolute;left:138mm;top:188.5mm;width:62mm">
  <table class="datos"><tr class="barra"><td colspan="2" style="color:var(--papel)">Jayri P6.1</td></tr>{filas}</table>
</div>
<div style="position:absolute;left:62mm;right:10mm;bottom:5mm;display:flex;justify-content:space-between;font:400 6.2pt/1.3 Mono;color:var(--gris)">
  <span>Placa M1, 18-06-2027, 18:30. Simulación.</span><span>Comprobada en modelo. Todavía no se imprimió.</span></div>
</section>''']
