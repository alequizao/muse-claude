<?php
session_start(); require dirname(__DIR__) . '/db.php';
$pdo = db(); $page = $_GET['page'] ?? 'dashboard'; $msg='';
// Primeiro acesso: cria admin a partir de variáveis de ambiente da VPS (nunca do Git).
if ((int)$pdo->query("SELECT COUNT(*) FROM admins")->fetchColumn() === 0) {
  $u = getenv('CATALOGO_ADMIN_USER'); $p = getenv('CATALOGO_ADMIN_PASS');
  if ($u && $p) $pdo->prepare("INSERT INTO admins(username,password_hash) VALUES(?,?)")->execute([$u,password_hash($p,PASSWORD_DEFAULT)]);
}
if (isset($_GET['logout'])) { session_destroy(); header('Location: ./'); exit; }
if ($_SERVER['REQUEST_METHOD']==='POST' && ($_POST['action']??'')==='login') {
  $st=$pdo->prepare("SELECT * FROM admins WHERE username=?"); $st->execute([$_POST['username']??'']); $a=$st->fetch();
  if ($a && password_verify($_POST['password']??'', $a['password_hash'])) { $_SESSION['admin']=$a['username']; header('Location: ./'); exit; }
  $msg='Usuário ou senha inválidos.';
}
if (empty($_SESSION['admin'])) { ?>
<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no"><title>Admin · Catálogo Alequizão</title><link rel="stylesheet" href="../assets/admin.css?v=1.3.0"></head>
<body><main class="login"><section class="panel"><h1>Catálogo Alequizão</h1><p>Painel administrativo</p>
<?php if($msg):?><p style="color:#b91c1c"><?=e($msg)?></p><?php endif;?>
<form method="post"><input type="hidden" name="action" value="login">
<div class="field"><label>Usuário</label><input name="username" required autocomplete="username"></div><br>
<div class="field"><label>Senha</label><input type="password" name="password" required autocomplete="current-password"></div><br>
<button class="btn green" style="width:100%;margin:0">Entrar</button></form></section></main></body></html>
<?php exit; }

if ($_SERVER['REQUEST_METHOD']==='POST') {
  $act=$_POST['action']??'';
  if ($act==='save_product') {
    $vals=[$_POST['category_id']?:null,$_POST['sku']?:null,$_POST['name'],$_POST['description'],$_POST['size']?:null,$_POST['unit']?:'un',
      str_replace(',','.',$_POST['price']),($_POST['discount_price']!==''?str_replace(',','.',$_POST['discount_price']):null),
      ($_POST['stock']!==''?(int)$_POST['stock']:null),isset($_POST['featured'])?1:0,isset($_POST['active'])?1:0,(int)($_POST['sort_order']??0)];
    if (!empty($_POST['id'])) { $vals[]=(int)$_POST['id'];
      $pdo->prepare("UPDATE products SET category_id=?,sku=?,name=?,description=?,size=?,unit=?,price=?,discount_price=?,stock=?,featured=?,active=?,sort_order=? WHERE id=?")->execute($vals);
      $pid=(int)$_POST['id'];
    } else {
      $pdo->prepare("INSERT INTO products(category_id,sku,name,description,size,unit,price,discount_price,stock,featured,active,sort_order) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)")->execute($vals);
      $pid=(int)$pdo->lastInsertId();
    }
    if (!empty($_FILES['images']['name'][0])) {
      $dir=dirname(__DIR__).'/uploads'; if(!is_dir($dir)) mkdir($dir,0775,true);
      foreach($_FILES['images']['tmp_name'] as $i=>$tmp){
        if(!is_uploaded_file($tmp)) continue;
        $ext=strtolower(pathinfo($_FILES['images']['name'][$i],PATHINFO_EXTENSION));
        if(!in_array($ext,['jpg','jpeg','png','webp','gif'])) continue;
        $name='p'.$pid.'-'.bin2hex(random_bytes(6)).'.'.$ext;
        if(move_uploaded_file($tmp,$dir.'/'.$name))
          $pdo->prepare("INSERT INTO product_images(product_id,path,sort_order) VALUES(?,?,?)")->execute([$pid,'uploads/'.$name,$i]);
      }
    }
    header('Location: ?page=products&ok=1'); exit;
  }
  if ($act==='delete_product') { $pdo->prepare("DELETE FROM products WHERE id=?")->execute([(int)$_POST['id']]); header('Location: ?page=products'); exit; }
  if ($act==='save_category') {
    if(!empty($_POST['id'])) $pdo->prepare("UPDATE categories SET name=?,sort_order=?,active=? WHERE id=?")->execute([$_POST['name'],(int)$_POST['sort_order'],isset($_POST['active'])?1:0,(int)$_POST['id']]);
    else $pdo->prepare("INSERT INTO categories(name,sort_order,active) VALUES(?,?,?)")->execute([$_POST['name'],(int)$_POST['sort_order'],isset($_POST['active'])?1:0]);
    header('Location: ?page=categories'); exit;
  }
  if ($act==='save_settings') {
    foreach(['store_name','tagline','whatsapp'] as $k)
      $pdo->prepare("INSERT INTO settings(k,v) VALUES(?,?) ON DUPLICATE KEY UPDATE v=VALUES(v)")->execute([$k,trim($_POST[$k]??'')]);
    header('Location: ?page=settings&ok=1'); exit;
  }
  if ($act==='save_delivery') {
    foreach(['delivery_min_fee','free_shipping_min'] as $k)
      $pdo->prepare("INSERT INTO settings(k,v) VALUES(?,?) ON DUPLICATE KEY UPDATE v=VALUES(v)")->execute([$k,str_replace(',','.',trim($_POST[$k]??'0'))]);
    $pdo->prepare("INSERT INTO settings(k,v) VALUES('delivery_enabled',?) ON DUPLICATE KEY UPDATE v=VALUES(v)")->execute([isset($_POST['delivery_enabled'])?'1':'0']);
    if(($_POST['apply_all_fee']??'')!=='')
      $pdo->prepare("UPDATE neighborhoods SET fee=?")->execute([str_replace(',','.',$_POST['apply_all_fee'])]);
    header('Location: ?page=delivery&ok=1'); exit;
  }
  if ($act==='save_neighborhood') {
    if(!empty($_POST['id'])) $pdo->prepare("UPDATE neighborhoods SET name=?,fee=?,active=? WHERE id=?")
      ->execute([trim($_POST['name']),str_replace(',','.',$_POST['fee']),isset($_POST['active'])?1:0,(int)$_POST['id']]);
    else $pdo->prepare("INSERT INTO neighborhoods(name,fee,active) VALUES(?,?,?)")
      ->execute([trim($_POST['name']),str_replace(',','.',$_POST['fee']),isset($_POST['active'])?1:0]);
    header('Location: ?page=delivery'); exit;
  }
  if ($act==='delete_neighborhood') { $pdo->prepare("DELETE FROM neighborhoods WHERE id=?")->execute([(int)$_POST['id']]); header('Location: ?page=delivery'); exit; }
  if ($act==='save_coupon') {
    $vals=[strtoupper(trim($_POST['code'])),$_POST['type'],str_replace(',','.',$_POST['value']),
      str_replace(',','.',$_POST['min_subtotal']?:'0'),
      ($_POST['starts_at']?:null),($_POST['expires_at']?:null),
      ($_POST['max_uses']!==''?(int)$_POST['max_uses']:null),isset($_POST['active'])?1:0];
    if(!empty($_POST['id'])){$vals[]=(int)$_POST['id'];
      $pdo->prepare("UPDATE coupons SET code=?,type=?,value=?,min_subtotal=?,starts_at=?,expires_at=?,max_uses=?,active=? WHERE id=?")->execute($vals);}
    else $pdo->prepare("INSERT INTO coupons(code,type,value,min_subtotal,starts_at,expires_at,max_uses,active) VALUES(?,?,?,?,?,?,?,?)")->execute($vals);
    header('Location: ?page=coupons'); exit;
  }
  if ($act==='delete_coupon') { $pdo->prepare("DELETE FROM coupons WHERE id=?")->execute([(int)$_POST['id']]); header('Location: ?page=coupons'); exit; }
  if ($act==='order_status') { $pdo->prepare("UPDATE orders SET status=? WHERE id=?")->execute([$_POST['status'],(int)$_POST['id']]); header('Location: ?page=orders'); exit; }
}
if (isset($_GET['ajax'])) {
  header('Content-Type: application/json; charset=utf-8');
  $q=function($sql)use($pdo){try{return $pdo->query($sql)->fetchColumn();}catch(Throwable $e){return 0;}};
  $state=[
    'products'=>(int)$q("SELECT COUNT(*) FROM products"),
    'products_updated'=>$q("SELECT MAX(updated_at) FROM products"),
    'categories'=>(int)$q("SELECT COUNT(*) FROM categories"),
    'orders'=>(int)$q("SELECT COUNT(*) FROM orders"),
    'orders_new'=>(int)$q("SELECT COUNT(*) FROM orders WHERE status='novo'"),
    'coupons'=>(int)$q("SELECT COUNT(*) FROM coupons"),
    'coupons_used'=>(int)$q("SELECT COALESCE(SUM(used_count),0) FROM coupons"),
    'neighborhoods'=>(int)$q("SELECT COUNT(*) FROM neighborhoods"),
    'settings'=>$q("SELECT GROUP_CONCAT(CONCAT(k,'=',v) ORDER BY k SEPARATOR '|') FROM settings"),
  ];
  echo json_encode(['hash'=>md5(json_encode($state)),'state'=>$state]); exit;
}
$settings=[]; foreach($pdo->query("SELECT k,v FROM settings") as $r)$settings[$r['k']]=$r['v'];
$categories=$pdo->query("SELECT * FROM categories ORDER BY sort_order,name")->fetchAll();
$products=$pdo->query("SELECT p.*,c.name category_name,(SELECT path FROM product_images WHERE product_id=p.id ORDER BY sort_order,id LIMIT 1) image FROM products p LEFT JOIN categories c ON c.id=p.category_id ORDER BY p.sort_order,p.id DESC")->fetchAll();
$orders=$pdo->query("SELECT * FROM orders ORDER BY id DESC LIMIT 100")->fetchAll();
$neighborhoods=[]; try{$neighborhoods=$pdo->query("SELECT * FROM neighborhoods ORDER BY name")->fetchAll();}catch(Throwable $e){}
$coupons=[]; try{$coupons=$pdo->query("SELECT * FROM coupons ORDER BY id DESC")->fetchAll();}catch(Throwable $e){}
$edit=null; if($page==='product' && !empty($_GET['id'])){ $st=$pdo->prepare("SELECT * FROM products WHERE id=?");$st->execute([(int)$_GET['id']]);$edit=$st->fetch(); }
function nav($p,$label,$page){ echo '<a class="'.($page===$p?'on':'').'" href="?page='.$p.'">'.$label.'</a>'; }
?>
<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>Admin · Catálogo Alequizão</title><link rel="stylesheet" href="../assets/admin.css?v=1.3.0"></head><body>
<div class="layout"><aside class="side"><div class="logo">Catálogo Alequizão</div><p class="sub">Painel administrativo</p>
<nav class="nav"><?php nav('dashboard','Visão geral',$page);nav('products','Produtos',$page);nav('product','Novo produto',$page);nav('categories','Categorias',$page);nav('orders','Pedidos',$page);nav('delivery','Entrega / Bairros',$page);nav('coupons','Cupons',$page);nav('settings','Configurações',$page);?>
<a href="../" target="_blank">Ver catálogo</a><a href="?logout=1">Sair</a></nav></aside>
<main class="main">
<?php if($page==='dashboard'): ?>
<div class="head"><div><h1>Visão geral</h1><p>Resumo da loja, no estilo painel de cardápio digital.</p></div><a class="btn" href="?page=product">+ Novo produto</a></div>
<section class="cards">
<div class="stat"><small>Produtos ativos</small><b><?=count(array_filter($products,fn($p)=>$p['active']))?></b></div>
<div class="stat"><small>Categorias</small><b><?=count($categories)?></b></div>
<div class="stat"><small>Pedidos</small><b><?=count($orders)?></b></div>
<div class="stat"><small>Pedidos novos</small><b><?=count(array_filter($orders,fn($o)=>$o['status']==='novo'))?></b></div></section>
<section class="panel"><h2>Pedidos recentes</h2><table><tr><th>#</th><th>Cliente</th><th>Total</th><th>Status</th><th>Data</th></tr>
<?php foreach(array_slice($orders,0,8) as $o):?><tr><td><?=$o['id']?></td><td><?=e($o['customer_name'])?></td><td><?=money_br($o['total'])?></td><td><span class="pill"><?=e($o['status'])?></span></td><td><?=e($o['created_at'])?></td></tr><?php endforeach;?></table></section>

<?php elseif($page==='products'): ?>
<div class="head"><div><h1>Produtos</h1><p>Nome, fotos, tamanho, unidade, preço e desconto.</p></div><a class="btn" href="?page=product">+ Novo produto</a></div>
<section class="panel"><table><tr><th></th><th>Produto</th><th>Categoria</th><th>Tamanho</th><th>Preço</th><th>Estoque</th><th>Status</th><th></th></tr>
<?php foreach($products as $p):?><tr><td><img class="thumb" src="../<?=e($p['image']?:'assets/placeholder.svg')?>"></td>
<td><b><?=e($p['name'])?></b><br><small><?=e($p['sku'])?></small></td><td><?=e($p['category_name'])?></td><td><?=e($p['size'])?> <?=e($p['unit'])?></td>
<td><?php if($p['discount_price']>0):?><s><?=money_br($p['price'])?></s><br><b><?=money_br($p['discount_price'])?></b><?php else:?><b><?=money_br($p['price'])?></b><?php endif;?></td>
<td><?=e($p['stock']??'—')?></td><td><span class="pill <?=$p['active']?'':'off'?>"><?=$p['active']?'Ativo':'Inativo'?></span></td>
<td><a href="?page=product&id=<?=$p['id']?>"><b>Editar</b></a></td></tr><?php endforeach;?></table></section>

<?php elseif($page==='product'): ?>
<div class="head"><div><h1><?=$edit?'Editar':'Novo'?> produto</h1><p>Várias imagens viram o carrossel stories no celular.</p></div></div>
<section class="panel"><form class="grid" method="post" enctype="multipart/form-data"><input type="hidden" name="action" value="save_product"><input type="hidden" name="id" value="<?=e($edit['id']??'')?>">
<div class="field full"><label>Nome*</label><input name="name" required value="<?=e($edit['name']??'')?>"></div>
<div class="field"><label>Categoria</label><select name="category_id"><option value="">Sem categoria</option>
<?php foreach($categories as $c):?><option value="<?=$c['id']?>" <?=($edit['category_id']??'')==$c['id']?'selected':''?>><?=e($c['name'])?></option><?php endforeach;?></select></div>
<div class="field"><label>SKU / código</label><input name="sku" value="<?=e($edit['sku']??'')?>"></div>
<div class="field full"><label>Descrição</label><textarea name="description" rows="4"><?=e($edit['description']??'')?></textarea></div>
<div class="field"><label>Tamanho</label><input name="size" placeholder="Ex.: 500ml, G, 30x40cm" value="<?=e($edit['size']??'')?>"></div>
<div class="field"><label>Unidade de medida</label><select name="unit"><?php foreach(['un','kg','g','L','ml','m','m²','cx','pct','par'] as $u):?><option <?=($edit['unit']??'un')===$u?'selected':''?>><?=$u?></option><?php endforeach;?></select></div>
<div class="field"><label>Preço (R$)*</label><input name="price" required inputmode="decimal" value="<?=e($edit['price']??'')?>"></div>
<div class="field"><label>Preço com desconto (R$)</label><input name="discount_price" inputmode="decimal" value="<?=e($edit['discount_price']??'')?>"></div>
<div class="field"><label>Estoque (vazio = ilimitado)</label><input name="stock" type="number" min="0" value="<?=e($edit['stock']??'')?>"></div>
<div class="field"><label>Ordem</label><input name="sort_order" type="number" value="<?=e($edit['sort_order']??0)?>"></div>
<div class="field full"><label>Imagens (pode selecionar várias)</label><input type="file" name="images[]" accept="image/*" multiple></div>
<label><input type="checkbox" name="featured" <?=$edit&&$edit['featured']?'checked':''?>> Destaque</label>
<label><input type="checkbox" name="active" <?=!$edit||$edit['active']?'checked':''?>> Ativo no catálogo</label>
<button class="btn green full" style="margin:0">Salvar produto</button></form>
<?php if($edit):?><form method="post" onsubmit="return confirm('Excluir este produto?')" style="margin-top:14px"><input type="hidden" name="action" value="delete_product"><input type="hidden" name="id" value="<?=$edit['id']?>"><button class="btn light">Excluir produto</button></form><?php endif;?>
</section>

<?php elseif($page==='categories'): ?>
<div class="head"><div><h1>Categorias</h1><p>Organize o catálogo como no painel de cardápio.</p></div></div>
<section class="panel"><h2>Nova categoria</h2><form class="grid" method="post"><input type="hidden" name="action" value="save_category">
<div class="field"><label>Nome</label><input name="name" required></div><div class="field"><label>Ordem</label><input name="sort_order" type="number" value="0"></div>
<label><input type="checkbox" name="active" checked> Ativa</label><button class="btn green">Salvar</button></form></section>
<section class="panel"><table><tr><th>Nome</th><th>Ordem</th><th>Status</th></tr>
<?php foreach($categories as $c):?><tr><td><b><?=e($c['name'])?></b></td><td><?=$c['sort_order']?></td><td><span class="pill <?=$c['active']?'':'off'?>"><?=$c['active']?'Ativa':'Inativa'?></span></td></tr><?php endforeach;?></table></section>

<?php elseif($page==='orders'): ?>
<div class="head"><div><h1>Pedidos</h1><p>Pedidos registrados antes de abrir o WhatsApp.</p></div></div>
<section class="panel"><table><tr><th>#</th><th>Cliente</th><th>Itens</th><th>Total</th><th>Status</th><th></th></tr>
<?php foreach($orders as $o): $items=json_decode($o['items_json'],true)?:[];?><tr><td><?=$o['id']?></td><td><b><?=e($o['customer_name'])?></b><br><small><?=e($o['delivery'])?> · <?=e($o['payment'])?></small></td>
<td><?php foreach($items as $i) echo e($i['qty'].'x '.$i['name']).'<br>';?></td><td><b><?=money_br($o['total'])?></b></td><td><span class="pill"><?=e($o['status'])?></span></td>
<td><form method="post"><input type="hidden" name="action" value="order_status"><input type="hidden" name="id" value="<?=$o['id']?>">
<select name="status"><?php foreach(['novo','confirmado','preparando','entregue','cancelado'] as $s):?><option <?=$o['status']===$s?'selected':''?>><?=$s?></option><?php endforeach;?></select>
<button class="btn light">OK</button></form></td></tr><?php endforeach;?></table></section>

<?php elseif($page==='delivery'): ?>
<div class="head"><div><h1>Entrega / Bairros</h1><p>Maceió/AL · taxa mínima, frete grátis e taxa por bairro — tudo editável aqui.</p></div></div>
<section class="panel"><h2>Regra geral do frete</h2>
<form class="grid" method="post"><input type="hidden" name="action" value="save_delivery">
<div class="field"><label>Taxa mínima de entrega (R$)</label><input name="delivery_min_fee" inputmode="decimal" value="<?=e($settings['delivery_min_fee']??'10.00')?>"></div>
<div class="field"><label>Frete grátis em compras acima de (R$)</label><input name="free_shipping_min" inputmode="decimal" value="<?=e($settings['free_shipping_min']??'100.00')?>"></div>
<div class="field"><label>Aplicar esta taxa a TODOS os bairros (opcional)</label><input name="apply_all_fee" inputmode="decimal" placeholder="Ex.: 10,00"></div>
<label><input type="checkbox" name="delivery_enabled" <?=($settings['delivery_enabled']??'1')==='1'?'checked':''?>> Entrega ativa</label>
<button class="btn green">Salvar regra do frete</button></form>
<p style="color:#6b7280">Como funciona: cobra a taxa do bairro, nunca abaixo da taxa mínima. Passou do valor de frete grátis, o frete zera. Retirada nunca cobra.</p></section>
<section class="panel"><h2>Novo bairro</h2>
<form class="grid" method="post"><input type="hidden" name="action" value="save_neighborhood">
<div class="field"><label>Nome do bairro</label><input name="name" required></div>
<div class="field"><label>Taxa (R$)</label><input name="fee" inputmode="decimal" value="10,00"></div>
<label><input type="checkbox" name="active" checked> Ativo</label><button class="btn green">Cadastrar bairro</button></form></section>
<section class="panel"><h2>Bairros cadastrados (<?=count($neighborhoods)?>)</h2>
<table><tr><th>Bairro</th><th>Taxa (R$)</th><th>Ativo</th><th></th><th></th></tr>
<?php foreach($neighborhoods as $n):?><tr><form method="post"><input type="hidden" name="action" value="save_neighborhood"><input type="hidden" name="id" value="<?=$n['id']?>">
<td><input name="name" value="<?=e($n['name'])?>" style="border:1px solid #e5e7eb;border-radius:10px;padding:9px"></td>
<td><input name="fee" inputmode="decimal" value="<?=e(number_format($n['fee'],2,',','.'))?>" style="width:110px;border:1px solid #e5e7eb;border-radius:10px;padding:9px"></td>
<td><input type="checkbox" name="active" <?=$n['active']?'checked':''?>></td>
<td><button class="btn light">Salvar</button></td></form>
<td><form method="post" onsubmit="return confirm('Excluir este bairro?')"><input type="hidden" name="action" value="delete_neighborhood"><input type="hidden" name="id" value="<?=$n['id']?>"><button class="btn light">Excluir</button></form></td></tr><?php endforeach;?>
</table></section>

<?php elseif($page==='coupons'): ?>
<div class="head"><div><h1>Cupons de desconto</h1><p>Cadastre cupom com prazo, limite de usos e valor mínimo.</p></div></div>
<section class="panel"><h2>Novo cupom</h2>
<form class="grid" method="post"><input type="hidden" name="action" value="save_coupon">
<div class="field"><label>Código*</label><input name="code" required placeholder="BEMVINDO10" style="text-transform:uppercase"></div>
<div class="field"><label>Tipo</label><select name="type"><option value="percent">Porcentagem (%)</option><option value="fixed">Valor fixo (R$)</option></select></div>
<div class="field"><label>Valor do desconto*</label><input name="value" required inputmode="decimal" placeholder="10"></div>
<div class="field"><label>Compra mínima (R$)</label><input name="min_subtotal" inputmode="decimal" value="0"></div>
<div class="field"><label>Começa em</label><input type="datetime-local" name="starts_at"></div>
<div class="field"><label>Vence em (prazo)</label><input type="datetime-local" name="expires_at"></div>
<div class="field"><label>Quantidade máxima de usos (vazio = ilimitado)</label><input type="number" name="max_uses" min="1" placeholder="Ex.: 50"></div>
<label><input type="checkbox" name="active" checked> Ativo</label>
<button class="btn green">Cadastrar cupom</button></form></section>
<section class="panel"><h2>Cupons cadastrados (<?=count($coupons)?>)</h2>
<table><tr><th>Código</th><th>Desconto</th><th>Mínimo</th><th>Prazo</th><th>Usos</th><th>Status</th><th></th></tr>
<?php foreach($coupons as $c): $expired=$c['expires_at']&&strtotime($c['expires_at'])<time(); $out=$c['max_uses']!==null&&(int)$c['used_count']>=(int)$c['max_uses'];?>
<tr><td><b><?=e($c['code'])?></b></td><td><?=$c['type']==='percent'?e($c['value']).'%':money_br($c['value'])?></td>
<td><?=money_br($c['min_subtotal'])?></td><td><?=e($c['expires_at']?date('d/m/Y H:i',strtotime($c['expires_at'])):'sem prazo')?></td>
<td><?=$c['used_count']?> / <?=e($c['max_uses']??'∞')?></td>
<td><span class="pill <?=($c['active']&&!$expired&&!$out)?'':'off'?>"><?=!$c['active']?'Inativo':($expired?'Vencido':($out?'Esgotado':'Ativo'))?></span></td>
<td><form method="post" onsubmit="return confirm('Excluir este cupom?')"><input type="hidden" name="action" value="delete_coupon"><input type="hidden" name="id" value="<?=$c['id']?>"><button class="btn light">Excluir</button></form></td></tr>
<?php endforeach;?></table></section>

<?php elseif($page==='settings'): ?>
<div class="head"><div><h1>Configurações</h1><p>Loja e WhatsApp de finalização.</p></div></div>
<section class="panel"><form class="grid" method="post"><input type="hidden" name="action" value="save_settings">
<div class="field"><label>Nome da loja</label><input name="store_name" value="<?=e($settings['store_name']??'')?>"></div>
<div class="field"><label>WhatsApp (só números, com DDI)</label><input name="whatsapp" value="<?=e($settings['whatsapp']??'5582988717072')?>"></div>
<div class="field full"><label>Frase do topo</label><input name="tagline" value="<?=e($settings['tagline']??'')?>"></div>
<button class="btn green">Salvar configurações</button></form></section>
<?php endif; ?>
</main></div>
<div id="liveBar" style="display:none;position:fixed;left:50%;transform:translateX(-50%);bottom:18px;background:#111;color:#fff;padding:13px 18px;border-radius:99px;z-index:99;font-weight:800;cursor:pointer" onclick="location.reload()">Atualização disponível — tocar para recarregar</div>
<script>
let liveHash='';
async function liveCheck(){ if(document.hidden) return;
 try{ const r=await fetch('?ajax=ping',{cache:'no-store'}); const d=await r.json();
  if(!liveHash){liveHash=d.hash;return;}
  if(d.hash!==liveHash){
    const el=document.activeElement, typing=el&&['INPUT','TEXTAREA','SELECT'].includes(el.tagName);
    if(typing){document.querySelector('#liveBar').style.display='block';}
    else location.reload();
  }
 }catch(e){}
}
setInterval(liveCheck,8000); liveCheck();
document.addEventListener('visibilitychange',()=>{if(!document.hidden)liveCheck();});
</script></body></html>
