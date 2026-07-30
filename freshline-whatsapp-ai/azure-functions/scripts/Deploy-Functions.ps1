#!/usr/bin/env pwsh
# Provision + deploy Freshline Azure Functions (order-sync, invoice-generator),
# then wire ORDER_SYNC_URL into the existing backend Container App.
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
$LOC = "uaenorth"
$FUNC_APP = if ($env:FUNC_APP_NAME) { $env:FUNC_APP_NAME } else { "freshline-functions" }
$STORAGE = if ($env:FUNC_STORAGE_NAME) { $env:FUNC_STORAGE_NAME } else { "flfreshlinefunc01" }

$backendEnv = Get-DotEnv (Join-Path (Split-Path $Root) "backend\.env")
$dashEnv = Get-DotEnv (Join-Path (Split-Path $Root) "dashboard\.env.local")
$apiKey = $env:FUNCTION_API_KEY
if (-not $apiKey) { $apiKey = $dashEnv["DASHBOARD_API_KEY"] }
if (-not $apiKey) { $apiKey = $backendEnv["DASHBOARD_API_KEY"] }
if (-not $apiKey) { $apiKey = "dev-dashboard-key-change-me" }

Write-Host "==> Ensuring resource group $RG"
az group show -n $RG 1>$null 2>$null
if ($LASTEXITCODE -ne 0) { throw "Resource group $RG not found" }

Write-Host "==> Ensuring storage account $STORAGE"
$stExists = $false
try {
    az storage account show -n $STORAGE -g $RG 1>$null 2>$null
    if ($LASTEXITCODE -eq 0) { $stExists = $true }
} catch { $stExists = $false }
if (-not $stExists) {
    az storage account create `
        -n $STORAGE -g $RG -l $LOC `
        --sku Standard_LRS `
        --kind StorageV2 `
        --allow-blob-public-access false | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Failed to create storage $STORAGE" }
}

$ST_CONN = (az storage account show-connection-string -n $STORAGE -g $RG --query connectionString -o tsv).Trim()

Write-Host "==> Ensuring Function App $FUNC_APP"
$fnExists = $false
try {
    az functionapp show -n $FUNC_APP -g $RG 1>$null 2>$null
    if ($LASTEXITCODE -eq 0) { $fnExists = $true }
} catch { $fnExists = $false }

if (-not $fnExists) {
    Write-Host "    Creating consumption plan Function App (Python 3.12)..."
    az functionapp create `
        -n $FUNC_APP -g $RG `
        --consumption-plan-location $LOC `
        --runtime python `
        --runtime-version 3.12 `
        --functions-version 4 `
        --os-type Linux `
        --storage-account $STORAGE | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Failed to create function app $FUNC_APP" }
}

Write-Host "==> Configuring app settings"
az functionapp config appsettings set -n $FUNC_APP -g $RG --settings `
    "AzureWebJobsStorage=$ST_CONN" `
    "FUNCTIONS_WORKER_RUNTIME=python" `
    "FUNCTION_API_KEY=$apiKey" `
    "DASHBOARD_API_KEY=$apiKey" `
    "AZURE_STORAGE_CONNECTION_STRING=$ST_CONN" `
    "INVOICE_CONTAINER=invoices" | Out-Null

Write-Host "==> Creating invoices blob container (idempotent)"
az storage container create --name invoices --connection-string $ST_CONN 1>$null 2>$null

Write-Host "==> Deploying function code via Azure Functions Core Tools"
az functionapp config appsettings set -n $FUNC_APP -g $RG --settings `
    "SCM_DO_BUILD_DURING_DEPLOYMENT=true" `
    "ENABLE_ORYX_BUILD=true" `
    "AzureWebJobsFeatureFlags=EnableWorkerIndexing" | Out-Null

$funcExe = Get-Command func -ErrorAction SilentlyContinue
if (-not $funcExe) {
    throw "Azure Functions Core Tools (func) not found. Install from https://aka.ms/azfunc-get-started"
}

func azure functionapp publish $FUNC_APP --python --build remote
if ($LASTEXITCODE -ne 0) { throw "func azure functionapp publish failed" }

$fnHost = (az functionapp show -n $FUNC_APP -g $RG --query defaultHostName -o tsv).Trim()
$orderSyncUrl = "https://$fnHost/api/order-sync"
$invoiceUrl = "https://$fnHost/api/invoice-generator"

Write-Host "==> Wiring backend Container App env"
az containerapp update -n freshline-backend -g $RG --set-env-vars `
    "ORDER_SYNC_URL=$orderSyncUrl" `
    "INVOICE_GENERATOR_URL=$invoiceUrl" `
    "AZURE_FUNCTION_KEY=$apiKey" | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Warning "Could not update freshline-backend env vars - set them manually."
}

$envOut = @(
    "FUNC_APP_NAME=$FUNC_APP"
    "FUNC_STORAGE_NAME=$STORAGE"
    "ORDER_SYNC_URL=$orderSyncUrl"
    "INVOICE_GENERATOR_URL=$invoiceUrl"
    "FUNCTION_HOST=https://$fnHost"
) -join "`n"
Set-Content -Path (Join-Path $Root ".aca-functions.env") -Value $envOut -Encoding utf8

Write-Host ""
Write-Host "Functions deployed."
Write-Host "  order-sync:          $orderSyncUrl"
Write-Host "  invoice-generator:   $invoiceUrl"
Write-Host "Backend env updated with ORDER_SYNC_URL / INVOICE_GENERATOR_URL / AZURE_FUNCTION_KEY"
Write-Host "Confirm a WhatsApp order to exercise the fire-and-forget sync path."
