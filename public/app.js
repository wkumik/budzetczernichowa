(function(){
var L=window.LUDZIE,N='\u00a0',$=function(s){return [].slice.call(document.querySelectorAll(s))};
function lk(x,m){return x.toFixed(m).replace('.',',').replace(/\B(?=(\d{3})+(?!\d))/g,function(a,b,i,s){var k=s.indexOf(',');return k<0||i<k?N:''})}
function duze(x){return x>=1e6?lk(x/1e6,1).replace(/,0$/,'')+N+'mln'+N+'zł':x>=1e3?lk(x/1e3,x>=1e4?0:1).replace(/,0$/,'')+N+'tys.'+N+'zł':lk(x,0)+N+'zł'}
function osoba(x){return lk(x,x>=10?0:2)+N+'zł'}
function pokaz(j){$('.jed').forEach(function(k){k.textContent=j==='all'?'w całej gminie':'na mieszkańca '+(j==='mc'?'miesięcznie':'rocznie')});$('.kw').forEach(function(k){var v=+k.dataset.v;k.textContent=j==='all'?duze(v):osoba(v/L/(j==='mc'?12:1))})}
$('input[name=j]').forEach(function(r){r.addEventListener('change',function(){pokaz(r.value)});if(r.checked&&r.value!=='os')pokaz(r.value)});

// monety i legenda podświetlają się nawzajem
var h=document.querySelector('.hero');
$('.hero [data-g]').forEach(function(x){
  x.addEventListener('mouseenter',function(){h.classList.add('sel');$('.hero [data-g]').forEach(function(y){y.classList.toggle('on',y.dataset.g===x.dataset.g)})});
  x.addEventListener('mouseleave',function(){h.classList.remove('sel')});
});

// inwestycje
var mi=$('input[name=m]'),li=$('#inw li'),b=document.getElementById('wiecej'),ile=document.getElementById('ile'),ILE=12,all=false;
function zadan(n){var d=n%10,s=n%100;return n===1?'pozycja':d>1&&d<5&&(s<12||s>14)?'pozycje':'pozycji'}
function filtr(){
  var m=mi.filter(function(r){return r.checked})[0].value,n=0,suma=0,wsp=0;
  li.forEach(function(x){var t=x.dataset.m.split('|'),ok=!m||t.indexOf(m)>=0;if(ok){n++;suma+=+x.dataset.k;if(m&&t.length>1)wsp++}
    x.hidden=!ok||(!m&&!all&&n>ILE)});
  b.hidden=!!m||all;b.textContent='Pokaż wszystkie ('+li.length+')';
  ile.textContent=n+' '+zadan(n)+', razem '+duze(suma)+(wsp?'. '+(wsp===1?'Jedna jest wspólna':'W tym '+wsp+' wspólne')+' z innymi miejscowościami.':'');
}
mi.forEach(function(r){r.addEventListener('change',filtr)});b.addEventListener('click',function(){all=true;filtr()});filtr();
})();
