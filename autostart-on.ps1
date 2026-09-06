# Create a Windows startup shortcut for the XIAO desktop pet.
# Safe to re-run after moving the folder: paths are resolved from the script's own directory.
$startup = [Environment]::GetFolderPath('Startup')
$link    = Join-Path $startup 'QinXiao_Pet.lnk'

# Locate pythonw automatically (prefer pythonw.exe next to python, fall back to the pythonw command)
$pythonw = 'pythonw'
$py = Get-Command pythonw -ErrorAction SilentlyContinue
if ($py) {
    $pythonw = $py.Source
} else {
    $pyexe = (Get-Command python -ErrorAction Stop).Source
    $candidate = Join-Path (Split-Path $pyexe) 'pythonw.exe'
    if (Test-Path $candidate) { $pythonw = $candidate }
}

$pet = Join-Path $PSScriptRoot 'pet.py'
$dir = $PSScriptRoot

$W = New-Object -ComObject WScript.Shell
$s = $W.CreateShortcut($link)
$s.TargetPath = $pythonw
$s.Arguments = '"' + $pet + '"'
$s.WorkingDirectory = $dir
$s.Description = 'QinXiao desktop pet (auto-start)'
$s.Save()

Write-Host 'OK, created:' $link
