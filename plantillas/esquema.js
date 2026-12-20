 const palettes = {indigo:['#4f46e5','#6366f1','#8b5cf6','#2563eb','#0ea5e9'],mint:['#0f766e','#059669','#0891b2','#65a30d','#14b8a6'],multicolor:['#4f46e5','#0891b2','#059669','#d97706','#e11d48','#9333ea'],single:['#4f46e5']};
 const esc = text => String(text).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 const walk = (root,visit,path='0') => {if (!root) return;visit(root,path);(root.children || []).forEach((child,index)=>walk(child,visit,path+'.'+index));};
 function tipsInit(svg){
  const host=svg.parentElement||document.body;const tip=document.createElement('div');tip.id='nota-tip';tip.setAttribute('role','tooltip');tip.hidden=true;host.append(tip);let current=null;
  const find=target=>target&&target.closest?target.closest('[data-nota]'):null;
  function place(el){const r=el.getBoundingClientRect(),w=tip.offsetWidth,h=tip.offsetHeight,m=8;let left=r.left+r.width/2-w/2;left=Math.max(m,Math.min(left,window.innerWidth-w-m));let top=r.bottom+m;if(top+h>window.innerHeight-m)top=Math.max(m,r.top-h-m);tip.style.left=left+'px';tip.style.top=top+'px';}
  function show(el){current=el;tip.textContent=el.getAttribute('data-nota')||'';tip.hidden=false;place(el);}
  function hide(){current=null;tip.hidden=true;}
  svg.addEventListener('mouseover',e=>{const el=find(e.target);if(el&&el!==current)show(el);});
  svg.addEventListener('mouseout',e=>{const el=find(e.target);if(el&&!(e.relatedTarget&&el.contains(e.relatedTarget)))hide();});
  svg.addEventListener('focusin',e=>{const el=find(e.target);if(el)show(el);});
  svg.addEventListener('focusout',hide);
  svg.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'){hide();return;}const el=find(e.target);if(el&&el!==current)show(el);else hide();});
  svg.addEventListener('wheel',hide,{passive:true});
  document.addEventListener('keydown',e=>{if(e.key==='Escape')hide();});
 }
 const NOTE_RE=/\[\[([^\[\]|\n]+?)\|([^\[\]\n]+?)\]\]/g;
 function applyNotes(markdown){
  // Protege bloques de código y fórmulas; el resto admite [[concepto|nota]].
  const parts=markdown.split(/(```[\s\S]*?```|`[^`\n]*`|\$[^$\n]+\$)/g);
  return parts.map((part,i)=>i%2?part:part.replace(NOTE_RE,(all,text,note)=>'<span class="nota" tabindex="0" data-nota="'+esc(note.trim()).replace(/\s*\\n\s*/g,'&#10;')+'">'+text.trim()+'</span>')).join('');
 }
 function sanitizeTree(root) {
  walk(root,node=>{
   node.content=DOMPurify.sanitize(node.content||'',{USE_PROFILES:{html:true,mathMl:true,svg:true},FORBID_TAGS:['script','style','link','meta','iframe','object','embed','form','input','button','video','audio'],FORBID_ATTR:['srcset']});
   const template=document.createElement('template');template.innerHTML=node.content;
   template.content.querySelectorAll('a').forEach(a=>{a.setAttribute('target','_blank');a.setAttribute('rel','noopener noreferrer');});
   template.content.querySelectorAll('img').forEach(img=>{const cached=imageAssets[img.getAttribute('src')];if(typeof cached==='string'&&/^data:image\//.test(cached))img.setAttribute('src',cached);img.style.maxWidth='200px';img.style.maxHeight='150px';img.style.objectFit='contain';img.setAttribute('alt',img.getAttribute('alt')||'Imagen');});
   template.content.querySelectorAll('[style]').forEach(el=>{if(/url\s*\(|@import/i.test(el.getAttribute('style')))el.removeAttribute('style');});
   node.content=template.innerHTML;
  });return root;
 }
 function transform(markdown) {
  // Markmap tolerates invalid YAML; validate it explicitly so an error cannot look synchronized.
  const match=markdown.match(/^---\s*\r?\n([\s\S]*?)\r?\n---\s*(?:\r?\n|$)/);
  if (/^---\s*\r?\n/.test(markdown) && !match) throw new Error('Falta cerrar el bloque YAML con una línea de tres guiones (---).');
  const normalized=match?markdown.replace(/^---\s*\r?\n/,'---\n').replace(/\r\n/g,'\n').replace(/\n---[ \t]*(?:\n|$)/,'\n---\n'):markdown;
  const result=transformer.transform(applyNotes(normalized));
  if(match&&!result.frontmatterInfo)throw new Error('El bloque YAML contiene un error. Revisa los dos puntos, los corchetes y la sangría.');
  if(match && result.frontmatter?.markmap != null && (typeof result.frontmatter.markmap!=='object'||Array.isArray(result.frontmatter.markmap)))throw new Error('La opción «markmap» del YAML debe contener una lista de opciones, con sangría.');
  return {...result,root:sanitizeTree(result.root)};
 }
 function jsonOptions(frontmatter) {
  const options={duration:0,maxWidth:260,colorFreezeLevel:2,initialExpandLevel:-1,...(frontmatter?.markmap||{})};
  if(settings.palette!=='auto'){options.color=palettes[settings.palette];options.colorFreezeLevel=settings.palette==='single'?1:2;}
  if(settings.width)options.maxWidth=settings.width;
  if(settings.depth!=='yaml')options.initialExpandLevel=settings.depth==='all'?-1:Number(settings.depth);
  for(const key of ['maxWidth','nodeMinHeight','paddingX','spacingHorizontal','spacingVertical','duration','fitRatio','maxInitialScale','initialExpandLevel']){
   if(options[key]!=null && (!Number.isFinite(options[key]) || (key!=='initialExpandLevel'&&options[key]<0)))throw new Error(`La opción YAML «${key}» debe ser un número válido.`);
  }
  if(options.color && (!Array.isArray(options.color)||options.color.some(c=>typeof c!=='string'||!CSS.supports('color',c))))throw new Error('La opción YAML «color» debe ser una lista de colores válidos.');
  options.duration=0;return options;
 }
 function validSettings(raw={}) {return {font:[12,14,16,18,20,24,28].includes(Number(raw.font))?Number(raw.font):16,palette:['auto',...Object.keys(palettes)].includes(raw.palette)?raw.palette:'auto',width:[0,180,260,360,480].includes(Number(raw.width))?Number(raw.width):0,depth:['yaml','all','1','2','3','4','5'].includes(String(raw.depth))?String(raw.depth):'yaml',split:Math.min(70,Math.max(25,Number(raw.split)||44))};}

function readMarkdown(text) {
  const match=text.match(/\n<!-- esquema-ajustes: (\{[^\n]+\}) -->\s*$/);
  if (!match) return {markdown:text};
  return {markdown:text.slice(0,match.index),settings:validSettings(JSON.parse(match[1]))};
}
