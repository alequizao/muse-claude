const $=s=>document.querySelector(s), money=v=>Number(v||0).toLocaleString('pt-BR',{style:'currency',currency:'BRL'});
let DATA=window.DEMO||{settings:{store_name:'Catálogo Alequizão',whatsapp:'5582988717072',tagline:'Produtos selecionados, peça pelo WhatsApp'},categories:[],products:[]};
let coupon=null, cat='all', cart=JSON.parse(localStorage.getItem('catalogoalex_cart')||'{}'), view={p:null,i:0,timer:null};
const finalPrice=p=>Number(p.discount_price)>0?Number(p.discount_price):Number(p.price);
let lastSig='';
async function load(silent){ if(!window.DEMO){ try{ const r=await fetch('api.php?action=catalog',{cache:'no-store'}); const d=await r.json();
  const sig=JSON.stringify(d);
  if(silent && sig===lastSig) return;
  const changed=silent && lastSig && sig!==lastSig;
  DATA=d; lastSig=sig; render();
  if(document.querySelector('#cartBg').classList.contains('open')) renderCart();
  if(changed) toast('Catálogo atualizado');
  return;
 }catch(e){} } render(); }
if(!window.DEMO){ setInterval(()=>{ if(!document.hidden) load(true); },8000);
 document.addEventListener('visibilitychange',()=>{ if(!document.hidden) load(true); }); }
function saveCart(){localStorage.setItem('catalogoalex_cart',JSON.stringify(cart));renderCartBar()}
function toast(m){const t=$('#toast');t.textContent=m;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),2200)}
function render(){
 $('#storeName').textContent=DATA.settings.store_name||'Catálogo Alequizão'; $('#tagline').textContent=DATA.settings.tagline||'';
 const cats=[{id:'all',name:'Todos'},...(DATA.categories||[])];
 $('#chips').innerHTML=cats.map(c=>`<button class="chip ${String(cat)===String(c.id)?'on':''}" onclick="setCat('${c.id}')">${c.name}</button>`).join('');
 const q=($('#q').value||'').toLowerCase();
 let list=(DATA.products||[]).filter(p=>(cat==='all'||String(p.category_id)===String(cat)) && (p.name+' '+p.description).toLowerCase().includes(q));
 $('#count').textContent=list.length+' produto(s)';
 $('#grid').innerHTML=list.length?list.map(card).join(''):'<div class="empty">Nenhum produto encontrado.</div>';
 renderCartBar();
}
function card(p){const imgs=p.images?.length?p.images:['assets/placeholder.svg'];const off=Number(p.discount_price)>0?Math.round((1-p.discount_price/p.price)*100):0;
 return `<article class="card"><div class="ph" onclick="openViewer(${p.id})"><img loading="lazy" src="${imgs[0]}" alt="">${off?`<span class="off">-${off}%</span>`:''}${imgs.length>1?`<span class="dots">${imgs.map((_,i)=>`<i class="${i?'':'on'}"></i>`).join('')}</span>`:''}</div>
 <div class="body"><span class="cat">${p.category_name||''}</span><h3>${p.name}</h3><div class="desc">${p.description||''}</div>
 <div class="meta">${p.size?`Tamanho: ${p.size} · `:''}${p.unit||'un'}${p.stock!==null&&p.stock!==undefined?` · Estoque: ${p.stock}`:''}</div>
 <div class="price">${off?`<span class="old">${money(p.price)}</span>`:''}<span class="now">${money(finalPrice(p))}</span> <span class="unit">/${p.unit||'un'}</span></div>
 <button class="add" ${Number(p.stock)===0?'disabled':''} onclick="addCart(${p.id})">${Number(p.stock)===0?'Esgotado':'Adicionar ao carrinho'}</button></div></article>`}
function setCat(c){cat=c;render()}
function addCart(id){cart[id]=(cart[id]||0)+1;saveCart();toast('Adicionado ao carrinho')}
function cartItems(){return Object.entries(cart).map(([id,q])=>({p:DATA.products.find(x=>String(x.id)===String(id)),q})).filter(x=>x.p&&x.q>0)}
function cartTotal(){return cartItems().reduce((s,x)=>s+finalPrice(x.p)*x.q,0)}
function renderCartBar(){const n=cartItems().reduce((s,x)=>s+x.q,0);$('#cartBadge').textContent=n;$('#barTotal').textContent=money(cartTotal());$('#barCount').textContent=n?`${n} item(ns) no carrinho`:'Carrinho vazio'}
function openCart(){renderCart();$('#cartBg').classList.add('open')}
function closeCart(){$('#cartBg').classList.remove('open')}
function changeQty(id,d){cart[id]=(cart[id]||0)+d;if(cart[id]<=0)delete cart[id];saveCart();renderCart()}
async function applyCoupon(){const code=document.querySelector('#couponInput').value.trim().toUpperCase();const msg=document.querySelector('#couponMsg');
 if(!code){coupon=null;msg.textContent='';renderCart();return}
 try{const r=await fetch(`api.php?action=coupon&code=${encodeURIComponent(code)}&subtotal=${cartTotal()}`,{cache:'no-store'});const d=await r.json();
  if(d.ok){coupon=d;msg.style.color='#0b6b3a';msg.textContent=`Cupom ${d.code} aplicado: -${money(d.discount)}`}
  else{coupon=null;msg.style.color='#b91c1c';msg.textContent=d.error||'Cupom inválido.'}
 }catch(e){coupon=null;msg.textContent='Não consegui validar o cupom agora.'}
 renderCart();}
function shipInfo(){const sub=cartTotal(),discount=coupon?Math.min(coupon.discount,sub):0,sel=document.querySelector('#deliverySel'),hood=document.querySelector('#hoodSel');
 const minFee=Number(DATA.settings.delivery_min_fee??10),freeMin=Number(DATA.settings.free_shipping_min??100);
 if(!sel||sel.value!=='Entrega')return{sub,discount,fee:0,total:sub-discount,minFee,freeMin,hood:null};
 const n=(DATA.neighborhoods||[]).find(x=>String(x.id)===String(hood?.value));
 let fee=n?Math.max(minFee,Number(n.fee)):minFee; if(freeMin>0&&(sub-discount)>freeMin)fee=0;
 return{sub,discount,fee,total:sub-discount+fee,minFee,freeMin,hood:n}}
function renderCart(){const items=cartItems();
 const hoodSel=document.querySelector('#hoodSel');
 if(hoodSel&&!hoodSel.options.length)hoodSel.innerHTML=(DATA.neighborhoods||[]).map(n=>`<option value="${n.id}">${n.name} — ${money(Math.max(Number(DATA.settings.delivery_min_fee??10),Number(n.fee)))}</option>`).join('');
 const sh=shipInfo();const hf=document.querySelector('#hoodField');if(hf)hf.style.display=document.querySelector('#deliverySel')?.value==='Entrega'?'':'none';
 const box=document.querySelector('#shipBox');
 if(box)box.innerHTML=document.querySelector('#deliverySel')?.value==='Entrega'
  ?`Subtotal: <b>${money(sh.sub)}</b>${sh.discount?`<br>Cupom ${coupon.code}: <b>-${money(sh.discount)}</b>`:''}<br>Frete${sh.hood?' ('+sh.hood.name+')':''}: <b>${sh.fee===0?'GRÁTIS':money(sh.fee)}</b>${sh.fee>0&&sh.freeMin>0?`<br><span style="color:#0b6b3a">Faltam ${money(sh.freeMin-sh.sub+0.01)} para frete grátis (acima de ${money(sh.freeMin)})</span>`:''}`
  :`Subtotal: <b>${money(sh.sub)}</b>${sh.discount?`<br>Cupom ${coupon.code}: <b>-${money(sh.discount)}</b>`:''}<br>Retirada no local: <b>sem frete</b>`;$('#cartLines').innerHTML=items.length?items.map(({p,q})=>`<div class="line"><img src="${p.images?.[0]||'assets/placeholder.svg'}"><div><b>${p.name}</b><small>${money(finalPrice(p))} / ${p.unit||'un'}${p.size?' · '+p.size:''}</small></div><div class="qty"><button onclick="changeQty(${p.id},-1)">−</button><b>${q}</b><button onclick="changeQty(${p.id},1)">+</button></div></div>`).join(''):'<p style="color:#6b7280">Seu carrinho está vazio.</p>';
 $('#cartTotal').textContent=money(shipInfo().total);}
async function checkout(ev){ev.preventDefault();const items=cartItems();if(!items.length)return toast('Carrinho vazio');
 const f=new FormData(ev.target), cust=Object.fromEntries(f.entries()); cust.coupon_code=coupon?coupon.code:'';
 const lines=items.map(({p,q})=>`• ${q}x ${p.name}${p.size?' ('+p.size+')':''} — ${money(finalPrice(p)*q)}`);
 const sh=shipInfo();
 const msg=`Olá! Quero finalizar meu pedido no ${DATA.settings.store_name||'Catálogo Alequizão'}:\n\n${lines.join('\n')}\n\nSubtotal: ${money(sh.sub)}${sh.discount?'\nCupom '+coupon.code+': -'+money(sh.discount):''}\nFrete${sh.hood?' ('+sh.hood.name+')':''}: ${sh.fee===0?'GRÁTIS':money(sh.fee)}\nTotal: ${money(sh.total)}\n\nNome: ${cust.name}\nEntrega/retirada: ${cust.delivery}${sh.hood?'\nBairro: '+sh.hood.name+' - Maceió/AL':''}\nEndereço: ${cust.address||'-'}\nPagamento: ${cust.payment}\nObservações: ${cust.notes||'-'}`;
 if(!window.DEMO){try{await fetch('api.php?action=order',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({customer:cust,items:items.map(x=>({id:x.p.id,qty:x.q})),total:sh.total})})}catch(e){}}
 window.open(`https://wa.me/${DATA.settings.whatsapp||'5582988717072'}?text=${encodeURIComponent(msg)}`,'_blank');}
function openViewer(id){view.p=DATA.products.find(p=>String(p.id)===String(id));view.i=0;$('#viewer').classList.add('open');showSlide()}
function closeViewer(){clearTimeout(view.timer);$('#viewer').classList.remove('open')}
function showSlide(){const p=view.p,imgs=p.images?.length?p.images:['assets/placeholder.svg'];clearTimeout(view.timer);
 $('#vImg').src=imgs[view.i];$('#vName').textContent=p.name;$('#vName2').textContent=p.name;$('#vCount').textContent=`${view.i+1} de ${imgs.length}`;
 $('#vDesc').textContent=p.description||'';$('#vPrice').innerHTML=`${Number(p.discount_price)>0?`<span class="old">${money(p.price)}</span>`:''}${money(finalPrice(p))} <small>/${p.unit||'un'}${p.size?' · '+p.size:''}</small>`;
 $('#bars').innerHTML=imgs.map((_,i)=>`<span class="bar ${i<view.i?'done':i===view.i?'run':''}"><i></i></span>`).join('');
 if(imgs.length>1)view.timer=setTimeout(()=>step(1),4000);}
function step(d){const n=(view.p.images?.length||1);view.i=(view.i+d+n)%n;showSlide()}
document.addEventListener('keydown',e=>{if(e.key==='Escape'){closeViewer();closeCart()}if($('#viewer').classList.contains('open')){if(e.key==='ArrowRight')step(1);if(e.key==='ArrowLeft')step(-1)}});
if('serviceWorker' in navigator && !window.DEMO){navigator.serviceWorker.register('sw.js?v=1.3.0').then(r=>setInterval(()=>r.update(),60000))}
load();
