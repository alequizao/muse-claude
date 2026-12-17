<?php
require __DIR__ . '/db.php';
header('Content-Type: application/json; charset=utf-8');
$action = $_GET['action'] ?? 'catalog';
try {
  $pdo = db();
  if ($action === 'catalog') {
    $settings = [];
    foreach ($pdo->query("SELECT k,v FROM settings") as $r) $settings[$r['k']] = $r['v'];
    $categories = $pdo->query("SELECT id,name FROM categories WHERE active=1 ORDER BY sort_order,name")->fetchAll();
    $products = $pdo->query("SELECT p.*, c.name category_name FROM products p LEFT JOIN categories c ON c.id=p.category_id WHERE p.active=1 ORDER BY p.featured DESC,p.sort_order,p.id DESC")->fetchAll();
    $imgs = [];
    foreach ($pdo->query("SELECT product_id,path FROM product_images ORDER BY sort_order,id") as $r) $imgs[$r['product_id']][] = $r['path'];
    foreach ($products as &$p) {
      $p['id']=(int)$p['id']; $p['price']=(float)$p['price'];
      $p['discount_price']=$p['discount_price']===null?null:(float)$p['discount_price'];
      $p['stock']=$p['stock']===null?null:(int)$p['stock'];
      $p['images']=$imgs[$p['id']] ?? [];
    }
    $neighborhoods = [];
    try { $neighborhoods = $pdo->query("SELECT id,name,fee FROM neighborhoods WHERE active=1 ORDER BY name")->fetchAll();
      foreach($neighborhoods as &$n){$n['id']=(int)$n['id'];$n['fee']=(float)$n['fee'];}
    } catch (Throwable $e) {}
    echo json_encode(['settings'=>$settings,'categories'=>$categories,'products'=>$products,'neighborhoods'=>$neighborhoods], JSON_UNESCAPED_UNICODE);
    exit;
  }
  if ($action === 'order' && $_SERVER['REQUEST_METHOD']==='POST') {
    $in = json_decode(file_get_contents('php://input'), true) ?: [];
    $cust = $in['customer'] ?? []; $items = $in['items'] ?? [];
    // Recalcula total no servidor, nunca confia no navegador.
    $total = 0; $detail = [];
    $st = $pdo->prepare("SELECT id,name,size,unit,price,discount_price FROM products WHERE id=? AND active=1");
    foreach ($items as $it) {
      $st->execute([(int)$it['id']]); $p=$st->fetch(); if(!$p) continue;
      $qty=max(1,(int)$it['qty']); $price=$p['discount_price']>0?(float)$p['discount_price']:(float)$p['price'];
      $total += $price*$qty; $detail[]=['id'=>(int)$p['id'],'name'=>$p['name'],'size'=>$p['size'],'unit'=>$p['unit'],'qty'=>$qty,'price'=>$price];
    }
    $subtotal=$total; $fee=0; $hood='';
    if (($cust['delivery']??'')==='Entrega') {
      $cfg=[]; foreach($pdo->query("SELECT k,v FROM settings") as $r)$cfg[$r['k']]=$r['v'];
      $minFee=(float)($cfg['delivery_min_fee']??10); $freeMin=(float)($cfg['free_shipping_min']??100);
      $st=$pdo->prepare("SELECT name,fee FROM neighborhoods WHERE id=? AND active=1");
      $st->execute([(int)($cust['neighborhood_id']??0)]); $n=$st->fetch();
      if($n){$hood=$n['name'];$fee=max($minFee,(float)$n['fee']);}
      if($freeMin>0 && $subtotal>$freeMin) $fee=0;
      $total=$subtotal+$fee;
    }
    try {
      $pdo->prepare("INSERT INTO orders(customer_name,delivery,address,payment,notes,items_json,neighborhood,subtotal,delivery_fee,total) VALUES(?,?,?,?,?,?,?,?,?,?)")
        ->execute([$cust['name']??'',$cust['delivery']??'',$cust['address']??'',$cust['payment']??'',$cust['notes']??'',json_encode($detail,JSON_UNESCAPED_UNICODE),$hood,$subtotal,$fee,$total]);
    } catch (Throwable $e) {
      $pdo->prepare("INSERT INTO orders(customer_name,delivery,address,payment,notes,items_json,total) VALUES(?,?,?,?,?,?,?)")
        ->execute([$cust['name']??'',$cust['delivery']??'',$cust['address']??'',$cust['payment']??'',$cust['notes']??'',json_encode($detail,JSON_UNESCAPED_UNICODE),$total]);
    }
    echo json_encode(['ok'=>true,'order_id'=>$pdo->lastInsertId(),'subtotal'=>$subtotal,'delivery_fee'=>$fee,'total'=>$total]);
    exit;
  }
  http_response_code(404); echo json_encode(['error'=>'ação inválida']);
} catch (Throwable $ex) {
  http_response_code(500); echo json_encode(['error'=>'erro interno']);
}
