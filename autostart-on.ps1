# 创建 Windows 开机自启快捷方式（秦肖桌面宠物）
# 把 XIAO 文件夹挪过位置也能重新跑：路径自动取当前脚本所在目录。
$startup = [Environment]::GetFolderPath('Startup')
$link    = Join-Path $startup 'QinXiao_Pet.lnk'

# 自动定位 pythonw（优先找 python 同目录的 pythonw，找不到再退回到 pythonw 命令）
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
