# Instala o OlhoMouse no usuario atual (sem admin):
#  - copia agente.ps1 para %LOCALAPPDATA%\OlhoMouse
#  - gera config.json com token aleatorio (se ainda nao existir)
#  - cria atalho no Startup (autostart no login)
#  - inicia o agente agora
# Uso: powershell -ExecutionPolicy Bypass -File instalar.ps1 [-RelayUrl https://...]
# O token e impresso UMA vez no final, so nesta maquina.
# NAO colar o token em repo publico, chat ou log compartilhado.
param([string]$RelayUrl = '')

$ErrorActionPreference = 'Stop'
$origem = Split-Path -Parent $MyInvocation.MyCommand.Path
$destino = Join-Path $env:LOCALAPPDATA 'OlhoMouse'
New-Item -ItemType Directory -Force -Path $destino | Out-Null
Copy-Item (Join-Path $origem 'agente.ps1') (Join-Path $destino 'agente.ps1') -Force

$cfgPath = Join-Path $destino 'config.json'
if (Test-Path $cfgPath) {
  $cfg = Get-Content $cfgPath -Raw | ConvertFrom-Json
  if ($RelayUrl) { $cfg | Add-Member -NotePropertyName relay_url -NotePropertyValue $RelayUrl -Force }
} else {
  $bytes = New-Object byte[] 32
  [Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
  $token = [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_')
  $cfg = [ordered]@{ token = $token; porta = 47933; relay_url = $RelayUrl }
}
$cfg | ConvertTo-Json | Set-Content -Path $cfgPath -Encoding UTF8

# Autostart: atalho na pasta Startup do usuario
$startup = [Environment]::GetFolderPath('Startup')
$shell = New-Object -ComObject WScript.Shell
$lnk = $shell.CreateShortcut((Join-Path $startup 'OlhoMouse.lnk'))
$lnk.TargetPath = 'powershell.exe'
$lnk.Arguments = "-NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$destino\agente.ps1`""
$lnk.WorkingDirectory = $destino
$lnk.Save()

# Inicia agora (mata instancia anterior na mesma porta, se houver)
Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" |
  Where-Object { $_.CommandLine -like '*OlhoMouse\agente.ps1*' -and $_.ProcessId -ne $PID } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Process powershell.exe -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$destino\agente.ps1`""
Start-Sleep -Seconds 2

$cfgFinal = Get-Content $cfgPath -Raw | ConvertFrom-Json
try {
  $st = Invoke-RestMethod -Uri "http://127.0.0.1:$($cfgFinal.porta)/status" -Headers @{ 'X-Token' = $cfgFinal.token } -TimeoutSec 5
  Write-Host "OlhoMouse no ar: maquina=$($st.maquina) tela=$($st.tela.largura)x$($st.tela.altura) relay=$($st.relay)"
} catch {
  Write-Host "Agente iniciado mas /status nao respondeu ainda: $($_.Exception.Message)"
}
Write-Host "Instalado em: $destino"
Write-Host "TOKEN (guardar fora de repo/chat publico): $($cfgFinal.token)"
