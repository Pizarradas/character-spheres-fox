# Cómo está hecho

## El recorrido

1. `esferas.py` coloca las esferas del cuerpo y de la ropa. Cada esfera tiene posición, radio, padre y, a veces, un nombre.
2. Body Spheres las convierte en una malla cerrada de cuadriláteros.
3. `pintura.py` pinta por zonas, según la esfera más cercana.
4. `esqueleto.py` crea los huesos a partir de las mismas esferas y reparte los pesos.
5. `animacion.py` escribe la caminata, los parpadeos y la prueba de la cara.
6. `estudio.py` pone luces y cámara.

`comun.py` reúne el acceso al complemento y los colores.

## Decisiones

- **La mandíbula es otra pieza.** Hocico y mandíbula se tocan sin fundirse, y así la boca se abre de verdad. El interior se pinta en la zona que queda tapada en reposo.
- **La cara se apoya en la piel real.** Ojos, cejas, dientes y lengua se colocan lanzando rayos contra la malla, porque añadir esferas cambia cuánto abultan las vecinas.
- **Los párpados son esferas.** Una clave de forma las lleva de abiertas a cerradas, y un controlador las une a `parpadeo` y a los huesos `parpado`.
- **La piel bajo la ropa se oculta** con un modificador Mask, para que no asome al doblar. Si quitas la camisa, desactívalo.
- **El pie rueda sobre sus propias esferas,** de modo que apoya y despega sin patinar.

## Conviene saber

- El cuerpo tiene 252.322 vértices. Va muy bien para vídeo; para un juego hay que simplificarlo.
- El personaje usa la malla detallada: en una figura tan compleja, la ligera de Body Spheres 0.15 falla en las orejas y la boca.
- Con la boca muy abierta y de cerca, el borde del color en las comisuras se ve algo dentado.
- Los dedos de los pies no tienen huesos.
- El código usa módulos internos de Body Spheres, así que quizá haya que adaptarlo a versiones futuras.
