# Ensayo 6 · Esgrafiado: raspar la propuesta de la máquina

Estado: el visor está hecho y probado. La placa física queda por ensayar.

Es el ensayo de la [cámara de dos capas](../../jayri/digital/README.md), la propuesta de Joaco: abajo lo hallado, encima lo que la máquina supone y, entre las dos, la mano que raspa.

## En la pantalla

[`visor.html`](visor.html) abre dos imágenes del mismo tamaño, la capa de abajo y la de encima, y deja raspar la de encima con el dedo o el ratón. Funciona en el teléfono y no necesita instalar nada.

- **Raspar:** una punta de borde irregular.
- **Despegar:** una tira ancha de borde rasgado, como un *décollage*.
- **Volver a cubrir:** empieza de nuevo.
- **Guardar PNG:** guarda la placa raspada.

Mientras se raspa, el visor lleva dos cuentas: **cuánto de la hipótesis sigue en pie** (la tinta violeta que queda) y **cuánto de lo hallado está a la vista**. Son el registro de lo que decidió la mano y conviene anotarlas junto al acta.

`jayri_litio.py` genera un `esgrafiado.html` por toma, con las dos capas adentro. Sirven de ejemplo los de [`jayri/digital/muestras/`](../../jayri/digital/muestras/). Para una placa propia, en el visor vacío se cargan las capas con "Abajo…" y "Encima…". Por ejemplo, el escaneo de un negativo del P3 abajo y la capa `encima.png` de la misma toma arriba.

## En la mano

La placa se arma en cuatro pasos, siempre en este orden.

**1. Lo hallado.** Hay tres caminos:
- **Plata:** una copia por contacto del negativo de papel del P3. La capa de la máquina se genera en la geometría `plata`, con el mismo *shift*, así que la línea del horizonte cae sobre el horizonte de la copia. Las cruces de registro se alinean con las esquinas del área de imagen.
- **Doce píxeles:** las doce lecturas del ojo. Se pueden imprimir en gris o pasar a mano a doce campos de pastel al óleo, que es el método de *Cosecha de piedras*.
- **Contacto:** un frotado (*frottage*) del lugar o una huella térmica. Este camino queda abierto: la máquina igual puede proponer encima.

**2. La capa opaca.** Hay que probar varias y anotar cómo se raspa cada una:
- cera de abeja o parafina con pigmento blanco;
- grafito;
- pastel al óleo;
- témpera con unas gotas de jabón, como en el esgrafiado escolar, para que la tinta no se corra.

**3. La propuesta, en violeta.** Se toma `encima.svg`, en milímetros y a escala 1:1. Hay tres maneras de ponerla:
- **Plotter** con una pluma violeta. Si la pluma golpea en vez de arrastrar, la línea sale punteada por el mecanismo y no por un estilo de dibujo. Así trabajaría la tornamesa LD.
- **Estarcido** (*spolvero*): imprimir el dibujo, perforar los puntos con una aguja y pasar pigmento violeta por los agujeros. El punteado queda hecho de agujeros.
- **Papel carbónico violeta:** calcar el dibujo a mano. La mano copia la hipótesis de la máquina con el papel de las copias de oficina.

El violeta es la tinta de los sellos oficiales y de las copias en papel carbónico. Por eso le queda bien a una capa que habla con la voz del catastro, del mapa y de la efeméride.

**4. Raspar o despegar.** Con punta seca, espátula o uña. Fotografiar o escanear la placa antes y después, y anotar qué se dejó de la propuesta y por qué.

## Qué medir

- Si la tinta violeta agarra sobre cada capa opaca y si se raspa junto con ella.
- Si el registro coincide: una copia del P3 y su `encima.svg` impreso a escala 1:1 tienen que alinear las cruces dentro de 0,5 mm.
- Cuánto se lleva el raspado de la capa de abajo. En la plata hay que cuidar la gelatina, que se raya, y conviene probar primero en una copia descartada.
