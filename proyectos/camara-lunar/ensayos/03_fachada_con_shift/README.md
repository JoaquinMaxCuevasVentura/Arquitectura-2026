# Ensayo 3 · Fachada con *shift*

**Pregunta.** ¿Cuánto cielo se gana al subir el estenopo 10 mm, y cuánta luz pierden las esquinas?

**Estado.** Listo para hacer. Falta la cámara impresa.

![Dos cortes de la cámara. Con el shift en 0 el cuadro va de 36° abajo a 36° arriba; con el shift en 10, de 29° abajo a 42° arriba](esquema.svg)

## Lo que se espera

| | *Shift* en 0 | *Shift* en 10 |
|---|---|---|
| El cuadro va de | 36° bajo el horizonte a 36° sobre él | 29° bajo a 42° sobre |
| Centro del papel | Mira al horizonte | Mira 10° hacia arriba |
| Esquina más oscura | 1,7 pasos menos que el centro | 2,2 pasos menos |
| Verticales de la fachada | Paralelas | Paralelas |

Sale de la geometría de la [P6.1](../../jayri/p6/README.md): 55 mm de distancia, estenopo de 0,30 mm, papel de 60 × 80. La cámara no se inclina, y por eso las verticales no convergen. El diámetro sigue el criterio de [Mielenz](https://www.nist.gov/publications/diffraction-limit-lensless-imaging) para luz azul, que es la que ve el papel.

Con un edificio a 20 m, esos 6° de más arriba son unos 3,6 m de fachada.

## Antes

Hacer las cuatro pruebas de la [guía de la cámara](../../jayri/p6/README.md#probar-antes-de-la-primera-foto): luz, distancia, estenopo y rayas.

## Las tomas

1. Elegir una fachada con verticales claras y algo reconocible arriba y abajo. Mejor con el cielo parejo, a la sombra o con sol velado.
2. Nivelar en el trípode. No mover más el trípode hasta el final.
3. Encontrar el tiempo con una tira: 30 s, 1, 2, 4 y 8 min.
4. Tomar una hoja con el *shift* en 0 y otra en 10, con el mismo tiempo. Subir siempre desde 0, así el juego del tornillo no cambia la altura. Si cambia la luz, repetir las dos.
5. Tomar un par igual frente a una pared lisa. Sirve para medir la caída de luz sin confundirla con sombras del edificio.
6. Revelar juntas y escanear con los mismos ajustes, sin corrección automática.

## Qué mirar

- Dónde quedó el borde de arriba en cada hoja, y si coincide con las rayas del costado.
- Si dos verticales alejadas siguen paralelas.
- Cuánto más oscura es la esquina que el centro en la pared lisa.
- Las tres marcas del borde. En el positivo bien orientado, **dos quedan arriba, a la derecha del centro**, y **una a la derecha, abajo**. Si la suelta aparece a la izquierda, la imagen está en espejo.

| Hoja | *Shift* | Papel | Luz | Tiempo | Borde de arriba | Esquina | Archivo |
|---|---|---|---|---|---|---|---|
| | 0 | | | | | | |
| | 10 | | | | | | |

## El par no da volumen

El estenopo sube 10 mm y una fachada a 10 m se corre 0,055 mm en el papel. El desenfoque es seis veces mayor. En el [visor de parpadeo](../05_parpadeo/visor.html) la imagen sube y baja como un plano.
