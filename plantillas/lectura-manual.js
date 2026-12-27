function actualizar(){
 let i=0;
 Array.from(lectura.children).forEach((s,j)=>{if(s.getBoundingClientRect().top<innerHeight*.28)i=j});
 const a=indice.children[i];
 if(!a.hasAttribute('aria-current')){
  indice.querySelector('[aria-current]')?.removeAttribute('aria-current');
  a.setAttribute('aria-current','location');
  indice.scrollLeft=a.offsetLeft-indice.offsetLeft;
 }
 document.querySelector('#progreso').style.width=100*scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)+'%';
}
addEventListener('scroll',actualizar,{passive:true});addEventListener('resize',actualizar);actualizar();
let cerrados=[];
addEventListener('beforeprint',()=>{cerrados=[...document.querySelectorAll('details:not([open])')];cerrados.forEach(d=>d.open=true)});
addEventListener('afterprint',()=>cerrados.forEach(d=>d.open=false));
