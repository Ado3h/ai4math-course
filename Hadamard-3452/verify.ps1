param([switch]$Full,[string]$Python='python')
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function Invoke-Check([string]$Script,[string]$DataPath='') {
    if ($DataPath) { & $Python -X utf8 $Script $DataPath } else { & $Python -X utf8 $Script }
    if($LASTEXITCODE -ne 0){throw "Failed: $Script"}
}
Invoke-Check 'agent/audit.py'
Invoke-Check 'proof/arithmetic07.py'
Add-Type -Path "$PWD/proof/Cover.cs"
Add-Type -Path "$PWD/proof/Recheck.cs"
Add-Type -Path "$PWD/proof/Stress.cs"
foreach($q in 4..9){[Cover]::Go($q)}
[Recheck]::Run()
[Stress]::Run()
if ($Full){
 $d=Join-Path $PWD ('work/trial-'+[guid]::NewGuid().ToString('N'))
 New-Item -ItemType Directory -Force -Path $d | Out-Null
 Copy-Item experiments "$d/experiments" -Recurse
 foreach($n in @('sweep','refine','walk')){New-Item -ItemType Directory "$d/$n"|Out-Null}
 Copy-Item experiments/starts.txt "$d/walk"
 foreach($n in @('Sweep','Refine','Walk')){Add-Type -Path "$PWD/experiments/$n.cs"}
 [Sweep]::Go("$d/sweep",0,600)
 [Refine]::Go("$d/refine",0,80)
 [Walk]::Go("$d/walk",0,48)
 Invoke-Check "$d/experiments/review600.py" "$d/sweep"
 Invoke-Check "$d/experiments/review80.py" "$d/refine"
 Invoke-Check "$d/experiments/verify_walk.py" "$d/walk"
 Invoke-Check "$d/experiments/verify06.py"
 foreach($f in 'runs.csv','refine.csv','walk.csv','screen06.csv'){
  if(Compare-Object (Get-Content "experiments/$f") (Get-Content "$d/experiments/$f")){throw "Mismatch in $f"}
 }
 Write-Output 'All 728 search records match.'
}
