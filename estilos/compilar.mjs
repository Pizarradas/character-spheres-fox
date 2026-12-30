// Compila docs/informe.css con SYX. Usa el paquete instalado o, si existe, la carpeta de SYX_RUTA.
import { execFileSync } from 'node:child_process';
import { cpSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const raiz = path.dirname(aqui);
const syx = path.resolve(process.env.SYX_RUTA ?? path.join(raiz, 'node_modules/syx-design-system'));
const requiere = createRequire(process.env.SYX_RUTA ? pathToFileURL(path.join(syx, 'package.json')) : import.meta.url);
const sass = requiere('sass');
const salida = path.join(raiz, 'docs/informe.css');
const tintas = path.join(aqui, 'zorro/_tintas-respaldo.scss');

const compila = (style) =>
  sass
    .compile(path.join(aqui, 'informe.scss'), {
      style,
      loadPaths: [aqui, path.join(syx, 'scss')],
      quietDeps: true,
    })
    .css.replaceAll('../fonts/', 'fonts/');

// SYX calcula las tintas de respaldo sobre la hoja ya compilada: por eso se compila dos veces.
writeFileSync(salida, compila('expanded'));
execFileSync(process.execPath, [path.join(syx, 'scripts/build-tintas-respaldo.js'), salida, tintas], { stdio: 'inherit' });
writeFileSync(salida, compila('compressed') + '\n');

for (const familia of ['google-syne', 'google-instrument-sans']) {
  mkdirSync(path.join(raiz, 'docs/fonts', familia), { recursive: true });
  cpSync(path.join(syx, 'fonts', familia), path.join(raiz, 'docs/fonts', familia), {
    recursive: true,
    filter: (f) => !/Syne-(Medium|Regular)/.test(f),
  });
}
console.log(`docs/informe.css: ${(readFileSync(salida).length / 1024).toFixed(0)} KB`);
