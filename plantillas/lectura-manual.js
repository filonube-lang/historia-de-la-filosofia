const selector=document.querySelector('#selector');
selector.addEventListener('change',()=>location.assign(selector.value));
addEventListener('pageshow',()=>selector.selectedIndex=[...selector.options].findIndex(o=>o.defaultSelected));
{{LATERAL_JS}}
const enlaces=[...document.querySelectorAll('#indice a')],apartados=[...document.querySelectorAll('article>section')];
const temarios=document.querySelectorAll('aside .temario'),lateral=document.querySelector('aside'),movil=matchMedia('(max-width:760px)');
if(temarios.length>1)ajustarLateral(temarios[0],temarios[1],()=>lateral.scrollHeight<=lateral.clientHeight+1,movil)();
else if(movil.matches&&temarios.length)temarios[0].open=false;
function actualizar(){
 const i=apartadoActivo(apartados);
 enlaces.forEach((a,j)=>j===i?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'));
 document.querySelector('#progreso').style.width=100*scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)+'%';
}
addEventListener('hashchange',actualizar);addEventListener('scroll',actualizar,{passive:true});addEventListener('resize',actualizar);actualizar();
let cerrados=[];
addEventListener('beforeprint',()=>{cerrados=[...document.querySelectorAll('article details:not([open])')];cerrados.forEach(d=>d.open=true)});
addEventListener('afterprint',()=>cerrados.forEach(d=>d.open=false));
