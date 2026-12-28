# 이벤트 패치 v1.0 시험. 이 폴더의 work\ 안에 만든 가짜 게임 폴더에서만 켜고 끈다. 실제 게임은 건드리지도 읽지도 않는다.
param([string]$Ps = '')
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot; $work = Join-Path $here 'work'
if (-not $Ps) { $Ps = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe' }
$exe = 'San12PK CostModZ.exe'; $out = New-Object System.Collections.Generic.List[string]; $fail = 0
function Say($m) { $out.Add($m); Write-Host $m }
function Sha($p) { if (Test-Path -LiteralPath $p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash } else { 'NONE' } }
$rel = @($exe, 'PK/event/ECF00000.SEH', 'PK/event/ECF00000.SES', 'PK/Msg/S12MSG05.s12', 'PK/Scenario/Scenario1.dat')
$g = Join-Path $work 'game'
function New0 { if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }; New-Item -ItemType Directory -Path $work | Out-Null
  Copy-Item -LiteralPath (Join-Path $here 'orig') -Destination $g -Recurse; foreach ($k in 'event', 'duel', 'gacha') { Copy-Item -LiteralPath (Join-Path $here $k) -Destination (Join-Path $work $k) -Recurse } }
function State0 { (@($rel | ForEach-Object { (Sha (Join-Path $g $_)).Substring(0, 8) }) -join ' ') }
$file = @{ e = 'event/event_patch.ps1'; d = 'duel/duel_recruit.ps1'; g = 'gacha/gacha.ps1' }
function Do1([string]$k, [string]$m) { $p = $ErrorActionPreference; $ErrorActionPreference = 'Continue'
  $t = & $Ps -NoProfile -ExecutionPolicy Bypass -File (Join-Path $work $file[$k]) -Mode $m -Game $g 2>&1 | Out-String; $c = $LASTEXITCODE; $ErrorActionPreference = $p; @{ code = $c; text = $t } }
function Check([string]$n, [bool]$ok, [string]$info) { if (-not $ok) { $script:fail++ }; Say ('{0}  {1}' -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $n); if (-not $ok) { Say ('      ' + $info) } }
# 차례대로 켜고(+) 끄고(-) 난 뒤의 해시를 견준다
function Seq([string]$n, [string]$steps, [string]$want) { New0; $bad = ''
  foreach ($s in $steps.Split(' ')) { $r = Do1 $s.Substring(0, 1) $(if ($s[1] -eq '+') { 'On' } else { 'Off' }); if ($r.code -ne 0) { $bad += "$s 끝 값 $($r.code): $($r.text.Trim()) " } }
  $now = State0; Check $n (($now -eq $want) -and -not $bad) "$bad 지금 $now / 바라는 값 $want" }
Say ('PowerShell ' + (& $Ps -NoProfile -Command '$PSVersionTable.PSVersion.ToString()'))
New0; $O = State0; Check '00 시험용 원본' ($O -eq 'B1DCC19C E09BA158 8B369D51 A76540BD A987CCE6') $O
Seq '01 이벤트 켜기' 'e+' '038D6DDD 7F9642B1 8D67A847 E2B5A9F2 A987CCE6'
Seq '02 이벤트 켜고 끄기' 'e+ e-' $O
Seq '03 두 번 켜고 두 번 끄기' 'e+ e+ e- e-' $O
Seq '04 일기토 뒤에 켜고, 이벤트 먼저 끄기' 'e+ d+ e-' 'B982E8CF E09BA158 8B369D51 A76540BD A987CCE6'
Seq '05 이어서 일기토 끄기' 'e+ d+ e- d-' $O
Seq '06 일기토를 먼저 켜고 먼저 끄기' 'd+ e+ d- e-' $O
Seq '07 일기토를 먼저 켜고 나중에 끄기' 'd+ e+ e- d-' $O
Seq '08 셋을 켜고 이벤트만 끄기' 'e+ d+ g+ e-' 'AA8FAA30 E09BA158 8B369D51 A76540BD A987CCE6'
Seq '09 셋을 켜고 켠 순서대로 끄기' 'e+ d+ g+ e- d- g-' $O
Seq '10 셋을 켜고 거꾸로 끄기' 'e+ d+ g+ g- d- e-' $O
Seq '11 껐다가 다시 켜고 끄기' 'e+ d+ e- e+ d- e-' $O
function Refuse([string]$n, [string]$want) { $a = State0; $r = Do1 'e' 'On'; $b = State0; Check $n (($r.code -ne 0) -and ($r.text -like "*$want*") -and ($a -eq $b)) ("끝 값 $($r.code) " + $r.text.Trim()) }
New0; Set-Content -LiteralPath (Join-Path $g 'PK/Scenario/Scenario1.dat') -Value 'x'; Refuse '12 무장패치가 없으면 멈춤' '무장패치'
New0; Add-Content -LiteralPath (Join-Path $g 'PK/Msg/S12MSG05.s12') -Value 'x'; Refuse '13 글 파일이 다르면 멈춤' '와룡패치 원본과 다른 파일'
New0; Set-ItemProperty -LiteralPath (Join-Path $g 'PK/event/ECF00000.SES') -Name IsReadOnly -Value $true; Refuse '14 읽기 전용이면 멈춤' '읽기 전용'; Set-ItemProperty -LiteralPath (Join-Path $g 'PK/event/ECF00000.SES') -Name IsReadOnly -Value $false
New0; Add-Content -LiteralPath (Join-Path $work 'event/data/ECF00000.SES.delta') -Value 'x'; Refuse '15 묶음이 손상되면 멈춤' '손상'
New0; [void](Do1 'e' 'On'); Remove-Item -LiteralPath $g -Recurse -Force; Copy-Item -LiteralPath (Join-Path $here 'orig') -Destination $g -Recurse
$r = Do1 'e' 'On'; $s = State0; Check '16 게임이 원본으로 돌아간 뒤 다시 켜기' (($r.code -eq 0) -and ($s -eq '038D6DDD 7F9642B1 8D67A847 E2B5A9F2 A987CCE6')) $r.text
if ($env:OS -eq 'Windows_NT') {   # bat 을 게임 폴더 안에 두고 두 번 누른 것처럼
  New0; $k = Join-Path $g 'pack'; Copy-Item -LiteralPath (Join-Path $here 'event') -Destination $k -Recurse
  foreach ($x in @(@('On', '038D6DDD 7F9642B1 8D67A847 E2B5A9F2 A987CCE6'), @('Off', $O))) { $null = "`n" | & cmd /c ('"' + (Join-Path $k "EventPatch_$($x[0]).bat") + '"') 2>&1; $s = State0; Check "17 EventPatch_$($x[0]).bat" ($s -eq $x[1]) $s } }
# 덕왕패치 1.2.0 의 입체 지도가 켜진 exe 흉내: 맨 뒤에 .dwmap 구역을 붙이고 그 패치가 바꾸는 자리 하나를 바꾼다
function FakeRelief { $p = Join-Path $g $exe; $b = [IO.File]::ReadAllBytes($p); $h = [BitConverter]::ToInt32($b, 60); $n = [BitConverter]::ToUInt16($b, $h + 6); $q = $h + 24 + [BitConverter]::ToUInt16($b, $h + 20) + 40 * $n
  $u = { param($o) [BitConverter]::ToUInt32($b, $o) }; $va = [uint32]([Math]::Ceiling(((& $u ($q - 28)) + [Math]::Max((& $u ($q - 32)), (& $u ($q - 24)))) / 4096) * 4096)
  $z = New-Object byte[] ($b.Length + 512); [Array]::Copy($b, $z, $b.Length); $x = [Text.Encoding]::ASCII.GetBytes('.dwmap'); [Array]::Copy($x, 0, $z, $q, 6)
  $put = { param($o, $v) [Array]::Copy([BitConverter]::GetBytes([uint32]$v), 0, $z, $o, 4) }; & $put ($q + 8) 4096; & $put ($q + 12) $va; & $put ($q + 16) 512; & $put ($q + 20) $b.Length; & $put ($q + 36) 0x60000020; $z[$h + 6] = [byte]($n + 1); & $put ($h + 80) ($va + 4096)
  $z[0x198b378] = 0; [IO.File]::WriteAllBytes($p, $z) }
New0; FakeRelief; Refuse '18 입체 지도가 켜져 있으면 켜기 멈춤' '입체 지도'
New0; [void](Do1 'e' 'On'); FakeRelief; $a = State0; $r = Do1 'e' 'Off'; Check '19 입체 지도가 켜져 있으면 끄기 멈춤' (($r.code -ne 0) -and ($r.text -like '*입체 지도*') -and ($a -eq (State0))) ("끝 값 $($r.code) " + $r.text.Trim())
Say ("FAILED: $fail")
Remove-Item -LiteralPath $work -Recurse -Force
[IO.File]::WriteAllLines((Join-Path $here 'result.txt'), $out, (New-Object System.Text.UTF8Encoding($true)))
exit $fail
