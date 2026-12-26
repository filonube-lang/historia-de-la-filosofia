// Test de autoevaluación de las unidades de 1.º. Se abre con #test dentro de la misma página.
(() => {
  const {unidad, nombre, preguntas} = JSON.parse(document.getElementById('test-datos').textContent);
  const quiz = document.getElementById('quiz'), articulo = document.querySelector('article');
  const notas = document.getElementById('notas'), enlace = document.getElementById('test-link');
  const clave = 'problemas-filosoficos/tests/v1/' + unidad;
  let lectura = 0;

  function nodo(tag, texto = '', clase = '') {
    const e = document.createElement(tag);
    e.textContent = texto;
    if (clase) e.className = clase;
    if (tag === 'button') e.type = 'button';
    return e;
  }
  function barajar(lista) {
    const copia = [...lista];
    for (let i = copia.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [copia[i], copia[j]] = [copia[j], copia[i]];
    }
    return copia;
  }
  function leerNota() {
    try {
      const n = JSON.parse(localStorage.getItem(clave));
      if (Number.isInteger(n?.count) && n.count > 0 && [n.last, n.best, n.date].every(Number.isFinite)) return n;
    } catch {}
    return null;
  }
  const decimal = x => x.toLocaleString('es-ES', {maximumFractionDigits:1}) + '/10';
  function mostrarNotas() {
    notas.replaceChildren();
    const n = leerNota();
    if (!n) return;
    const borrar = nodo('button', 'Borrar resultados', 'enlace');
    borrar.onclick = () => {
      if (!confirm('¿Borrar los resultados del test de la unidad ' + unidad + ' en este navegador?')) return;
      try { localStorage.removeItem(clave); mostrarNotas(); enlace.focus(); }
      catch { borrar.textContent = 'No se han podido borrar los resultados'; }
    };
    notas.append(nodo('div', 'Último intento: ' + decimal(n.last) + ' · ' + new Date(n.date).toLocaleDateString('es-ES')),
      nodo('div', 'Mejor nota: ' + decimal(n.best) + ' · ' + n.count + (n.count === 1 ? ' intento' : ' intentos')), borrar);
  }
  function empezar() {
    const items = barajar(preguntas), respuestas = [];
    const barra = nodo('div', '', 'barra'), volver = nodo('button', '← Volver a la unidad', 'enlace');
    volver.onclick = cerrar;
    barra.append(nodo('strong', 'Test de autoevaluación'), volver);
    const cuenta = nodo('p', '', 'cuenta'), avance = nodo('progress'), panel = nodo('div');
    avance.max = 1;
    avance.setAttribute('aria-label', 'Preguntas respondidas');
    quiz.replaceChildren(barra, nodo('p', 'Unidad ' + unidad + ' · ' + nombre), cuenta, avance, panel);
    function mostrar(titulo, ...hijos) {
      const h = nodo('h2', titulo);
      h.tabIndex = -1;
      panel.replaceChildren(h, ...hijos);
      h.focus({preventScroll:true});
      if (innerWidth <= 760) quiz.scrollIntoView(); else scrollTo(0, 0);
    }
    function siguiente() {
      const i = respuestas.length, item = items[i];
      if (!item) return resultados();
      cuenta.textContent = 'Pregunta ' + (i + 1) + ' de ' + items.length;
      avance.value = i / items.length;
      const opciones = nodo('div', '', 'opciones');
      barajar(item.o.map((_, k) => k)).forEach((k, j) => {
        const b = nodo('button');
        b.append(nodo('span', 'ABCD'[j]), nodo('span', item.o[k]));
        b.onclick = () => { if (respuestas.length === i) { respuestas.push(k); siguiente(); } };
        opciones.append(b);
      });
      mostrar(item.q, opciones);
    }
    function resultados() {
      const aciertos = items.filter((x, i) => respuestas[i] === x.a).length, nota = 10 * aciertos / items.length;
      const previa = leerNota();
      let aviso = '';
      try {
        localStorage.setItem(clave, JSON.stringify({last:nota, best:Math.max(nota, previa?.best ?? 0),
          count:(previa?.count ?? 0) + 1, date:Date.now()}));
      } catch { aviso = 'No se ha podido guardar la nota en este navegador.'; }
      mostrarNotas();
      cuenta.textContent = 'Resultados del test';
      avance.value = 1;
      const repetir = nodo('button', 'Repetir test', 'enlace');
      repetir.onclick = empezar;
      const revision = items.map((x, i) => {
        const bien = respuestas[i] === x.a, ficha = nodo('div', '', bien ? 'revision' : 'revision error');
        ficha.append(nodo('strong', (i + 1) + (bien ? '. Acierto' : '. Error')), nodo('h3', x.q),
          nodo('p', 'Tu respuesta: ' + x.o[respuestas[i]]));
        if (!bien) ficha.append(nodo('p', 'Respuesta correcta: ' + x.o[x.a]));
        if (x.e) ficha.append(nodo('p', x.e));
        return ficha;
      });
      mostrar(aciertos + ' de ' + items.length + ' aciertos · ' + nota.toLocaleString('es-ES', {minimumFractionDigits:1}) + ' / 10',
        ...(aviso ? [nodo('p', aviso)] : []), repetir, ...revision);
    }
    siguiente();
  }
  function cerrar() {
    history.replaceState(null, '', location.pathname);
    segunDireccion();
    scrollTo(0, lectura);
    enlace.focus({preventScroll:true});
  }
  function segunDireccion() {
    const abierto = location.hash === '#test';
    if (abierto === !quiz.hidden) return;
    quiz.hidden = !abierto;
    articulo.hidden = abierto;
    if (abierto) empezar();
    else if (location.hash) document.querySelector(location.hash)?.scrollIntoView();
  }
  enlace.addEventListener('click', () => { if (quiz.hidden) lectura = scrollY; });
  addEventListener('hashchange', segunDireccion);
  addEventListener('keydown', e => { if (e.key === 'Escape' && !quiz.hidden) cerrar(); });
  mostrarNotas();
  segunDireccion();
})();
