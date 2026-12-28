# 시나리오 묶음 PS 5.1 시험. kit\26 에 창천이사 묶음, kit\27 에 동오멸망전 묶음을 둔다. 가짜 게임 폴더(이 폴더의 fake\)에서만 넣고 뺀다. 실제 게임 폴더는 읽기만 한다(KAODATA.S12, Scenario1.dat 복사).
param([string]$Real = 'D:\Program Files (x86)\Steam\steamapps\common\San12WPK')
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot; $kit = Join-Path $here 'kit'; $work = Join-Path $here 'work'; $log = Join-Path $here 'result.txt'
$ps = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$OURS = '353E5CE766E8EE4F1EDBDC6DDECF5343767A25A603941AFE135D2DDC287F0FE1'
$out = New-Object System.Collections.Generic.List[string]; $fail = 0
function Say($m) { $out.Add($m); Write-Host $m }
function Sha($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToUpper() }
if (Test-Path -LiteralPath $work) { Remove-Item -LiteralPath $work -Recurse -Force }
$g = Join-Path $work 'game'; $k = Join-Path $work 'kit'
function NewGame([bool]$mj, [bool]$bf) {
  if (Test-Path -LiteralPath $g) { Remove-Item -LiteralPath $g -Recurse -Force }
  New-Item -ItemType Directory -Force -Path (Join-Path $g 'PK\Scenario'), (Join-Path $g 'Data') | Out-Null
  Set-Content -LiteralPath (Join-Path $g 'resfiles_01.bin') -Value 'x'
  if ($mj) { Copy-Item -LiteralPath (Join-Path $Real 'Data\KAODATA.S12') -Destination (Join-Path $g 'Data\KAODATA.S12') }
  if ($bf) { Set-Content -LiteralPath (Join-Path $g 'resfiles_newmap.bin') -Value 'n' }
}
function NewKit { if (Test-Path -LiteralPath $k) { Remove-Item -LiteralPath $k -Recurse -Force }; Copy-Item -LiteralPath $kit -Destination $k -Recurse }
$cur = '26'   # -Id 가 없을 때 쓸 묶음
function Run([string[]]$a) { $w = $script:cur; if ($a -contains '27') { $w = '27' } elseif ($a -contains '26') { $w = '26' }; $o = & $ps -NoProfile -ExecutionPolicy Bypass -File ([IO.Path]::Combine($k, $w, 'scenpack.ps1')) -Game $g @a 2>&1 | Out-String; return @{ code = $LASTEXITCODE; text = $o } }
function Check([string]$name, $r, [int]$code, [string]$want, [string]$state) {
  $d = Join-Path $g 'PK\Scenario\Scenario26.dat'
  $st = 'none'; if (Test-Path -LiteralPath $d) { $h = Sha $d; if ($h -eq $OURS) { $st = 'ours' } else { $st = 'other' } }
  $ok = ($r.code -eq $code) -and ($r.text -like "*$want*") -and ($st -eq $state)
  if (-not $ok) { $script:fail++ }
  Say ("{0}  {1}  (exit {2}, file {3})" -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $name, $r.code, $st)
  if (-not $ok) { Say ('      output: ' + $r.text.Trim()) }
}
Say ("PowerShell " + (& $ps -NoProfile -Command '$PSVersionTable.PSVersion.ToString()'))
Say ("kit Scenario26 = 창천이사: " + ((Sha (Join-Path $kit '26\scenarios\26_창천이사\Scenario26.dat')) -eq $OURS))
Say ("real game Scenario26 = 창천이사: " + ((Sha (Join-Path $Real 'PK\Scenario\Scenario26.dat')) -eq $OURS))
$realBefore = Sha (Join-Path $Real 'PK\Scenario\Scenario26.dat')
NewKit; NewGame $true $true
Check '01 목록' (Run @('-Mode','list')) 0 '창천이사' 'none'
Check '02 넣기' (Run @('-Mode','on','-Id','26')) 0 '넣었습니다' 'ours'
Check '03 두 번 넣기' (Run @('-Mode','on','-Id','26')) 0 '이미 들어 있습니다' 'ours'
Check '04 목록(들어 있음)' (Run @('-Mode','list')) 0 '들어 있음' 'ours'
Check '05 빼기' (Run @('-Mode','off','-Id','26')) 0 '뺐습니다' 'none'
Check '06 두 번 빼기' (Run @('-Mode','off','-Id','26')) 0 '이미 빠져 있습니다' 'none'
Check '07 없는 번호' (Run @('-Mode','on','-Id','28')) 1 '시나리오가 없습니다' 'none'
NewGame $false $true
Check '08 무장패치 없음' (Run @('-Mode','on','-Id','26')) 1 '무장패치' 'none'
Copy-Item -LiteralPath (Join-Path $Real 'PK\Scenario\Scenario1.dat') -Destination (Join-Path $g 'PK\Scenario\Scenario1.dat')
Check '09 KAODATA 없어도 Scenario1 이 무장패치면 넣기' (Run @('-Mode','on','-Id','26')) 0 '넣었습니다' 'ours'
NewGame $true $false
Check '10 전장패치 없음' (Run @('-Mode','on','-Id','26')) 1 '전장패치' 'none'
NewGame $true $true; Set-Content -LiteralPath (Join-Path $g 'PK\Scenario\Scenario26.dat') -Value 'foreign'
Check '11 남의 파일 넣기 거부' (Run @('-Mode','on','-Id','26')) 1 '덮어쓰지 않았습니다' 'other'
Check '12 남의 파일 빼기 거부' (Run @('-Mode','off','-Id','26')) 1 '지우지 않았습니다' 'other'
$oldv = Join-Path $here 'Scenario26_v9.dat'
Copy-Item -LiteralPath $oldv -Destination (Join-Path $g 'PK\Scenario\Scenario26.dat') -Force
Check '13 예전 판(9판) 을 새 판으로' (Run @('-Mode','on','-Id','26')) 0 '예전 판을 새 판으로' 'ours'
Copy-Item -LiteralPath $oldv -Destination (Join-Path $g 'PK\Scenario\Scenario26.dat') -Force
Check '14 예전 판 빼기' (Run @('-Mode','off','-Id','26')) 0 '뺐습니다' 'none'
Run @('-Mode','on','-Id','26') | Out-Null; Set-ItemProperty -LiteralPath (Join-Path $g 'PK\Scenario\Scenario26.dat') -Name IsReadOnly -Value $true
Check '15 읽기 전용 파일 빼기 거부' (Run @('-Mode','off','-Id','26')) 1 '읽기 전용' 'ours'
Set-ItemProperty -LiteralPath (Join-Path $g 'PK\Scenario\Scenario26.dat') -Name IsReadOnly -Value $false
Set-Content -LiteralPath (Join-Path $k '26\scenarios\26_창천이사\Scenario26.dat') -Value 'bad'; NewGame $true $true
Check '16 묶음 손상' (Run @('-Mode','on','-Id','26')) 1 '손상' 'none'
NewKit; Add-Content -LiteralPath (Join-Path $k '26\scenarios.csv') -Value '26,b,b,BB,,' -Encoding UTF8
Check '17 번호 겹침' (Run @('-Mode','list')) 1 '두 번' 'none'
NewKit; Add-Content -LiteralPath (Join-Path $k '26\scenarios.csv') -Value '14,b,b,BB,,' -Encoding UTF8
Check '18 게임이 쓰는 번호' (Run @('-Mode','list')) 1 '쓰는 번호' 'none'
# 고르는 화면: 26 넣기 -> 99 -> abc -> 26 빼기 -> Enter
NewKit; NewGame $true $true
$o = "26`n99`nabc`n26`n`n" | & $ps -NoProfile -ExecutionPolicy Bypass -File (Join-Path $k '26\scenpack.ps1') -Game $g 2>&1 | Out-String
Check '19 고르는 화면(넣기·없는 번호·글자·빼기·끝)' @{ code = $LASTEXITCODE; text = $o } 0 '뺐습니다' 'none'
if (($o -notlike '*넣었습니다*') -or ($o -notlike '*목록에 없는 번호*') -or ($o -notlike '*숫자를 입력*')) { $fail++; Say ('FAIL  19b 화면 글: ' + $o.Trim()) } else { Say 'PASS  19b 화면 글' }
# 게임 폴더 자동 찾기: 묶음을 가짜 게임 폴더 안에 둠
$k2 = Join-Path $g 'pack'; Copy-Item -LiteralPath (Join-Path $kit '26') -Destination $k2 -Recurse
$o = & $ps -NoProfile -ExecutionPolicy Bypass -File (Join-Path $k2 'scenpack.ps1') -Mode on -Id 26 2>&1 | Out-String
Check '20 게임 폴더 자동 찾기' @{ code = $LASTEXITCODE; text = $o } 0 ('게임 폴더: ' + $g) 'ours'
# bat 으로 실행(고르는 화면에 바로 Enter)
$o = "`n" | & cmd /c ('"' + (Join-Path $k2 'Changcheonisa.bat') + '"') 2>&1 | Out-String
if ($o -like '*창천이사*') { Say 'PASS  21 Changcheonisa.bat 실행(목록 표시)' } else { $fail++; Say ('FAIL  21 bat: ' + $o.Trim()) }
# ---- 27번 동오멸망전: 무장패치 + 이벤트 패치(needs.csv 의 event)가 있어야 넣는다 ----
# 이벤트 패치가 만든 PK\Event\ECF00000.SEH 는 이 폴더의 event_seh\ECF00000.SEH, 예전 판(합본 3판)은 Scenario27_old.dat 를 쓴다.
$OURS27 = '0C0B4142832177006ADB8CE5C35A89EF091AFDF2A677FCB54F434936271B2D58'
$seh = Join-Path $here 'event_seh\ECF00000.SEH'; $old27 = Join-Path $here 'Scenario27_old.dat'
function PutSeh([string]$src) { New-Item -ItemType Directory -Force -Path (Join-Path $g 'PK\Event') | Out-Null; if ($src) { Copy-Item -LiteralPath $src -Destination (Join-Path $g 'PK\Event\ECF00000.SEH') -Force } else { Set-Content -LiteralPath (Join-Path $g 'PK\Event\ECF00000.SEH') -Value 'other' } }
function Check27([string]$name, $r, [int]$code, [string]$want, [string]$state) {
  $d = Join-Path $g 'PK\Scenario\Scenario27.dat'
  $st = 'none'; if (Test-Path -LiteralPath $d) { $h = Sha $d; if ($h -eq $OURS27) { $st = 'ours' } else { $st = 'other' } }
  $ok = ($r.code -eq $code) -and ($r.text -like "*$want*") -and ($st -eq $state)
  if (-not $ok) { $script:fail++ }
  Say ("{0}  {1}  (exit {2}, file {3})" -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $name, $r.code, $st)
  if (-not $ok) { Say ('      output: ' + $r.text.Trim()) }
}
Say ("kit Scenario27 = 최종판: " + ((Sha (Join-Path $kit '27\scenarios\27_동오멸망전\Scenario27.dat')) -eq $OURS27))
$real27 = Join-Path $Real 'PK\Scenario\Scenario27.dat'; $real27Before = ''; if (Test-Path -LiteralPath $real27) { $real27Before = Sha $real27 }
NewKit; $cur = '27'; NewGame $false $false
Check27 '22 27번: 무장패치 없음' (Run @('-Mode','on','-Id','27')) 1 '무장패치' 'none'
NewGame $true $false
Check27 '23 27번: 이벤트 패치 없음(전장패치는 없어도 됨)' (Run @('-Mode','on','-Id','27')) 1 'EventPatch_On.bat' 'none'
PutSeh ''
Check27 '24 27번: 이벤트 파일이 다른 판' (Run @('-Mode','on','-Id','27')) 1 'EventPatch_On.bat' 'none'
PutSeh $seh
Check27 '25 27번: 목록' (Run @('-Mode','list')) 0 '동오멸망전 (무장패치 + 동오멸망전 이벤트 패치)' 'none'
Check27 '26 27번: 넣기' (Run @('-Mode','on','-Id','27')) 0 '넣었습니다' 'ours'
Check27 '27 27번: 두 번 넣기' (Run @('-Mode','on','-Id','27')) 0 '이미 들어 있습니다' 'ours'
Check27 '28 27번: 빼기' (Run @('-Mode','off','-Id','27')) 0 '뺐습니다' 'none'
Copy-Item -LiteralPath $old27 -Destination (Join-Path $g 'PK\Scenario\Scenario27.dat') -Force
Check27 '29 27번: 예전 판을 새 판으로' (Run @('-Mode','on','-Id','27')) 0 '예전 판을 새 판으로' 'ours'
Set-Content -LiteralPath (Join-Path $g 'PK\Scenario\Scenario27.dat') -Value 'foreign'
Check27 '30 27번: 남의 파일 넣기 거부' (Run @('-Mode','on','-Id','27')) 1 '덮어쓰지 않았습니다' 'other'
Check27 '31 27번: 남의 파일 빼기 거부' (Run @('-Mode','off','-Id','27')) 1 '지우지 않았습니다' 'other'
Remove-Item -LiteralPath (Join-Path $g 'PK\Scenario\Scenario27.dat') -Force
Check '32 26번은 전장패치가 없으면 그대로 거절' (Run @('-Mode','on','-Id','26')) 1 '전장패치' 'none'
$o = "27`n27`n`n" | & $ps -NoProfile -ExecutionPolicy Bypass -File (Join-Path $k '27\scenpack.ps1') -Game $g 2>&1 | Out-String
Check27 '33 27번: 고르는 화면(넣기·빼기·끝)' @{ code = $LASTEXITCODE; text = $o } 0 '뺐습니다' 'none'
Remove-Item -LiteralPath (Join-Path $k '27\needs.csv') -Force
Check27 '34 needs.csv 가 없으면 멈춤' (Run @('-Mode','list')) 1 '모르는 패치 이름' 'none'
# ---- 둘 다 넣고 하나씩 빼도 다른 하나는 그대로다. ----
$cur = '26'; NewKit; NewGame $true $true; PutSeh $seh
Run @('-Mode','on','-Id','27') | Out-Null
Check '34b 27번이 든 게임에 26번 넣기' (Run @('-Mode','on','-Id','26')) 0 '넣었습니다' 'ours'
Check27 '34c 26번을 넣은 뒤 27번 빼기' (Run @('-Mode','off','-Id','27')) 0 '뺐습니다' 'none'
Check '34d 27번을 뺀 뒤 26번은 그대로' (Run @('-Mode','status')) 0 'STATE 26 on' 'ours'
# ---- 덕왕패치 v1.0.0·v1.1.0 이 넣은 26번(옛 이름)은 바꾸지도 빼지도 않는다. Scenario26_deokwang.dat 를 쓴다. ----
$cur = '26'; NewKit; NewGame $true $true; Copy-Item -LiteralPath (Join-Path $here 'Scenario26_deokwang.dat') -Destination (Join-Path $g 'PK\Scenario\Scenario26.dat')
Check '35 덕왕패치 옛 판: 목록' (Run @('-Mode','list')) 0 '덕왕패치 옛 판' 'other'
Check '36 덕왕패치 옛 판: 넣기 거부' (Run @('-Mode','on','-Id','26')) 1 '여기서는 바꾸지 않습니다' 'other'
Check '37 덕왕패치 옛 판: 빼기 거부' (Run @('-Mode','off','-Id','26')) 1 '여기서는 바꾸지 않습니다' 'other'
Check '38 상태 줄' (Run @('-Mode','status')) 0 'STATE 26 dw' 'other'
$same27 = $true; if ($real27Before) { $same27 = ((Sha $real27) -eq $real27Before) }
Say ("real game Scenario27 unchanged: $same27"); if (-not $same27) { $fail++ }
$same = ((Sha (Join-Path $Real 'PK\Scenario\Scenario26.dat')) -eq $realBefore)
Say ("real game Scenario26 unchanged: $same"); if (-not $same) { $fail++ }
Say ("FAILED: $fail")
Remove-Item -LiteralPath $work -Recurse -Force
[IO.File]::WriteAllLines($log, $out, (New-Object System.Text.UTF8Encoding($true)))
exit $fail
