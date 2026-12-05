# Daddy Panth Link
# Reads YOUR OWN champ select and game from the League client and hands them to Daddy Panth Lab.html.
# In champ select it sets the lab's rune page (on its own page called "Daddy Panth Lab", never one of yours), your
# summoner spells and an item set for the in-game shop, the same way Blitz, Porofessor and the U.GG app do. In game it reads Riot's live game data on your PC
# (players, lanes, items, your gold). It uses only the client's local API and the official live-game API.
# v3: it also notes which of your accounts is signed in, logs each Rift game you finish (from the client's own match
# history, into the games folder here) for the lab's coach report and your-stats overlays, and shows the lab's
# kill line on a small click-through overlay in game (Borderless or Windowed mode; turn it off in the lab).
# Close this window to stop it.

$ErrorActionPreference = 'Stop'
$Port = 52700
try { $Host.UI.RawUI.WindowTitle = 'Daddy Panth Link' } catch {}

# Everything the link says also goes to DaddyPanthLink.log next to this script (the last ~1 MB, then DaddyPanthLink.log.old).
$LogPath = [System.IO.Path]::Combine($PSScriptRoot, 'DaddyPanthLink.log')
function Log($msg) {
  try {
    if ((Test-Path -LiteralPath $LogPath) -and (Get-Item -LiteralPath $LogPath).Length -gt 1MB) { Move-Item -Force -LiteralPath $LogPath -Destination ($LogPath + '.old') }
    [IO.File]::AppendAllText($LogPath, ('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg) + [Environment]::NewLine, (New-Object System.Text.UTF8Encoding $false))
  } catch {}
}
function Say($msg, $color = 'Gray') { Write-Host ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $msg) -ForegroundColor $color; Log $msg }

# ---------- trust the League client's own certificate, for 127.0.0.1 only (Windows PowerShell 5.1) ----------
$IsCore = $PSVersionTable.PSVersion.Major -ge 6
if (-not $IsCore) {
  if (-not ('DPL.LoopbackTrust' -as [type])) {
    Add-Type -TypeDefinition @"
using System.Net;
using System.Net.Security;
using System.Security.Cryptography.X509Certificates;
namespace DPL {
  public static class LoopbackTrust {
    public static void Enable() {
      ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12;
      ServicePointManager.ServerCertificateValidationCallback = delegate (object sender, X509Certificate cert, X509Chain chain, SslPolicyErrors errors) {
        if (errors == SslPolicyErrors.None) return true;
        HttpWebRequest req = sender as HttpWebRequest;
        return req != null && req.RequestUri.IsLoopback;
      };
    }
  }
}
"@
  }
  [DPL.LoopbackTrust]::Enable()
}

# ---------- find the running League client ----------
$script:diag = ''
function Diag($msg) { if ($msg -ne $script:diag) { $script:diag = $msg; Say $msg 'Yellow' } }

function Read-Lockfile($path) {
  try {
    if (-not $path -or -not (Test-Path -LiteralPath $path)) { return $null }
    $fs = [System.IO.File]::Open($path, 'Open', 'Read', 'ReadWrite')
    try { $txt = (New-Object System.IO.StreamReader($fs)).ReadToEnd() } finally { $fs.Close() }
    $p = $txt.Split(':')
    if ($p.Length -ge 5) { return @{ Port = $p[2]; Token = $p[3]; From = $path } }
  } catch {}
  return $null
}

# Lockfile in a folder, without Join-Path: Join-Path throws when the drive doesn't exist (no D: drive, say).
function Lock-In($dir) { try { if (-not $dir) { return $null }; return Read-Lockfile ([System.IO.Path]::Combine([string]$dir, 'lockfile')) } catch { return $null } }

function Is-Admin {
  try { return ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator) } catch { return $false }
}

# Every folder League might live in: Riot's own install record, the uninstall entry, then the usual spots.
function League-Folders {
  $dirs = New-Object System.Collections.ArrayList
  try {
    $yaml = Join-Path $env:ProgramData 'Riot Games\Metadata\league_of_legends.live\league_of_legends.live.product_settings.yaml'
    if (Test-Path -LiteralPath $yaml) {
      foreach ($l in Get-Content -LiteralPath $yaml) { if ($l -match 'product_install_(full|root)_path:\s*"?([^"]+)"?') { [void]$dirs.Add($matches[2].Trim().Replace('/', '\')) } }
    }
  } catch {}
  foreach ($k in 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\Riot Game league_of_legends.live', 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\Riot Game league_of_legends.live', 'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Riot Game league_of_legends.live') {
    try { $v = (Get-ItemProperty -LiteralPath $k -ErrorAction Stop).InstallLocation; if ($v) { [void]$dirs.Add($v) } } catch {}
  }
  foreach ($d in 'C', 'D', 'E', 'F', 'G') {
    if (-not (Test-Path -LiteralPath "${d}:\")) { continue }
    foreach ($sub in 'Riot Games\League of Legends', 'Games\Riot Games\League of Legends', 'Games\League of Legends', 'League of Legends', 'Program Files\Riot Games\League of Legends', 'Program Files (x86)\Riot Games\League of Legends') { [void]$dirs.Add("${d}:\$sub") }
  }
  return $dirs
}

function Find-Client {
  $running = $null
  # 1) the client's own command line (works wherever League is installed)
  try {
    $proc = Get-CimInstance Win32_Process -Filter "Name='LeagueClientUx.exe'" -ErrorAction Stop | Select-Object -First 1
    if ($proc) {
      $running = $proc
      if ($proc.CommandLine) {
        $port = [regex]::Match($proc.CommandLine, '--app-port=(\d+)').Groups[1].Value
        $tok = [regex]::Match($proc.CommandLine, '--remoting-auth-token=([^\s"]+)').Groups[1].Value
        if ($port -and $tok) { return @{ Port = $port; Token = $tok; From = 'client command line' } }
        $dir = [regex]::Match($proc.CommandLine, '--install-directory=([^"]+?)(" |"$| --)').Groups[1].Value
        if ($dir) { $lf = Lock-In $dir.Trim(); if ($lf) { return $lf } }
      }
      if ($proc.ExecutablePath) { $lf = Lock-In (Split-Path $proc.ExecutablePath); if ($lf) { return $lf } }
    }
  } catch {}
  if (-not $running) { try { $running = Get-Process -Name LeagueClientUx -ErrorAction Stop | Select-Object -First 1 } catch {} }
  if ($running) {
    try {
      $rid = $(if ($running.ProcessId) { $running.ProcessId } else { $running.Id })
      $pp = (Get-Process -Id $rid -ErrorAction Stop).Path
      if ($pp) { $lf = Lock-In (Split-Path $pp); if ($lf) { return $lf } }
    } catch {}
  }
  # 2) the lockfile wherever League is installed
  try { foreach ($root in League-Folders) { $lf = Lock-In $root; if ($lf) { return $lf } } } catch {}
  # 3) League is open but Windows hides its details: the client is running as administrator, so this window must too
  if ($running) {
    if (-not (Is-Admin) -and -not $script:askedAdmin) {
      $script:askedAdmin = $true
      Say 'League is open, but it is running as administrator, so Windows hides it from this window.' 'Yellow'
      Say 'Reopening Daddy Panth Link as administrator: click Yes on the Windows prompt.' 'Yellow'
      try {
        $exe = (Get-Process -Id $PID).Path
        Start-Process -FilePath $exe -Verb RunAs -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"")
        exit 0
      } catch {
        Say "Couldn't reopen as administrator ($($_.Exception.Message))." 'Red'
        Say 'Close this window, then right-click "Daddy Panth Lab (live)" and choose "Run as administrator".' 'Red'
      }
    } else {
      Diag 'League is open, but its connection details are hidden. Tell Claude this line.'
    }
  }
  return $null
}

function Lcu($client, $path, $method = 'Get', $body = $null) {
  $uri = "https://127.0.0.1:$($client.Port)$path"
  $auth = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("riot:$($client.Token)"))
  $p = @{ Uri = $uri; Headers = @{ Authorization = $auth }; TimeoutSec = 4; Method = $method }   # no Accept header: Windows PowerShell 5.1 refuses to set it this way
  if ($null -ne $body) { $p.Body = [Text.Encoding]::UTF8.GetBytes([string]$body); $p.ContentType = 'application/json' }
  if ($IsCore) { $p.SkipCertificateCheck = $true }
  $r = Invoke-RestMethod @p
  Write-Output $r   # unrolls a JSON list into its items (Windows PowerShell 5.1 hands it back as one blob)
}

# Big JSON files (the item list is over 2 MB). Windows PowerShell 5.1 refuses JSON over 2 MB, so read it raw and parse it without that limit.
function LcuBig($client, $path) {
  if ($IsCore) { return (Lcu $client $path) }
  $auth = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("riot:$($client.Token)"))
  $r = Invoke-WebRequest -Uri "https://127.0.0.1:$($client.Port)$path" -Headers @{ Authorization = $auth } -UseBasicParsing -TimeoutSec 15
  $txt = $r.Content; if ($txt -is [byte[]]) { $txt = [Text.Encoding]::UTF8.GetString($txt) }
  Add-Type -AssemblyName System.Web.Extensions
  $ser = New-Object System.Web.Script.Serialization.JavaScriptSerializer
  $ser.MaxJsonLength = [int]::MaxValue; $ser.RecursionLimit = 256
  $o = $ser.DeserializeObject($txt)
  Write-Output $o
}

# Riot's live game API (only up while a game is running)
function Game($path) {
  $p = @{ Uri = "https://127.0.0.1:2999/liveclientdata/$path"; TimeoutSec = 2 }
  if ($IsCore) { $p.SkipCertificateCheck = $true }
  $r = Invoke-RestMethod @p
  Write-Output $r
}

function Norm($s) { return ([string]$s -replace '[^A-Za-z0-9]', '').ToLowerInvariant() }

# ---------- state ----------
$PageName = 'Daddy Panth Lab'
$script:client = $null
$script:names = @{}; $script:ids = @{}; $script:roles = @{}; $script:cinfo = @{}
$script:perkId = @{}; $script:styleId = @{}; $script:styleOf = @{}; $script:styles = @{}; $script:perkName = @{}; $script:myPageId = ''; $script:fixedAfterLock = $false; $script:itemId = @{}; $script:itemStore = @{}
$script:itemsJs = ''
$script:itemsErr = ''
$script:mySpells = @(0, 0)
$script:lastChamp = ''
$script:state = [ordered]@{ v = 2; t = 0; phase = 'NoClient'; mode = ''; map = 0; slots = @(); me = $null; enemies = @(); allies = @(); bans = @(); champs = @{}; game = $null }
$script:lastLine = ''

function Now-Ms { [DateTimeOffset]::UtcNow.ToUnixTimeMilliseconds() }

# damage type (physical / magic / mixed) and class for a champion, from the client's own champion data
function Champ-Info($name) {
  $id = $script:ids[$name]; if (-not $id) { return $null }
  if (-not $script:cinfo.ContainsKey($id)) {
    $info = [ordered]@{ i = $id; d = ''; r = @($script:roles[$name]) }
    try { $c = Lcu $script:client "/lol-game-data/assets/v1/champions/$id.json"; if ($c.tacticalInfo -and $c.tacticalInfo.damageType) { $info.d = [string]$c.tacticalInfo.damageType } } catch {}
    $script:cinfo[$id] = $info
  }
  return $script:cinfo[$id]
}
function Add-Champs($list) { foreach ($n in $list) { if ($n -and -not $script:state.champs.ContainsKey($n)) { $i = Champ-Info $n; if ($i) { $script:state.champs[$n] = $i } } } }

function Clear-Select { $script:state.me = $null; $script:state.enemies = @(); $script:state.allies = @(); $script:state.bans = @(); $script:state.cands = @(); $script:state.sel = ''; $script:state.lane = ''; $script:state.auto = $null; $script:enemyCells = @() }

function Update-State {
  if (-not $script:client) {
    $script:client = Find-Client
    if (-not $script:client) { $script:state.phase = 'NoClient'; Clear-Select; $script:state.game = $null; return }
    $script:names = @{}; $script:ids = @{}; $script:itemsJs = ''; $script:perkId = @{}; $script:styles = @{}
  }
  try {
    if ($script:names.Count -eq 0) {
      foreach ($c in @(Lcu $script:client '/lol-game-data/assets/v1/champion-summary.json')) { foreach ($x in @($c)) { if ([int]$x.id -gt 0) { $script:names[[int]$x.id] = [string]$x.name; if ([int]$x.id -ge 1000) { continue }; if (-not $script:ids[[string]$x.name] -or [int]$x.id -lt $script:ids[[string]$x.name]) { $script:ids[[string]$x.name] = [int]$x.id }; $script:roles[[string]$x.name] = @($x.roles) } } }
      Say "Loaded $($script:names.Count) champions." 'DarkGray'
    }
    $phase = [string](Lcu $script:client '/lol-gameflow/v1/gameflow-phase')
  } catch {
    Diag "Found League (port $($script:client.Port), via $($script:client.From)) but it didn't answer: $($_.Exception.Message)"
    $script:client = $null; $script:state.phase = 'NoClient'; return
  }
  if ($script:diag) { $script:diag = ''; Say "Connected to League (port $($script:client.Port))." 'Green' }
  if ($phase -ne $script:state.phase) { $script:state.mode = ''; $script:state.map = 0; if ($phase -eq 'ChampSelect') { $script:state.champs = @{}; $script:myPageId = ''; $script:fixedAfterLock = $false; $script:csId = [guid]::NewGuid().ToString(); $script:choice = $null; $script:auto = $null; $script:autoKey = ''; $script:autoTry = 0; $script:lastOdds = '' } }
  if (-not $script:state.mode -and $phase -in @('ChampSelect', 'GameStart', 'InProgress', 'Reconnect')) {
    try { $gs = Lcu $script:client '/lol-gameflow/v1/session'; $script:state.mode = [string]$gs.gameData.queue.gameMode; if (-not $script:state.mode) { $script:state.mode = [string]$gs.map.gameMode }; $script:state.map = [int]$gs.map.id } catch {}
  }
  $script:state.phase = $phase
  if ($phase -in @('Lobby', 'Matchmaking', 'ReadyCheck')) { Update-Slots }
  if ($phase -in @('GameStart', 'InProgress', 'Reconnect')) { Update-Game } else { $script:state.game = $null }
  if ($phase -ne 'ChampSelect') { Clear-Select; return }
  try { $s = Lcu $script:client '/lol-champ-select/v1/session' } catch { return }
  $meCell = $s.localPlayerCellId
  $myCells = @(@($s.myTeam) | ForEach-Object { $_.cellId })
  $me = @($s.myTeam) | Where-Object { $_.cellId -eq $meCell } | Select-Object -First 1
  $champId = 0
  if ($me) { if ($me.championId -gt 0) { $champId = [int]$me.championId } elseif ($me.championPickIntent -gt 0) { $champId = [int]$me.championPickIntent }; $script:mySpells = @([int]$me.spell1Id, [int]$me.spell2Id) }
  $locked = $false
  $bans = New-Object System.Collections.ArrayList
  $banBy = @{}
  foreach ($group in @($s.actions)) { foreach ($a in @($group)) {
    if ($a.actorCellId -eq $meCell -and $a.type -eq 'pick' -and $a.completed) { $locked = $true }
    if ($a.type -eq 'ban' -and $a.completed -and [int]$a.championId -gt 0) { $n = $script:names[[int]$a.championId]; if ($n) { [void]$bans.Add([ordered]@{ c = $n; mine = ($myCells -contains $a.actorCellId) }); $banBy[[int]$a.actorCellId] = $n } }
  } }
  $champ = $(if ($champId) { $script:names[$champId] } else { '' })
  if ($champ) { $script:lastChamp = $champ }
  $script:state.me = [ordered]@{ champ = $champ; pos = $(if ($me) { [string]$me.assignedPosition } else { '' }); locked = $locked; spells = $script:mySpells }
  $script:state.enemies = @(@($s.theirTeam) | Where-Object { $_.championId -gt 0 } | ForEach-Object { $script:names[[int]$_.championId] } | Where-Object { $_ })
  $script:state.allies = @(@($s.myTeam) | Where-Object { $_.cellId -ne $meCell -and $_.championId -gt 0 } | ForEach-Object { $script:names[[int]$_.championId] } | Where-Object { $_ })
  $script:state.bans = @($bans)
  if ($locked -and $script:myPageId -and -not $script:fixedAfterLock) {
    $script:fixedAfterLock = $true
    try {
      Start-Sleep -Milliseconds 600
      $cp = Lcu $script:client '/lol-perks/v1/currentpage'
      if ([string]$cp.id -ne $script:myPageId) {
        $still = @(Lcu $script:client '/lol-perks/v1/pages') | Where-Object { [string]$_.id -eq $script:myPageId } | Select-Object -First 1
        if ($still) { Lcu $script:client '/lol-perks/v1/currentpage' 'Put' $script:myPageId | Out-Null; Say "League switched runes when you locked in; put ""$PageName"" back." 'DarkGray' }
      }
    } catch {}
  }
  $script:enemyCells = @(@($s.theirTeam) | Where-Object { $_.championId -gt 0 -and $script:names[[int]$_.championId] } | ForEach-Object { [ordered]@{ c = $script:names[[int]$_.championId]; ban = $banBy[[int]$_.cellId] } })
  Add-Champs $script:state.enemies
  Brain
  $od = (@($script:state.cands) | ForEach-Object { "$($_.c) $([math]::Round($_.p * 100))%$(if ($_.ban) { " (banned $($_.ban))" })" }) -join ', '
  if ($od -and $od -ne $script:lastOdds) { $script:lastOdds = $od; Log "Lane odds ($($script:state.me.pos)): $od. Using: $($script:state.sel) [$($script:state.selHow), $($script:state.selMode)]" }
}

function Is-Smite($p) {
  $ss = $p.summonerSpells; if (-not $ss) { return $false }
  return ("$($ss.summonerSpellOne.displayName) $($ss.summonerSpellOne.rawDisplayName) $($ss.summonerSpellTwo.displayName) $($ss.summonerSpellTwo.rawDisplayName)" -match 'Smite')
}

# Swiftplay / Quickplay: you pick two champions and lanes in the lobby, and there is no champ select.
function Update-Slots {
  try { $lb = Lcu $script:client '/lol-lobby/v2/lobby' } catch { $script:state.slots = @(); return }
  # only Swiftplay/Quickplay lobbies: other queues can keep old picks in their slots
  $gc = $lb.gameConfig
  if (-not ($gc -and ([string]$gc.gameMode -eq 'SWIFTPLAY' -or [int]$gc.queueId -in @(480, 490)))) { $script:state.slots = @(); $script:slotKey = ''; return }
  $sl = @(@($lb.localMember.playerSlots) | Where-Object { $_ -and [int]$_.championId -gt 0 } | ForEach-Object { [ordered]@{ c = [string]$script:names[[int]$_.championId]; pos = ([string]$_.positionPreference).ToLowerInvariant() } } | Where-Object { $_.c })
  $k = ($sl | ForEach-Object { $_.c + '/' + $_.pos }) -join ', '
  if ($k -ne $script:slotKey) { $script:slotKey = $k; if ($k) { Say "Lobby picks: $k" 'Green' } }
  $script:state.slots = [object[]]$sl
}

function Update-Game {
  try { $pl = @(Game 'playerlist'); $ap = Game 'activeplayer' } catch { $script:state.game = $null; return }
  if (-not $pl.Count) { $script:state.game = $null; return }
  $gt = 0; $gm = ''; $gmap = 0; try { $gsx = Game 'gamestats'; $gt = [double]$gsx.gameTime; $gm = [string]$gsx.gameMode; $gmap = [int]$gsx.mapNumber } catch {}
  $meP = $pl | Where-Object { ($ap.riotId -and $_.riotId -eq $ap.riotId) -or ($ap.summonerName -and $_.summonerName -eq $ap.summonerName) } | Select-Object -First 1
  if (-not $meP -and $script:lastChamp) { $meP = $pl | Where-Object { $_.championName -eq $script:lastChamp } | Select-Object -First 1 }
  $team = $(if ($meP) { $meP.team } else { '' })
  $players = foreach ($p in $pl) {
    [ordered]@{ c = [string]$p.championName; ally = ($team -and $p.team -eq $team); me = ($meP -and $p.riotId -eq $meP.riotId -and $p.championName -eq $meP.championName); pos = [string]$p.position; smite = (Is-Smite $p); lvl = [int]$p.level; k = [int]$p.scores.kills; d = [int]$p.scores.deaths; cs = [int]$p.scores.creepScore; dead = [bool]$p.isDead; items = [object[]]@(@($p.items) | Where-Object { $_ } | ForEach-Object { [int]$_.itemID }) }
  }
  Add-Champs @($pl | ForEach-Object { [string]$_.championName })
  $script:state.game = [ordered]@{ mode = $gm; map = $gmap; time = [math]::Round($gt); gold = [math]::Floor([double]$ap.currentGold); me = $(if ($meP) { [string]$meP.championName } else { '' }); pos = $(if ($meP) { [string]$meP.position } else { '' }); lvl = [int]$ap.level; st = (V3-Stats $ap); players = [object[]]@($players) }
}

function State-Json {
  $script:state.t = Now-Ms
  $o = [ordered]@{ v = 2; t = $script:state.t; phase = $script:state.phase; mode = $script:state.mode; map = $script:state.map; slots = [object[]]@($script:state.slots); itemsErr = $script:itemsErr; me = $script:state.me; enemies = [object[]]@($script:state.enemies); allies = [object[]]@($script:state.allies); bans = [object[]]@($script:state.bans); champs = $script:state.champs; game = $script:state.game
    brain = 1; practice = [bool]$script:state.practice; lane = $script:state.lane; cands = [object[]]@($script:state.cands); sel = $script:state.sel; selHow = $script:state.selHow; selMode = $script:state.selMode; auto = $script:state.auto; si = (Stand-Ins)
    book = [ordered]@{ n = $script:bookN; v = $script:bookV; at = $script:bookAt }; rates = $script:ratesFrom; card = [bool]$script:settings.card; defMode = $script:settings.mode; admin = $script:isAdmin; v3 = (V3-State) }
  return (ConvertTo-Json -InputObject $o -Compress -Depth 6)
}

# ---------- item list for the in-game buy path (names, costs, recipes, icons), straight from the client ----------
function Items-Js {
  if (-not $script:itemsJs) {
    if (-not $script:client) { return 'window.__dplItems&&window.__dplItems(null);' }
    try {
      $out = [ordered]@{}
      foreach ($x in @(LcuBig $script:client '/lol-game-data/assets/v1/items.json')) { foreach ($i in @($x)) {
        $id = [int]$i.id
        if ($id -le 0 -or $id -ge 10000 -or $i.requiredChampion) { continue }
        $out["$id"] = @([string]$i.name, [int]$i.price, [int]$i.priceTotal, [object[]]@(@($i.from) | Where-Object { $_ } | ForEach-Object { [int]$_ }), [string]$i.iconPath, [bool]$i.inStore)
        $k = Norm $i.name; $prev = $script:itemId[$k]
        if (-not $prev -or ([bool]$i.inStore -and -not $script:itemStore[$prev]) -or ([bool]$i.inStore -eq [bool]$script:itemStore[$prev] -and $id -lt $prev)) { $script:itemId[$k] = $id }
        $script:itemStore[$id] = [bool]$i.inStore
      } }
      $sp = [ordered]@{}; $pk = [ordered]@{}
      try { foreach ($x in @(Lcu $script:client '/lol-game-data/assets/v1/summoner-spells.json')) { foreach ($i in @($x)) { if ($i.name) { $sp[[string]$i.name] = [string]$i.iconPath } } } } catch {}
      try { foreach ($x in @(LcuBig $script:client '/lol-game-data/assets/v1/perks.json')) { foreach ($i in @($x)) { if ($i.name) { $pk[(Norm $i.name)] = [string]$i.iconPath } } } } catch {}
      $all = [ordered]@{ items = $out; spells = $sp; perks = $pk }
      $script:itemsJs = 'window.__dplItems&&window.__dplItems(' + (ConvertTo-Json -InputObject $all -Compress -Depth 5) + ');'
      $script:itemsErr = ''
      Say "Loaded $($out.Count) items for the in-game buy path and item sets." 'DarkGray'
    } catch {
      $msg = $_.Exception.Message
      if ($msg -ne $script:itemsErr) { $script:itemsErr = $msg; Say "Couldn't load the item list: $msg" 'Yellow' }
      return 'window.__dplItems&&window.__dplItems(null);'
    }
  }
  return $script:itemsJs
}

# ---------- set runes and spells (champ select only) ----------
function Ensure-Perks {
  if ($script:styles -and $script:styles.Count) { return }
  $script:perkName = @{}
  foreach ($x in @(Lcu $script:client '/lol-perks/v1/perks')) { foreach ($p in @($x)) { $script:perkName[[int]$p.id] = [string]$p.name } }
  $script:styles = @{}
  foreach ($x in @(Lcu $script:client '/lol-perks/v1/styles')) { foreach ($st in @($x)) {
    $info = [ordered]@{ id = [int]$st.id; name = [string]$st.name; key = @(); rows = New-Object System.Collections.ArrayList; stat = New-Object System.Collections.ArrayList }
    foreach ($slot in @($st.slots)) {
      $ps = [int[]]@(@($slot.perks) | ForEach-Object { [int]$_ })
      if ($slot.type -eq 'kKeyStone') { $info.key = $ps } elseif ($slot.type -eq 'kStatMod') { [void]$info.stat.Add($ps) } else { [void]$info.rows.Add($ps) }
    }
    $script:styles[(Norm $st.name)] = $info
  } }
}

function Find-In($ids, $name) { foreach ($i in $ids) { if ((Norm $script:perkName[$i]) -eq (Norm $name)) { return $i } }; return $null }

# Builds a page the client will accept: every rune looked up in the tree it belongs to, rows in order, shards by row.
function Build-Page($r) {
  Ensure-Perks
  $notes = @()
  $style = $null
  foreach ($stv in $script:styles.Values) { if (Find-In $stv.key $r.ks) { $style = $stv; break } }
  if (-not $style) { $style = $script:styles[(Norm $r.tree)] }
  if (-not $style) { throw "no rune tree has $($r.ks)" }
  $ks = Find-In $style.key $r.ks; if (-not $ks) { $ks = $style.key[0]; $notes += "$($r.ks) isn't in $($style.name), used $($script:perkName[$ks])" }
  $prim = @()
  for ($row = 0; $row -lt $style.rows.Count; $row++) {
    $pick = $null; foreach ($n in @($r.prim)) { $hit = Find-In $style.rows[$row] $n; if ($hit) { $pick = $hit; break } }
    if (-not $pick) { $pick = $style.rows[$row][0]; $notes += "used $($script:perkName[$pick]) in $($style.name) row $($row + 1)" }
    $prim += $pick
  }
  $sub = $script:styles[(Norm $r.tree2)]
  if (-not $sub -or $sub.id -eq $style.id) { foreach ($stv in $script:styles.Values) { if ($stv.id -ne $style.id) { foreach ($n in @($r.sec)) { foreach ($rw in $stv.rows) { if (Find-In $rw $n) { $sub = $stv; break } } ; if ($sub -and $sub.id -ne $style.id) { break } } }; if ($sub -and $sub.id -ne $style.id) { break } } }
  if (-not $sub -or $sub.id -eq $style.id) { throw "can't find the second tree $($r.tree2)" }
  $sec = @(); $usedRows = @()
  foreach ($n in @($r.sec)) { for ($row = 0; $row -lt $sub.rows.Count; $row++) { if ($usedRows -contains $row) { continue }; $hit = Find-In $sub.rows[$row] $n; if ($hit) { $sec += [pscustomobject]@{ row = $row; id = $hit }; $usedRows += $row; break } } }
  for ($row = 0; $sec.Count -lt 2 -and $row -lt $sub.rows.Count; $row++) { if ($usedRows -notcontains $row) { $sec += [pscustomobject]@{ row = $row; id = $sub.rows[$row][0] }; $usedRows += $row; $notes += "used $($script:perkName[$sub.rows[$row][0]]) in $($sub.name)" } }
  $sec = @($sec | Sort-Object row | ForEach-Object { $_.id })
  # shards: match each row by name, using the lab's codes
  $want = @{ ad = 'adaptive'; ap = 'adaptive'; as = 'attackspeed'; ah = 'abilityhaste'; ms = 'movespeed|movementspeed'; hp = 'healthscaling|scalinghealth'; hp65 = '^health$'; ten = 'tenacity' }
  $stat = @()
  for ($row = 0; $row -lt 3; $row++) {
    $opts = $(if ($style.stat.Count -gt $row) { $style.stat[$row] } else { @() })
    $code = [string]@($r.shardCodes)[$row]; $fallback = [int]@($r.shards)[$row]
    $pick = $null
    if ($opts.Count -and $code -and $want[$code]) { foreach ($i in $opts) { if ((Norm $script:perkName[$i]) -match $want[$code]) { $pick = $i; break } } }
    if (-not $pick -and $opts.Count -and ($opts -contains $fallback)) { $pick = $fallback }
    if (-not $pick -and $opts.Count) { $pick = $opts[0]; $notes += "shard row $($row + 1): used $($script:perkName[$pick])" }
    if (-not $pick) { $pick = $fallback }
    $stat += $pick
  }
  return [pscustomobject]@{ primary = $style.id; sub = $sub.id; ids = [int[]](@($ks) + $prim + $sec + $stat); notes = $notes }
}

function Item-Id($name) {
  $k = Norm $name
  $alias = @{ muramana = 'manamune'; seraphsembrace = 'archangelsstaff' }
  if ($alias.ContainsKey($k)) { $k = $alias[$k] }
  if ($script:itemId[$k]) { return $script:itemId[$k] }
  foreach ($key in $script:itemId.Keys) { if ($key.StartsWith($k)) { return $script:itemId[$key] } }
  return $null
}

# Writes (or replaces) one item set called "Daddy Panth Lab ..." for this champion. Your other item sets are sent back unchanged.
function Set-ItemSet($d) {
  if (-not $script:itemsJs) { [void](Items-Js) }
  if (-not $script:itemId.Count) { throw "the item list didn't load ($script:itemsErr)" }
  $sum = Lcu $script:client '/lol-summoner/v1/current-summoner'
  $champId = $script:ids[[string]$d.items.champ]
  $missing = @()
  $blocks = foreach ($b in @($d.items.blocks)) {
    $its = foreach ($it in @($b.items)) { $id = Item-Id $it.n; if ($id) { [ordered]@{ count = [int]$(if ($it.c) { $it.c } else { 1 }); id = "$id" } } else { $missing += [string]$it.n } }
    if (@($its).Count) { [ordered]@{ hideIfSummonerSpell = ''; items = [object[]]@($its); showIfSummonerSpell = ''; type = [string]$b.type } }
  }
  if (-not @($blocks).Count) { throw "none of the build's items matched the client's item list" }
  $title = [string]$d.items.title
  $set = [ordered]@{ associatedChampions = [object[]]@($(if ($champId) { [int]$champId } else { @() })); associatedMaps = [object[]]@(11); blocks = [object[]]@($blocks)
    map = 'any'; mode = 'any'; preferredItemSlots = [object[]]@(); sortrank = 0; startedFrom = 'blank'; title = $title; type = 'custom'; uid = [guid]::NewGuid().ToString() }
  $path = "/lol-item-sets/v1/item-sets/$($sum.summonerId)/sets"
  $cur = Lcu $script:client $path
  $keep = [object[]]@(@($cur.itemSets) | Where-Object { $_ -and -not ([string]$_.title).StartsWith('Daddy Panth Lab') })
  # One-time cleanup you asked for (Nov 25): remove your "Recommended Set for <champion>" copies and keep every other set.
  # They're saved first to item-sets-removed-<date>.json next to this script, so they can be put back.
  $cleaned = @()
  if (-not $script:settings.recCleanup) {
    $cleaned = [object[]]@($keep | Where-Object { ([string]$_.title) -match '^Recommended Set for ' })
    if ($cleaned.Count) {
      $bk = [System.IO.Path]::Combine($PSScriptRoot, ('item-sets-removed-{0}.json' -f (Get-Date -Format 'yyyy-MM-dd')))
      [System.IO.File]::WriteAllText($bk, (ConvertTo-Json -Depth 14 -InputObject ([ordered]@{ removed = (Get-Date -Format 'yyyy-MM-dd HH:mm'); itemSets = $cleaned })), (New-Object System.Text.UTF8Encoding $false))
      $keep = [object[]]@($keep | Where-Object { ([string]$_.title) -notmatch '^Recommended Set for ' })
    }
  }
  # The shop opens on the highest-ranked set for the champion, so rank ours above your own sets (e.g. "Recommended Set for Pantheon")
  $top = 0; foreach ($k in @($keep)) { try { if ([int]$k.sortrank -gt $top) { $top = [int]$k.sortrank } } catch {} }
  $set.sortrank = $top + 1
  $acct = $(if ($cur.accountId) { $cur.accountId } else { $sum.accountId })
  $body = ConvertTo-Json -Compress -Depth 14 -InputObject ([ordered]@{ accountId = $acct; itemSets = [object[]]@($keep + @($set)); timestamp = (Now-Ms) })
  $bodyKB = [math]::Round([Text.Encoding]::UTF8.GetByteCount($body) / 1024)
  try { Lcu $script:client $path 'Put' $body | Out-Null }
  catch {
    $msg = $_.Exception.Message
    if ($msg -notmatch '413|[Tt]oo [Ll]arge') { throw }
    # The client caps the size of one upload, and every upload carries ALL of the account's item sets. Retry with the
    # same sets written compactly: empty fields (blank summoner-spell filters, empty preferred slots) left out.
    $slim = [object[]]@($keep | ForEach-Object { Slim-Set $_ })
    $body2 = ConvertTo-Json -Compress -Depth 14 -InputObject ([ordered]@{ accountId = $acct; itemSets = [object[]]@($slim + @($set)); timestamp = (Now-Ms) })
    $kb2 = [math]::Round([Text.Encoding]::UTF8.GetByteCount($body2) / 1024)
    Log "item set upload refused at $bodyKB KB ($(@($keep).Count) other sets); retrying compact at $kb2 KB. Your other sets: $((@($keep) | ForEach-Object { '{0} ({1})' -f $_.title, ([Text.Encoding]::UTF8.GetByteCount((ConvertTo-Json -Compress -Depth 14 -InputObject $_))) }) -join '; ')"
    try { Lcu $script:client $path 'Put' $body2 | Out-Null }
    catch {
      if ($_.Exception.Message -notmatch '413|[Tt]oo [Ll]arge') { throw }
      throw "League refused the item set: your account already has $(@($keep).Count) item sets ($bodyKB KB) and the client won't take a bigger upload. Delete a few old ones in the client (Collection, then Items) and it works again"
    }
  }
  if (-not $script:settings.recCleanup) {
    $script:settings.recCleanup = $true; Save-Settings
    if ($cleaned.Count) { Say "Removed $($cleaned.Count) of your ""Recommended Set for..."" item sets as you asked, and kept your other $(@($keep).Count). A copy is in item-sets-removed-$(Get-Date -Format 'yyyy-MM-dd').json next to the link." 'Cyan' }
  }
  Start-Sleep -Milliseconds 300
  $chk = Lcu $script:client $path
  $mine = @($chk.itemSets) | Where-Object { $_ -and [string]$_.title -eq $title } | Select-Object -First 1
  if (-not $mine) { throw "the client didn't keep the item set" }
  $n = @(@($mine.blocks) | ForEach-Object { @($_.items) }).Count
  $note = "ok"; if ($missing.Count) { $note = "ok (skipped: $($missing -join ', '))" }
  Say "Item set ""$title"" saved: $n items in $(@($mine.blocks).Count) groups." 'DarkGray'
  return $note
}

# The same item set with empty fields left out (blank summoner-spell filters, empty slot lists, nulls): it shows the same.
function Slim-Set($o) {
  if ($null -eq $o) { return $null }
  if ($o -is [string] -or $o -is [ValueType]) { return $o }
  if ($o -is [System.Collections.IEnumerable] -and -not ($o -is [System.Collections.IDictionary])) { return , [object[]]@($o | ForEach-Object { Slim-Set $_ }) }   # the comma keeps a one-item list a list
  $out = [ordered]@{}
  $props = $(if ($o -is [System.Collections.IDictionary]) { $o.Keys | ForEach-Object { @{ Name = $_; Value = $o[$_] } } } else { $o.PSObject.Properties | ForEach-Object { @{ Name = $_.Name; Value = $_.Value } } })
  foreach ($p in $props) {
    $v = $p.Value
    if ($null -eq $v) { continue }
    if ($p.Name -in @('hideIfSummonerSpell', 'showIfSummonerSpell') -and [string]$v -eq '') { continue }
    if ($p.Name -eq 'preferredItemSlots' -and @($v).Count -eq 0) { continue }
    $out[$p.Name] = Slim-Set $v
  }
  return $out
}

function Apply-Loadout($d) {
  $res = [ordered]@{ ok = $true; key = [string]$d.key; runes = ''; spells = ''; items = '' }
  if (-not $script:client -or $script:state.phase -ne 'ChampSelect') { $res.ok = $false; $res.runes = 'not in champ select'; return $res }
  if ($script:state.mode -and $script:state.mode -notin @('CLASSIC', 'SWIFTPLAY') -and $script:state.map -ne 11) { $res.ok = $false; $res.runes = "this is $($script:state.mode), not Summoner's Rift, so nothing was changed"; return $res }
  if ($d.runes) {
    try {
      $pg = Build-Page $d.runes
      $old = @(Lcu $script:client '/lol-perks/v1/pages') | Where-Object { $_.name -eq $PageName } | Select-Object -First 1
      if ($old) { Lcu $script:client "/lol-perks/v1/pages/$($old.id)" 'Delete' | Out-Null }
      $body = ConvertTo-Json -Compress -Depth 4 -InputObject ([ordered]@{ name = $PageName; primaryStyleId = $pg.primary; subStyleId = $pg.sub; selectedPerkIds = $pg.ids; current = $true })
      try { $new = Lcu $script:client '/lol-perks/v1/pages' 'Post' $body } catch { throw 'no free rune page: delete one page in the client and the lab will use that slot' }
      $names = ($pg.ids | ForEach-Object { $script:perkName[$_] }) -join ', '
      if ($new -and $null -ne $new.isValid -and -not $new.isValid) { throw "the client says this page isn't valid: $names" }
      $script:myPageId = [string]$new.id; $script:fixedAfterLock = $false
      $okPage = $false
      for ($try = 0; $try -lt 3 -and $new -and $new.id -and -not $okPage; $try++) {
        try { Lcu $script:client '/lol-perks/v1/currentpage' 'Put' ([string]$new.id) | Out-Null } catch {}
        Start-Sleep -Milliseconds 350
        try { $cp = Lcu $script:client '/lol-perks/v1/currentpage'; $okPage = ([string]$cp.id -eq [string]$new.id); $shown = [string]$cp.name } catch {}
      }
      if (-not $okPage) { throw "made the ""$PageName"" page, but the client kept ""$shown"" selected: pick ""$PageName"" in the rune page list" }
      $res.runes = 'ok'
      if ($pg.notes.Count) { Say "Rune note: $($pg.notes -join '; ')" 'DarkGray' }
    } catch { $res.ok = $false; $res.runes = $_.Exception.Message }
  }
  if ($d.spells) {
    try {
      $a = [int]@($d.spells)[0]; $b = [int]@($d.spells)[1]
      $flashOnF = ($script:mySpells[1] -eq 4)
      if (($a -eq 4 -and $flashOnF) -or ($b -eq 4 -and -not $flashOnF -and $script:mySpells[0] -eq 4)) { $t = $a; $a = $b; $b = $t }   # Flash stays on the key you use
      Lcu $script:client '/lol-champ-select/v1/session/my-selection' 'Patch' (ConvertTo-Json -Compress -InputObject ([ordered]@{ spell1Id = $a; spell2Id = $b })) | Out-Null
      Start-Sleep -Milliseconds 250
      $chk = Lcu $script:client '/lol-champ-select/v1/session'; $m2 = @($chk.myTeam) | Where-Object { $_.cellId -eq $chk.localPlayerCellId } | Select-Object -First 1
      if ($m2) { $script:mySpells = @([int]$m2.spell1Id, [int]$m2.spell2Id) }
      if ($m2 -and -not (([int]$m2.spell1Id -eq $a -and [int]$m2.spell2Id -eq $b))) { throw 'the client refused that pair of spells' }
      $res.spells = 'ok'
    } catch { $res.ok = $false; $res.spells = $_.Exception.Message }
  }
  if ($d.items) {
    try { $res.items = [string](Set-ItemSet $d) } catch { $res.ok = $false; $res.items = $_.Exception.Message }
  }
  $what = @(); if ($d.runes) { $what += 'rune page' }; if ($d.spells) { $what += 'spells' }; if ($d.items) { $what += 'item set' }
  if ($res.ok) { Say "Set your $($what -join ', '): $($d.label)" 'Green' } else { Say "Couldn't set everything ($($d.label)): runes $($res.runes); spells $($res.spells); items $($res.items)" 'Yellow' }
  return $res
}

# ---------- the link's own brain: who's in your lane, and your loadout set without the browser ----------
# Role rates: how often each champion is played in each role, from the League client's own champion-statistics data.
$RoleKeys = @('TOP', 'JUNGLE', 'MIDDLE', 'BOTTOM', 'UTILITY')
$RatesPath = [System.IO.Path]::Combine($PSScriptRoot, 'role-rates.json')
$BookPath = [System.IO.Path]::Combine($PSScriptRoot, 'book.json')
$SettingsPath = [System.IO.Path]::Combine($PSScriptRoot, 'settings.json')
$script:rates = $null; $script:ratesFrom = ''; $script:ratesTried = $false
$script:book = $null; $script:bookV = ''; $script:bookN = 0; $script:bookAt = ''
$script:settings = [ordered]@{ mode = 'burst'; modes = @{}; card = $true; auto = $true; recCleanup = $false; hud = $true }
$script:choice = $null          # what you picked this champ select: @{ c; mode }
$script:csId = ''               # changes every champ select
$script:auto = $null            # the last loadout the link set (or tried to)
$script:autoKey = ''; $script:autoTry = 0; $script:autoNext = [datetime]::MinValue; $script:selSince = [datetime]::MinValue; $script:selKey = ''
$script:hubSeen = [datetime]::MinValue
$script:enemyCells = @()        # @{ c; ban } per enemy cell with a champion

function Parse-Json-Big([string]$txt) {
  if ($IsCore) { return (ConvertFrom-Json -InputObject $txt -AsHashtable) }
  Add-Type -AssemblyName System.Web.Extensions
  $ser = New-Object System.Web.Script.Serialization.JavaScriptSerializer
  $ser.MaxJsonLength = [int]::MaxValue; $ser.RecursionLimit = 256
  return $ser.DeserializeObject($txt)
}

function Load-Settings {
  try { if (Test-Path -LiteralPath $SettingsPath) { $j = Get-Content -LiteralPath $SettingsPath -Raw | ConvertFrom-Json; if ($j.mode -in @('burst', 'math', 'ladder')) { $script:settings.mode = [string]$j.mode }; if ($j.modes) { foreach ($p in $j.modes.PSObject.Properties) { if ([string]$p.Value -in @('burst', 'math', 'ladder')) { $script:settings.modes[$p.Name] = [string]$p.Value } } }; if ($null -ne $j.card) { $script:settings.card = [bool]$j.card }; if ($null -ne $j.auto) { $script:settings.auto = [bool]$j.auto }; if ($null -ne $j.recCleanup) { $script:settings.recCleanup = [bool]$j.recCleanup }; if ($null -ne $j.hud) { $script:settings.hud = [bool]$j.hud } } } catch {}
}
function Save-Settings { try { ConvertTo-Json -InputObject $script:settings | Set-Content -LiteralPath $SettingsPath -Encoding UTF8 } catch {} }

# The champion-statistics script holds an object like TOP:{266:.012,...},JUNGLE:{...},... (keys may or may not be quoted).
function Parse-Rates([string]$txt) {
  $out = @{}
  foreach ($m in [regex]::Matches($txt, '["'']?(TOP|JUNGLE|MIDDLE|BOTTOM|SUPPORT|UTILITY)["'']?\s*:\s*\{([^{}]{200,})\}')) {
    $role = $m.Groups[1].Value; if ($role -eq 'SUPPORT') { $role = 'UTILITY' }
    if ($out.ContainsKey($role)) { continue }
    $h = @{}
    foreach ($p in [regex]::Matches($m.Groups[2].Value, '["'']?(\d+)["'']?\s*:\s*([0-9.eE+-]+)')) {
      $v = 0.0
      if ([double]::TryParse($p.Groups[2].Value, [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$v)) { $h["$([int]$p.Groups[1].Value)"] = $v }
    }
    if ($h.Count -ge 20) { $out[$role] = $h }
  }
  foreach ($r in $RoleKeys) { if (-not $out.ContainsKey($r)) { return $null } }
  return $out
}

function Load-Rates {
  if ($script:ratesTried) { return }
  $script:ratesTried = $true
  $cached = $null
  try {
    if (Test-Path -LiteralPath $RatesPath) {
      $j = Parse-Json-Big (Get-Content -LiteralPath $RatesPath -Raw)
      if ($j -and $j['rates']) { $cached = $j; $script:rates = $j['rates']; $script:ratesFrom = "saved copy from $($j['at'])" }
      $age = (Get-Date) - (Get-Item -LiteralPath $RatesPath).LastWriteTime
      if ($cached -and $age.TotalDays -lt 4) { Say "Role rates: $($script:ratesFrom)." 'DarkGray'; return }
    }
  } catch {}
  $txt = $null; $from = ''
  foreach ($p in @('/fe/lol-champion-statistics/rcp-fe-lol-champion-statistics.js', '/fe/lol-champion-statistics/index.js')) {
    if ($txt) { break }
    if (-not $script:client) { break }
    try {
      $auth = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("riot:$($script:client.Token)"))
      $q = @{ Uri = "https://127.0.0.1:$($script:client.Port)$p"; Headers = @{ Authorization = $auth }; UseBasicParsing = $true; TimeoutSec = 8 }
      if ($IsCore) { $q.SkipCertificateCheck = $true }
      $r = Invoke-WebRequest @q
      $t = $r.Content; if ($t -is [byte[]]) { $t = [Text.Encoding]::UTF8.GetString($t) }
      if (Parse-Rates $t) { $txt = $t; $from = 'the League client' }
    } catch {}
  }
  if (-not $txt) {
    try {
      $r = Invoke-WebRequest -Uri 'https://raw.communitydragon.org/latest/plugins/rcp-fe-lol-champion-statistics/global/default/rcp-fe-lol-champion-statistics.js' -UseBasicParsing -TimeoutSec 12
      $t = $r.Content; if ($t -is [byte[]]) { $t = [Text.Encoding]::UTF8.GetString($t) }
      if (Parse-Rates $t) { $txt = $t; $from = 'CommunityDragon (the client''s champion-statistics data)' }
    } catch { Log "role rates download failed: $($_.Exception.Message)" }
  }
  if ($txt) {
    $script:rates = Parse-Rates $txt; $script:ratesFrom = $from
    try { ConvertTo-Json -Compress -Depth 4 -InputObject ([ordered]@{ at = (Get-Date -Format 'yyyy-MM-dd'); from = $from; rates = $script:rates }) | Set-Content -LiteralPath $RatesPath -Encoding UTF8 } catch {}
    Say "Role rates loaded from $from ($($script:rates['TOP'].Count) champions)." 'DarkGray'
  } elseif ($cached) { Say "Role rates: couldn't refresh, using the $($script:ratesFrom)." 'DarkGray' }
  else { $script:ratesFrom = 'champion classes (role rates unavailable)'; Say 'Role rates unavailable: guessing lanes from champion classes instead.' 'Yellow' }
}

# chance of each role (TOP, JUNGLE, MIDDLE, BOTTOM, UTILITY) for a champion, adding up to 1
function Role-Q($name) {
  $q = New-Object double[] 5
  $id = $script:ids[$name]
  if ($script:rates -and $id) {
    for ($i = 0; $i -lt 5; $i++) { $v = $script:rates[$RoleKeys[$i]]["$id"]; if ($v) { $q[$i] = [double]$v } }
  }
  $sum = 0.0; foreach ($v in $q) { $sum += $v }
  if ($sum -le 0) {
    $w = @{ fighter = @(1.4, 1.0, 0.6, 0.1, 0.2); tank = @(1.3, 1.0, 0.4, 0.05, 0.9); mage = @(0.4, 0.3, 1.6, 0.3, 0.9); assassin = @(0.6, 1.2, 1.5, 0.1, 0.2); marksman = @(0.2, 0.1, 0.4, 2.2, 0.1); support = @(0.1, 0.1, 0.4, 0.1, 2.2) }
    foreach ($r in @($script:roles[$name])) { $x = $w[[string]$r]; if ($x) { for ($i = 0; $i -lt 5; $i++) { $q[$i] += $x[$i] } } }
    $sum = 0.0; foreach ($v in $q) { $sum += $v }
    if ($sum -le 0) { for ($i = 0; $i -lt 5; $i++) { $q[$i] = 1 }; $sum = 5 }
  }
  for ($i = 0; $i -lt 5; $i++) { $q[$i] = 0.004 + $q[$i] / $sum }
  return $q
}

# Places every enemy pick in a different role at once (all orders weighed), so their jungler isn't mistaken for
# your laner. An enemy's ban is a small clue: players usually ban champions from their own lane.
function Lane-Odds($myRole) {
  $cells = @($script:enemyCells)
  $k = $cells.Count
  if ($k -eq 0 -or $myRole -lt 0) { return @() }
  $allQ = @()   # (PowerShell names ignore case: keep this apart from $one)
  foreach ($cell in $cells) {
    $one = Role-Q $cell.c
    if ($cell.ban) { $bq = Role-Q $cell.ban; for ($i = 0; $i -lt 5; $i++) { $one[$i] = $one[$i] * (0.55 + $bq[$i]) } }
    $allQ += , $one
  }
  $marg = New-Object double[] $k
  $script:oddsTotal = 0.0
  $walk = {
    param($i, $used, $w, $roleOf)
    if ($i -eq $k) {
      $script:oddsTotal += $w
      for ($j = 0; $j -lt $k; $j++) { if ($roleOf[$j] -eq $myRole) { $marg[$j] += $w } }
      return
    }
    for ($r = 0; $r -lt 5; $r++) {
      if ($used -band (1 -shl $r)) { continue }
      $roleOf[$i] = $r
      & $walk ($i + 1) ($used -bor (1 -shl $r)) ($w * $allQ[$i][$r]) $roleOf
    }
  }
  & $walk 0 0 1.0 (New-Object int[] $k)
  $out = for ($j = 0; $j -lt $k; $j++) { [ordered]@{ c = $cells[$j].c; p = [math]::Round($marg[$j] / [math]::Max($script:oddsTotal, 1e-12), 3); ban = $cells[$j].ban } }
  return @($out | Sort-Object { - $_.p })
}

# stand-in opponents for a Practice Tool test, most common first, only ones the book has
function Practice-Opps($champ, $lane) {
  $pref = @{ top = @('Darius', 'Garen', 'Aatrox', 'Sett', 'Renekton', 'Jax', 'Fiora', 'Riven', 'Camille', 'Malphite'); mid = @('Ahri', 'Syndra', 'Zed', 'Yasuo', 'Viktor', 'Sylas', 'Orianna'); sup = @('Thresh', 'Nautilus', 'Lulu', 'Karma', 'Leona', 'Bard') }[$lane]
  $out = @(@($pref) | Where-Object { $_ -and (Book-Entry $champ $lane $_) })
  if (-not $out.Count -and $script:book) { $out = @($script:book['e'].Keys | Where-Object { $_ -like "$champ|$lane|*" } | ForEach-Object { $_.Split('|')[2] } | Sort-Object | Select-Object -First 6) }
  return $out
}

function Lane-Of($pos) { switch (([string]$pos).ToLowerInvariant()) { 'top' { 'top' } 'middle' { 'mid' } 'mid' { 'mid' } 'utility' { 'sup' } 'support' { 'sup' } default { '' } } }
function Role-Index($pos) { switch (([string]$pos).ToLowerInvariant()) { 'top' { 0 } 'jungle' { 1 } 'middle' { 2 } 'mid' { 2 } 'bottom' { 3 } 'utility' { 4 } 'support' { 4 } default { -1 } } }
$ModeName = @{ burst = 'Max burst'; math = 'Math'; ladder = 'Ladder' }

function Book-Entry($champ, $lane, $opp) {
  if (-not $script:book -or -not $champ -or -not $lane -or -not $opp) { return $null }
  $e = $script:book['e']; if (-not $e) { return $null }
  $key = "$champ|$lane|$opp"
  if ($e.ContainsKey($key)) { return $e[$key] }
  return $null
}

# An opponent the lab has no data for (say Nocturne top): use the build against the closest opponent it does have
# (same main class first, then shared classes; most-played first on a tie), so runes, items and the in-game panel still work.
$script:siCache = @{}; $script:clList = $null; $script:clV = ''
function Book-Lanes {
  if ($script:clV -ne $script:bookV -or $null -eq $script:clList) {
    $script:clV = $script:bookV; $script:siCache = @{}
    $script:clList = @(@($script:book['e'].Keys) | ForEach-Object { $p = $_.Split('|'); "$($p[0])|$($p[1])" } | Sort-Object -Unique)
  }
  return $script:clList
}
function Stand-In($champ, $lane, $opp) {
  if (-not $script:book -or -not $champ -or -not $lane -or -not $opp) { return '' }
  if (Book-Entry $champ $lane $opp) { return [string]$opp }
  [void](Book-Lanes)
  $k = "$champ|$lane|$opp"; if ($script:siCache.ContainsKey($k)) { return $script:siCache[$k] }
  $cands = @()
  $o = $script:book['o']; if ($o -and $o["$champ|$lane"]) { $cands = @(@($o["$champ|$lane"]) | Where-Object { Book-Entry $champ $lane $_ }) }
  if (-not $cands.Count) { $cands = @(@($script:book['e'].Keys) | Where-Object { $_.StartsWith("$champ|$lane|") } | ForEach-Object { $_.Split('|')[2] } | Sort-Object) }
  $ro = @(@($script:roles[[string]$opp]) | Where-Object { $_ } | ForEach-Object { ([string]$_).ToLowerInvariant() })
  $best = ''; $bs = -1
  foreach ($c in $cands) {
    $rc = @(@($script:roles[[string]$c]) | Where-Object { $_ } | ForEach-Object { ([string]$_).ToLowerInvariant() })
    $s = 0; if ($ro.Count -and $rc.Count -and $ro[0] -eq $rc[0]) { $s += 3 }; foreach ($r in $ro) { if ($rc -contains $r) { $s += 1 } }
    if ($s -gt $bs) { $bs = $s; $best = [string]$c }
  }
  $script:siCache[$k] = $best; return $best
}
# for the lab: every champion in this game that a lab has no data for, and who stands in for it
function Stand-Ins {
  $si = @{}
  if (-not $script:book -or -not $script:state.champs) { return $si }
  foreach ($n in @($script:state.champs.Keys)) { foreach ($cl in (Book-Lanes)) { $p = $cl.Split('|'); if (-not (Book-Entry $p[0] $p[1] $n)) { $x = Stand-In $p[0] $p[1] $n; if ($x) { $si["$cl|$n"] = $x } } } }
  return $si
}

function Load-Book {
  try {
    if (Test-Path -LiteralPath $BookPath) {
      $b = Parse-Json-Big ([IO.File]::ReadAllText($BookPath))
      if ($b -and $b['e']) { $script:book = $b; $script:bookV = [string]$b['v']; $script:bookN = $b['e'].Count; $script:bookAt = [string]$b['at']; Say "Loadout book: $($script:bookN) matchups (saved $($script:bookAt))." 'DarkGray' }
    }
  } catch { Log "book.json didn't load: $($_.Exception.Message)" }
}

function Save-Book([string]$txt) {
  $b = Parse-Json-Big $txt
  if (-not $b -or -not $b['e']) { throw 'empty book' }
  $script:book = $b; $script:bookV = [string]$b['v']; $script:bookN = $b['e'].Count; $script:bookAt = [string]$b['at']
  [IO.File]::WriteAllText($BookPath, $txt, (New-Object System.Text.UTF8Encoding $false))
  Say "Loadout book saved: $($script:bookN) matchups from the lab. The link can now set your loadout even with the lab closed." 'DarkGray'
}

# Every poll in champ select: work out the lane opponent, then set the loadout for it from the book.
function Brain {
  $st = $script:state
  if ($st.phase -ne 'ChampSelect' -or -not $st.me) { $st.cands = @(); $st.sel = ''; return }
  Load-Rates
  $me = $st.me; $lane = Lane-Of $me.pos; $role = Role-Index $me.pos
  $st.practice = ($st.mode -eq 'PRACTICETOOL')
  if ($st.practice) {
    # Practice Tool has no lanes or enemies: test the whole chain against a stand-in opponent you can switch
    $lane = $(if ($script:choice -and $script:choice.lane) { $script:choice.lane } else { 'top' })
    $opps = @(Practice-Opps $me.champ $lane)
    $st.cands = [object[]]@($opps | Select-Object -First 5 | ForEach-Object { [ordered]@{ c = $_; p = 0 } })
    $sel = $(if ($opps.Count) { $opps[0] } else { '' }); $how = 'test'
    if ($script:choice -and $script:choice.c -and (Book-Entry $me.champ $lane $script:choice.c)) { $sel = $script:choice.c; $how = 'you' }
  } else {
  $odds = @(Lane-Odds $role)
  $st.cands = [object[]]@($odds | Select-Object -First 5)
  $guess = $(if ($odds.Count -and $odds[0].p -ge 0.2) { $odds[0].c } else { '' })
  $sel = $guess; $how = 'guess'
  if ($script:choice -and $script:choice.c -and ($st.enemies -contains $script:choice.c)) { $sel = $script:choice.c; $how = 'you' }
  }
  $mode = $script:settings.mode; if ($script:settings.modes -and $me.champ -and $script:settings.modes[[string]$me.champ]) { $mode = $script:settings.modes[[string]$me.champ] }; if ($script:choice -and $script:choice.mode) { $mode = $script:choice.mode }
  $st.sel = $sel; $st.selHow = $how; $st.selMode = $mode; $st.lane = $lane
  if (-not $sel -or -not $lane -or -not $me.champ) { return }
  $as = $sel; $entry = Book-Entry $me.champ $lane $sel
  if (-not $entry) { $as = Stand-In $me.champ $lane $sel; if ($as) { $entry = Book-Entry $me.champ $lane $as } }
  if (-not $entry) { $st.auto = [ordered]@{ ok = $false; none = "No plan for $($me.champ) $lane vs $sel in the lab's data."; key = '' }; return }
  if ($as -ne $sel -and $script:siSaid -ne "$($me.champ)|$lane|$sel") { $script:siSaid = "$($me.champ)|$lane|$sel"; Say "$sel isn't in the $($me.champ) $lane data, so using the build vs $as (closest match)." 'DarkGray' }
  $key = "$($me.champ)|$lane|$as|$mode"
  if (-not $script:settings.auto) { $st.auto = [ordered]@{ ok = $false; none = 'Setting your loadout automatically is off (turn it on in the lab).'; key = '' }; return }
  if ($key -ne $script:selKey) { $script:selKey = $key; $script:selSince = Get-Date }
  if ($key -eq $script:autoKey -and $script:auto -and $script:auto.ok) { return }
  if ($key -eq $script:autoKey -and (Get-Date) -lt $script:autoNext) { return }
  if (((Get-Date) - $script:selSince).TotalMilliseconds -lt 700) { return }   # let a burst of picks settle
  if ($key -ne $script:autoKey) { $script:autoTry = 0 }
  if ($script:autoTry -ge 4) { return }
  $txt = $entry[$mode]; if (-not $txt) { $txt = $entry['math'] }; if (-not $txt) { $txt = $entry['burst'] }
  if (-not $txt) { return }
  $d = ConvertFrom-Json ([string]$txt)
  $d | Add-Member -NotePropertyName key -NotePropertyValue $key -Force
  if ($as -ne $sel -and $d.items -and $d.items.title) { $t = ("Daddy Panth Lab: $($me.champ) vs $sel") -replace '[^\x20-\x7e]', '-'; $d.items.title = $t.Substring(0, [math]::Min(60, $t.Length)); $d.label = "$($d.label) (closest match to $sel)" }
  $script:autoKey = $key; $script:autoTry++
  $r = Apply-Loadout $d
  $script:auto = [ordered]@{ ok = [bool]$r.ok; key = $key; c = $as; vs = $sel; mode = $mode; label = [string]$d.label; runes = $r.runes; spells = $r.spells; items = $r.items; at = (Now-Ms) }
  $st.auto = $script:auto
  if (-not $r.ok) { $script:autoNext = (Get-Date).AddSeconds(4) }
}

# ---------- the check-in card on top of the League client ----------
$script:card = $null; $script:cardKey = ''; $script:cardHidden = ''
function Card-Init {
  if ($script:card -or $script:cardFailed -or $IsCore) { return }
  try {
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    if (-not ('DPL.Card' -as [type])) {
      Add-Type -ReferencedAssemblies System.Windows.Forms, System.Drawing -TypeDefinition @"
using System.Windows.Forms;
namespace DPL {
  public class Card : Form {
    protected override bool ShowWithoutActivation { get { return true; } }
    protected override CreateParams CreateParams { get { CreateParams cp = base.CreateParams; cp.ExStyle |= 0x08000000 | 0x00000080 | 0x00000008; return cp; } }
  }
}
"@
    }
    $f = New-Object DPL.Card
    $f.FormBorderStyle = 'None'; $f.TopMost = $true; $f.ShowInTaskbar = $false; $f.StartPosition = 'Manual'
    $f.BackColor = [System.Drawing.Color]::FromArgb(14, 16, 22); $f.ForeColor = [System.Drawing.Color]::FromArgb(230, 230, 235)
    $f.Padding = New-Object System.Windows.Forms.Padding 2
    $f.AutoSize = $true; $f.AutoSizeMode = 'GrowAndShrink'
    $p = New-Object System.Windows.Forms.FlowLayoutPanel
    $p.FlowDirection = 'TopDown'; $p.AutoSize = $true; $p.AutoSizeMode = 'GrowAndShrink'; $p.WrapContents = $false
    $p.Padding = New-Object System.Windows.Forms.Padding 10; $p.BackColor = $f.BackColor
    $f.Controls.Add($p)
    $f.Add_Paint({ param($s, $e) $pen = New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(212, 32, 46)), 2; $e.Graphics.DrawRectangle($pen, 1, 1, $s.Width - 2, $s.Height - 2) })
    $script:card = $f; $script:cardPanel = $p
  } catch { $script:cardFailed = $true; Log "check-in card unavailable: $($_.Exception.Message)" }
}

function Card-Button($text, $tag, $on) {
  $b = New-Object System.Windows.Forms.Button
  $b.Text = $text; $b.Tag = $tag; $b.AutoSize = $true; $b.FlatStyle = 'Flat'; $b.Cursor = [System.Windows.Forms.Cursors]::Hand
  $b.Font = New-Object System.Drawing.Font('Segoe UI', 9, $(if ($on) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }))
  $b.FlatAppearance.BorderColor = $(if ($on) { [System.Drawing.Color]::FromArgb(212, 32, 46) } else { [System.Drawing.Color]::FromArgb(60, 64, 76) })
  $b.BackColor = $(if ($on) { [System.Drawing.Color]::FromArgb(60, 14, 20) } else { [System.Drawing.Color]::FromArgb(24, 27, 36) })
  $b.ForeColor = [System.Drawing.Color]::FromArgb(235, 235, 240)
  $b.Margin = New-Object System.Windows.Forms.Padding 0, 0, 6, 0
  $b.Add_Click({ param($s, $e) $t = [string]$s.Tag
    if ($t -eq 'x') { $script:cardHidden = $script:csId; Card-Update; return }
    if ($t.StartsWith('m:')) { Choose $null $t.Substring(2) 'card' } else { Choose $t.Substring(2) $null 'card' }
  })
  return $b
}
function Card-Label($text, $size, $bold, $dim) {
  $l = New-Object System.Windows.Forms.Label
  $l.Text = $text; $l.AutoSize = $true; $l.MaximumSize = New-Object System.Drawing.Size 420, 0
  $l.Font = New-Object System.Drawing.Font('Segoe UI', $size, $(if ($bold) { [System.Drawing.FontStyle]::Bold } else { [System.Drawing.FontStyle]::Regular }))
  $l.ForeColor = $(if ($dim) { [System.Drawing.Color]::FromArgb(150, 154, 166) } else { [System.Drawing.Color]::FromArgb(236, 236, 241) })
  $l.Margin = New-Object System.Windows.Forms.Padding 0, 0, 0, 4
  return $l
}
function Card-Row { $r = New-Object System.Windows.Forms.FlowLayoutPanel; $r.AutoSize = $true; $r.AutoSizeMode = 'GrowAndShrink'; $r.WrapContents = $false; $r.Margin = New-Object System.Windows.Forms.Padding 0, 2, 0, 6; return $r }

function Card-Update {
  if ($script:cardFailed) { return }
  $st = $script:state
  $show = $script:settings.card -and $st.phase -eq 'ChampSelect' -and $st.me -and $st.me.champ -and $st.lane -and $script:bookN -gt 0 -and $script:cardHidden -ne $script:csId -and @($st.cands).Count
  if (-not $show) { if ($script:card -and $script:card.Visible) { $script:card.Hide() }; $script:cardKey = ''; return }
  Card-Init; if (-not $script:card) { return }
  $a = $script:auto
  $key = @($st.me.champ, $st.lane, $st.sel, $st.selMode, (@($st.cands) | ForEach-Object { "$($_.c):$($_.p)" }) -join ',', $(if ($a) { "$($a.key)/$($a.ok)/$($a.runes)" } else { '' }), $(if ($st.auto) { $st.auto.none } else { '' })) -join '|'
  if ($key -eq $script:cardKey -and $script:card.Visible) { return }
  $script:cardKey = $key
  $p = $script:cardPanel; $p.SuspendLayout(); $p.Controls.Clear()
  $laneName = @{ top = 'top'; mid = 'mid'; sup = 'support' }[$st.lane]
  $top = @($st.cands | Where-Object { $_.c -eq $st.sel } | Select-Object -First 1)
  $pct = $(if ($top.Count -and $st.selHow -eq 'guess') { " ($([math]::Round($top[0].p * 100))% sure)" } else { '' })
  $head = Card-Row
  $head.Controls.Add((Card-Label $(if ($st.practice) { "PRACTICE TOOL TEST  ·  $($st.me.champ) $laneName" } else { "DADDY PANTH  ·  $($st.me.champ) $laneName" }) 8 $true $true))
  $x = Card-Button '×' 'x' $false; $x.Margin = New-Object System.Windows.Forms.Padding 12, 0, 0, 0; $head.Controls.Add($x)
  $p.Controls.Add($head)
  if ($st.sel) {
    $q = $(if ($st.practice) { "Testing vs $($st.sel)" } elseif ($st.selHow -eq 'you') { "vs $($st.sel) (your pick)" } else { "$($st.sel) $laneName?$pct" })
    $p.Controls.Add((Card-Label $q 13 $true $false))
  } else { $p.Controls.Add((Card-Label "Their $laneName laner isn't clear yet." 11 $true $false)) }
  $line = ''
  if ($st.auto -and $st.auto.none) { $line = $st.auto.none }
  elseif ($a -and $a.c -eq $st.sel -and $a.mode -eq $st.selMode) {
    if ($a.ok) { $line = "Set: $($ModeName[$a.mode]) runes, spells and build vs $($a.c)." } else { $line = "Couldn't set everything: $(@($a.runes, $a.spells, $a.items | Where-Object { $_ -and $_ -notmatch '^ok' }) -join '; ')" }
  } elseif ($st.sel) { $line = "Setting $($ModeName[$st.selMode]) vs $($st.sel)…" }
  if ($line) { $p.Controls.Add((Card-Label $line 9 $false $true)) }
  $others = @($st.cands | Where-Object { $_.c -ne $st.sel -and ($st.practice -or $_.p -ge 0.04) } | Select-Object -First 4)
  if ($others.Count) {
    $p.Controls.Add((Card-Label $(if ($st.practice) { 'Test another opponent' } else { 'Someone else?' }) 8 $false $true))
    $r1 = Card-Row
    foreach ($o in $others) { $r1.Controls.Add((Card-Button $(if ($st.practice) { $o.c } else { "$($o.c) $([math]::Round($o.p * 100))%" }) ("c:" + $o.c) $false)) }
    $p.Controls.Add($r1)
  }
  $p.Controls.Add((Card-Label 'Runes' 8 $false $true))
  $r2 = Card-Row
  $entry = Book-Entry $st.me.champ $st.lane (Stand-In $st.me.champ $st.lane $st.sel)
  foreach ($m in @('burst', 'math', 'ladder')) { if ($entry -and -not $entry[$m]) { continue }; $r2.Controls.Add((Card-Button $ModeName[$m] ("m:" + $m) ($m -eq $st.selMode))) }
  $p.Controls.Add($r2)
  $p.ResumeLayout()
  $wa = [System.Windows.Forms.Screen]::PrimaryScreen.WorkingArea
  if (-not $script:card.Visible) { $script:card.Show() }
  $script:card.PerformLayout()
  $script:card.Location = New-Object System.Drawing.Point ($wa.Right - $script:card.Width - 24), ($wa.Top + 90)
  $script:card.Invalidate()
}

# a choice from the check-in card or the lab: an opponent, a rune style, or both
function Choose($c, $mode, $from, $lane) {
  if ($script:state.phase -ne 'ChampSelect') { return }
  if (-not $script:choice) { $script:choice = @{ c = ''; mode = ''; lane = '' } }
  if ($lane -and $lane -in @('top', 'mid', 'sup')) { $script:choice.lane = [string]$lane }
  if ($c) { $script:choice.c = [string]$c }
  if ($mode -and $mode -in @('burst', 'math', 'ladder')) { $script:choice.mode = [string]$mode }
  $what = @(); if ($c) { $what += "vs $c" }; if ($mode) { $what += $ModeName[[string]$mode] }
  Say "You chose ($from): $($what -join ', ')." 'Cyan'
  $script:autoTry = 0; $script:autoNext = [datetime]::MinValue
  Brain; Card-Update
}

function Report {
  $st = $script:state
  $line = switch ($st.phase) {
    'NoClient' { 'Waiting for the League client to open... (if League is already open, see the yellow lines)' }
    'ChampSelect' {
      $m = $st.me; $who = $(if ($m -and $m.champ) { "$($m.champ)$(if ($m.locked) { ' (locked)' } else { ' (hovering)' })" } else { 'no champion yet' })
      $lane = $(if ($m -and $m.pos) { $m.pos } else { 'no lane' })
      "Champ select: $who, $lane. Enemies: $(if ($st.enemies.Count) { $st.enemies -join ', ' } else { 'none locked yet' })"
    }
    { $_ -in @('GameStart', 'InProgress', 'Reconnect') } {
      $g = $st.game
      if (-not $g) { 'Game loading. The lab checks the real lanes as soon as the game is up.' }
      else {
        $opp = @($g.players) | Where-Object { -not $_.ally -and $g.pos -and $_.pos -eq $g.pos } | Select-Object -First 1
        "In game: $($g.me) $($g.pos.ToLower())$(if ($opp) { " vs $($opp.c)" } else { '' }). The lab shows your next buy."
      }
    }
    default { "League client found ($($st.phase)). The lab fills in when champ select starts." }
  }
  if ($line -ne $script:lastLine) { $script:lastLine = $line; Say $line $(if ($st.phase -eq 'ChampSelect') { 'Green' } elseif ($st.phase -eq 'NoClient') { 'DarkGray' } else { 'Cyan' }) }
}

# ======================================================================================================
# v3: which account you're signed in to, a log of your games (match + timeline from the client's own
# match history), the lane tag from the live game, and the in-game kill-line overlay the lab feeds.
# Everything stays on this PC: games\<gameId>.json and accounts.json next to this script.
# ======================================================================================================
$GamesDir = [System.IO.Path]::Combine($PSScriptRoot, 'games')
$AcctsPath = [System.IO.Path]::Combine($PSScriptRoot, 'accounts.json')
$TagsPath = [System.IO.Path]::Combine($GamesDir, 'tags.json')
$script:acct = $null; $script:acctAt = [datetime]::MinValue; $script:accts = @{}
$script:gl = @{}; $script:glAt = 0; $script:glJs = ''; $script:glDirty = $true
$script:logQ = New-Object System.Collections.ArrayList
$script:backfilled = @{}; $script:postGameUntil = [datetime]::MinValue; $script:postNext = [datetime]::MinValue
$script:tags = @{}; $script:tagsDirty = $false
$script:liveGameId = ''; $script:postGameId = ''; $script:v3Phase = ''; $script:v3Err = ''
$script:hud = $null; $script:hudAt = [datetime]::MinValue; $script:hudForm = $null; $script:hudFailed = $false
$V3Backfill = 50                                   # how many recent games to pull per account the first time it's seen
$V3SrQueues = @(400, 420, 430, 440, 480, 490, 700, 0)   # draft, solo, blind, flex, swiftplay, quickplay, Clash, custom (custom only on the Rift)
$V3T3Boots = @(3170, 3171, 3172, 3173, 3174, 3175, 3176)   # tier-3 boots: the mid quest reward shows up as one of these

# read a key from a parsed JSON object, whichever way it was parsed (hashtable, .NET dictionary or PSCustomObject)
function G($o, $k) {
  if ($null -eq $o) { return $null }
  if ($o -is [System.Collections.IDictionary]) { if ($o.Contains($k)) { return $o[$k] } else { return $null } }
  $p = $o.PSObject.Properties[$k]; if ($p) { return $p.Value }; return $null
}
function V3-Text($uri, $auth, $timeout) {
  $p = @{ Uri = $uri; UseBasicParsing = $true; TimeoutSec = $timeout }
  if ($auth) { $p.Headers = @{ Authorization = $auth } }
  if ($IsCore) { $p.SkipCertificateCheck = $true }
  $r = Invoke-WebRequest @p
  # decode as UTF-8 ourselves: Windows PowerShell 5.1 guesses Latin-1 when a reply has no charset, which breaks non-Latin Riot IDs
  $ms = $r.RawContentStream; $ms.Position = 0
  $sr = New-Object System.IO.StreamReader($ms, [Text.Encoding]::UTF8)
  try { return $sr.ReadToEnd() } finally { $sr.Close() }
}
function V3-Lcu($path) {
  $auth = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("riot:$($script:client.Token)"))
  return (Parse-Json-Big (V3-Text "https://127.0.0.1:$($script:client.Port)$path" $auth 8))
}
function V3-Json($o) { return (ConvertTo-Json -InputObject $o -Compress -Depth 8) }
function V3-Write($path, [string]$txt) { [IO.File]::WriteAllText($path, $txt, (New-Object System.Text.UTF8Encoding $false)) }
function V3-Read($path) { return [IO.File]::ReadAllText($path, [Text.Encoding]::UTF8) }

function V3-Init {
  try { if (-not (Test-Path -LiteralPath $GamesDir)) { New-Item -ItemType Directory -Path $GamesDir | Out-Null } } catch { Log "v3: couldn't make the games folder: $($_.Exception.Message)" }
  try { if (Test-Path -LiteralPath $AcctsPath) { $a = Parse-Json-Big (V3-Read $AcctsPath); foreach ($k in @($a.Keys)) { $script:accts[[string]$k] = $a[$k] } } } catch {}
  try { if (Test-Path -LiteralPath $TagsPath) { $t = Parse-Json-Big (V3-Read $TagsPath); foreach ($k in @($t.Keys)) { $script:tags[[string]$k] = $t[$k] } } } catch {}
  try {
    foreach ($f in @(Get-ChildItem -LiteralPath $GamesDir -Filter '*.json' -ErrorAction SilentlyContinue)) {
      $id = [IO.Path]::GetFileNameWithoutExtension($f.Name); if ($id -notmatch '^\d+$') { continue }
      try { $script:gl[$id] = (V3-Read $f.FullName).Trim() } catch {}
    }
  } catch {}
  $script:glDirty = $true
  $n = @($script:gl.Values | Where-Object { $_ -notmatch '"skip":1' }).Count
  if ($n) { Say "Game log: $n games on file." 'DarkGray' }
}

# ---------- the account you're signed in to ----------
function V3-Account {
  if (-not $script:client) { return }
  if ($script:acct -and ((Get-Date) - $script:acctAt).TotalSeconds -lt 15) { return }
  $script:acctAt = Get-Date
  try { $s = V3-Lcu '/lol-summoner/v1/current-summoner' } catch { return }
  $pu = [string](G $s 'puuid'); if (-not $pu) { return }
  $nm = [string](G $s 'gameName'); if (-not $nm) { $nm = [string](G $s 'displayName') }
  $tg = [string](G $s 'tagLine')
  $changed = (-not $script:acct) -or ($script:acct.puuid -ne $pu)
  $script:acct = [ordered]@{ puuid = $pu; name = $nm; tag = $tg }
  if ($changed) {
    Say "Signed in as $nm#$tg. Games you play are logged under this account." 'Green'
    $now = Now-Ms; $e = $script:accts[$pu]
    if ($e) { $first = G $e 'first' } else { $first = $now }
    $script:accts[$pu] = [ordered]@{ puuid = $pu; name = $nm; tag = $tg; first = $first; last = $now }
    try { V3-Write $AcctsPath (V3-Json $script:accts) } catch {}
    $script:glDirty = $true
  }
}

# ---------- which games to pull ----------
function V3-Queue-History($count) {
  if (-not $script:acct) { return 0 }
  try { $h = V3-Lcu "/lol-match-history/v1/products/lol/current-summoner/matches?begIndex=0&endIndex=$count" } catch { Log "v3: match history didn't load: $($_.Exception.Message)"; return -1 }
  $gs = G (G $h 'games') 'games'; $added = 0
  # the list must be for the account we think is signed in (right after an account switch it can lag a moment)
  foreach ($g in @($gs)) { foreach ($pi in @(G $g 'participantIdentities')) { $pu = [string](G (G $pi 'player') 'puuid'); if ($pu -and $pu -ne $script:acct.puuid) { return -1 } } }
  foreach ($g in @($gs)) {
    $id = [string](G $g 'gameId'); if (-not $id -or $script:gl.ContainsKey($id) -or $script:logQ.Contains($id)) { continue }
    [void]$script:logQ.Add($id); $added++
  }
  return $added
}
function V3-Pos($lane, $role) {
  switch (([string]$lane).ToUpperInvariant()) { 'TOP' { 'top' } 'MIDDLE' { 'mid' } 'MID' { 'mid' } 'JUNGLE' { 'jg' } 'BOTTOM' { if ([string]$role -match 'SUPPORT') { 'sup' } else { 'bot' } } 'UTILITY' { 'sup' } default { '' } }
}
function V3-Slim-P($p, $cname) {
  $s = G $p 'stats'
  $items = @(); foreach ($k in 0..6) { $v = [int](G $s "item$k"); if ($v -gt 0) { $items += $v } }
  return [ordered]@{ c = $cname; lvl = [int](G $s 'champLevel'); k = [int](G $s 'kills'); d = [int](G $s 'deaths'); a = [int](G $s 'assists')
    cs = [int](G $s 'totalMinionsKilled') + [int](G $s 'neutralMinionsKilled'); gold = [int](G $s 'goldEarned'); dmg = [int](G $s 'totalDamageDealtToChampions'); taken = [int](G $s 'totalDamageTaken')
    items = [object[]]$items; spells = [object[]]@([int](G $p 'spell1Id'), [int](G $p 'spell2Id')); key = [int](G $s 'perk0'); prim = [int](G $s 'perkPrimaryStyle'); sub = [int](G $s 'perkSubStyle'); vis = [int](G $s 'visionScore') }
}
# one game from the client's match history -> the small record the lab reads
function V3-Log-Game($id) {
  $g = V3-Lcu "/lol-match-history/v1/games/$id"
  $map = [int](G $g 'mapId'); $q = [int](G $g 'queueId')
  if ($map -ne 11 -or ($V3SrQueues -notcontains $q)) { $script:gl[$id] = (V3-Json ([ordered]@{ id = $id; skip = 1; q = $q; map = $map })); V3-Write ([IO.Path]::Combine($GamesDir, "$id.json")) $script:gl[$id]; return }
  $ids = @{}; foreach ($pi in @(G $g 'participantIdentities')) { $pl = G $pi 'player'; $ids[[int](G $pi 'participantId')] = $pl }
  $parts = @(G $g 'participants')
  $me = $null; $acc = $script:acct
  foreach ($p in $parts) { $pl = $ids[[int](G $p 'participantId')]; if ($pl -and ([string](G $pl 'puuid') -eq $acc.puuid)) { $me = $p } }
  if (-not $me) { $script:gl[$id] = (V3-Json ([ordered]@{ id = $id; skip = 1; q = $q; why = 'not in game' })); return }
  $myId = [int](G $me 'participantId'); $myTeam = [int](G $me 'teamId')
  $cn = { param($p) [string]$script:names[[int](G $p 'championId')] }
  $tl = $null; try { $tl = V3-Lcu "/lol-match-history/v1/game-timelines/$id" } catch { Log "v3: no timeline for game ${id}: $($_.Exception.Message)" }
  $frames = @(G $tl 'frames')
  $mt = G $me 'timeline'; $pos = V3-Pos (G $mt 'lane') (G $mt 'role')
  $tag = $script:tags[$id]; if ($tag -and (G $tag 'pos')) { $pos = [string](G $tag 'pos') }
  $en = @($parts | Where-Object { [int](G $_ 'teamId') -ne $myTeam })
  $opp = $null
  if ($tag -and (G $tag 'opp')) { $opp = $en | Where-Object { (& $cn $_) -eq [string](G $tag 'opp') } | Select-Object -First 1 }
  if (-not $opp -and $frames.Count -gt 3 -and $pos -ne 'jg') {
    # the enemy who spent minutes 2-10 closest to you (junglers with Smite skipped) is your lane opponent
    $best = 1e12
    foreach ($e in $en) {
      if ([int](G $e 'spell1Id') -eq 11 -or [int](G $e 'spell2Id') -eq 11) { continue }
      $eid = [string](G $e 'participantId'); $sum = 0; $n = 0
      for ($f = 2; $f -le [math]::Min(10, $frames.Count - 1); $f++) {
        $pf = G $frames[$f] 'participantFrames'; $a = G (G $pf ([string]$myId)) 'position'; $b = G (G $pf $eid) 'position'
        if ($a -and $b) { $dx = [double](G $a 'x') - [double](G $b 'x'); $dy = [double](G $a 'y') - [double](G $b 'y'); $sum += [math]::Sqrt($dx * $dx + $dy * $dy); $n++ }
      }
      if ($n -and ($sum / $n) -lt $best) { $best = $sum / $n; $opp = $e }
    }
  }
  if (-not $opp -and $pos) { $opp = $en | Where-Object { (V3-Pos (G (G $_ 'timeline') 'lane') (G (G $_ 'timeline') 'role')) -eq $pos } | Select-Object -First 1 }
  $oppId = $(if ($opp) { [int](G $opp 'participantId') } else { 0 })
  $tlo = $null
  if ($frames.Count) {
    $fr = New-Object System.Collections.ArrayList; $deaths = New-Object System.Collections.ArrayList; $kills = New-Object System.Collections.ArrayList
    $buys = New-Object System.Collections.ArrayList; $obuys = New-Object System.Collections.ArrayList; $sk = New-Object System.Collections.ArrayList; $t3 = $null
    $byId = @{}; foreach ($p in $parts) { $byId[[int](G $p 'participantId')] = (& $cn $p) }
    foreach ($f in $frames) {
      $pf = G $f 'participantFrames'; $m = G $pf ([string]$myId); $o = $(if ($oppId) { G $pf ([string]$oppId) } else { $null })
      [void]$fr.Add([object[]]@([int](G $m 'totalGold'), [int](G $o 'totalGold'), ([int](G $m 'minionsKilled') + [int](G $m 'jungleMinionsKilled')), ([int](G $o 'minionsKilled') + [int](G $o 'jungleMinionsKilled')), [int](G $m 'level'), [int](G $o 'level')))
      foreach ($ev in @(G $f 'events')) {
        $ty = [string](G $ev 'type'); $ts = [math]::Round([double](G $ev 'timestamp') / 1000)
        $who = [int](G $ev 'participantId')
        if ($ty -eq 'CHAMPION_KILL') {
          if ([int](G $ev 'victimId') -eq $myId) { [void]$deaths.Add([object[]]@($ts, [string]$byId[[int](G $ev 'killerId')])) }
          elseif ([int](G $ev 'killerId') -eq $myId) { [void]$kills.Add([object[]]@($ts, [string]$byId[[int](G $ev 'victimId')])) }
        }
        elseif ($ty -eq 'ITEM_PURCHASED') { if ($who -eq $myId) { [void]$buys.Add([object[]]@($ts, [int](G $ev 'itemId'))) } elseif ($oppId -and $who -eq $oppId) { [void]$obuys.Add([object[]]@($ts, [int](G $ev 'itemId'))) } }
        elseif ($ty -eq 'ITEM_UNDO' -and $who -eq $myId) { $b = [int](G $ev 'beforeId'); for ($i = $buys.Count - 1; $i -ge 0; $i--) { if ($buys[$i][1] -eq $b) { $buys.RemoveAt($i); break } } }
        elseif ($ty -eq 'SKILL_LEVEL_UP' -and $who -eq $myId) { [void]$sk.Add($ts) }
        if ($who -eq $myId -and $null -eq $t3 -and ($V3T3Boots -contains [int](G $ev 'itemId') -or $V3T3Boots -contains [int](G $ev 'afterId'))) { $t3 = $ts }
      }
    }
    $tlo = [ordered]@{ fr = [object[]]$fr; deaths = [object[]]$deaths; kills = [object[]]$kills; buys = [object[]]$buys; obuys = [object[]]$obuys; sk = [object[]]$sk; t3 = $t3 }
  }
  $ms = G $me 'stats'
  $rec = [ordered]@{ id = $id; src = 'lcu'; t = [double](G $g 'gameCreation'); dur = [int](G $g 'gameDuration'); q = $q; qid = $q
    acct = [ordered]@{ puuid = $acc.puuid; name = $acc.name; tag = $acc.tag }; win = [bool](G $ms 'win'); pos = $pos
    me = (V3-Slim-P $me (& $cn $me)); opp = $(if ($opp) { V3-Slim-P $opp (& $cn $opp) } else { $null }); tl = $tlo }
  $txt = V3-Json $rec
  V3-Write ([IO.Path]::Combine($GamesDir, "$id.json")) $txt
  $script:gl[$id] = $txt; $script:glDirty = $true; $script:glAt = Now-Ms
  Say "Logged game ${id}: $($rec.me.c) $pos$(if ($rec.opp) { " vs $($rec.opp.c)" }), $(if ($rec.win) { 'win' } else { 'loss' })." 'DarkGray'
}

# ---------- every poll ----------
function V3-Tick {
  $ph = [string]$script:state.phase
  if (-not $script:client) { $script:v3Phase = $ph; return }
  V3-Account
  $wasGame = $script:v3Phase -in @('GameStart', 'InProgress', 'Reconnect')
  if ($ph -ne $script:v3Phase) {
    if ($wasGame -and $ph -notin @('GameStart', 'InProgress', 'Reconnect')) { $script:postGameUntil = (Get-Date).AddMinutes(4); $script:postNext = (Get-Date).AddSeconds(8); $script:postGameId = $script:liveGameId }
    if ($ph -in @('GameStart', 'InProgress', 'Reconnect')) { try { $gs = V3-Lcu '/lol-gameflow/v1/session'; $script:liveGameId = [string](G (G $gs 'gameData') 'gameId') } catch {} }
    elseif ($ph -notin @('WaitingForStats', 'PreEndOfGame', 'EndOfGame')) { $script:liveGameId = '' }
    $script:v3Phase = $ph
  }
  if ($ph -in @('GameStart', 'InProgress', 'Reconnect')) { V3-Tag; Hud-Update; return }
  Hud-Update
  if ($ph -eq 'ChampSelect') { return }
  if ($script:tagsDirty) { $script:tagsDirty = $false; try { V3-Write $TagsPath (V3-Json $script:tags) } catch {} }
  if ($script:acct -and -not $script:backfilled.ContainsKey($script:acct.puuid)) { $r = V3-Queue-History $V3Backfill; if ($r -ge 0) { $script:backfilled[$script:acct.puuid] = $true; if ($r -gt 0) { Say "Pulling $r of your recent games into the lab's game log (once per account)." 'DarkGray' } } }
  if ((Get-Date) -lt $script:postGameUntil -and (Get-Date) -ge $script:postNext) {
    $script:postNext = (Get-Date).AddSeconds(15); [void](V3-Queue-History 5)
    if ($script:postGameId -and $script:gl.ContainsKey($script:postGameId)) { $script:postGameUntil = [datetime]::MinValue }
  }
  if ($script:logQ.Count) {
    $id = [string]$script:logQ[0]; $script:logQ.RemoveAt(0)
    try { V3-Log-Game $id } catch { Log "v3: game $id didn't log: $($_.Exception.Message)" }
  }
}
# while the game runs: remember your lane and lane opponent from Riot's live data (more reliable than the match file's lane guess)
function V3-Tag {
  $g = $script:state.game; if (-not $g -or -not $script:liveGameId -or -not $g.pos) { return }
  $opp = @($g.players) | Where-Object { -not $_.ally -and $_.pos -eq $g.pos } | Select-Object -First 1
  $t = [ordered]@{ pos = (V3-Pos $g.pos ''); me = [string]$g.me; opp = $(if ($opp) { [string]$opp.c } else { '' }); puuid = $(if ($script:acct) { $script:acct.puuid } else { '' }) }
  $old = $script:tags[$script:liveGameId]
  if (-not $old -or (G $old 'opp') -ne $t.opp -or (G $old 'pos') -ne $t.pos) { $script:tags[$script:liveGameId] = $t; $script:tagsDirty = $true }
}
function V3-State {
  $list = @($script:accts.Values | ForEach-Object { [ordered]@{ puuid = (G $_ 'puuid'); name = (G $_ 'name'); tag = (G $_ 'tag') } })
  return [ordered]@{ acct = $script:acct; accts = [object[]]$list; n = @($script:gl.Values | Where-Object { $_ -notmatch '"skip":1' }).Count; at = $script:glAt; queued = $script:logQ.Count; gameId = $script:liveGameId; hud = [bool]$script:settings.hud }
}
function Games-Js {
  if ($script:glDirty -or -not $script:glJs) {
    $body = (@($script:gl.Values | Where-Object { $_ -notmatch '"skip":1' }) -join ',')
    $script:glJs = 'window.__dplGames&&window.__dplGames({"v":3,"link":' + (V3-Json (V3-State)) + ',"games":[' + $body + ']});'
    $script:glDirty = $false
  }
  return $script:glJs
}

# ---------- in-game kill-line overlay (numbers come from the lab's own damage engine) ----------
function Hud-Init {
  if ($script:hudForm -or $script:hudFailed -or $IsCore) { return }
  try {
    Add-Type -AssemblyName System.Windows.Forms, System.Drawing
    if (-not ('DPL.Hud' -as [type])) {
      Add-Type -ReferencedAssemblies System.Windows.Forms, System.Drawing -TypeDefinition @"
using System.Windows.Forms;
namespace DPL {
  public class Hud : Form {
    public Hud() { this.SetStyle(ControlStyles.OptimizedDoubleBuffer | ControlStyles.AllPaintingInWmPaint | ControlStyles.UserPaint, true); }
    protected override bool ShowWithoutActivation { get { return true; } }
    // no focus, no taskbar, always on top, and clicks pass straight through to the game
    protected override CreateParams CreateParams { get { CreateParams cp = base.CreateParams; cp.ExStyle |= 0x08000000 | 0x00000080 | 0x00000008 | 0x00000020 | 0x00080000; return cp; } }
  }
}
"@
    }
    $f = New-Object DPL.Hud
    $f.FormBorderStyle = 'None'; $f.TopMost = $true; $f.ShowInTaskbar = $false; $f.StartPosition = 'Manual'
    $f.BackColor = [System.Drawing.Color]::FromArgb(0, 0, 0); $f.Opacity = 0.88
    $f.Size = New-Object System.Drawing.Size 300, 150
    $f.Add_Paint({ param($s, $e) Hud-Paint $s $e })
    $script:hudForm = $f
  } catch { $script:hudFailed = $true; Log "kill-line overlay unavailable: $($_.Exception.Message)" }
}
function Hud-Paint($s, $e) {
  try {
    $gr = $e.Graphics; $gr.SmoothingMode = 'AntiAlias'; $gr.TextRenderingHint = 'ClearTypeGridFit'
    $h = $script:hud; if (-not $h) { return }
    $W = $s.Width; $ink = [System.Drawing.Color]::FromArgb(242, 243, 245); $dim = [System.Drawing.Color]::FromArgb(140, 145, 152)
    $acc = [System.Drawing.Color]::FromArgb(91, 157, 255); $hot = [System.Drawing.Color]::FromArgb(255, 92, 53); $line = [System.Drawing.Color]::FromArgb(36, 39, 44)
    $gr.DrawRectangle((New-Object System.Drawing.Pen $line, 1), 0, 0, $W - 1, $s.Height - 1)
    $gr.FillRectangle((New-Object System.Drawing.SolidBrush $acc), 0, 0, 3, $s.Height)
    $fs = New-Object System.Drawing.Font('Segoe UI', 7.5, [System.Drawing.FontStyle]::Bold); $fb = New-Object System.Drawing.Font('Segoe UI Semibold', 10.5); $fn = New-Object System.Drawing.Font('Consolas', 10, [System.Drawing.FontStyle]::Bold)
    $tt = [string](G $h 'title'); if (-not $tt) { $tt = 'KILL LINE  ·  VS ' + ([string](G $h 'opp')) + '  LV ' + [string](G $h 'olvl') }
    $gr.DrawString($tt.ToUpperInvariant(), $fs, (New-Object System.Drawing.SolidBrush $dim), 12, 8)
    $y = 28; $ft = New-Object System.Drawing.Font('Segoe UI', 9)
    foreach ($r in @(G $h 'rows')) {
      if ($null -eq $r[1]) {
        # text-only row (mission brief lines): wrap inside the panel
        $rc = New-Object System.Drawing.RectangleF 12, $y, ($W - 24), 34
        $gr.DrawString([string]$r[0], $ft, (New-Object System.Drawing.SolidBrush $ink), $rc); $y += 36; continue
      }
      $nm = [string]$r[0]; $pc = [double]$r[1]; $kill = $pc -ge 100
      $gr.DrawString($nm, $fb, (New-Object System.Drawing.SolidBrush $ink), 12, $y)
      $txt = ('{0:0}%' -f $pc); $sz = $gr.MeasureString($txt, $fn)
      $gr.DrawString($txt, $fn, (New-Object System.Drawing.SolidBrush $(if ($kill) { $hot } else { $ink })), $W - 12 - $sz.Width, $y + 1)
      $bw = $W - 24; $gr.FillRectangle((New-Object System.Drawing.SolidBrush $line), 12, $y + 21, $bw, 3)
      $gr.FillRectangle((New-Object System.Drawing.SolidBrush $(if ($kill) { $hot } else { $acc })), 12, $y + 21, [math]::Max(1, [math]::Min($bw, $bw * $pc / 100)), 3)
      $y += 30
    }
    $nt = [string](G $h 'note'); if ($nt) { $gr.DrawString($nt, $fs, (New-Object System.Drawing.SolidBrush $dim), 12, $y + 2) }
  } catch {}
}
function Hud-Update {
  if ($IsCore -or $script:hudFailed) { return }
  $ph = [string]$script:state.phase
  $brief = [bool](G $script:hud 'brief')
  # live kill line: only while a game is running and the lab keeps it fresh; mission brief: loading screen + first minute
  $life = $(if ($brief) { 65 } else { 6 }); $phs = $(if ($brief) { @('GameStart', 'InProgress', 'Reconnect') } else { @('InProgress', 'Reconnect') })
  $show = $script:settings.hud -and $script:hud -and ($ph -in $phs) -and ((Get-Date) - $script:hudAt).TotalSeconds -lt $life
  if (-not $show) { if ($script:hudForm -and $script:hudForm.Visible) { $script:hudForm.Hide() }; return }
  Hud-Init; if (-not $script:hudForm) { return }
  $hgt = 36 + 18; foreach ($r in @(G $script:hud 'rows')) { $hgt += $(if ($null -eq $r[1]) { 36 } else { 30 }) }
  $script:hudForm.Width = $(if ($brief) { 360 } else { 300 }); $script:hudForm.Height = $hgt
  $wa = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
  $script:hudForm.Location = New-Object System.Drawing.Point ($wa.Right - $script:hudForm.Width - 14), ([int]($wa.Top + $wa.Height * 0.36))
  if (-not $script:hudForm.Visible) { $script:hudForm.Show() }
  $script:hudForm.Invalidate()
}
# your live stats from Riot's live game API, for the overlay's sanity line (the kill math itself is the lab's engine)
function V3-Stats($ap) {
  $c = G $ap 'championStats'; if (-not $c) { return $null }
  $o = [ordered]@{}
  foreach ($k in @('attackDamage', 'abilityPower', 'armor', 'magicResist', 'maxHealth', 'currentHealth', 'physicalLethality', 'armorPenetrationPercent', 'magicPenetrationFlat', 'magicPenetrationPercent', 'abilityHaste', 'resourceMax')) { $v = G $c $k; if ($null -ne $v) { $o[$k] = [math]::Round([double]$v, 2) } }
  return $o
}

# ---------- tiny local server the lab reads from ----------
$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$Port/")
$started = $false
for ($i = 0; $i -lt 20 -and -not $started; $i++) {   # a window reopening as administrator waits for the old one to let go of the port
  try { $listener.Start(); $started = $true } catch { $err = $_.Exception.Message; Start-Sleep -Milliseconds 500; $listener = New-Object System.Net.HttpListener; $listener.Prefixes.Add("http://localhost:$Port/") }
}
if (-not $started) {
  $other = $false; try { $null = Invoke-WebRequest -Uri "http://localhost:$Port/state.json" -UseBasicParsing -TimeoutSec 2; $other = $true } catch {}
  if ($other) { Say 'Daddy Panth Link is already running in another window, so this one is closing.' 'Yellow'; Start-Sleep -Seconds 4; exit 0 }
  Say "Couldn't start on port $Port. Is Daddy Panth Link already open in another window? ($err)" 'Red'
  Read-Host 'Press Enter to close'
  exit 1
}
$script:isAdmin = [bool](Is-Admin)
if ($script:isAdmin) { Say 'Running as administrator.' 'DarkGray' }
Load-Settings
Load-Book
V3-Init

Write-Host ''
Write-Host '  DADDY PANTH LINK' -ForegroundColor Red
Write-Host '  Keep this window open while you play. Daddy Panth Lab fills in champ select, sets your runes and spells, and shows your next buy in game.' -ForegroundColor Gray
Write-Host '  It only touches its own rune page and item set (both called "Daddy Panth Lab") and your two spells. Close the window to stop.' -ForegroundColor DarkGray
Write-Host ''

function Serve($ctx) {
  try {
    $req = $ctx.Request; $res = $ctx.Response
    $path = $req.Url.AbsolutePath
    $ref = [string]$req.Headers['Referer']; $orig = [string]$req.Headers['Origin']
    $fromWeb = ($ref -match '^https?://') -or ($orig -match '^https?://')
    if ($path -eq '/apply.js') {
      if ($fromWeb) { $out = [ordered]@{ ok = $false; runes = 'refused'; spells = 'refused' } }
      else { $d = $null; try { $d = ConvertFrom-Json ([string]$req.QueryString['d']) } catch {}; $out = $(if ($d) { Apply-Loadout $d } else { [ordered]@{ ok = $false; runes = 'bad request'; spells = '' } }) }
      $body = 'window.__dplApply&&window.__dplApply(' + (ConvertTo-Json -InputObject $out -Compress -Depth 4) + ');'
    }
    elseif ($path -eq '/book') {
      if ($fromWeb -or $req.HttpMethod -ne 'POST') { $body = '{"ok":false}' }
      else { $rd = New-Object System.IO.StreamReader($req.InputStream, [Text.Encoding]::UTF8); $txt = $rd.ReadToEnd(); $rd.Close(); try { Save-Book $txt; $body = '{"ok":true}' } catch { $body = '{"ok":false}'; Say "The lab's loadout book didn't save: $($_.Exception.Message)" 'Yellow' } }
      $res.ContentType = 'application/json; charset=utf-8'
    }
    elseif ($path -eq '/choose.js') {
      if (-not $fromWeb) {
        $qs = $req.QueryString
        if ($qs['def'] -in @('burst', 'math', 'ladder')) { $dc = $(if ($script:state.me -and $script:state.me.champ) { [string]$script:state.me.champ } else { '' }); if ($dc) { if ($script:settings.modes[$dc] -ne [string]$qs['def']) { $script:settings.modes[$dc] = [string]$qs['def']; Save-Settings } } elseif ($qs['def'] -ne $script:settings.mode) { $script:settings.mode = [string]$qs['def']; Save-Settings } }
        if ($qs['card']) { $script:settings.card = ($qs['card'] -eq '1'); Save-Settings; Card-Update }
        if ($qs['auto']) { $script:settings.auto = ($qs['auto'] -eq '1'); Save-Settings; $script:autoKey = ''; $script:autoTry = 0 }
        if ($qs['c'] -or $qs['mode']) { Choose $qs['c'] $qs['mode'] 'lab' $qs['lane'] }
        if ($qs['force'] -eq '1') { $script:autoKey = ''; $script:autoTry = 0; Brain }
        if ($qs['hud']) { $script:settings.hud = ($qs['hud'] -eq '1'); Save-Settings; Hud-Update }
        if ($qs['relog'] -eq '1') { $script:backfilled = @{} }
      }
      $body = "window.__dpl&&window.__dpl($(State-Json));"
    }
    elseif ($path -eq '/log.js') { if (-not $fromWeb) { $m = [string]$req.QueryString['m']; if ($m) { Log ('lab: ' + $m.Substring(0, [math]::Min(400, $m.Length))) } }; $body = '' }
    elseif ($path -eq '/items.js') { $body = Items-Js }
    elseif ($path -eq '/games.js') { $body = Games-Js }
    elseif ($path -eq '/hud.js') { if (-not $fromWeb) { try { $script:hud = Parse-Json-Big ([string]$req.QueryString['d']); $script:hudAt = Get-Date } catch {} }; $body = '' }
    elseif ($path -eq '/state.json') { $body = State-Json; $res.ContentType = 'application/json; charset=utf-8' }
    else { $body = "window.__dpl&&window.__dpl($(State-Json));" }
    if (-not $res.ContentType) { $res.ContentType = 'application/javascript; charset=utf-8' }
    $res.Headers.Add('Cache-Control', 'no-store')
    $res.Headers.Add('Access-Control-Allow-Origin', '*')
    $bytes = [Text.Encoding]::UTF8.GetBytes($body)
    $res.ContentLength64 = $bytes.Length
    $res.OutputStream.Write($bytes, 0, $bytes.Length)
    $res.OutputStream.Close()
  } catch {}
}

$nextPoll = Get-Date
$pending = $listener.BeginGetContext($null, $null)
try {
  while ($listener.IsListening) {
    if ((Get-Date) -ge $nextPoll) {
      try { Update-State } catch { Diag "Problem reading League: $($_.Exception.Message)"; $script:client = $null; $script:state.phase = 'NoClient' }
      Report
      try { V3-Tick } catch { if ($script:v3Err -ne $_.Exception.Message) { $script:v3Err = $_.Exception.Message; Log "v3: $($script:v3Err)" } }
      try { Card-Update } catch { $script:cardFailed = $true; Say "The check-in card hit a problem and is off for now: $($_.Exception.Message)" 'Yellow'; try { if ($script:card) { $script:card.Hide() } } catch {} }
      $nextPoll = (Get-Date).AddMilliseconds($(if ($script:state.phase -eq 'NoClient') { 3000 } else { 1000 }))
    }
    if ($script:card -or $script:hudForm) { try { [System.Windows.Forms.Application]::DoEvents() } catch {} }
    if ($pending.AsyncWaitHandle.WaitOne($(if (($script:card -and $script:card.Visible) -or ($script:hudForm -and $script:hudForm.Visible)) { 40 } else { 150 }))) {
      try { $ctx = $listener.EndGetContext($pending); Serve $ctx } catch {}
      $pending = $listener.BeginGetContext($null, $null)
    }
  }
} finally {
  try { $listener.Stop(); $listener.Close() } catch {}
}
