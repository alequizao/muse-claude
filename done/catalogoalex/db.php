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
  return $pdo;
}
function e($v){ return htmlspecialchars((string)$v, ENT_QUOTES, 'UTF-8'); }
function money_br($v){ return 'R$ ' . number_format((float)$v, 2, ',', '.'); }
