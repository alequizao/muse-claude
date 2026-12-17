<?php
function db(): PDO {
  static $pdo = null;
  if ($pdo) return $pdo;
  $cfgFile = __DIR__ . '/config.php';
  if (!file_exists($cfgFile)) { http_response_code(503); exit('config.php ausente na VPS.'); }
  $c = require $cfgFile;
  $pdo = new PDO(
    "mysql:host={$c['db_host']};dbname={$c['db_name']};charset=utf8mb4",
    $c['db_user'], $c['db_pass'],
    [PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE=>PDO::FETCH_ASSOC]
  );
  ensure_schema($pdo);
  return $pdo;
}
function ensure_schema(PDO $pdo): void {
  try { $pdo->query("SELECT 1 FROM admins LIMIT 1"); return; } catch (Throwable $e) {}
  $sql = <<<'SQL'
CREATE TABLE IF NOT EXISTS admins (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(80) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS settings (
  k VARCHAR(80) PRIMARY KEY, v TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  sort_order INT DEFAULT 0,
  active TINYINT(1) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  category_id INT NULL,
  sku VARCHAR(80) NULL,
  name VARCHAR(180) NOT NULL,
  description TEXT,
  size VARCHAR(80) NULL,
  unit VARCHAR(30) DEFAULT 'un',
  price DECIMAL(12,2) NOT NULL DEFAULT 0,
  discount_price DECIMAL(12,2) NULL,
  stock INT NULL,
  featured TINYINT(1) DEFAULT 0,
  active TINYINT(1) DEFAULT 1,
  sort_order INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS product_images (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL,
  path VARCHAR(255) NOT NULL,
  sort_order INT DEFAULT 0,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_name VARCHAR(160), delivery VARCHAR(40), address TEXT,
  payment VARCHAR(60), notes TEXT, items_json LONGTEXT,
  neighborhood VARCHAR(120) NULL, subtotal DECIMAL(12,2) DEFAULT 0,
  coupon_code VARCHAR(60) NULL, discount DECIMAL(12,2) DEFAULT 0,
  delivery_fee DECIMAL(12,2) DEFAULT 0, total DECIMAL(12,2) DEFAULT 0,
  status VARCHAR(40) DEFAULT 'novo',
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO settings(k,v) VALUES
 ('store_name','Catálogo Alequizão'),
 ('tagline','Produtos selecionados, peça pelo WhatsApp'),
 ('whatsapp','5582988717072'),
 ('delivery_min_fee','10.00'),
 ('free_shipping_min','100.00'),
 ('delivery_enabled','1')
ON DUPLICATE KEY UPDATE v=VALUES(v);
INSERT INTO categories(name,sort_order) VALUES ('Destaques',1),('Promoções',2),('Novidades',3);

CREATE TABLE IF NOT EXISTS neighborhoods (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL UNIQUE,
  fee DECIMAL(12,2) NOT NULL DEFAULT 10.00,
  active TINYINT(1) DEFAULT 1,
  sort_order INT DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
INSERT INTO neighborhoods(name,fee,active,sort_order) VALUES
('Antares',10.00,1,1),
('Barro Duro',10.00,1,2),
('Bebedouro',10.00,1,3),
('Benedito Bentes',10.00,1,4),
('Bom Parto',10.00,1,5),
('Canaã',10.00,1,6),
('Centro',10.00,1,7),
('Chã da Jaqueira',10.00,1,8),
('Chã de Bebedouro',10.00,1,9),
('Cidade Universitária',10.00,1,10),
('Clima Bom',10.00,1,11),
('Cruz das Almas',10.00,1,12),
('Farol',10.00,1,13),
('Feitosa',10.00,1,14),
('Fernão Velho',10.00,1,15),
('Garça Torta',10.00,1,16),
('Gruta de Lourdes',10.00,1,17),
('Guaxuma',10.00,1,18),
('Ipioca',10.00,1,19),
('Jacarecica',10.00,1,20),
('Jacintinho',10.00,1,21),
('Jaraguá',10.00,1,22),
('Jatiúca',10.00,1,23),
('Jardim Petrópolis',10.00,1,24),
('Levada',10.00,1,25),
('Mangabeiras',10.00,1,26),
('Mutange',10.00,1,27),
('Ouro Preto',10.00,1,28),
('Pajuçara',10.00,1,29),
('Pescaria',10.00,1,30),
('Petrópolis',10.00,1,31),
('Pinheiro',10.00,1,32),
('Pitanguinha',10.00,1,33),
('Poço',10.00,1,34),
('Ponta da Terra',10.00,1,35),
('Ponta Grossa',10.00,1,36),
('Ponta Verde',10.00,1,37),
('Pontal da Barra',10.00,1,38),
('Prado',10.00,1,39),
('Riacho Doce',10.00,1,40),
('Rio Novo',10.00,1,41),
('Santa Amélia',10.00,1,42),
('Santa Lúcia',10.00,1,43),
('Santo Amaro',10.00,1,44),
('Santos Dumont',10.00,1,45),
('São Jorge',10.00,1,46),
('Serraria',10.00,1,47),
('Tabuleiro dos Martins',10.00,1,48),
('Trapiche da Barra',10.00,1,49),
('Vergel do Lago',10.00,1,50)
ON DUPLICATE KEY UPDATE sort_order=VALUES(sort_order);

CREATE TABLE IF NOT EXISTS coupons (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(60) NOT NULL UNIQUE,
  type ENUM('percent','fixed') NOT NULL DEFAULT 'percent',
  value DECIMAL(12,2) NOT NULL DEFAULT 0,
  min_subtotal DECIMAL(12,2) NOT NULL DEFAULT 0,
  starts_at DATETIME NULL,
  expires_at DATETIME NULL,
  max_uses INT NULL,
  used_count INT NOT NULL DEFAULT 0,
  active TINYINT(1) DEFAULT 1,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

SQL;
  foreach (array_filter(array_map('trim', explode(';', $sql))) as $stmt) {
    try { $pdo->exec($stmt); } catch (Throwable $e) {}
  }
}
function e($v){ return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
function money_br($v){ return 'R$ ' . number_format((float)$v, 2, ',', '.'); }
