#requires -Version 7.0
[CmdletBinding()]
param(
 [Parameter(Mandatory)][string]$Source,
 [ValidatePattern('^[a-zA-Z][a-zA-Z0-9_]*_$')][string]$Prefix='DDM_GMP_',
 [ValidatePattern('^[a-zA-Z0-9_]+$')][string]$Pbo='ddm_german_music',
 [ValidatePattern('^@[a-zA-Z0-9_-]+$')][string]$Folder='@DDM_GermanMusicPack',
 [ValidatePattern('^[\p{L}\p{N} _.-]+$')][string]$Title='DDM German Music Pack',
 [string]$Output=(Join-Path $PSScriptRoot '..\dist'),
 [string]$Work=(Join-Path $PSScriptRoot '..\work'),
 [string]$FFmpegDir='',
 [Parameter(Mandatory)][string]$Tools,
 [ValidateRange(1,180)][int]$Minutes=60,
 [string]$Python='python'
)
$ErrorActionPreference='Stop'
$Source=(Resolve-Path -LiteralPath $Source).Path
$Tools=(Resolve-Path -LiteralPath $Tools).Path
if (!$FFmpegDir) {$FFmpegDir=Split-Path (Get-Command ffmpeg.exe).Source}
$FFmpegDir=(Resolve-Path -LiteralPath $FFmpegDir).Path
foreach($exe in 'ffmpeg.exe','ffprobe.exe'){if(!(Test-Path "$FFmpegDir\$exe")){throw "Missing $exe"}}
$Work=[IO.Path]::GetFullPath($Work,$pwd.Path)
$Output=[IO.Path]::GetFullPath($Output,$pwd.Path)
$Mod=Join-Path $Output $Folder
foreach($d in $Work,$Mod,$Output){
 if(($d+'\').StartsWith($Source.TrimEnd('\')+'\',[StringComparison]::OrdinalIgnoreCase)){throw "Source and output must be separate"}
}
$KeyName=$Prefix+'100'
$Sign=Join-Path $Work 'sign'
New-Item -ItemType Directory -Force -Path $Sign,$Output | Out-Null
$Private=Join-Path $Sign "$KeyName.biprivatekey"
$Public=Join-Path $Sign "$KeyName.bikey"
if(!(Test-Path $Private)){
 if((Test-Path $Public) -or (Test-Path "$Mod\Keys\$KeyName.bikey")){throw 'Restore the original private key in work\sign'}
 Push-Location $Sign
 try {& "$Tools\DsUtils\DSCreateKey.exe" $KeyName
 if($LASTEXITCODE -ne 0){throw 'DSCreateKey failed'}} finally {Pop-Location}
}
if(!(Test-Path $Public)){throw 'Public key missing'}
& $Python -B -X utf8 "$PSScriptRoot\pack.py" $Source $FFmpegDir "$Work\cache" ($Minutes*60) $Tools $Mod $Prefix $Pbo $Title
if($LASTEXITCODE -ne 0){throw 'Conversion or package validation failed'}
& $Python -B -X utf8 "$PSScriptRoot\catalog.py" "$Output\${Prefix}Catalog.csv" "$Work\cache\$Prefix" $Title
if($LASTEXITCODE -ne 0){throw 'Catalog generation failed'}
$Bank="$Mod\Addons\$Pbo.pbo"
Copy-Item -LiteralPath $Public -Destination "$Mod\Keys" -Force
& "$Tools\DsUtils\DSSignFile.exe" $Private $Bank
if($LASTEXITCODE -ne 0 -or !(Test-Path "$Bank.$KeyName.bisign")){throw 'Signing failed'}
$verification=& "$Tools\DsUtils\DSCheckSignatures.exe" "$Mod\Addons" "$Mod\Keys" 2>&1
if($LASTEXITCODE -ne 0 -or "$verification" -notmatch 'is OK'){throw "$verification"}
$verification
$guide=Get-Content -Raw "$PSScriptRoot\Admin.md"
$guide.Replace('{MOD}',$Folder).Replace('{TITLE}',$Title).Replace('{KEY}',$KeyName) | Set-Content "$Mod\README.md" -Encoding utf8
$report=Join-Path $Output ($Prefix+'Report.json')
$r=Get-Content -Raw $report | ConvertFrom-Json -AsHashtable
$r.signature='DSCheckSignatures OK'
$r.pbo_sha256=(Get-FileHash -LiteralPath $Bank).Hash
$r.mod_bytes=(Get-ChildItem $Mod -Recurse -File | Measure-Object Length -Sum).Sum
$r | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $report -Encoding utf8
$r | Select-Object tracks,tapes,groups,peak_dbfs,mod_bytes,signature
