(()=>{
const caja=document.querySelector('.buscador'),campo=document.querySelector('#buscar'),estado=document.querySelector('#estado'),zona=document.querySelector('#resultados');
const TANDA=20;
let datos=null,cargando=false,espera;
caja.hidden=false;
// Conserva la longitud del texto para poder resaltar sobre el original.
// La ñ se guarda como «_» para que «año» no encuentre «anomalía».
const llano=t=>t.replace(/ñ/gi,'_').replace(/[^\x00-\x7f]/g,c=>c.normalize('NFD')[0]).toLowerCase();
const VACIAS=new Set('a al con de del e el en la las lo los o por que se su un una y'.split(' '));
const nodo=(etiqueta,texto='')=>{const e=document.createElement(etiqueta);e.textContent=texto;return e};
const escapar=t=>t.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
// Cada palabra se busca desde su comienzo: «ética» no encuentra «estética».
const patron=(t,entera)=>new RegExp((/^\w/.test(t)?'\\b':'')+escapar(t)+(entera?'(?!\\w)':''));
function cargar(){
 if(datos||cargando)return;
 cargando=true;
 const s=document.createElement('script');
 s.src='manual-buscador.js';
 s.onload=()=>{
  datos=window.TEXTO_MANUAL.map(([n,titulo,archivo,apartados])=>({n,titulo,archivo,llano:llano(titulo),apartados:apartados.map(([ancla,nombre,subtitulos,negritas,texto])=>
   ({ancla,nombre,texto,titulos:llano([nombre,...subtitulos].join('\n')),negritas:llano(negritas.join('\n')),llano:llano(texto)}))}));
  buscar();
 };
 s.onerror=()=>{cargando=false;s.remove();if(campo.value.trim())estado.textContent='No se ha podido cargar el buscador. Vuelve a intentarlo.'};
 document.head.append(s);
}
function fragmento(texto,plano,{frase,entera,palabras}){
 const lineas=plano.split('\n'),originales=texto.split('\n');
 let mejor=0,puntos=-1;
 lineas.forEach((l,i)=>{const p=(frase.test(l)?10:0)+(entera.test(l)?5:0)+palabras.filter(r=>r.test(l)).length;if(p>puntos){puntos=p;mejor=i}});
 const l=lineas[mejor],o=originales[mejor];
 const donde=(l.match(entera)||l.match(frase)||palabras.map(r=>l.match(r)).find(Boolean)||{index:0}).index;
 let a=Math.max(0,donde-70),b=Math.min(o.length,a+210);
 if(a)a=o.indexOf(' ',a)+1;
 if(b<o.length)b=Math.max(donde+1,o.lastIndexOf(' ',b));
 return [o.slice(a,b),a>0,b<o.length];
}
function resaltar(padre,texto,palabras){
 const plano=llano(texto),tramos=[];
 for(const r of palabras)for(const m of plano.matchAll(new RegExp(r.source,'g'))){
  let fin=m.index+m[0].length;
  while(/\w/.test(plano[fin]||''))fin++;
  tramos.push([m.index,fin]);
 }
 tramos.sort((x,y)=>x[0]-y[0]);
 let i=0;
 for(const [a,b] of tramos){if(a<i)continue;padre.append(texto.slice(i,a),nodo('mark',texto.slice(a,b)));i=b}
 padre.append(texto.slice(i));
}
function encontrar(consulta){
 const utiles=consulta.split(' ').filter(p=>!VACIAS.has(p));
 const frase=patron(consulta),entera=patron(consulta,true),palabras=utiles.map(p=>patron(p)),todas=t=>palabras.every(r=>r.test(t));
 const salida=[];
 for(const c of datos){
  const delCapitulo=todas(c.llano);
  if(delCapitulo)salida.push({c,puntos:1000,texto:c.apartados[0].texto.split('\n')[0]});
  for(const s of c.apartados){
   const enTitulo=todas(s.titulos);
   // Si el capítulo ya aparece por su título, no se repiten todos sus apartados.
   if(delCapitulo&&!enTitulo)continue;
   if(!todas(c.llano+'\n'+s.titulos+'\n'+s.llano)||!palabras.some(r=>r.test(s.titulos+'\n'+s.llano)))continue;
   const veces=[...s.llano.matchAll(new RegExp(frase.source,'g'))].length;
   const puntos=(enTitulo?400:0)+(s.negritas.split('\n').some(todas)?200:0)+(veces?100:0)+(entera.test(s.llano)?60:0)
    +(palabras.some(r=>r.test(c.llano))?80:0)+(s.llano.split('\n').some(todas)?40:0)+Math.min(veces,20);
   salida.push({c,s,puntos});
  }
 }
 salida.sort((x,y)=>y.puntos-x.puntos||x.c.n-y.c.n);
 return {salida,frase,entera,palabras};
}
function pintar(r){
 const {salida,palabras}=r;
 const lista=nodo('ol'),mas=nodo('button','Ver más resultados');
 mas.type='button';mas.className='enlace';
 let puestos=0;
 const tanda=()=>{
  const nuevos=salida.slice(puestos,puestos+TANDA).map(({c,s,texto})=>{
   const li=nodo('li'),a=nodo('a'),linea=nodo('span'),b=nodo('b');
   a.href=c.archivo+'.html'+(s?'#'+s.ancla:'');
   const [trozo,antes,despues]=s?fragmento(s.texto,s.llano,r):fragmento(texto,llano(texto),r);
   if(antes)linea.append('… ');
   resaltar(linea,trozo,palabras);
   if(despues)linea.append(' …');
   resaltar(b,s?s.nombre:c.titulo,palabras);
   a.append(nodo('small',s?c.n+' · '+c.titulo:'Capítulo '+c.n),b,linea);
   li.append(a);return li;
  });
  lista.append(...nuevos);puestos+=nuevos.length;
  mas.hidden=puestos>=salida.length;
  return nuevos;
 };
 mas.onclick=()=>tanda()[0].firstChild.focus();
 tanda();
 zona.replaceChildren(nodo('h2','Resultados'),lista,mas);
}
function buscar(){
 const consulta=llano(campo.value.normalize('NFC')).replace(/[«»"“”()¿?¡!.,;:]/g,' ').trim().replace(/\s+/g,' ');
 history.replaceState({...history.state,buscar:campo.value},'');
 const activa=consulta.length>1&&consulta.split(' ').some(p=>!VACIAS.has(p));
 document.body.classList.toggle('buscando',activa&&!!datos);
 zona.hidden=!activa||!datos;
 if(document.querySelector('article').getBoundingClientRect().top<0)scrollTo(0,0);
 if(!activa){zona.replaceChildren();estado.textContent='';dispatchEvent(new Event('scroll'));return}
 if(!datos){estado.textContent='Cargando…';cargar();return}
 const r=encontrar(consulta),n=r.salida.length,k=new Set(r.salida.map(x=>x.c.n)).size;
 estado.textContent=n?`${n} ${n===1?'resultado':'resultados'} en ${k} ${k===1?'capítulo':'capítulos'}`:'No hay resultados. Prueba con otra palabra.';
 if(n)pintar(r);else zona.replaceChildren(nodo('h2','Sin resultados'));
}
campo.addEventListener('focus',cargar);
campo.addEventListener('input',()=>{clearTimeout(espera);espera=setTimeout(buscar,120)});
campo.addEventListener('keydown',e=>{if(e.key==='Escape'&&campo.value){e.preventDefault();campo.value='';buscar()}});
const salir=()=>{if(campo.value){campo.value='';buscar()}};
document.querySelector('#indice').addEventListener('click',salir);
// Un resultado del capítulo abierto no recarga la página: hay que cerrar la búsqueda.
zona.addEventListener('click',e=>{if(e.target.closest('a')?.pathname===location.pathname)salir()});
// Al volver de un capítulo se recupera la búsqueda.
if(history.state?.buscar){campo.value=history.state.buscar;buscar()}
})();
