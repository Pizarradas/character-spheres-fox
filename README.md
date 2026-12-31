# Un zorro hecho con esferas

**[Ver el informe](https://pizarradas.github.io/character-spheres-fox/)** · [English](https://pizarradas.github.io/character-spheres-fox/en/) · [Français](https://pizarradas.github.io/character-spheres-fox/fr/) · [中文](https://pizarradas.github.io/character-spheres-fox/zh/)

Un personaje animado en Blender, hecho entero con esferas. La malla la crea el complemento [Body Spheres](https://github.com/Pizarradas/character-spheres-maker) y el código lo escribió una IA. Tiene esqueleto, camina, parpadea y enseña la lengua y los dientes.

![El zorro saluda con la boca abierta](docs/medios/pose.webp)

El informe cuenta cómo se hizo y qué aporta Body Spheres frente a otras formas de crear la malla. Está en `docs/index.html`, en español, [inglés](docs/en/index.html), [francés](docs/fr/index.html) y [chino](docs/zh/index.html). También reúne los prompts y las descargas.

Body Spheres funciona con cualquier asistente de IA, y también sin ninguno. En esta prueba se usó Claude Opus 5.6.

## Qué hay aquí

| Ruta | Contenido |
| --- | --- |
| `personaje/zorro.blend` | El personaje listo para abrir, posar y animar |
| `zorro/` | El código que lo construye: esferas, color, esqueleto y animación |
| `construir.py` | Rehace el personaje desde cero, en menos de un minuto |
| `renderizar.py` | Rehace las imágenes y los vídeos |
| `pruebas/` | Comprobación del personaje y comparativa entre métodos |
| `pagina/` | La plantilla del informe y sus textos en cada idioma |
| `docs/` | El informe ya generado, los vídeos, las descargas y la documentación |
| `estilos/` | El tema «zorro» de [SYX](https://github.com/Pizarradas/syx) con el que está hecha la página |

## Empezar

Para ver el personaje basta con Blender 5.2: abre `personaje/zorro.blend` y pulsa la barra espaciadora.

Para reconstruirlo o pasar las pruebas necesitas además [Body Spheres 0.15](https://github.com/Pizarradas/character-spheres-maker/releases/tag/v0.15.0) instalado y activado:

```bash
blender -b --python construir.py
blender -b personaje/zorro.blend --python-exit-code 1 --python pruebas/comprobar.py
```

## Documentación

- [Guía de uso](docs/guia-de-uso.md): posar, parpadear, animar y renderizar.
- [Cómo está hecho](docs/como-esta-hecho.md): las piezas del código, las decisiones y lo que conviene saber.

## Publicar el informe

La página no necesita servidor ni compilación. En GitHub, activa **Settings > Pages** con la rama `main` y la carpeta `/docs`.

## Licencia

[MIT](LICENSE). La página usa SYX (MIT) y las tipografías Epilogue y JetBrains Mono, con licencia OFL incluida en `docs/fonts/`.
