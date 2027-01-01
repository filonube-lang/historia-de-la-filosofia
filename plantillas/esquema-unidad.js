// Los cuatro apartados del resumen se pueden consultar juntos o por separado.
Object.assign(options, {
  maxInitialScale: 1.55, maxWidth: 315,
  spacingVertical: 10, spacingHorizontal: 44, fitRatio: .94
});
const estilo = document.createElement('style');
estilo.textContent = `
  body{display:flex;flex-direction:column;color:#193e37;font:15px/1.45 "Segoe UI",sans-serif}
  [hidden]{display:none!important}
  #mindmap{min-height:0;flex:1}
  #mindmap [aria-expanded]{cursor:pointer}
  #mindmap [aria-expanded]:hover foreignObject{text-decoration:underline}
  #mindmap [aria-expanded]:focus-visible{outline:2px solid #337467}
  @media(min-width:600px){#lista{display:none}}
  @media(max-width:599px){#mindmap{position:absolute;visibility:hidden}}
  #lista{overflow:auto;padding:0 16px 16px;font-size:16px}
  #lista h1{font:normal 1.5rem/1.25 Georgia,serif}
  #lista details{border-top:1px solid #d6ded4}
  #lista summary{cursor:pointer;color:#245544;font-weight:600;padding:12px 0}
  #lista details details,#lista p{margin:0 0 0 14px}
  #lista p{padding:4px 0 10px;font:1rem/1.5 Georgia,serif}
`;
document.head.append(estilo);
const lista = document.createElement('div');
lista.id = 'lista';
svg.before(lista);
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
  if (nodo === root) {
    const fold = root.children.some(rama => !rama.payload?.fold) ? 1 : 0;
    for (const rama of root.children) rama.payload = {...rama.payload, fold};
    await mm.setData();
    return ajustar();
  }
  await mm.toggleNode(nodo);
  await ajustar();
}
svg.addEventListener('click', abrirRama, true);
svg.addEventListener('keydown', e => {
  if (e.key === 'Enter' || e.key === ' ') abrirRama(e);
}, true);
window.addEventListener('load', ajustar, {once:true});
