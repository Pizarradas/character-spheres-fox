# A fox made of spheres

**[Read the report](https://pizarradas.github.io/character-spheres-fox/en/)** · [Español](https://pizarradas.github.io/character-spheres-fox/) · [Français](https://pizarradas.github.io/character-spheres-fox/fr/) · [中文](https://pizarradas.github.io/character-spheres-fox/zh/)

An animated Blender character made entirely of spheres. The [Body Spheres](https://github.com/Pizarradas/character-spheres-maker) add-on creates the mesh, and an AI wrote the code. The fox has a skeleton. It walks, blinks, and opens its mouth to show its tongue and teeth.

![The fox waving with its mouth open](docs/medios/pose.webp)

The report explains how it was made and how Body Spheres compares with other ways of creating the mesh. It also has the prompts and the downloads. You can read it online or open it from this repository in [English](docs/en/index.html), [Spanish](docs/index.html), [French](docs/fr/index.html) or [Chinese](docs/zh/index.html).

I used Claude Opus 5.6 for this test, but Body Spheres works with any AI assistant, or with none.

*File names, code comments and the linked docs are in Spanish.*

## What's in here

| Path | Contents |
| --- | --- |
| `personaje/zorro.blend` | The character, ready to open, pose and animate |
| `zorro/` | The code that builds it: spheres, color, skeleton and animation |
| `construir.py` | Rebuilds the character from scratch in under a minute |
| `renderizar.py` | Renders the images and videos again |
| `pruebas/` | A check of the character and the comparison between methods |
| `pagina/` | The report template and its text in each language |
| `docs/` | The generated report, videos, downloads and documentation |
| `estilos/` | The "zorro" theme for [SYX](https://github.com/Pizarradas/syx), used to style the page |

## Getting started

To see the character you only need Blender 5.2. Open `personaje/zorro.blend` and press the spacebar.

To rebuild it or run the tests, you also need [Body Spheres 0.15](https://github.com/Pizarradas/character-spheres-maker/releases/tag/v0.15.0) installed and enabled:

```bash
blender -b --python construir.py
blender -b personaje/zorro.blend --python-exit-code 1 --python pruebas/comprobar.py
```

`construir.py` overwrites `personaje/zorro.blend`, so save your own animation under another name first.

## Documentation

- [User guide](docs/guia-de-uso.md): posing, blinking, animating and rendering.
- [How it's made](docs/como-esta-hecho.md): how the code is split up, why it works that way, and its known limits.

## Publishing the report

The page is already built and doesn't need a server of its own. On GitHub, go to **Settings > Pages** and choose the `main` branch and the `/docs` folder.

## License

[MIT](LICENSE). The page uses SYX (MIT) and the Epilogue and JetBrains Mono typefaces, whose OFL licenses are included in `docs/fonts/`.
