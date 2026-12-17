<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<title>Catálogo Alequizão</title><meta name="theme-color" content="#111111"><link rel="manifest" href="manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/app.css?v=1.2.0"></head><body>
<main class="wrap">
<header class="top"><div class="avatar">A</div><div><h1 id="storeName">Catálogo Alequizão</h1><p id="tagline">Produtos selecionados</p></div>
<button class="iconbtn" onclick="openCart()" aria-label="Carrinho">🛒<span class="badge" id="cartBadge">0</span></button></header>
<label class="search">⌕<input id="q" placeholder="Buscar produto..." oninput="render()"></label>
<section class="hero"><h2>Escolha, monte o carrinho e finalize no WhatsApp.</h2><p>Catálogo rápido, fotos em tela cheia estilo stories e pedido organizado em segundos.</p><button class="cta" onclick="document.querySelector('#grid').scrollIntoView({behavior:'smooth'})">Ver produtos</button></section>
<section class="promo"><div><b>Ofertas com desconto</b><span>Preço promocional aparece direto no produto.</span></div><button onclick="openCart()">Meu carrinho</button></section>
<nav class="chips" id="chips"></nav>
<div class="sec"><h2>Produtos</h2><span id="count"></span></div>
<section class="grid" id="grid"></section>
</main>
<div class="bottom"><div><small id="barCount">Carrinho vazio</small><b id="barTotal">R$ 0,00</b></div><button onclick="openCart()">Finalizar</button></div>
<div class="sheetbg" id="cartBg" onclick="if(event.target===this)closeCart()"><section class="sheet">
<button class="x" onclick="closeCart()">×</button><h2>Seu carrinho</h2><div id="cartLines"></div>
<div class="field"><label>Cupom de desconto</label><div style="display:flex;gap:8px"><input name="coupon_code" id="couponInput" placeholder="Ex.: BEMVINDO10" style="text-transform:uppercase"><button type="button" class="add" style="width:auto;margin:0;padding:0 18px" onclick="applyCoupon()">Aplicar</button></div><small id="couponMsg" style="color:#6b7280"></small></div>
<div id="shipBox" style="background:#f0fdf4;border-radius:16px;padding:14px;margin:14px 0;font-size:14px"></div>
<div class="total"><span>Total</span><span id="cartTotal">R$ 0,00</span></div>
<form onsubmit="checkout(event)">
<div class="field"><label>Seu nome*</label><input name="name" required autocomplete="name"></div>
<div class="field"><label>Entrega ou retirada*</label><select name="delivery" id="deliverySel" onchange="renderCart()"><option>Entrega</option><option>Retirada</option></select></div>
<div class="field" id="hoodField"><label>Bairro (Maceió/AL)*</label><select name="neighborhood_id" id="hoodSel" onchange="renderCart()"></select></div>
<div class="field"><label>Endereço</label><input name="address" autocomplete="street-address" placeholder="Rua, número, bairro"></div>
<div class="field"><label>Pagamento</label><select name="payment"><option>Pix</option><option>Cartão</option><option>Dinheiro</option><option>A combinar</option></select></div>
<div class="field"><label>Observações</label><textarea name="notes" rows="2"></textarea></div>
<button class="wa">Finalizar no WhatsApp</button></form></section></div>
<div class="viewer" id="viewer"><div class="bars" id="bars"></div>
<div class="vtop"><b id="vName"></b><span id="vCount"></span><button class="vclose" onclick="closeViewer()">×</button></div>
<img class="main" id="vImg" alt=""><button class="tap l" onclick="step(-1)" aria-label="Anterior"></button><button class="tap r" onclick="step(1)" aria-label="Próxima"></button>
<div class="vfoot"><h2 id="vName2"></h2><p id="vDesc"></p><div class="row"><span class="now" id="vPrice"></span><button onclick="addCart(view.p.id)">Adicionar</button></div></div></div>
<div class="toast" id="toast"></div>
<script src="assets/app.js?v=1.2.0"></script></body></html>
