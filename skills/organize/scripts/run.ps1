# Keep this dispatcher ASCII-compatible with Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'
if ($args.Count -lt 1 -or $args[0] -notin @('notes','collection','study','archive')) { throw 'Choose one of notes, collection, study, archive' }
$scriptFile = Join-Path $PSScriptRoot ($args[0] + '.py')
$extra = @($args | Select-Object -Skip 1)
$candidates = @('py','python','python3')
if ($env:MY_SKILLS_PYTHON) { $candidates = @($env:MY_SKILLS_PYTHON) }
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
foreach ($candidate in $candidates) {
    $exe = Get-Command -Name $candidate -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $exe) { continue }
    $flags = @()
    if ($exe.Name -in @('py.exe','py')) { $flags = @('-3') }
    try {
        & $exe.Source @flags -I -B -c 'import sys; sys.exit(sys.version_info < (3,10))' 2>$null
        if ($LASTEXITCODE -ne 0) { continue }
    } catch { continue }
    if ($MyInvocation.ExpectingInput) {
        $input | & $exe.Source @flags -B -X utf8 $scriptFile @extra
    } else {
        & $exe.Source @flags -B -X utf8 $scriptFile @extra
    }
    exit $LASTEXITCODE
}
throw 'Python 3.10+ required. Set MY_SKILLS_PYTHON to an interpreter path.'
