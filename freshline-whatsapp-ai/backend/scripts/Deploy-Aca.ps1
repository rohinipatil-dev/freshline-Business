# Deploy Freshline backend via Bicep + ACR build (no containerapp CLI extension).
# Usage (from backend/):  .\scripts\Deploy-Aca.ps1
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

function Get-DotEnv([string]$Path) {
    $map = @{}
    Get-Content $Path | ForEach-Object {
        $line = $_.Trim()
        if (-not $line -or $line.StartsWith("#")) { return }
        $i = $line.IndexOf("=")
        if ($i -lt 1) { return }
        $map[$line.Substring(0, $i).Trim()] = $line.Substring($i + 1).Trim()
    }
    return $map
}

function New-PgPassword {
    # Avoid shell-special characters that break az --parameters parsing.
    $bytes = New-Object byte[] 18
    [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
    $b64 = [Convert]::ToBase64String($bytes) -replace '[/+=]', 'x'
    return ($b64.Substring(0, 20) + "Aa1x")
}

$envMap = Get-DotEnv (Join-Path $Root ".env")
foreach ($required in @(
    "TWILIO_ACCOUNT_SID", "TWILIO_AUTH_TOKEN", "TWILIO_WHATSAPP_NUMBER",
    "AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_GPT_DEPLOYMENT", "AZURE_OPENAI_WHISPER_DEPLOYMENT"
)) {
    if (-not $envMap[$required]) { throw "Missing $required in .env" }
}

$RG = "freshline-rg"
$LOC = "uaenorth"
$ACR_NAME = if ($env:ACR_NAME) { $env:ACR_NAME } else { "freshlineacr$((Get-Random -Maximum 99999))" }
$IMAGE_TAG = if ($env:IMAGE_TAG) { $env:IMAGE_TAG } else { (Get-Date -Format "yyyyMMddHHmmss") }
$PG_ADMIN = "freshlineadmin"
$PG_DB = "freshline"
$PG_ADMIN_PASSWORD = if ($env:PG_ADMIN_PASSWORD) { $env:PG_ADMIN_PASSWORD } else { New-PgPassword }

Write-Host "==> Ensuring Container Registry: $ACR_NAME"
$acrExists = $false
try {
    az acr show -n $ACR_NAME -g $RG 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { $acrExists = $true }
} catch { $acrExists = $false }
if (-not $acrExists) {
    Write-Host "    Creating ACR..."
    az acr create -n $ACR_NAME -g $RG -l $LOC --sku Basic --admin-enabled true | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "Failed to create ACR $ACR_NAME" }
}
$ACR_LOGIN = (az acr show -n $ACR_NAME -g $RG --query loginServer -o tsv).Trim()
$ACR_USER = (az acr credential show -n $ACR_NAME --query username -o tsv).Trim()
$ACR_PASS = (az acr credential show -n $ACR_NAME --query "passwords[0].value" -o tsv).Trim()

Write-Host "==> Building image in ACR (cloud build): freshline-backend:$IMAGE_TAG"
az acr build `
    --registry $ACR_NAME `
    --image "freshline-backend:$IMAGE_TAG" `
    --file Dockerfile `
    .

$containerImage = "${ACR_LOGIN}/freshline-backend:${IMAGE_TAG}"
$deployName = "freshline-aca-$IMAGE_TAG"

Write-Host "==> Deploying infra (Postgres + Container Apps) via Bicep"
$outputsJson = az deployment group create `
    -g $RG `
    -n $deployName `
    --template-file (Join-Path $Root "infra\main.bicep") `
    --parameters `
        location=$LOC `
        namePrefix=freshline `
        containerImage=$containerImage `
        acrLoginServer=$ACR_LOGIN `
        acrUsername=$ACR_USER `
        acrPassword=$ACR_PASS `
        pgAdminUser=$PG_ADMIN `
        pgAdminPassword=$PG_ADMIN_PASSWORD `
        pgDatabaseName=$PG_DB `
        twilioAccountSid=$($envMap.TWILIO_ACCOUNT_SID) `
        twilioAuthToken=$($envMap.TWILIO_AUTH_TOKEN) `
        twilioWhatsappNumber=$($envMap.TWILIO_WHATSAPP_NUMBER) `
        azureOpenaiEndpoint=$($envMap.AZURE_OPENAI_ENDPOINT) `
        azureOpenaiApiKey=$($envMap.AZURE_OPENAI_API_KEY) `
        azureOpenaiGptDeployment=$($envMap.AZURE_OPENAI_GPT_DEPLOYMENT) `
        azureOpenaiWhisperDeployment=$($envMap.AZURE_OPENAI_WHISPER_DEPLOYMENT) `
    --query properties.outputs -o json

if (-not $outputsJson) { throw "Bicep deployment returned no outputs" }
$outputs = $outputsJson | ConvertFrom-Json
$pgFqdn = $outputs.pgFqdn.value
$pgServerName = $outputs.pgServerName.value
$fqdn = $outputs.fqdn.value
$webhook = $outputs.webhookUrl.value
$DATABASE_URL = "postgresql://${PG_ADMIN}:${PG_ADMIN_PASSWORD}@${pgFqdn}:5432/${PG_DB}?sslmode=require"

@"
ACR_NAME=$ACR_NAME
ACA_APP_NAME=freshline-backend
PG_SERVER_NAME=$pgServerName
PG_ADMIN_USER=$PG_ADMIN
PG_FQDN=$pgFqdn
PG_DB_NAME=$PG_DB
IMAGE_TAG=$IMAGE_TAG
ACA_FQDN=$fqdn
WEBHOOK_URL=$webhook
"@ | Set-Content -Path (Join-Path $Root ".aca-deploy.env") -Encoding utf8

@"
PG_ADMIN_PASSWORD=$PG_ADMIN_PASSWORD
DATABASE_URL=$DATABASE_URL
"@ | Set-Content -Path (Join-Path $Root ".aca-db.secret") -Encoding utf8

Write-Host ""
Write-Host "Deployed successfully."
Write-Host "  Health : https://$fqdn/health"
Write-Host "  Webhook: $webhook"
Write-Host ""
Write-Host "Update Twilio sandbox webhook to the URL above."
Write-Host "Then allow your IP on Postgres and import the catalog."
