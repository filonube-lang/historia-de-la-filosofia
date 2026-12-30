// Común a Apuntes, las unidades de 1.º y el manual.
// Apartado que se está leyendo: el último cuyo título ha pasado del tercio superior.
function apartadoActivo(apartados){
 let i=0;
 apartados.forEach((s,j)=>{if(s.getBoundingClientRect().top<innerHeight*.28)i=j});
 // Los últimos apartados pueden no llegar arriba: al final de la página cuenta el elegido en el índice o el último.
 if(scrollY>0&&scrollY+innerHeight>=document.documentElement.scrollHeight-2){
  const elegido=apartados.findIndex(s=>'#'+s.id===decodeURIComponent(location.hash));
  const y=elegido<0?-1:apartados[elegido].getBoundingClientRect().top;
  i=y>=0&&y<innerHeight?elegido:apartados.length-1;
 }
 return i;
}
// El índice y la lista de enlaces están abiertos a la vez si caben; si no, al abrir uno se cierra el otro.
function ajustarLateral(indice,lista,cabe,movil){
 const columna=indice.closest('aside');
 const revisar=(abierto,otro)=>{
  columna.classList.remove('junto');
  if(movil.matches||cabe())return;
  if(abierto.open&&otro.open)otro.open=false;
  // Último recurso: juntar las líneas del índice.
  columna.classList.toggle('junto',!cabe());
 };
 indice.addEventListener('toggle',()=>revisar(indice,lista));
 lista.addEventListener('toggle',()=>revisar(lista,indice));
 addEventListener('resize',()=>revisar(indice,lista));
 return(reabrir=true)=>{if(reabrir)indice.open=lista.open=!movil.matches;revisar(indice,lista)};
}
