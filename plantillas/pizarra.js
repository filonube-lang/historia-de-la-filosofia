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
    boardTools.hidden = true;
    document.body.classList.remove('projecting');
    setPencil(false);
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

  // Subrayado: se pinta sobre el texto sin modificarlo y se guarda en este navegador.
  const pencil = byId('pencil');
  const canUnderline = 'Highlight' in window && !!CSS.highlights;
  let strokes = [], draft = null, start = null, skipClick = false;
  const isPencilOn = () => document.body.classList.contains('underlining');
  function setPencil(on) {
    document.body.classList.toggle('underlining', on);
    pencil.setAttribute('aria-pressed', on);
    start = draft = null;
    if (canUnderline) paint();
  }
  function paint() {
    strokes = strokes.filter(range => !range.collapsed);
    CSS.highlights.set('subrayado', new Highlight(...strokes, ...(draft ? [draft] : [])));
  }
  // Cada página, y cada tema de los apuntes, guarda los suyos como [posición, texto].
  const strokesKey = () => 'subrayado:' + location.pathname.split('/').pop().replace(/\.html$/, '')
    + ':' + (byId('trail-topic').textContent.match(/^\d+/)?.[0] || '');
  function saveStrokes() {
    const saved = strokes.map(range => {
      const before = document.createRange();
      before.setStart(reader, 0);
      before.setEnd(range.startContainer, range.startOffset);
      return [before.toString().length, range.toString()];
    });
    try {
      if (saved.length) localStorage.setItem(strokesKey(), JSON.stringify(saved));
      else localStorage.removeItem(strokesKey());
    } catch {} // Sin permiso de almacenamiento, el subrayado dura hasta cambiar de texto.
  }
  // Si el texto se ha corregido, busca el fragmento cerca de donde estaba.
  function locate(all, at, text) {
    if (all.startsWith(text, at)) return at;
    let best = -1;
    for (let i = all.indexOf(text); i >= 0; i = all.indexOf(text, i + 1))
      if (Math.abs(i - at) < 2000 && (best < 0 || Math.abs(i - at) < Math.abs(best - at))) best = i;
    return best;
  }
  function restoreStrokes() {
    let saved = [];
    try { saved = JSON.parse(localStorage.getItem(strokesKey())) || []; } catch {}
    const nodes = [], walker = document.createTreeWalker(reader, NodeFilter.SHOW_TEXT);
    let all = '';
    while (walker.nextNode()) { nodes.push([all.length, walker.currentNode]); all += walker.currentNode.data; }
    const point = (at, end) => {
      const [from, node] = nodes.findLast(([from]) => end ? from < at : from <= at);
      return [node, at - from];
    };
    strokes = [];
    if (Array.isArray(saved)) for (const [at, text] of saved) {
      const found = text ? locate(all, at, text) : -1;
      if (found < 0) continue;
      const range = document.createRange();
      range.setStart(...point(found));
      range.setEnd(...point(found + text.length, true));
      strokes.push(range);
    }
    start = draft = null;
    paint();
  }
  function textAt(x, y) {
    const caret = document.caretPositionFromPoint?.(x, y);
    const range = caret ? null : document.caretRangeFromPoint?.(x, y);
    const node = caret?.offsetNode || range?.startContainer;
    if (node?.nodeType !== Node.TEXT_NODE || !reader.contains(node)) return null;
    return {node, offset:caret ? caret.offset : range.startOffset};
  }
  // Extiende el trazo a palabras completas, porque en la pizarra es difícil apuntar a una letra.
  function wholeWords(range) {
    const letter = /[\p{L}\p{M}\p{N}]/u;
    const {startContainer:first, endContainer:last} = range;
    let from = range.startOffset, to = range.endOffset;
    if (first.nodeType === Node.TEXT_NODE && letter.test(first.data[from] || ''))
      while (from > 0 && letter.test(first.data[from - 1])) from--;
    if (last.nodeType === Node.TEXT_NODE && to > 0 && letter.test(last.data[to - 1]))
      while (to < last.length && letter.test(last.data[to])) to++;
    if (last.nodeType === Node.TEXT_NODE)
      while (to > (first === last ? from : 0) && /\s/.test(last.data[to - 1])) to--;
    if (first.nodeType === Node.TEXT_NODE)
      while (from < (first === last ? to : first.length) && /\s/.test(first.data[from])) from++;
    range.setStart(first, from);
    range.setEnd(last, to);
    return range;
  }
  function between(a, b) {
    const range = document.createRange();
    range.setStart(a.node, a.offset);
    if (range.comparePoint(b.node, b.offset) < 0) [a, b] = [b, a];
    range.setStart(a.node, a.offset);
    range.setEnd(b.node, b.offset);
    return range.collapsed ? null : wholeWords(range);
  }
  function eraseAt(x, y) {
    const kept = strokes.filter(range => ![...range.getClientRects()].some(box =>
      x >= box.left && x <= box.right && y >= box.top && y <= box.bottom));
    const erased = kept.length < strokes.length;
    strokes = kept;
    return erased;
  }
  if (canUnderline) {
    pencil.hidden = false;
    pencil.onclick = () => {
      const on = !isPencilOn(), selection = getSelection();
      const chosen = on && selection.rangeCount && !selection.isCollapsed ? selection.getRangeAt(0) : null;
      if (chosen && reader.contains(chosen.commonAncestorContainer)) {
        strokes.push(wholeWords(chosen.cloneRange()));
        saveStrokes();
        selection.removeAllRanges();
      }
      setPencil(on);
    };
    reader.addEventListener('mousedown', event => { if (isPencilOn() && event.button === 0) event.preventDefault(); });
    reader.addEventListener('pointerdown', event => {
      skipClick = false;
      if (!isPencilOn() || event.button !== 0 || !event.isPrimary) return;
      start = {x:event.clientX, y:event.clientY, text:textAt(event.clientX, event.clientY)};
    });
    document.addEventListener('pointermove', event => {
      if (!start?.text || !event.isPrimary) return;
      if (!draft && Math.hypot(event.clientX - start.x, event.clientY - start.y) < 6) return;
      const end = textAt(event.clientX, event.clientY);
      if (end) { draft = between(start.text, end); paint(); }
    });
    document.addEventListener('pointerup', event => {
      if (!start || !event.isPrimary) return;
      if (draft) { strokes.push(draft); skipClick = true; }
      else skipClick = eraseAt(event.clientX, event.clientY);
      if (skipClick) saveStrokes();
      start = draft = null;
      paint();
    });
    document.addEventListener('pointercancel', () => { start = draft = null; paint(); });
    // Al subrayar o borrar sobre un enlace o un desplegable, no se abre.
    reader.addEventListener('click', event => {
      if (!skipClick) return;
      skipClick = false;
      event.preventDefault();
      event.stopPropagation();
    }, true);
    // Al cambiar de tema se vuelve a dibujar el texto; también puede cambiar en otra pestaña.
    new MutationObserver(restoreStrokes).observe(reader, {childList:true});
    window.addEventListener('storage', event => { if (event.key === strokesKey()) restoreStrokes(); });
    restoreStrokes();
  }

  byId('smaller').onclick = () => resizeBoard(-10);
  byId('larger').onclick = () => resizeBoard(10);
  byId('leave-board').onclick = leaveBoard;
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) leaveBoard(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') leaveBoard(); });
  new MutationObserver(syncBoard).observe(reader, {attributes:true, attributeFilter:['hidden']});
  syncBoard();
})();
