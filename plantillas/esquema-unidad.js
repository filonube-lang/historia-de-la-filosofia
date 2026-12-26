// Vista de 1.º. Al abrir una rama, cerrar las hermanas para mantener legible el mapa.
Object.assign(options, {
  initialExpandLevel: 2, maxInitialScale: 1.55, maxWidth: 240,
  spacingVertical: 18, spacingHorizontal: 48, fitRatio: .92,
  color: ['#245544','#a15a32','#337467','#80517b','#38668d','#967126']
});
const estilo = document.createElement('style');
estilo.textContent = `
  body{display:flex;flex-direction:column;color:#193e37;font:15px/1.45 "Segoe UI",sans-serif}
  [hidden]{display:none!important}
  #mindmap{min-height:0;flex:1}
  #mindmap [aria-expanded]{cursor:pointer}
  #mindmap [aria-expanded]:hover foreignObject{text-decoration:underline}
  #mindmap [aria-expanded]:focus-visible{outline:2px solid #337467}
  #barra{display:flex;align-items:center;gap:6px;flex-wrap:wrap;padding:9px 12px;border-bottom:1px solid #d6ded4}
  #barra button{font:600 14px/1.5 "Segoe UI",sans-serif;color:#245544;min-height:36px;min-width:36px;border:0;border-radius:6px;background:#e6eee5;cursor:pointer;padding:6px 10px}
  #barra button:hover{background:#d6e5d7}
  #barra button:disabled{opacity:.5;cursor:default}
  #cambiar{margin-right:auto}
  #lista{overflow:auto;padding:0 16px 16px;font-size:16px}
  #lista h1{font:normal 1.5rem/1.25 Georgia,serif}
  #lista details{border-top:1px solid #d6ded4}
  #lista summary{cursor:pointer;color:#245544;font-weight:600;padding:12px 0}
  #lista details details,#lista p{margin:0 0 0 14px}
  #lista p{padding:4px 0 10px;font:1rem/1.5 Georgia,serif}
`;
document.head.append(estilo);
const barra = document.createElement('div'), lista = document.createElement('div');
barra.id = 'barra';
lista.id = 'lista';
svg.before(barra, lista);
function boton(texto, accion, etiqueta = texto) {
  const b = document.createElement('button');
  b.textContent = texto;
  b.setAttribute('aria-label', etiqueta);
  b.onclick = accion;
  barra.append(b);
  return b;
}
function crearLista(nodo, padre) {
  const rama = nodo.children?.length;
  const item = document.createElement(rama ? 'details' : 'p');
  if (rama) item.append(document.createElement('summary'));
  // transform() ya ha saneado el contenido de cada nodo con DOMPurify.
  (rama ? item.firstChild : item).innerHTML = nodo.content;
  padre.append(item);
  for (const hijo of nodo.children || []) crearLista(hijo, item);
}
lista.append(document.createElement('h1'));
lista.firstChild.innerHTML = root.content;
for (const hijo of root.children) crearLista(hijo, lista);
const cambiar = boton('', () => mostrarLista(lista.hidden));
cambiar.id = 'cambiar';
const plegar = boton('Plegar', async () => {
  if (!lista.hidden) {
    lista.querySelectorAll('details').forEach(d => d.open = false);
    lista.scrollTop = 0;
  } else {
    await mm.setData(root);
    await ajustar();
  }
}, 'Plegar todas las ramas');
const menos = boton('−', () => mm.rescale(.8), 'Alejar');
const mas = boton('+', () => mm.rescale(1.25), 'Acercar');
const encajar = boton('Ajustar', () => mm.fit(), 'Ajustar el mapa a la pantalla');
if (document.fullscreenEnabled) boton('⛶', () => document.fullscreenElement
  ? document.exitFullscreen() : document.documentElement.requestFullscreen(), 'Pantalla completa');
function mostrarLista(activa) {
  lista.hidden = !activa;
  svg.style.display = activa ? 'none' : 'block';
  cambiar.textContent = activa ? 'Ver mapa' : 'Ver lista';
  cambiar.setAttribute('aria-label', cambiar.textContent);
  for (const b of [menos, mas, encajar]) b.hidden = activa;
  if (!activa) requestAnimationFrame(() => mm.setData().then(ajustar));
}
async function ajustar() {
  for (const g of svg.querySelectorAll('g.markmap-node')) {
    const nodo = d3.select(g).datum();
    if (!nodo.children?.length || nodo === root) continue;
    g.setAttribute('role','button');
    g.setAttribute('tabindex','0');
    g.setAttribute('aria-expanded',String(!nodo.payload?.fold));
  }
  await mm.fit();
}
async function abrirRama(event) {
  const grupo = event.target.closest('g.markmap-node');
  if (!grupo || event.target.closest('a,[data-nota]')) return;
  const nodo = d3.select(grupo).datum();
  if (!nodo.children?.length) return;
  event.stopPropagation();
  event.preventDefault();
  if (nodo === root) return plegar.click();
  if (nodo.payload?.fold) {
    walk(root, padre => {
      if (padre.children?.includes(nodo)) {
        for (const otra of padre.children) {
          if (otra !== nodo && otra.children?.length) otra.payload = {...otra.payload, fold:1};
        }
      }
    });
  }
  await mm.toggleNode(nodo);
  await ajustar();
}
svg.addEventListener('click', abrirRama, true);
svg.addEventListener('keydown', e => {
  if (e.key === 'Enter' || e.key === ' ') abrirRama(e);
}, true);
// Esperar a que el visor termine de medir los nodos antes de cambiar de vista.
requestAnimationFrame(() => {
  mostrarLista(innerWidth < 600);
});
