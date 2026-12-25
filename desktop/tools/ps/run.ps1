param([string]$Job="paint", [string]$Entry="render")
$ErrorActionPreference = 'Stop'
$root = (Get-Item -LiteralPath (Join-Path $PSScriptRoot '../..')).FullName
$main = (Join-Path $PSScriptRoot "$Entry.jsx").Replace('\','/')
$dir = $root.Replace('\','/')
$jobFile = "$dir/work/ps/$Job.jsxinc"
if (!(Test-Path -LiteralPath $jobFile)) { throw "Missing $jobFile" }
$app = New-Object -ComObject Photoshop.Application
$projectJson = ConvertTo-Json -InputObject $dir -Compress
$jobJson = ConvertTo-Json -InputObject $jobFile -Compress
$code = "var PROJECT = $projectJson; var JOBFILE = $jobJson;`n" + ((Get-Content -LiteralPath $main -Encoding utf8 | Where-Object {$_ -notmatch '^#target '}) -join "`n")
$result = $app.DoJavaScript($code)
Write-Output $result
if ($result -match '^FAILED') { throw $result }
