-- Atualização Catálogo Alequizão: bairros de Maceió/AL + frete editável
-- Taxa mínima R$ 10,00 · frete grátis em compras acima de R$ 100,00 (tudo editável no admin)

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

INSERT INTO settings(k,v) VALUES
 ('delivery_min_fee','10.00'),('free_shipping_min','100.00'),('delivery_enabled','1')
ON DUPLICATE KEY UPDATE v=VALUES(v);
ALTER TABLE orders ADD COLUMN IF NOT EXISTS neighborhood VARCHAR(120) NULL;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS subtotal DECIMAL(12,2) DEFAULT 0;
ALTER TABLE orders ADD COLUMN IF NOT EXISTS delivery_fee DECIMAL(12,2) DEFAULT 0;
UPDATE settings SET v='Catálogo Alequizão' WHERE k='store_name' AND v IN ('Catálogo Alex','Catálogo Alequizão');
