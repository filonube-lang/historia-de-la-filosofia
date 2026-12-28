// Mantener el tamaño original si harían falta dos líneas incluso a 2 rem.
function ajustarTituloManual(){
 const titulo=document.querySelector('.hero h1');
 titulo.style.removeProperty('font-size');
 if(!matchMedia('screen and (min-width:761px)').matches)return;
 const disponible=titulo.getBoundingClientRect().width;
 titulo.style.width='max-content';
 const ancho=titulo.getBoundingClientRect().width;
 titulo.style.removeProperty('width');
 if(ancho<=disponible)return;
 const tamano=parseFloat(getComputedStyle(titulo).fontSize);
 const ajuste=Math.floor(tamano*(disponible-2)/ancho);
 if(ajuste>=2*parseFloat(getComputedStyle(document.documentElement).fontSize)){
  titulo.style.fontSize=ajuste+'px';
 }
}
ajustarTituloManual();
window.addEventListener('resize',ajustarTituloManual);
document.fonts.ready.then(ajustarTituloManual);
