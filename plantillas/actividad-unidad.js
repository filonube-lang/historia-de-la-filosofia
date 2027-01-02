// Las dos actividades de 1.º admiten enlaces a una unidad aunque siga vacía.
function unidadActual() {
  const numero = Number(location.hash.match(/^#unidad-(\d+)$/)?.[1]);
  return numero <= data.topics.length ? numero : 1;
}

function actualizarUnidad(numero) {
  const destino = '#unidad-' + numero;
  for (const enlace of document.querySelectorAll('.nav-links a')) {
    if (enlace.classList.contains('guia') || enlace.hasAttribute('aria-current')) continue;
    if (/problemas-(comentario|vocabulario)\.html$/.test(enlace.pathname)) {
      enlace.setAttribute('href', enlace.getAttribute('href').split('#')[0] + destino);
    } else if (/problemas(-\d+)?\.html$/.test(enlace.pathname)) {
      // «Apuntes» vuelve a la unidad; si se ven todas, a la lista.
      enlace.setAttribute('href', numero ? 'problemas-' + String(numero).padStart(2, '0') + '.html' : 'problemas.html');
    }
  }
}

function mostrarVacio(tipo) {
  random.disabled = true;
  delete reader.dataset.view;
  if (!entries.length) {
    query.closest('form').hidden = pendingOnly.closest('label').hidden = true;
    document.querySelector('.progress-box').hidden = true;
    document.querySelector('.practice-tools').hidden = true;
  }
  if (location.hash !== '#unidad-' + topic) history.replaceState(null, '', '#unidad-' + topic);
  if (tipo === 'textos') {
    topicView.checked = false;
    byId('topic-view-label').hidden = true;
  }
  const panel = element('article', '', 'reader');
  panel.append(element('h2', topic ? data.topics[topic - 1] : 'Todas las unidades'));
  const texto = element('p', 'Todavía no hay ' + tipo + (topic ? ' en esta unidad.' : ' disponibles.'), 'fragment');
  panel.append(texto);
  const guia = document.querySelector('.guia').cloneNode(true);
  guia.textContent += ' →';
  panel.append(guia);
  reader.replaceChildren(panel);
}

// Conservar el ejercicio al abrir la guía, incluso si se abre en otra pestaña.
function actualizarGuia(event) {
  const enlace = event.target.closest('a.guia');
  if (enlace) enlace.search = '?volver=' + encodeURIComponent(location.hash || '#unidad-' + topic);
}
document.addEventListener('pointerdown', actualizarGuia);
document.addEventListener('click', actualizarGuia);
