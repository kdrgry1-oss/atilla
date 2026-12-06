(function(){
  var t=document.querySelector('.track'),d=document.querySelectorAll('.dots button');
  if(!t||!d.length)return;
  function at(){return Math.round(t.scrollLeft/t.clientWidth)}
  function mark(){var i=at();d.forEach(function(b,j){b.setAttribute('aria-current',i===j?'true':'false')})}
  d.forEach(function(b,j){b.addEventListener('click',function(){t.scrollTo({left:j*t.clientWidth,behavior:'smooth'})})});
  t.addEventListener('scroll',function(){window.requestAnimationFrame(mark)},{passive:true});
  var n=d.length,stop=false;
  t.addEventListener('pointerdown',function(){stop=true});
  setInterval(function(){if(stop||document.hidden)return;var i=(at()+1)%n;t.scrollTo({left:i*t.clientWidth,behavior:'smooth'})},6500);
})();
