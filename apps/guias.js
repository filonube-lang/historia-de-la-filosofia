const enlacesGuia = [...document.querySelectorAll('.sumario a')];
const apartadosGuia = enlacesGuia.map(a => document.getElementById(a.hash.slice(1)));
function marcarApartado() {
  const actual = apartadoActivo(apartadosGuia);
  enlacesGuia.forEach((a, i) => {
    if (i === actual) a.setAttribute('aria-current', 'location');
    else a.removeAttribute('aria-current');
  });
}
// Mantener el ejercicio de origen a un solo paso en el historial.
for (const enlace of enlacesGuia) {
  enlace.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    location.replace(enlace.href);
  });
}
addEventListener('scroll', marcarApartado, {passive:true});
addEventListener('resize', marcarApartado);
addEventListener('hashchange', marcarApartado);
marcarApartado();
