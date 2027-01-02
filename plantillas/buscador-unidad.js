const selector = document.querySelector('#selector');
selector.addEventListener('change', () => location.assign(selector.value));
addEventListener('pageshow', () => selector.selectedIndex = [...selector.options].findIndex(o => o.defaultSelected));

const campo = document.querySelector('#buscar');
const lista = document.querySelector('#resultados');
const normalizar = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
function buscarUnidad() {
  const consulta = normalizar(campo.value.trim()).replace(/\s+/g,' ');
  lista.replaceChildren();
  for (const [n, unidad, k, titulo, texto] of apartadosPrimero) {
    if (!consulta) break;
    const pos = normalizar(texto).indexOf(consulta);
    if (pos < 0 && !normalizar(unidad + ' ' + titulo).includes(consulta)) continue;
    const a = document.createElement('a');
    a.href = 'problemas-' + String(n).padStart(2,'0') + '.html#apartado-' + k;
    a.textContent = n + '. ' + unidad + ' · ' + titulo;
    if (pos >= 0) {
      const fragmento = document.createElement('span');
      const marca = document.createElement('mark');
      const fin = pos + consulta.length;
      marca.textContent = texto.slice(pos, fin);
      fragmento.append((pos > 36 ? '…' : '') + texto.slice(Math.max(0,pos-36),pos),
        marca, texto.slice(fin,fin+52) + (texto.length > fin+52 ? '…' : ''));
      a.append(fragmento);
    }
    lista.append(a);
  }
  const total = lista.childElementCount;
  document.querySelector('#cuenta').textContent = !consulta ? '' : total === 0 ? 'Sin resultados' :
    total === 1 ? '1 apartado' : total + ' apartados';
}
campo.addEventListener('input', buscarUnidad);
campo.addEventListener('keydown', e => {
  if (e.key === 'Enter') lista.firstElementChild?.click();
});
addEventListener('pageshow', buscarUnidad);


// En el móvil, cada botón abre o cierra su parte del lateral.
const botones = document.querySelector('.mobile-tools');
const estrecho = matchMedia('(max-width:760px)');
function abrirPanel(panel = '') {
  botones.parentElement.dataset.panel = panel;
  for (const boton of botones.children) boton.setAttribute('aria-expanded', String(boton.dataset.panel === panel));
  if (!estrecho.matches) return;
  document.querySelector('#panel-indice').open = panel === 'indice';
  if (panel === 'buscar') campo.focus();
}
botones.addEventListener('click', event => {
  const panel = event.target.dataset.panel;
  if (panel) abrirPanel(botones.parentElement.dataset.panel === panel ? '' : panel);
});
// Se cierra antes de saltar al apartado, para que el salto acabe en su sitio.
botones.parentElement.addEventListener('click', event => {
  if (estrecho.matches && event.target.closest('a[href*="#"]')) abrirPanel();
});
estrecho.addEventListener('change', () => {
  abrirPanel();
  if (!estrecho.matches) document.querySelector('#panel-indice').open = true;
});
