from pathlib import Path
import os, subprocess, sys

root = Path(__file__).resolve().parent
profile = Path(os.environ['USERPROFILE'])/'AppData/Local/MuseumrBot/Site'
mode = sys.argv[1]
if mode == 'site':
    import browsers
    browsers.launch()
    sys.exit()
if mode not in ('all','bot','web','check'):
    sys.exit(1)
script = r"""
$ErrorActionPreference='Stop'
$dry=$env:MUSEUM_MODE -eq 'check'
$items=Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='msedge.exe'"
if ($env:MUSEUM_MODE -ne 'web') {
  $found=$false
  foreach ($item in $items) {
    if ($item.Name -ne 'python.exe' -or $item.ExecutablePath -ne $env:MUSEUM_PY) {continue}
    $p=Get-Process -Id $item.ProcessId -ErrorAction SilentlyContinue
    if (!$p) {continue}
    $p.Handle | Out-Null

    if (!$item.CommandLine.EndsWith(' -B "'+$env:MUSEUM_ROOT+'\bot.py"',[StringComparison]::OrdinalIgnoreCase)) {continue}
    if ([Math]::Abs(($p.StartTime-$item.CreationDate).TotalSeconds) -gt 1) {continue}
    $found=$true
    if ($dry) {Write-Host "Bot found" $p.Id} else {
        $p.Kill()
        if (!$p.WaitForExit(5000)) {throw 'Bot is still running'}
        Write-Host 'Бот остановлен.'
    }
  }
  if (!$found) {Write-Host 'Бот не запущен.'}
}
if ($env:MUSEUM_MODE -ne 'bot') {
  $found=$false
  foreach ($item in $items) {
    if ($item.Name -ne 'msedge.exe' -or !$item.CommandLine -or !$item.CommandLine.Contains('--user-data-dir='+$env:MUSEUM_PROFILE) -or $item.CommandLine.Contains('--type=')) {continue}
    $p=Get-Process -Id $item.ProcessId -ErrorAction SilentlyContinue
    if (!$p -or !$p.MainWindowHandle.ToInt64() -or $p.MainWindowTitle -notlike '*Два взгляда*') {continue}
    $found=$true
    if ($dry) {Write-Host 'Site found'} elseif ($p.CloseMainWindow()) {Write-Host 'Окну сайта отправлена команда закрытия.'}
    else {throw 'Закройте окно сайта вручную.'}
  }
  if (!$found) {Write-Host 'Отдельное окно сайта не найдено.'}
}
"""
env = dict(os.environ,MUSEUM_MODE=mode,MUSEUM_ROOT=str(root),MUSEUM_PY=sys.executable,
           MUSEUM_PROFILE=str(profile))
sys.exit(subprocess.call(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env=env))

