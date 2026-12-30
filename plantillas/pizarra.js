(() => {
  const byId = id => document.getElementById(id);
  const reader = document.querySelector('article');
  function syncBoard() {
    if (reader.hidden) leaveBoard();
    byId('trail').hidden = byId('board').hidden = reader.hidden;
  }
  const boardTools = byId('board-tools');
  function leaveBoard() {
    if (boardTools.hidden) return;
    stopReading();
    boardTools.hidden = true;
    document.body.classList.remove('projecting');
    if (document.fullscreenElement === document.documentElement) document.exitFullscreen().catch(() => {});
    if (!reader.hidden) byId('board').focus();
  }
  let size = 155;
  function resizeBoard(delta) {
    size = Math.max(100, Math.min(250, size + delta));
    reader.style.setProperty('--board-size', size / 100 + 'rem');
    byId('smaller').disabled = size === 100;
    byId('larger').disabled = size === 250;
  }
  byId('board').onclick = () => {
    document.body.classList.add('projecting');
    boardTools.hidden = false;
    byId('leave-board').focus();
    // La vista ampliada también funciona sin permiso de pantalla completa.
    if (document.fullscreenEnabled) document.documentElement.requestFullscreen().catch(() => {});
  };
  byId('legible').onclick = event => {
    const on = document.body.classList.toggle('legible');
    event.currentTarget.setAttribute('aria-pressed', on);
  };

  // Lectura en voz alta con la voz española más natural que ofrezca el navegador.
  const synth = window.speechSynthesis;
  const speakButton = byId('speak');
  let current = null, reading = 0;
  speakButton.hidden = !synth;
  synth?.getVoices(); // Algunos navegadores cargan la lista con retraso: se pide ya.
  function pickVoice(localOnly) {
    const score = v => (/natural/i.test(v.name) ? 8 : /google|online|premium|enhanced|mejorada/i.test(v.name) ? 4 : 0)
      + (/^es[-_]ES/i.test(v.lang) ? 3 : 0);
    return synth.getVoices().filter(v => /^es\b|^es_/i.test(v.lang) && (!localOnly || v.localService))
      .sort((a, b) => score(b) - score(a))[0];
  }
  function markReading(block) {
    current?.classList.remove('speaking');
    if (!block) return;
    current = block;
    block.classList.add('speaking');
    const box = block.getBoundingClientRect();
    if (box.top < 60 || box.bottom > innerHeight - 40) {
      const smooth = !matchMedia('(prefers-reduced-motion:reduce)').matches;
      scrollBy({top:box.top - innerHeight * .2, behavior:smooth ? 'smooth' : 'auto'});
    }
  }
  function stopReading() {
    reading++;
    synth?.cancel();
    markReading(null);
    speakButton.setAttribute('aria-pressed', false);
  }
  // Frases sueltas: algunas voces se cortan con textos largos. «a. C.» no termina frase.
  const sentences = text => text.replace(/\b([ad])\.\s?C\.(?=(\s+\p{Lu}|\s*$)?)/gu,
    (_, era, end) => (era === 'a' ? 'antes' : 'después') + ' de Cristo' + (end === undefined ? '' : '.'))
    .replace(/\s+/g, ' ').trim().split(/(?<=[\p{L}\d)»]{3}[.!?…]»?)\s+(?=[¿¡«\p{Lu}])/u);
  function startReading() {
    const blocks = [...reader.querySelectorAll('h1,h2,h3,h4,p,li,td,th')].filter(b => b.getClientRects().length
      && b.textContent.trim() && !b.closest('nav,details:not([open])') && !b.parentElement.closest('li,td,th'));
    const visible = b => { const r = b.getBoundingClientRect(); return r.bottom > 60 && r.top < innerHeight; };
    let i = blocks.includes(current) && visible(current) ? blocks.indexOf(current) : blocks.findIndex(visible);
    if (i < 0) return;
    const turn = ++reading;
    let voice = pickVoice(), queue = [];
    speakButton.setAttribute('aria-pressed', true);
    function next() {
      if (turn !== reading) return;
      if (!queue.length) {
        if (i === blocks.length) { stopReading(); current = null; return; }
        markReading(blocks[i]);
        queue = sentences(blocks[i++].textContent);
      }
      const phrase = new SpeechSynthesisUtterance(queue[0]);
      if (voice) phrase.voice = voice;
      phrase.lang = voice?.lang || 'es-ES';
      phrase.onend = () => { if (turn === reading) { queue.shift(); next(); } };
      phrase.onerror = () => {
        if (turn !== reading) return;
        // Las voces naturales necesitan conexión. Si fallan, sigue la del equipo.
        const local = voice && !voice.localService && pickVoice(true);
        if (local) { voice = local; next(); } else stopReading();
      };
      startReading.phrase = phrase; // Evita que el navegador la descarte antes de terminar.
      synth.speak(phrase);
    }
    synth.cancel();
    next();
  }
  speakButton.onclick = () => speakButton.getAttribute('aria-pressed') === 'true' ? stopReading() : startReading();
  addEventListener('pagehide', stopReading);
  addEventListener('hashchange', stopReading);

  byId('smaller').onclick = () => resizeBoard(-10);
  byId('larger').onclick = () => resizeBoard(10);
  byId('leave-board').onclick = leaveBoard;
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) leaveBoard(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') leaveBoard(); });
  new MutationObserver(syncBoard).observe(reader, {attributes:true, attributeFilter:['hidden']});
  syncBoard();
})();
