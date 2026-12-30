# Guía de uso

## Posar

Selecciona `ZORRO_esqueleto` y entra en el modo Pose. El zorro mira hacia -Y y los huesos `.L` son los de su izquierda.

| Quiero | Hueso | Giro local |
| --- | --- | --- |
| Llevar un brazo o un muslo adelante | `brazo`, `muslo` | X positivo |
| Separar el brazo del cuerpo | `brazo.L` / `brazo.R` | Z positivo / negativo |
| Cerrar los dedos | `indice`, `corazon`, `menique`, `pulgar` | X positivo |
| Abrir la boca | `mandibula` | X negativo, hasta unos -22° |
| Levantar la lengua | `lengua.1` a `lengua.3` | X positivo |
| Mover un pie | `IK_pie.L`, `IK_pie.R` | Mover y girar |

En las propiedades personalizadas del esqueleto hay dos controles:

- `parpadeo`: 0 son los ojos abiertos y 1 los cierra. Para guiñar, gira `parpado.L` o `parpado.R` 40° en X.
- `IK_piernas`: con 1, las piernas siguen a los pies; con 0 se giran hueso a hueso.

Desde Python, `zorro.esqueleto.pon` coloca una pose en grados. El doble guion bajo sustituye al punto:

```python
pon(rig, brazo__L=(10, 0, 75), mandibula=(-20, 0, 0))
```

## Animaciones

| Acción | Qué hace | Fotogramas |
| --- | --- | --- |
| `Caminar` | Avanza 0,42 m por ciclo | 1 a 96 |
| `Caminar_en_el_sitio` | La misma caminata sin avanzar, en bucle | 1 a 96 |
| `Cara` | Parpadeo, lengua y guiño | 1 a 72 |

Todas van a 24 fotogramas por segundo.

## Cambiar la forma

Las esferas de cada pieza están ocultas en el archivo, con el nombre acabado en `_esferas`. Lo más seguro es cambiar los números en `zorro/esferas.py` y ejecutar `construir.py`: rehace la malla, el color, los pesos y las animaciones.

> `construir.py` sobrescribe `personaje/zorro.blend`. Guarda con otro nombre lo que hayas animado a mano.

## Renderizar

```bash
blender -b personaje/zorro.blend --python renderizar.py
blender -b personaje/zorro.blend --python renderizar.py -- cara pose
```

La primera orden rehace todo; la segunda, solo lo que se pide: `portada`, `caminata`, `cara`, `pose` o `giro`.

## Pruebas

```bash
blender -b personaje/zorro.blend --python-exit-code 1 --python pruebas/comprobar.py
blender -b personaje/zorro.blend --python pruebas/comparativa/comparar.py
```

- `comprobar.py` revisa que las mallas estén cerradas, que todos los vértices sigan al esqueleto, que los pies no patinen y que los ojos cierren.
- `comparar.py` pasa las mismas esferas por seis métodos. Actualiza las imágenes y `resultados.json`, de donde la página toma las medidas.

## La página del informe

`docs/` contiene la página ya generada, así que no la edites a mano. Cambia lo que necesites y vuelve a generarla:

```bash
npm install
npm run estilos      # si cambias algo en estilos/
npm run descargas    # si cambian el zorro, los medios o el código
npm run pagina       # si cambian los textos, la plantilla o las medidas
```

Los textos están en `pagina/textos/`, con un archivo por idioma. Para añadir otro, copia `es.json`, tradúcelo y ejecuta `npm run pagina`: el idioma aparece solo en el menú. El comando avisa si falta alguna clave.

Si ya tienes SYX en local, indica su carpeta en la variable `SYX_RUTA` y no necesitas instalar nada.
