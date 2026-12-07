[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$Project,

    [Parameter(Mandatory = $false)]
    [string]$UV4 = "D:\tool\keil5MDK\UV4\UV4.exe"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $UV4)) {
    $fallback = "D:\tool\Keil\UV4\UV4.exe"
    if (Test-Path -LiteralPath $fallback) {
        $UV4 = $fallback
    }
    else {
        Write-Error "未找到 Keil UV4.exe：$UV4 或 $fallback"
        exit 99
    }
}

$resolvedProj = (Resolve-Path -LiteralPath $Project).Path
$projDir = Split-Path -Parent $resolvedProj
$logPath = Join-Path $projDir "build.log"

if (Test-Path -LiteralPath $logPath) {
    Remove-Item -LiteralPath $logPath -Force
}

Write-Host "[build.ps1] UV4     : $UV4"
Write-Host "[build.ps1] Project : $resolvedProj"

$proc = Start-Process -FilePath $UV4 `
    -ArgumentList @("-b", "`"$resolvedProj`"", "-j0", "-o", "`"$logPath`"") `
    -Wait -PassThru

$exitCode = $proc.ExitCode

if (Test-Path -LiteralPath $logPath) {
    $lines = Get-Content -LiteralPath $logPath -Encoding Default
    $diag = $lines | Where-Object { $_ -match "(?i)\berror\b|\bwarning\b|Error\(s\)" }
    if ($diag) {
        Write-Host "--- 编译诊断摘要 ---"
        $diag | ForEach-Object { Write-Host $_ }
    }
    else {
        Write-Host "--- 编译日志尾部 ---"
        $lines | Select-Object -Last 10 | ForEach-Object { Write-Host $_ }
    }
}
else {
    Write-Warning "未生成 build.log：$logPath"
}

Write-Host "[build.ps1] 退出码：$exitCode（0=成功，1=有警告，>=2=有错误）"
exit $exitCode
