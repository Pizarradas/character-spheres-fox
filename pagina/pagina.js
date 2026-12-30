// Vídeos que solo corren a la vista, y el giro del zorro.
const textos = document.querySelector('script[data-pausa]').dataset;
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
const portada = document.querySelector('.zorro-portada__video');
const pausa = document.querySelector('.zorro-pausa');
let parada = quieto;

const pinta = () => {
  pausa.setAttribute('aria-pressed', String(portada.paused));
  pausa.setAttribute('aria-label', portada.paused ? textos.play : textos.pausa);
};
portada.addEventListener('play', pinta);
portada.addEventListener('pause', pinta);
pinta();
pausa.addEventListener('click', () => {
  parada = !portada.paused;
  if (parada) portada.pause();
  else portada.play();
});

if (!quieto) {
  const ver = new IntersectionObserver(
    (vistos) =>
      vistos.forEach(({ target, isIntersecting }) => {
        if (!isIntersecting) target.pause();
        else if (target !== portada || !parada) target.play().catch(() => {});
      }),
    { threshold: 0.3 },
  );
  document.querySelectorAll('video[data-solo]').forEach((v) => ver.observe(v));
}

const giro = document.querySelector('.zorro-giro');
const [vista, piel] = giro.querySelectorAll('input');
const aplica = () => {
  giro.style.setProperty('--vista', vista.value);
  giro.style.setProperty('--piel', `${piel.value}%`);
  vista.setAttribute('aria-valuetext', vista.dataset.texto.replace('{n}', vista.value * 15));
  piel.setAttribute('aria-valuetext', piel.dataset.texto.replace('{n}', piel.value));
};
giro.addEventListener('input', aplica);
aplica();

// Arrastrar sobre el zorro también lo gira.
const plato = giro.querySelector('.zorro-giro__plato');
let origen = null;
plato.addEventListener('pointerdown', (e) => {
  origen = { x: e.clientX, v: Number(vista.value) };
  plato.setPointerCapture(e.pointerId);
});
plato.addEventListener('pointermove', (e) => {
  if (!origen) return;
  const pasos = Math.round((e.clientX - origen.x) / (plato.clientWidth / 24));
  vista.value = (((origen.v - pasos) % 24) + 24) % 24;
  aplica();
});
for (const fin of ['pointerup', 'pointercancel']) plato.addEventListener(fin, () => (origen = null));
