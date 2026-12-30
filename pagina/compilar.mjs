// Escribe la página en cada idioma: docs/index.html (es), docs/en/, docs/fr/ y docs/zh/.
// Para añadir otro, crea textos/<idioma>.json con las mismas claves.
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { codigo, plantilla, url } from './plantilla.mjs';

const aqui = path.dirname(fileURLToPath(import.meta.url));
const docs = path.join(aqui, '../docs');
const lee = (f) => JSON.parse(readFileSync(f, 'utf8'));
const textos = Object.fromEntries(readdirSync(path.join(aqui, 'textos')).map((f) => [path.basename(f, '.json'), lee(path.join(aqui, 'textos', f))]));

// Todos los idiomas llevan exactamente las mismas claves.
const forma = (x) => JSON.stringify(x, (k, v) => (typeof v === 'string' ? '' : v));
for (const [id, t] of Object.entries(textos)) if (forma(t) !== forma(textos.es)) throw new Error(`textos/${id}.json no tiene las mismas claves que es.json`);

const idiomas = Object.keys(textos)
  .sort((a, b) => (b === 'es') - (a === 'es') || a.localeCompare(b))
  .map((id) => ({ id, nombre: textos[id].idioma, corto: textos[id].corto }));
const medidas = lee(path.join(aqui, '../pruebas/comparativa/resultados.json')).metodos;
const peso = (f) => statSync(path.join(docs, 'descargas', f)).size;
if (!existsSync(path.join(docs, 'descargas/zorro.blend'))) throw new Error('Faltan las descargas: ejecuta antes python pagina/empaquetar.py');
const pesos = { complemento: 112731, zorro: peso('zorro.blend'), medios: peso('zorro-medios.zip'), codigo: peso('zorro-codigo.zip') };

mkdirSync(path.join(docs, 'js'), { recursive: true });
copyFileSync(path.join(aqui, 'pagina.js'), path.join(docs, 'js/pagina.js'));
for (const { id } of idiomas) {
  const carpeta = id === 'es' ? docs : path.join(docs, id);
  mkdirSync(carpeta, { recursive: true });
  writeFileSync(path.join(carpeta, 'index.html'), plantilla({ t: textos[id], idioma: id, idiomas, medidas, pesos }));
}
// Mapa del sitio, con las versiones de cada idioma.
const versiones = idiomas.map((i) => `    <xhtml:link rel="alternate" hreflang="${codigo(i.id)}" href="${url(i.id)}"/>`).concat(`    <xhtml:link rel="alternate" hreflang="x-default" href="${url('en')}"/>`).join('\n');
writeFileSync(
  path.join(docs, 'sitemap.xml'),
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${idiomas.map((i) => `  <url>\n    <loc>${url(i.id)}</loc>\n${versiones}\n  </url>`).join('\n')}\n</urlset>\n`,
);
console.log('Página en', idiomas.map((i) => i.id).join(', '));
