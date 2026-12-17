/* Treinos Alequizão — catálogo de exercícios em português. Desenvolvido por Alequizão (instagram.com/alequizao) */
(function(){
'use strict';
var $=function(s){return document.querySelector(s)};
var DADOS=[],FILTRADOS=[],MOSTRADOS=0,LOTE=48;
var est={q:'',reg:'',alvo:'',equip:'',fav:false};
var FAV=lerFav();

function lerFav(){try{return JSON.parse(localStorage.getItem('treinos.fav')||'[]')}catch(e){return[]}}
function gravarFav(){try{localStorage.setItem('treinos.fav',JSON.stringify(FAV))}catch(e){}$('#n-fav').textContent=FAV.length}
function norm(s){return (s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()}
function esc(s){return String(s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}

var toastT;
function toast(msg,tipo){var t=$('#toast');t.textContent=msg;t.className='toast on '+(tipo||'');clearTimeout(toastT);toastT=setTimeout(function(){t.className='toast'},2400)}
function progresso(p){var b=$('#barra-progresso');b.style.width=p+'%';b.style.opacity=p>=100?0:1;if(p>=100)setTimeout(function(){b.style.width=0},400)}

/* ---------- atualização forçada ---------- */
function confereVersao(){
  fetch('versao.json?t='+Date.now(),{cache:'no-store'}).then(function(r){return r.ok?r.json():null}).then(function(j){
    if(j&&j.versao&&window.VERSAO.indexOf('__')<0&&j.versao!==window.VERSAO){
      toast('Nova versão '+j.versao+' — atualizando…','ok');
      setTimeout(function(){location.reload()},1200);
    }
  }).catch(function(){});
}
setInterval(confereVersao,120000);
document.addEventListener('visibilitychange',function(){if(!document.hidden)confereVersao()});

/* ---------- carga ---------- */
progresso(15);
fetch('dados.json?v='+window.VERSAO).then(function(r){progresso(60);if(!r.ok)throw 0;return r.json()}).then(function(d){
  DADOS=d.map(function(x){x.k=norm([x.n,x.o,x.r,x.e,x.a,x.m.join(' ')].join(' '));return x});
  montarFiltros();aplicarURL();filtrar();progresso(100);abrirPeloHash();
}).catch(function(){progresso(100);$('#contagem').textContent='Não foi possível carregar os exercícios. Verifique a conexão e recarregue a página.';toast('Erro ao carregar','erro')});

function contar(campo){var c={};DADOS.forEach(function(x){c[x[campo]]=(c[x[campo]]||0)+1});return c}
function montarFiltros(){
  var regs=contar('r'),ordemReg=Object.keys(regs).sort(function(a,b){return regs[b]-regs[a]});
  var h='<button class="chip on" data-r="">Tudo</button>';
  ordemReg.forEach(function(r){h+='<button class="chip" data-r="'+esc(r)+'">'+esc(r)+' <small>'+regs[r]+'</small></button>'});
  $('#chips').innerHTML=h;
  $('#chips').addEventListener('click',function(e){var b=e.target.closest('.chip');if(!b)return;est.reg=b.getAttribute('data-r');filtrar(true)});
  [['a','#f-alvo'],['e','#f-equip']].forEach(function(p){
    var c=contar(p[0]),sel=$(p[1]);
    Object.keys(c).sort(function(a,b){return a.localeCompare(b,'pt')}).forEach(function(v){var o=document.createElement('option');o.value=v;o.textContent=v+' ('+c[v]+')';sel.appendChild(o)});
  });
  $('#f-alvo').addEventListener('change',function(){est.alvo=this.value;filtrar(true)});
  $('#f-equip').addEventListener('change',function(){est.equip=this.value;filtrar(true)});
  var qt;$('#q').addEventListener('input',function(){var v=this.value;clearTimeout(qt);qt=setTimeout(function(){est.q=v;filtrar(true)},150)});
  $('#limpar').addEventListener('click',function(){est={q:'',reg:'',alvo:'',equip:'',fav:est.fav};$('#q').value='';$('#f-alvo').value='';$('#f-equip').value='';filtrar(true);toast('Filtros limpos','ok')});
  $('#btn-fav').addEventListener('click',function(){est.fav=!est.fav;filtrar(true)});
  gravarFav();
}

function aplicarURL(){
  var p=new URLSearchParams(location.search);
  est.q=p.get('q')||'';est.reg=p.get('regiao')||'';est.alvo=p.get('musculo')||'';est.equip=p.get('equip')||'';
  $('#q').value=est.q;$('#f-alvo').value=est.alvo;$('#f-equip').value=est.equip;
}
function gravarURL(){
  var p=new URLSearchParams();
  if(est.q)p.set('q',est.q);if(est.reg)p.set('regiao',est.reg);if(est.alvo)p.set('musculo',est.alvo);if(est.equip)p.set('equip',est.equip);
  var s=p.toString();history.replaceState(null,'',location.pathname+(s?'?'+s:'')+location.hash);
}

function filtrar(gravar){
  var termos=norm(est.q).split(/\s+/).filter(Boolean);
  FILTRADOS=DADOS.filter(function(x){
    if(est.reg&&x.r!==est.reg)return false;
    if(est.alvo&&x.a!==est.alvo)return false;
    if(est.equip&&x.e!==est.equip)return false;
    if(est.fav&&FAV.indexOf(x.i)<0)return false;
    for(var i=0;i<termos.length;i++)if(x.k.indexOf(termos[i])<0)return false;
    return true;
  });
  if(termos.length){var t0=termos.join(' ');FILTRADOS.sort(function(a,b){return (norm(b.n).indexOf(t0)===0)-(norm(a.n).indexOf(t0)===0)})}
  document.querySelectorAll('.chip').forEach(function(c){c.classList.toggle('on',c.getAttribute('data-r')===est.reg)});
  $('#btn-fav').setAttribute('aria-pressed',est.fav);$('#btn-fav').classList.toggle('on',est.fav);
  $('#limpar').hidden=!(est.q||est.reg||est.alvo||est.equip);
  var n=FILTRADOS.length;
  $('#contagem').textContent=n?(n===1?'1 exercício':n.toLocaleString('pt-BR')+' exercícios')+(est.fav?' favoritos':''):(est.fav&&!FAV.length?'Você ainda não favoritou nenhum exercício. Abra um e toque em ☆ Favoritar.':'Nenhum exercício encontrado. Tente outro nome ou limpe os filtros.');
  $('#grade').innerHTML='';MOSTRADOS=0;mais();
  if(gravar)gravarURL();
}

function cartao(x){
  var fav=FAV.indexOf(x.i)>=0;
  return '<a class="card" href="e/'+x.s+'.html" data-id="'+x.i+'">'+
    '<span class="thumb"><img src="midia/img/'+x.i+'.jpg" alt="" loading="lazy" width="180" height="180">'+(fav?'<i class="estrela">★</i>':'')+'</span>'+
    '<span class="c-txt"><strong>'+esc(x.n)+'</strong><span class="c-meta">'+esc(x.a)+' · '+esc(x.e)+'</span></span></a>';
}
function mais(){
  if(MOSTRADOS>=FILTRADOS.length)return;
  var h='',fim=Math.min(MOSTRADOS+LOTE,FILTRADOS.length);
  for(var i=MOSTRADOS;i<fim;i++)h+=cartao(FILTRADOS[i]);
  $('#grade').insertAdjacentHTML('beforeend',h);MOSTRADOS=fim;
}
if('IntersectionObserver' in window){new IntersectionObserver(function(e){if(e[0].isIntersecting)mais()},{rootMargin:'600px'}).observe($('#fim'))}
else window.addEventListener('scroll',function(){if(innerHeight+scrollY>document.body.offsetHeight-800)mais()});

$('#grade').addEventListener('click',function(e){
  var c=e.target.closest('.card');if(!c||e.ctrlKey||e.metaKey||e.shiftKey)return;
  e.preventDefault();abrir(c.getAttribute('data-id'),true);
});

/* ---------- ficha ---------- */
var ATUAL=null,dlg=$('#ficha');
function porId(id){for(var i=0;i<DADOS.length;i++)if(DADOS[i].i===id)return DADOS[i];return null}
function abrir(id,push){
  var x=porId(id);if(!x)return;ATUAL=x;
  $('#m-gif').src='midia/gif/'+x.i+'.gif';$('#m-gif').alt='Animação: '+x.n;
  $('#m-nome').textContent=x.n;$('#m-orig').textContent=x.o;$('#m-reg').textContent=x.r;
  $('#m-alvo').textContent=x.a;$('#m-equip').textContent=x.e;$('#m-sec').textContent=x.m.join(', ')||'—';
  $('#m-passos').innerHTML=x.p.map(function(p){return '<li>'+esc(p)+'</li>'}).join('');
  $('#m-link').href='e/'+x.s+'.html';
  botaoFav();
  if(!dlg.open){dlg.showModal?dlg.showModal():dlg.setAttribute('open','')}
  dlg.querySelector('.modal-in').scrollTop=0;
  if(push)history.pushState(null,'',location.pathname+location.search+'#'+x.i);
  document.title=x.n+' — Treinos Alequizão';
}
function fechar(){if(dlg.open)dlg.close();}
dlg.addEventListener('close',function(){ATUAL=null;document.title='Exercícios de academia em português — 1.324 exercícios com animação | Alequizão';if(location.hash)history.pushState(null,'',location.pathname+location.search)});
$('#m-fechar').addEventListener('click',fechar);
dlg.addEventListener('click',function(e){if(e.target===dlg)fechar()});
function abrirPeloHash(){var h=location.hash.slice(1);if(/^\d{4}$/.test(h))abrir(h,false);else fechar()}
window.addEventListener('popstate',abrirPeloHash);

function botaoFav(){var on=ATUAL&&FAV.indexOf(ATUAL.i)>=0;var b=$('#m-fav');b.textContent=on?'★ Favorito':'☆ Favoritar';b.classList.toggle('on',on)}
$('#m-fav').addEventListener('click',function(){
  if(!ATUAL)return;var k=FAV.indexOf(ATUAL.i);
  if(k>=0){FAV.splice(k,1);toast('Removido dos favoritos')}else{FAV.push(ATUAL.i);toast('★ Adicionado aos favoritos','ok')}
  gravarFav();botaoFav();
  var c=document.querySelector('.card[data-id="'+ATUAL.i+'"]');if(c)c.outerHTML=cartao(ATUAL);
});
$('#m-comp').addEventListener('click',function(){
  if(!ATUAL)return;var url=location.origin+location.pathname.replace(/[^/]*$/,'')+'e/'+ATUAL.s+'.html';
  if(navigator.share){navigator.share({title:ATUAL.n,text:ATUAL.n+' — passo a passo',url:url}).catch(function(){})}
  else if(navigator.clipboard){navigator.clipboard.writeText(url).then(function(){toast('✓ Link copiado','ok')},function(){toast('Não foi possível copiar','erro')})}
});
})();
