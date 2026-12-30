# Un zorro hecho con esferas

Un personaje animado en Blender, construido entero con esferas mediante el complemento [Body Spheres](https://github.com/Pizarradas/character-spheres-maker) y código escrito con IA. Incluye esqueleto, caminata, parpadeo, lengua y dientes.

![El zorro saluda con la boca abierta](docs/medios/pose.webp)

El proyecto sirve también de prueba: compara el resultado **con el complemento y sin él**. Las conclusiones están en el informe, `docs/index.html`, en español, [inglés](docs/en/index.html) y [francés](docs/fr/index.html). La página incluye los prompts usados y las descargas.

Body Spheres no depende de ninguna IA. El informe nombra Claude Opus 5.6 porque es la que se usó en esta prueba.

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
- [Cómo está hecho](docs/como-esta-hecho.md): las piezas del código, las decisiones y sus límites.

## Publicar el informe

La página no necesita servidor ni compilación. En GitHub, activa **Settings > Pages** con la rama `main` y la carpeta `/docs`.

## Licencia

[MIT](LICENSE). La página usa SYX (MIT) y las tipografías Epilogue y JetBrains Mono, con licencia OFL incluida en `docs/fonts/`.
