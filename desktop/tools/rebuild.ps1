param(
    [ValidateSet('Check','Pack','Import','Repaint','Proof','Test')]
    [string]$Mode = 'Check'
)
$ErrorActionPreference='Stop'
$root=(Get-Item -LiteralPath (Join-Path $PSScriptRoot '..')).FullName
Push-Location -LiteralPath $root
try {
    $py=Join-Path $root '.venv\Scripts\python.exe'
    if(!(Test-Path -LiteralPath $py)) { $py='python.exe' }
    foreach ($subdir in 'work\ps','work\checks','art\PSD') {
        $location=Join-Path $root $subdir
        if(!(Test-Path -LiteralPath $location)) {New-Item -Path $location -ItemType Directory | Out-Null}
    }
    function Invoke-PrismPython {
        & $py @args
        if ($LASTEXITCODE -ne 0) {throw "Failed to run $args"}
    }
    if ($Mode -eq 'Check') {
        Invoke-PrismPython tools/from_psd.py
    }
    if ($Mode -eq 'Import') {
        Invoke-PrismPython tools/from_psd.py --apply
    }
    if ($Mode -eq 'Repaint') {
        $sections=[ordered]@{portrait='portrait';fringe='fringe';tresses='tresses';hands='grip';gown='gown';skirts='skirts';polish='polish';atmosphere='glass';horizon='sky'}
        foreach($entry in $sections.GetEnumerator()) {
            Invoke-PrismPython "tools/$($entry.Key).py"
            & .\tools\ps\run.ps1 -Job $entry.Value
        }
        Invoke-PrismPython tools/masters.py
        & .\tools\ps\run.ps1 -Job 'Prism_Character' -Entry 'assemble'
        Invoke-PrismPython tools/masters.py sky
        & .\tools\ps\run.ps1 -Job 'Prism_Atmosphere' -Entry 'assemble'
    }
    if ($Mode -in 'Pack','Import','Repaint') {
        Invoke-PrismPython tools/atlas.py
        Invoke-PrismPython tools/rig.py
        Invoke-PrismPython tools/skypack.py
    }
    & node.exe tools/check_core.cjs
    if ($LASTEXITCODE -ne 0) {throw 'Core validation failed'}
    if ($Mode -eq 'Proof') {
        Invoke-PrismPython tools/composition.py render
        & .\tools\ps\run.ps1 -Job 'Prism_Composition' -Entry 'composition'
        Invoke-PrismPython tools/composition.py check
    }
    if ($Mode -eq 'Test') {
        Invoke-PrismPython tools/reactions.py
        Invoke-PrismPython tools/transitions.py
        Invoke-PrismPython tools/view.py face
        Invoke-PrismPython tools/livecheck.py gpu demo
        Invoke-PrismPython tools/hostcheck.py
        Invoke-PrismPython tools/screens.py
        Invoke-PrismPython tools/gallery.py
    }
} finally { Pop-Location }
