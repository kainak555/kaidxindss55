param(
    [string]$BaseUrl = "http://xlcs.jjsuan.cn",
    [string]$ProjectRoot = (Get-Location).Path
)

$ErrorActionPreference = "Stop"
$BaseUrl = $BaseUrl.TrimEnd("/")
$AppJs = Join-Path $ProjectRoot "js/chunk.app.1794883056419.js"
if (-not (Test-Path $AppJs)) {
    throw "找不到 $AppJs。请在解压后的 static-invite-pages 目录运行此脚本。"
}

$AppText = Get-Content -Raw -Encoding UTF8 $AppJs
$ChunkIds = [regex]::Matches($AppText, '\.e\("([^"]+)"\)') |
    ForEach-Object { $_.Groups[1].Value } |
    Sort-Object -Unique

$JsDir = Join-Path $ProjectRoot "js"
$CssDir = Join-Path $ProjectRoot "css"
New-Item -ItemType Directory -Force -Path $JsDir, $CssDir | Out-Null

$Results = [System.Collections.Generic.List[object]]::new()

foreach ($Chunk in $ChunkIds) {
    $JsName = "chunk.$Chunk.1794883056419.js"
    $JsPath = Join-Path $JsDir $JsName
    $JsUrl = "$BaseUrl/js/$JsName"

    if (Test-Path $JsPath) {
        $Results.Add([pscustomobject]@{ Type="JS"; Chunk=$Chunk; Status="already-present"; Url=$JsUrl })
    } else {
        & curl.exe --silent --show-error --location --max-redirs 5 --fail --output $JsPath $JsUrl
        if ($LASTEXITCODE -eq 0 -and (Test-Path $JsPath) -and (Get-Item $JsPath).Length -gt 0) {
            $Results.Add([pscustomobject]@{ Type="JS"; Chunk=$Chunk; Status="downloaded"; Url=$JsUrl })
        } else {
            if (Test-Path $JsPath) { Remove-Item $JsPath -Force }
            $Results.Add([pscustomobject]@{ Type="JS"; Chunk=$Chunk; Status="failed-or-not-found"; Url=$JsUrl })
        }
    }

    $CssName = "chunk.$Chunk.1794883056419.css"
    $CssPath = Join-Path $CssDir $CssName
    $CssUrl = "$BaseUrl/css/$CssName"

    if (Test-Path $CssPath) {
        $Results.Add([pscustomobject]@{ Type="CSS"; Chunk=$Chunk; Status="already-present"; Url=$CssUrl })
    } else {
        & curl.exe --silent --show-error --location --max-redirs 5 --fail --output $CssPath $CssUrl 2>$null
        if ($LASTEXITCODE -eq 0 -and (Test-Path $CssPath) -and (Get-Item $CssPath).Length -gt 0) {
            $Results.Add([pscustomobject]@{ Type="CSS"; Chunk=$Chunk; Status="downloaded"; Url=$CssUrl })
        } else {
            if (Test-Path $CssPath) { Remove-Item $CssPath -Force }
            $Results.Add([pscustomobject]@{ Type="CSS"; Chunk=$Chunk; Status="not-found-or-failed"; Url=$CssUrl })
        }
    }
}

$Report = Join-Path $ProjectRoot "chunk-download-report.csv"
$Results | Export-Csv -NoTypeInformation -Encoding UTF8 $Report
$Results | Group-Object Type, Status | Select-Object Name, Count | Format-Table -AutoSize
Write-Host "报告已写入：$Report"
Write-Host "若大量请求报错，请尝试将 BaseUrl 改为 https://xlcs.jjsuan.cn；若仍提示重定向过多，说明源站/CDN 当前存在跳转问题。"
