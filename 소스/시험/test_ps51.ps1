# 시나리오 모음 PS 5.1 시험. 가짜 게임 폴더(이 폴더의 fake\)에서만 넣고 뺀다. 실제 게임 폴더는 읽기만 한다(KAODATA.S12, Scenario1.dat 복사).
param([string]$Real = 'D:\Program Files (x86)\Steam\steamapps\common\San12WPK')
$ErrorActionPreference = 'Stop'
$here = $PSScriptRoot; $kit = Join-Path $here 'kit'; $work = Join-Path $here 'work'; $log = Join-Path $here 'result.txt'
$ps = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
$OURS = '0264604750F3658AC61FB4E6C13680F13486FB123400608087C965D05417CD9A'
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
function Run([string[]]$a) { $o = & $ps -NoProfile -ExecutionPolicy Bypass -File (Join-Path $k 'scenpack.ps1') -Game $g @a 2>&1 | Out-String; return @{ code = $LASTEXITCODE; text = $o } }
function Check([string]$name, $r, [int]$code, [string]$want, [string]$state) {
  $d = Join-Path $g 'PK\Scenario\Scenario26.dat'
  $st = 'none'; if (Test-Path -LiteralPath $d) { $h = Sha $d; if ($h -eq $OURS) { $st = 'ours' } else { $st = 'other' } }
  $ok = ($r.code -eq $code) -and ($r.text -like "*$want*") -and ($st -eq $state)
  if (-not $ok) { $script:fail++ }
  Say ("{0}  {1}  (exit {2}, file {3})" -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $name, $r.code, $st)
  if (-not $ok) { Say ('      output: ' + $r.text.Trim()) }
}
Say ("PowerShell " + (& $ps -NoProfile -Command '$PSVersionTable.PSVersion.ToString()'))
Say ("kit Scenario26 = 10판: " + ((Sha (Join-Path $kit 'scenarios\26_황건초창기\Scenario26.dat')) -eq $OURS))
Say ("real game Scenario26 = 10판: " + ((Sha (Join-Path $Real 'PK\Scenario\Scenario26.dat')) -eq $OURS))
$realBefore = Sha (Join-Path $Real 'PK\Scenario\Scenario26.dat')
NewKit; NewGame $true $true
Check '01 목록' (Run @('-Mode','list')) 0 '황건초창기' 'none'
Check '02 넣기' (Run @('-Mode','on','-Id','26')) 0 '넣었습니다' 'ours'
Check '03 두 번 넣기' (Run @('-Mode','on','-Id','26')) 0 '이미 들어 있습니다' 'ours'
Check '04 목록(들어 있음)' (Run @('-Mode','list')) 0 '들어 있음' 'ours'
Check '05 빼기' (Run @('-Mode','off','-Id','26')) 0 '뺐습니다' 'none'
Check '06 두 번 빼기' (Run @('-Mode','off','-Id','26')) 0 '이미 빠져 있습니다' 'none'
Check '07 없는 번호' (Run @('-Mode','on','-Id','27')) 1 '시나리오가 없습니다' 'none'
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
Set-Content -LiteralPath (Join-Path $k 'scenarios\26_황건초창기\Scenario26.dat') -Value 'bad'; NewGame $true $true
Check '16 묶음 손상' (Run @('-Mode','on','-Id','26')) 1 '손상' 'none'
NewKit; Add-Content -LiteralPath (Join-Path $k 'scenarios.csv') -Value '26,b,b,BB,,' -Encoding UTF8
Check '17 번호 겹침' (Run @('-Mode','list')) 1 '두 번' 'none'
NewKit; Add-Content -LiteralPath (Join-Path $k 'scenarios.csv') -Value '14,b,b,BB,,' -Encoding UTF8
Check '18 게임이 쓰는 번호' (Run @('-Mode','list')) 1 '쓰는 번호' 'none'
# 고르는 화면: 26 넣기 -> 99 -> abc -> 26 빼기 -> Enter
NewKit; NewGame $true $true
$o = "26`n99`nabc`n26`n`n" | & $ps -NoProfile -ExecutionPolicy Bypass -File (Join-Path $k 'scenpack.ps1') -Game $g 2>&1 | Out-String
Check '19 고르는 화면(넣기·없는 번호·글자·빼기·끝)' @{ code = $LASTEXITCODE; text = $o } 0 '뺐습니다' 'none'
if (($o -notlike '*넣었습니다*') -or ($o -notlike '*목록에 없는 번호*') -or ($o -notlike '*숫자를 입력*')) { $fail++; Say ('FAIL  19b 화면 글: ' + $o.Trim()) } else { Say 'PASS  19b 화면 글' }
# 게임 폴더 자동 찾기: 묶음을 가짜 게임 폴더 안에 둠
$k2 = Join-Path $g 'pack'; Copy-Item -LiteralPath $kit -Destination $k2 -Recurse
$o = & $ps -NoProfile -ExecutionPolicy Bypass -File (Join-Path $k2 'scenpack.ps1') -Mode on -Id 26 2>&1 | Out-String
Check '20 게임 폴더 자동 찾기' @{ code = $LASTEXITCODE; text = $o } 0 ('게임 폴더: ' + $g) 'ours'
# bat 으로 실행(고르는 화면에 바로 Enter)
$o = "`n" | & cmd /c ('"' + (Join-Path $k2 'ScenarioPack.bat') + '"') 2>&1 | Out-String
if ($o -like '*황건초창기*') { Say 'PASS  21 ScenarioPack.bat 실행(목록 표시)' } else { $fail++; Say ('FAIL  21 bat: ' + $o.Trim()) }
$same = ((Sha (Join-Path $Real 'PK\Scenario\Scenario26.dat')) -eq $realBefore)
Say ("real game Scenario26 unchanged: $same"); if (-not $same) { $fail++ }
Say ("FAILED: $fail")
Remove-Item -LiteralPath $work -Recurse -Force
[IO.File]::WriteAllLines($log, $out, (New-Object System.Text.UTF8Encoding($true)))
exit $fail
