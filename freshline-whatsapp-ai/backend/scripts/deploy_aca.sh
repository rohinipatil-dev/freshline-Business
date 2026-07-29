#!/usr/bin/env bash
# Provision Freshline backend on Azure Container Apps (UAE North).
# Usage (from backend/): bash scripts/deploy_aca.sh
#
# Reads secrets from backend/.env — never prints secret values.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

# shellcheck disable=SC1091
set -a
source .env
set +a

RG="${AZURE_RESOURCE_GROUP:-freshline-rg}"
LOC="${AZURE_LOCATION:-uaenorth}"
ACR_NAME="${ACR_NAME:-freshlineacr$RANDOM}"
ENV_NAME="${ACA_ENV_NAME:-freshline-env}"
APP_NAME="${ACA_APP_NAME:-freshline-backend}"
PG_SERVER="${PG_SERVER_NAME:-freshlinepg$RANDOM}"
PG_ADMIN="${PG_ADMIN_USER:-freshlineadmin}"
PG_DB="${PG_DB_NAME:-freshline}"
IMAGE_TAG="${IMAGE_TAG:-$(date +%Y%m%d%H%M%S)}"

if [[ -z "${TWILIO_ACCOUNT_SID:-}" || -z "${AZURE_OPENAI_API_KEY:-}" ]]; then
  echo "Missing required vars in .env (TWILIO_*, AZURE_OPENAI_*)" >&2
  exit 1
fi

# Generate a strong Postgres password if not provided.
if [[ -z "${PG_ADMIN_PASSWORD:-}" ]]; then
  PG_ADMIN_PASSWORD="$(openssl rand -base64 24 | tr -d '/+=' | cut -c1-24)Aa1"
fi

echo "==> Resource group: $RG ($LOC)"
az group show -n "$RG" >/dev/null

echo "==> Ensuring Container Registry: $ACR_NAME"
if ! az acr show -n "$ACR_NAME" -g "$RG" >/dev/null 2>&1; then
  az acr create -n "$ACR_NAME" -g "$RG" -l "$LOC" --sku Basic --admin-enabled true >/dev/null
fi
ACR_LOGIN="$(az acr show -n "$ACR_NAME" -g "$RG" --query loginServer -o tsv)"

echo "==> Ensuring Log Analytics + Container Apps Environment: $ENV_NAME"
if ! az containerapp env show -n "$ENV_NAME" -g "$RG" >/dev/null 2>&1; then
  LAW="freshline-logs"
  if ! az monitor log-analytics workspace show -n "$LAW" -g "$RG" >/dev/null 2>&1; then
    az monitor log-analytics workspace create -n "$LAW" -g "$RG" -l "$LOC" >/dev/null
  fi
  LAW_ID="$(az monitor log-analytics workspace show -n "$LAW" -g "$RG" --query customerId -o tsv)"
  LAW_KEY="$(az monitor log-analytics workspace get-shared-keys -n "$LAW" -g "$RG" --query primarySharedKey -o tsv)"
  az containerapp env create \
    -n "$ENV_NAME" -g "$RG" -l "$LOC" \
    --logs-workspace-id "$LAW_ID" \
    --logs-workspace-key "$LAW_KEY" >/dev/null
fi

echo "==> Ensuring Azure Postgres Flexible Server: $PG_SERVER"
if ! az postgres flexible-server show -n "$PG_SERVER" -g "$RG" >/dev/null 2>&1; then
  az postgres flexible-server create \
    -n "$PG_SERVER" -g "$RG" -l "$LOC" \
    --admin-user "$PG_ADMIN" \
    --admin-password "$PG_ADMIN_PASSWORD" \
    --sku-name Standard_B1ms \
    --tier Burstable \
    --storage-size 32 \
    --version 16 \
    --yes >/dev/null
  az postgres flexible-server db create \
    -g "$RG" -s "$PG_SERVER" -d "$PG_DB" >/dev/null
  # Allow Azure services (Container Apps) to connect.
  az postgres flexible-server firewall-rule create \
    -g "$RG" -n "$PG_SERVER" \
    --rule-name AllowAzureServices \
    --start-ip-address 0.0.0.0 \
    --end-ip-address 0.0.0.0 >/dev/null
fi

PG_FQDN="$(az postgres flexible-server show -n "$PG_SERVER" -g "$RG" --query fullyQualifiedDomainName -o tsv)"
# URL-encode is minimal; password was generated without reserved URL chars.
DATABASE_URL="postgresql://${PG_ADMIN}:${PG_ADMIN_PASSWORD}@${PG_FQDN}:5432/${PG_DB}?sslmode=require"

echo "==> Building and pushing image ${ACR_LOGIN}/freshline-backend:${IMAGE_TAG}"
az acr login -n "$ACR_NAME" >/dev/null
docker build -t "${ACR_LOGIN}/freshline-backend:${IMAGE_TAG}" .
docker push "${ACR_LOGIN}/freshline-backend:${IMAGE_TAG}"

ACR_USER="$(az acr credential show -n "$ACR_NAME" --query username -o tsv)"
ACR_PASS="$(az acr credential show -n "$ACR_NAME" --query passwords[0].value -o tsv)"

echo "==> Deploying Container App: $APP_NAME"
if az containerapp show -n "$APP_NAME" -g "$RG" >/dev/null 2>&1; then
  az containerapp update \
    -n "$APP_NAME" -g "$RG" \
    --image "${ACR_LOGIN}/freshline-backend:${IMAGE_TAG}" >/dev/null
  az containerapp secret set -n "$APP_NAME" -g "$RG" \
    --secrets \
      "database-url=${DATABASE_URL}" \
      "twilio-account-sid=${TWILIO_ACCOUNT_SID}" \
      "twilio-auth-token=${TWILIO_AUTH_TOKEN}" \
      "twilio-whatsapp-number=${TWILIO_WHATSAPP_NUMBER}" \
      "azure-openai-endpoint=${AZURE_OPENAI_ENDPOINT}" \
      "azure-openai-api-key=${AZURE_OPENAI_API_KEY}" \
      "azure-openai-gpt-deployment=${AZURE_OPENAI_GPT_DEPLOYMENT}" \
      "azure-openai-whisper-deployment=${AZURE_OPENAI_WHISPER_DEPLOYMENT}" >/dev/null
  az containerapp update -n "$APP_NAME" -g "$RG" \
    --set-env-vars \
      "DATABASE_URL=secretref:database-url" \
      "TWILIO_ACCOUNT_SID=secretref:twilio-account-sid" \
      "TWILIO_AUTH_TOKEN=secretref:twilio-auth-token" \
      "TWILIO_WHATSAPP_NUMBER=secretref:twilio-whatsapp-number" \
      "AZURE_OPENAI_ENDPOINT=secretref:azure-openai-endpoint" \
      "AZURE_OPENAI_API_KEY=secretref:azure-openai-api-key" \
      "AZURE_OPENAI_GPT_DEPLOYMENT=secretref:azure-openai-gpt-deployment" \
      "AZURE_OPENAI_WHISPER_DEPLOYMENT=secretref:azure-openai-whisper-deployment" >/dev/null
else
  az containerapp create \
    -n "$APP_NAME" -g "$RG" \
    --environment "$ENV_NAME" \
    --image "${ACR_LOGIN}/freshline-backend:${IMAGE_TAG}" \
    --registry-server "$ACR_LOGIN" \
    --registry-username "$ACR_USER" \
    --registry-password "$ACR_PASS" \
    --target-port 8000 \
    --ingress external \
    --min-replicas 1 \
    --max-replicas 3 \
    --cpu 0.5 --memory 1.0Gi \
    --secrets \
      "database-url=${DATABASE_URL}" \
      "twilio-account-sid=${TWILIO_ACCOUNT_SID}" \
      "twilio-auth-token=${TWILIO_AUTH_TOKEN}" \
      "twilio-whatsapp-number=${TWILIO_WHATSAPP_NUMBER}" \
      "azure-openai-endpoint=${AZURE_OPENAI_ENDPOINT}" \
      "azure-openai-api-key=${AZURE_OPENAI_API_KEY}" \
      "azure-openai-gpt-deployment=${AZURE_OPENAI_GPT_DEPLOYMENT}" \
      "azure-openai-whisper-deployment=${AZURE_OPENAI_WHISPER_DEPLOYMENT}" \
    --env-vars \
      "DATABASE_URL=secretref:database-url" \
      "TWILIO_ACCOUNT_SID=secretref:twilio-account-sid" \
      "TWILIO_AUTH_TOKEN=secretref:twilio-auth-token" \
      "TWILIO_WHATSAPP_NUMBER=secretref:twilio-whatsapp-number" \
      "AZURE_OPENAI_ENDPOINT=secretref:azure-openai-endpoint" \
      "AZURE_OPENAI_API_KEY=secretref:azure-openai-api-key" \
      "AZURE_OPENAI_GPT_DEPLOYMENT=secretref:azure-openai-gpt-deployment" \
      "AZURE_OPENAI_WHISPER_DEPLOYMENT=secretref:azure-openai-whisper-deployment" >/dev/null
fi

FQDN="$(az containerapp show -n "$APP_NAME" -g "$RG" --query properties.configuration.ingress.fqdn -o tsv)"
WEBHOOK="https://${FQDN}/freshline/whatsapp/webhook"

# Persist non-secret deploy metadata for local follow-up (catalog import).
cat > .aca-deploy.env <<EOF
ACR_NAME=${ACR_NAME}
ACA_ENV_NAME=${ENV_NAME}
ACA_APP_NAME=${APP_NAME}
PG_SERVER_NAME=${PG_SERVER}
PG_ADMIN_USER=${PG_ADMIN}
PG_FQDN=${PG_FQDN}
PG_DB_NAME=${PG_DB}
IMAGE_TAG=${IMAGE_TAG}
ACA_FQDN=${FQDN}
WEBHOOK_URL=${WEBHOOK}
EOF

# Keep DB password for one-time catalog import (gitignored).
umask 077
cat > .aca-db.secret <<EOF
PG_ADMIN_PASSWORD=${PG_ADMIN_PASSWORD}
DATABASE_URL=${DATABASE_URL}
EOF

echo ""
echo "Deployed successfully."
echo "  Health : https://${FQDN}/health"
echo "  Webhook: ${WEBHOOK}"
echo ""
echo "Update Twilio sandbox 'When a message comes in' to the Webhook URL above."
echo "Next: import catalog with scripts/import_catalog_to_azure.py (uses .aca-db.secret)."
