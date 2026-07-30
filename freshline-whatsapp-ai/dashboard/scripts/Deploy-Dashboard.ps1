#!/usr/bin/env pwsh
# Deploy Freshline ops dashboard to Azure Container Apps.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function Get-DotEnv([string]$Path) {
    $map = @{}
    if (-not (Test-Path $Path)) { return $map }
    Get-Content $Path | ForEach-Object {
        $line = $_.Trim()
        if (-not $line -or $line.StartsWith("#")) { return }
        $i = $line.IndexOf("=")
        if ($i -lt 1) { return }
        $map[$line.Substring(0, $i).Trim()] = $line.Substring($i + 1).Trim()
    }
    return $map
}

$RG = "freshline-rg"
$ACR_NAME = "freshlineacr4603"
$IMAGE_TAG = if ($env:IMAGE_TAG) { $env:IMAGE_TAG } else { "v1" }
$BACKEND_URL = "https://freshline-backend.jollywave-c78faff3.uaenorth.azurecontainerapps.io"

$backendEnv = Get-DotEnv (Join-Path (Split-Path $Root) "backend\.env")
$localEnv = Get-DotEnv (Join-Path $Root ".env.local")
$dashKey = $localEnv["DASHBOARD_API_KEY"]
if (-not $dashKey) { $dashKey = $backendEnv["DASHBOARD_API_KEY"] }
if (-not $dashKey) { $dashKey = "dev-dashboard-key-change-me" }
$dashPassword = $localEnv["DASHBOARD_PASSWORD"]
if (-not $dashPassword) { $dashPassword = $env:DASHBOARD_PASSWORD }
if (-not $dashPassword) { throw "Set DASHBOARD_PASSWORD in dashboard/.env.local or environment before deploy." }
$dashSessionSecret = $localEnv["DASHBOARD_SESSION_SECRET"]
if (-not $dashSessionSecret) { $dashSessionSecret = $env:DASHBOARD_SESSION_SECRET }
if (-not $dashSessionSecret) { $dashSessionSecret = $dashKey }
$dashEmail = $localEnv["DASHBOARD_EMAIL"]
if (-not $dashEmail) { $dashEmail = $env:DASHBOARD_EMAIL }
if (-not $dashEmail) { $dashEmail = "freshlineadmin@autothinker.org" }

$ACR_LOGIN = (az acr show -n $ACR_NAME -g $RG --query loginServer -o tsv).Trim()
$ACR_USER = (az acr credential show -n $ACR_NAME --query username -o tsv).Trim()
$ACR_PASS = (az acr credential show -n $ACR_NAME --query "passwords[0].value" -o tsv).Trim()

$image = "${ACR_LOGIN}/freshline-dashboard:${IMAGE_TAG}"
Write-Host "==> Building $image in ACR (no local Docker required)"
# --no-logs avoids Windows Azure CLI charmap crashes on Next.js build output (▲)
az acr build `
    -r $ACR_NAME `
    -g $RG `
    -t "freshline-dashboard:${IMAGE_TAG}" `
    --build-arg "BACKEND_API_URL=$BACKEND_URL" `
    --build-arg "DASHBOARD_API_KEY=$dashKey" `
    --no-logs `
    .
if ($LASTEXITCODE -ne 0) { throw "acr build failed" }
Write-Host "==> Waiting for ACR build to finish..."
$deadline = (Get-Date).AddMinutes(25)
do {
    Start-Sleep -Seconds 15
    $run = az acr task list-runs -r $ACR_NAME --top 1 -o json | ConvertFrom-Json | Select-Object -First 1
    $status = $run.status
    Write-Host "    run $($run.runId): $status"
    if ($status -eq "Succeeded") { break }
    if ($status -eq "Failed" -or $status -eq "Canceled") { throw "acr build ended with status $status" }
} while ((Get-Date) -lt $deadline)
if ($status -ne "Succeeded") { throw "acr build timed out (last status: $status)" }

Write-Host "==> Deploying Container App freshline-dashboard"
$outputsJson = az deployment group create `
    -g $RG `
    -n "freshline-dashboard-$IMAGE_TAG" `
    --template-file (Join-Path $Root "infra\main.bicep") `
    --parameters `
        location=uaenorth `
        containerImage=$image `
        acrLoginServer=$ACR_LOGIN `
        acrUsername=$ACR_USER `
        acrPassword=$ACR_PASS `
        environmentName=freshline-env `
        backendApiUrl=$BACKEND_URL `
        dashboardApiKey=$dashKey `
        dashboardPassword=$dashPassword `
        dashboardSessionSecret=$dashSessionSecret `
        dashboardEmail=$dashEmail `
    --query properties.outputs -o json

$outputs = $outputsJson | ConvertFrom-Json
$url = $outputs.url.value
Write-Host ""
Write-Host "Dashboard deployed: $url"
Write-Host $url | Set-Content (Join-Path $Root ".aca-dashboard.url") -Encoding utf8
