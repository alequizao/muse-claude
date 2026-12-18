# OlhoMouse - agente leve para o Muse enxergar a tela e mover/clicar o mouse
# Windows PowerShell 5.1, sem admin, sem instalar nada.
# Servidor HTTP SOMENTE em 127.0.0.1 (nada exposto na rede).
# Acesso de fora e via relay na VPS (poll de saida, HTTPS) - ver README.md.
# Token fica em config.json ao lado deste arquivo (gerado na instalacao).
# NUNCA commitar config.json nem o token (repo da ponte e publico).

$ErrorActionPreference = 'Stop'
$base = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfgPath = Join-Path $base 'config.json'
if (-not (Test-Path $cfgPath)) { throw "config.json nao encontrado. Rode instalar.ps1 primeiro." }
$cfg = Get-Content $cfgPath -Raw | ConvertFrom-Json
$token = [string]$cfg.token
$porta = 47933
if ($cfg.porta) { $porta = [int]$cfg.porta }
$relay = ''
if ($cfg.relay_url) { $relay = ([string]$cfg.relay_url).TrimEnd('/') }

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;
using System.Runtime.InteropServices;
public static class MouseWin32 {
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(uint flags, int dx, int dy, uint data, IntPtr extra);
  [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
  public struct POINT { public int X; public int Y; }
}
"@

function Get-PrintPng {
  $b = [System.Windows.Forms.SystemInformation]::VirtualScreen
  $bmp = New-Object System.Drawing.Bitmap($b.Width, $b.Height)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.CopyFromScreen($b.X, $b.Y, 0, 0, $bmp.Size)
  $ms = New-Object System.IO.MemoryStream
  $bmp.Save($ms, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
  return @{ bytes = $ms.ToArray(); largura = $b.Width; altura = $b.Height; x0 = $b.X; y0 = $b.Y }
}

function Move-Mouse([int]$x, [int]$y) {
  [void][MouseWin32]::SetCursorPos($x, $y)
}

function Click-Mouse([int]$x, [int]$y, [string]$botao) {
  Move-Mouse $x $y
  Start-Sleep -Milliseconds 120
  if ($botao -eq 'direito') {
    [MouseWin32]::mouse_event(0x0008, 0, 0, 0, [IntPtr]::Zero) # RIGHTDOWN
    Start-Sleep -Milliseconds 60
    [MouseWin32]::mouse_event(0x0010, 0, 0, 0, [IntPtr]::Zero) # RIGHTUP
  } elseif ($botao -eq 'duplo') {
    1..2 | ForEach-Object {
      [MouseWin32]::mouse_event(0x0002, 0, 0, 0, [IntPtr]::Zero)
      Start-Sleep -Milliseconds 50
      [MouseWin32]::mouse_event(0x0004, 0, 0, 0, [IntPtr]::Zero)
      Start-Sleep -Milliseconds 90
    }
  } else {
    [MouseWin32]::mouse_event(0x0002, 0, 0, 0, [IntPtr]::Zero) # LEFTDOWN
    Start-Sleep -Milliseconds 60
    [MouseWin32]::mouse_event(0x0004, 0, 0, 0, [IntPtr]::Zero) # LEFTUP
  }
}

function Get-Cursor {
  $p = New-Object MouseWin32+POINT
  [void][MouseWin32]::GetCursorPos([ref]$p)
  return @{ x = $p.X; y = $p.Y }
}

function Get-Status {
  $b = [System.Windows.Forms.SystemInformation]::VirtualScreen
  $c = Get-Cursor
  return @{ ok = $true; maquina = $env:COMPUTERNAME; tela = @{ x0 = $b.X; y0 = $b.Y; largura = $b.Width; altura = $b.Height }; cursor = $c; relay = [bool]$relay }
}

# Executa um comando (mesmo formato local e via relay).
# Retorna hashtable de resultado; print vai em base64 quando pedido.
function Invoke-Comando($cmd) {
  switch ([string]$cmd.acao) {
    'status' { return Get-Status }
    'cursor' { return @{ ok = $true; cursor = (Get-Cursor) } }
    'print' {
      $p = Get-PrintPng
      return @{ ok = $true; largura = $p.largura; altura = $p.altura; x0 = $p.x0; y0 = $p.y0; png_base64 = [Convert]::ToBase64String($p.bytes) }
    }
    'mover' {
      Move-Mouse ([int]$cmd.x) ([int]$cmd.y)
      return @{ ok = $true; cursor = (Get-Cursor) }
    }
    'clicar' {
      $botao = 'esquerdo'
      if ($cmd.botao) { $botao = [string]$cmd.botao }
      Click-Mouse ([int]$cmd.x) ([int]$cmd.y) $botao
      return @{ ok = $true; cursor = (Get-Cursor) }
    }
    default { return @{ ok = $false; erro = "acao desconhecida: $($cmd.acao)" } }
  }
}

# --- Relay (opcional): poll de saida para a VPS, sem abrir porta no PC ---
# Contrato esperado do relay (Claude implementa na VPS, ver README):
#   GET  $relay/comando        header X-Token -> { id, acao, x, y, botao } ou 204/null
#   POST $relay/resultado      header X-Token, body { id, resultado }
if ($relay -and $env:OLHO_RELAY_ONLY -ne '1') {
  Start-Job -Name olho-relay -ScriptBlock {
    param($relay, $token, $agentePath)
    # Job separado nao herda funcoes: recarrega este arquivo em modo relay-only
    # via variavel de ambiente para nao subir o HttpListener de novo.
    $env:OLHO_RELAY_ONLY = '1'
    . $agentePath
  } -ArgumentList $relay, $token, $MyInvocation.MyCommand.Path | Out-Null
}

if ($env:OLHO_RELAY_ONLY -eq '1') {
  while ($true) {
    try {
      $cmd = Invoke-RestMethod -Uri "$relay/comando" -Headers @{ 'X-Token' = $token } -TimeoutSec 10
      if ($cmd -and $cmd.acao) {
        $res = Invoke-Comando $cmd
        $body = @{ id = $cmd.id; resultado = $res } | ConvertTo-Json -Depth 6 -Compress
        Invoke-RestMethod -Uri "$relay/resultado" -Method Post -Headers @{ 'X-Token' = $token } -ContentType 'application/json' -Body $body -TimeoutSec 30 | Out-Null
      }
    } catch { Start-Sleep -Seconds 3 }
    Start-Sleep -Milliseconds 800
  }
}

# --- Servidor local (127.0.0.1) para teste e para o Alequizao Terminal ---
$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://127.0.0.1:$porta/")
$listener.Start()
Write-Host "OlhoMouse ouvindo em http://127.0.0.1:$porta/ (relay: $([bool]$relay))"

while ($listener.IsListening) {
  $ctx = $listener.GetContext()
  $req = $ctx.Request
  $resp = $ctx.Response
  try {
    if ($req.Headers['X-Token'] -ne $token) {
      $resp.StatusCode = 401
      $out = [Text.Encoding]::UTF8.GetBytes('{"ok":false,"erro":"token invalido"}')
      $resp.ContentType = 'application/json'
      $resp.OutputStream.Write($out, 0, $out.Length)
      continue
    }
    $path = $req.Url.AbsolutePath.TrimEnd('/')
    if ($path -eq '') { $path = '/' }
    if ($req.HttpMethod -eq 'GET' -and $path -eq '/print') {
      $p = Get-PrintPng
      $resp.ContentType = 'image/png'
      $resp.Headers.Add('X-Tela-Largura', [string]$p.largura)
      $resp.Headers.Add('X-Tela-Altura', [string]$p.altura)
      $resp.Headers.Add('X-Tela-X0', [string]$p.x0)
      $resp.Headers.Add('X-Tela-Y0', [string]$p.y0)
      $resp.OutputStream.Write($p.bytes, 0, $p.bytes.Length)
    } else {
      $cmd = $null
      if ($req.HttpMethod -eq 'GET') {
        $acao = $path.TrimStart('/')
        if ($acao -eq '') { $acao = 'status' }
        $cmd = @{ acao = $acao }
      } else {
        $reader = New-Object System.IO.StreamReader($req.InputStream, $req.ContentEncoding)
        $cmd = $reader.ReadToEnd() | ConvertFrom-Json
      }
      $res = Invoke-Comando $cmd
      $out = [Text.Encoding]::UTF8.GetBytes(($res | ConvertTo-Json -Depth 6 -Compress))
      $resp.ContentType = 'application/json'
      $resp.OutputStream.Write($out, 0, $out.Length)
    }
  } catch {
    try {
      $resp.StatusCode = 500
      $out = [Text.Encoding]::UTF8.GetBytes((@{ ok = $false; erro = $_.Exception.Message } | ConvertTo-Json -Compress))
      $resp.ContentType = 'application/json'
      $resp.OutputStream.Write($out, 0, $out.Length)
    } catch {}
  } finally {
    $resp.OutputStream.Close()
  }
}
