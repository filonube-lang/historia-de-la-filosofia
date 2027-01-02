// El menú superior de 2.º lleva a las demás secciones en el tema que se está viendo.
function enlazarMenu(tema) {
  for (const enlace of document.querySelectorAll('.nav-links a:not([aria-current])')) {
    const ruta = enlace.getAttribute('href').split('#')[0];
    if (/^(apuntes|comentario-texto-pau|vocabulario-filosofia-pau|redacciones)\.html$/.test(ruta)) {
      enlace.setAttribute('href', ruta + (tema ? '#tema-' + tema : ''));
    }
  }
}
