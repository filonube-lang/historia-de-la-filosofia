// Esquemas de 1.º: muestra solo el que indica la dirección (#esquema-2). Sin JavaScript se ven todos.
(() => {
  const enlaces = [...document.querySelectorAll('#pestanas a')];
  function mostrar() {
    const activo = enlaces.find(a => a.hash === location.hash) || enlaces[0];
    for (const a of enlaces) {
      document.querySelector(a.hash).hidden = a !== activo;
      if (a === activo) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
    }
  }
  enlaces.forEach(a => a.addEventListener('click', e => {
    if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    history.replaceState(null, '', a.hash);
    mostrar();
  }));
  addEventListener('hashchange', mostrar);
  mostrar();
})();
