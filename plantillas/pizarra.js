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

  byId('smaller').onclick = () => resizeBoard(-10);
  byId('larger').onclick = () => resizeBoard(10);
  byId('leave-board').onclick = leaveBoard;
  document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) leaveBoard(); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') leaveBoard(); });
  new MutationObserver(syncBoard).observe(reader, {attributes:true, attributeFilter:['hidden']});
  syncBoard();
})();
