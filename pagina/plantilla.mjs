// La página del informe. Recibe los textos de un idioma y las medidas de la comparativa.
const FASES = [
  // segundos, segundos en Blender, llamadas, tokens, ¿modelado?
  [352, 123, 46, 27057, true],
  [206, 34, 13, 19376, true],
  [207, 68, 29, 16130, true],
  [119, 43, 16, 8904, true],
  [548, 255, 30, 34480, false],
  [792, 512, 31, 29665, false],
];
const SITIO = 'https://pizarradas.github.io/character-spheres-fox/';
const FECHA = '2026-12-30';
const AUTOR = { '@type': 'Person', '@id': 'https://joseluispizarro.com/#person', name: 'José Luis Pizarro', url: 'https://joseluispizarro.com/' };
const COMPLEMENTO = 'https://github.com/Pizarradas/character-spheres-maker';
const LOCAL = { es: 'es_ES', en: 'en_US', fr: 'fr_FR', zh: 'zh_CN' };
export const url = (id) => SITIO + (id === 'es' ? '' : `${id}/`);
export const codigo = (id) => (id === 'zh' ? 'zh-Hans' : id);

// Datos estructurados: solo lo que también se ve en la página.
const datos = (t, idioma) =>
  JSON.stringify({
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'TechArticle',
        '@id': `${url(idioma)}#articulo`,
        headline: t.portada.h1,
        description: t.descripcion,
        inLanguage: codigo(idioma),
        datePublished: FECHA,
        image: `${SITIO}medios/compartir-${idioma}.png`,
        mainEntityOfPage: url(idioma),
        author: AUTOR,
        about: { '@id': `${COMPLEMENTO}#complemento` },
        video: { '@id': `${url(idioma)}#video` },
      },
      {
        '@type': 'SoftwareApplication',
        '@id': `${COMPLEMENTO}#complemento`,
        name: 'Body Spheres',
        applicationCategory: 'DesignApplication',
        softwareRequirements: 'Blender',
        softwareVersion: '0.15.0',
        url: COMPLEMENTO,
        downloadUrl: VERSION,
        author: { '@id': AUTOR['@id'] },
      },
      {
        '@type': 'VideoObject',
        '@id': `${url(idioma)}#video`,
        name: t.portada.video,
        description: t.portada.h1,
        thumbnailUrl: `${SITIO}medios/portada.webp`,
        contentUrl: `${SITIO}medios/portada.mp4`,
        uploadDate: `${FECHA}T16:00:00+01:00`,
      },
    ],
  }).replace(/</g, '\\u003c');
const VERSION = 'https://github.com/Pizarradas/character-spheres-maker/releases/download/v0.15.0/body_spheres-0.15.0.zip';
const REPO = 'https://github.com/Pizarradas/character-spheres-maker';
const TONO = { complemento: 'success', 'script-1': 'warning', 'script-2': 'neutral', remesh: 'neutral', metaballs: 'danger', ligera: 'danger' };

const atributo = (s) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;');
const suma = (i) => FASES.reduce((a, f) => a + f[i], 0);

export function plantilla({ t, idioma, idiomas, medidas, pesos }) {
  const raiz = idioma === 'es' ? '' : '../';
  const enlace = (i) => (i === idioma ? './' : i === 'es' ? '../' : `${raiz}${i}/`);
  const num = (n, d = 0) => new Intl.NumberFormat(idioma, { useGrouping: 'always', minimumFractionDigits: d, maximumFractionDigits: d }).format(n);
  const [min, seg] = idioma === 'zh' ? ['分', '秒'] : ['min', 's'];
  const tiempo = (s) => (s < 60 ? `${s} ${seg}` : `${Math.floor(s / 60)} ${min} ${s % 60} ${seg}`).replace(/ /g, '\u00a0');
  const peso = (b) => (b < 1e6 ? `${num(b / 1e3)}\u00a0KB` : `${num(b / 1e6, 1)}\u00a0MB`);
  const puntos = (l) => `<ul class="zorro-puntos">${l.map((p) => `<li>${p}</li>`).join('')}</ul>`;
  const tabla = (nombre, cab, filas) => `
        <div class="atom-table__container atom-table--resp" role="region" aria-label="${atributo(nombre)}" tabindex="0">
          <table class="atom-table atom-table--primary">
            <thead><tr>${cab.map((c) => `<th class="atom-table__th" scope="col">${c}</th>`).join('')}</tr></thead>
            <tbody>${filas.map((f) => `<tr>${f.map((c) => `<td class="atom-table__td">${c}</td>`).join('')}</tr>`).join('\n')}</tbody>
          </table>
        </div>`;
  const cifra = (s) => `<span class="zorro-cifra">${s}</span>`;
  const secciones = Object.entries(t.nav).map(([id, n]) => [id, n]);
  // El chino no separa con espacios: Intl.Segmenter encuentra las palabras en cualquier idioma.
  const trozos = [...new Intl.Segmenter(idioma, { granularity: 'word' }).segment(t.frase)].map((s) => s.segment);
  let n = 0;
  const palabras = trozos.map((p) => (/[\p{L}\p{N}]/u.test(p) ? `<span style="--i:${n++}">${/^(Body|Spheres)$/.test(p) ? `<strong>${p}</strong>` : p}</span>` : p)).join('');
  const mayor = Math.max(...FASES.map((f) => f[0]));
  const descargas = [
    [VERSION, pesos.complemento],
    [`${raiz}descargas/zorro.blend`, pesos.zorro],
    [`${raiz}descargas/zorro-medios.zip`, pesos.medios],
    [`${raiz}descargas/zorro-codigo.zip`, pesos.codigo],
  ];

  return `<!doctype html>
<html lang="${codigo(idioma)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${t.titulo}</title>
  <meta name="description" content="${atributo(t.descripcion)}">
  <meta name="robots" content="max-image-preview:large">
  <link rel="canonical" href="${url(idioma)}">
  ${idiomas.map((i) => `<link rel="alternate" hreflang="${codigo(i.id)}" href="${url(i.id)}">`).join('\n  ')}
  <link rel="alternate" hreflang="x-default" href="${url('en')}">
  <meta name="author" content="${AUTOR.name}">
  <meta property="og:type" content="article">
  <meta property="og:site_name" content="Body Spheres">
  <meta property="og:title" content="${atributo(t.titulo)}">
  <meta property="og:description" content="${atributo(t.descripcion)}">
  <meta property="og:url" content="${url(idioma)}">
  <meta property="og:locale" content="${LOCAL[idioma]}">
  ${idiomas.filter((i) => i.id !== idioma).map((i) => `<meta property="og:locale:alternate" content="${LOCAL[i.id]}">`).join('\n  ')}
  <meta property="og:image" content="${SITIO}medios/compartir-${idioma}.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="${atributo(t.portada.h1)}">
  <meta property="article:published_time" content="${FECHA}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">${datos(t, idioma)}</script>
  <link rel="preload" href="${raiz}medios/portada.webp" as="image" type="image/webp" fetchpriority="high">
  <link rel="icon" href="${raiz}imagenes/icono.svg" type="image/svg+xml">
  <link rel="preload" href="${raiz}fonts/epilogue/Epilogue-Variable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="${raiz}informe.css">
</head>
<body>
  <a class="atom-link atom-link--primary zorro-saltar" href="#contenido">${t.saltar}</a>
  <header class="org-site-header">
    <a class="org-site-header__brand" href="${enlace(idioma)}">Zorro</a>
    <nav class="org-site-header__nav" aria-label="${t.menu}">${secciones.map(([id, n]) => `<a href="#${id}">${n}</a>`).join('')}</nav>
    <div class="org-site-header__actions">
      <nav class="zorro-idiomas" aria-label="${t.idiomas}">${idiomas.map((i) => `<a href="${enlace(i.id)}" lang="${codigo(i.id)}" hreflang="${codigo(i.id)}" aria-label="${i.nombre}"${i.id === idioma ? ' aria-current="page"' : ''}>${i.corto}</a>`).join('')}</nav>
      <button class="org-site-header__burger" type="button" aria-controls="cajon" aria-expanded="false" aria-label="${t.abrir}"><span class="org-site-header__burger-line" aria-hidden="true"></span><span class="org-site-header__burger-line" aria-hidden="true"></span><span class="org-site-header__burger-line" aria-hidden="true"></span></button>
    </div>
  </header>
  <div class="org-site-nav-overlay" aria-hidden="true"></div>
  <nav class="org-site-nav-drawer" id="cajon" aria-label="${t.menu}">${secciones.map(([id, n]) => `<a class="org-site-nav-drawer__link" href="#${id}">${n}</a>`).join('')}</nav>

  <main id="contenido">
    <section class="zorro-portada">
      <div class="zorro-portada__marco">
        <video class="zorro-portada__video" src="${raiz}medios/portada.mp4" poster="${raiz}medios/portada.webp" width="1600" height="900" muted loop playsinline preload="metadata" aria-label="${atributo(t.portada.video)}" data-solo></video>
        <div class="zorro-portada__caja">
          <h1 class="zorro-portada__titulo">${t.portada.h1}</h1>
          <p class="zorro-portada__guia">${t.portada.lead}</p>
          <div class="zorro-portada__botones">
            <a class="atom-btn atom-btn--primary atom-btn--filled" href="#descargas">${t.portada.boton}</a>
            <a class="atom-btn atom-btn--primary" href="#comparativa">${t.portada.segundo}</a>
          </div>
        </div>
        <button class="zorro-pausa" type="button" aria-pressed="true" aria-label="${t.portada.pausa}"></button>
      </div>
    </section>

    <section class="zorro-banda" id="resultado">
      <div class="zorro-banda__caja zorro-par">
        <div>
          <h2 class="zorro-titulo">${t.giro.h2}</h2>
          ${puntos(t.giro.puntos)}
        </div>
        <div class="zorro-giro">
          <div class="zorro-giro__plato" role="img" aria-label="${atributo(t.giro.alt)}">
            <div class="zorro-giro__capa zorro-giro__capa--esferas" style="background-image:url(${raiz}medios/giro-esferas.webp)"></div>
            <div class="zorro-giro__capa zorro-giro__capa--piel" style="background-image:url(${raiz}medios/giro-zorro.webp)"></div>
          </div>
          <div class="zorro-giro__mandos">
            <label class="zorro-giro__mando">${t.giro.girar}<input type="range" min="0" max="23" value="0" data-giro="vista" data-texto="${atributo(t.giro.grados)}"></label>
            <label class="zorro-giro__mando">${t.giro.piel}<input type="range" min="0" max="100" value="55" data-giro="piel" data-texto="${atributo(t.giro.cien)}"></label>
          </div>
        </div>
      </div>
    </section>

    <section class="zorro-banda zorro-banda--junta">
      <div class="zorro-banda__caja"><p class="zorro-frase">${palabras}</p></div>
    </section>

    <section class="zorro-banda zorro-banda--noche" id="comparativa">
      <div class="zorro-banda__caja">
        <h2 class="zorro-titulo">${t.comp.h2}</h2>
        <p class="zorro-banda__guia">${t.comp.p}</p>
        <ul class="zorro-pruebas">
${Object.entries(t.comp.m).map(([k, [nombre, juicio, texto]]) => {
  const m = medidas[k];
  const foto = (v, alto) => `<img src="${raiz}imagenes/comparativa/${k}-${v}.webp" width="560" height="${alto}" loading="lazy" alt="${atributo(`${nombre}: ${t.comp[v]}`)}">`;
  return `          <li class="zorro-prueba">
            <div class="zorro-prueba__vistas">${foto('cara', 400)}${foto('mano', 400)}${foto('cuerpo', 720)}</div>
            <h3 class="zorro-prueba__nombre">${nombre}</h3>
            <span class="atom-pill atom-pill--${TONO[k]}">${juicio}</span>
            <p class="zorro-prueba__texto">${texto}</p>
            <dl><dt>${t.comp.seg}</dt><dd>${num(m.segundos, 1)}</dd><dt>${t.comp.ver}</dt><dd>${num(m.vertices)}</dd><dt>${t.comp.dedos}</dt><dd>${t.comp.de.replace('{n}', m.dedos_en_los_nudillos)}</dd><dt>${t.comp.mand}</dt><dd>${m.mandibula_aparte ? t.comp.si : t.comp.no}</dd></dl>
          </li>`;
}).join('\n')}
        </ul>
        <p class="zorro-banda__nota">${t.comp.nota}</p>
      </div>
    </section>

    <section class="zorro-banda" id="tiempos">
      <div class="zorro-banda__caja">
        <h2 class="zorro-titulo">${t.tiempo.h2}</h2>
        <p class="zorro-banda__guia">${t.tiempo.p}</p>${tabla(t.tiempo.h2, t.tiempo.cab, [
          ...FASES.map(([s, b, l, k, modelado], i) => [t.tiempo.fases[i], `<span class="zorro-barra zorro-cifra${modelado ? ' zorro-barra--modelado' : ''}" style="--parte:${(s / mayor).toFixed(3)}">${tiempo(s)}</span>`, cifra(tiempo(b)), cifra(num(l)), cifra(num(k))]),
          [`<strong>${t.tiempo.total}</strong>`, cifra(tiempo(suma(0))), cifra(tiempo(suma(1))), cifra(num(suma(2))), cifra(num(suma(3)))],
        ])}
        <p class="zorro-banda__nota">${t.tiempo.nota}</p>
      </div>
    </section>

    <section class="zorro-banda zorro-banda--junta">
      <div class="zorro-banda__caja">
        <h2 class="zorro-titulo">${t.quien.h2}</h2>
        <div class="zorro-par zorro-par--ancho">
          <div>${tabla(t.quien.h2, t.quien.cab, t.quien.filas)}
            <p class="zorro-banda__nota">${t.quien.nota}</p>
          </div>
          <video class="zorro-video" src="${raiz}medios/cara.mp4" width="900" height="900" controls muted loop playsinline preload="metadata" aria-label="${atributo(t.quien.video)}" data-solo></video>
        </div>
      </div>
    </section>

    <section class="zorro-banda zorro-banda--junta">
      <div class="zorro-banda__caja">
        <h2 class="zorro-titulo">${t.pros.h2}</h2>
        <div class="zorro-par zorro-par--iguales">
          <div><h3 class="zorro-titulo zorro-titulo--menor">${t.pros.favor}</h3>${puntos(t.pros.a)}</div>
          <div><h3 class="zorro-titulo zorro-titulo--menor">${t.pros.contra}</h3>${puntos(t.pros.b)}</div>
        </div>
      </div>
    </section>

    <section class="zorro-banda zorro-banda--junta" id="decision">
      <div class="zorro-banda__caja">
        <h2 class="zorro-titulo">${t.dec.h2}</h2>
        <div class="zorro-par zorro-par--ancho">
          <div>${tabla(t.dec.h2, t.dec.cab, t.dec.filas)}</div>
          <div><h3 class="zorro-titulo zorro-titulo--menor">${t.dec.mejoras}</h3>${puntos(t.dec.m)}</div>
        </div>
      </div>
    </section>

    <section class="zorro-banda zorro-banda--junta" id="prompts">
      <div class="zorro-banda__caja">
        <h2 class="zorro-titulo">${t.prompts.h2.replace('{n}', t.prompts.prompt.length)}</h2>
        <p class="zorro-banda__guia">${t.prompts.p}</p>
        <ol class="zorro-prompts" role="list">
${t.prompts.prompt.map((p, i) => `          <li><span class="zorro-prompts__n">${String(i + 1).padStart(2, '0')}</span><blockquote>${p.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</blockquote><p>${t.prompts.r[i]}</p></li>`).join('\n')}
        </ol>
      </div>
    </section>

    <section class="zorro-banda zorro-banda--junta" id="descargas">
      <div class="zorro-banda__caja">
        <h2 class="zorro-titulo">${t.desc.h2}</h2>
        <ul class="zorro-descargas" role="list">
${t.desc.f.map(([nombre, texto, boton], i) => `          <li><h3>${nombre}</h3><p>${texto}</p><span class="zorro-cifra">${peso(descargas[i][1])}</span><a class="atom-btn atom-btn--primary${i ? '' : ' atom-btn--filled'}" href="${descargas[i][0]}"${i ? ' download' : ''}>${boton}</a></li>`).join('\n')}
        </ul>
        <p class="zorro-banda__nota"><a class="atom-link atom-link--primary" href="${REPO}">${t.desc.repo}</a></p>
      </div>
    </section>
  </main>

  <footer class="zorro-banda zorro-banda--plato">
    <div class="zorro-banda__caja">
      <h2 class="zorro-titulo">${t.cierre.h2}</h2>
      ${t.cierre.p.map((p) => `<p class="zorro-banda__guia">${p}</p>`).join('\n      ')}
      <p class="zorro-banda__nota"><a class="zorro-autor" href="${AUTOR.url}" rel="author">${AUTOR.name}</a>. ${t.cierre.pie}</p>
      <p class="zorro-nombre" aria-hidden="true">Zorro</p>
    </div>
  </footer>

  <script defer src="${raiz}js/syx-site-nav.js"></script>
  <script defer src="${raiz}js/pagina.js" data-pausa="${t.portada.pausa}" data-play="${t.portada.play}"></script>
</body>
</html>
`;
}
