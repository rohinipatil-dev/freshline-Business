@description('Azure region')
param location string = resourceGroup().location

@description('Base name for resources')
param namePrefix string = 'freshline'

@description('Container image (ACR loginServer/repo:tag)')
param containerImage string

@secure()
@description('ACR admin password')
param acrPassword string

@description('ACR login server, e.g. myacr.azurecr.io')
param acrLoginServer string

@description('ACR username')
param acrUsername string

@secure()
param twilioAccountSid string

@secure()
param twilioAuthToken string

@secure()
param twilioWhatsappNumber string

@secure()
param azureOpenaiEndpoint string

@secure()
param azureOpenaiApiKey string

@secure()
param dashboardApiKey string

param azureOpenaiGptDeployment string = 'gpt-5.1'
param azureOpenaiWhisperDeployment string = 'whisper'

@secure()
param pgAdminPassword string

param pgAdminUser string = 'freshlineadmin'
param pgDatabaseName string = 'freshline'

var envName = '${namePrefix}-env'
var appName = '${namePrefix}-backend'
var lawName = '${namePrefix}-logs'
var pgServerName = '${namePrefix}pg${uniqueString(resourceGroup().id)}'

resource law 'Microsoft.OperationalInsights/workspaces@2022-10-01' = {
  name: lawName
  location: location
  properties: {
    sku: { name: 'PerGB2018' }
    retentionInDays: 30
  }
}

resource cae 'Microsoft.App/managedEnvironments@2024-03-01' = {
  name: envName
  location: location
  properties: {
    appLogsConfiguration: {
      destination: 'log-analytics'
      logAnalyticsConfiguration: {
        customerId: law.properties.customerId
        sharedKey: law.listKeys().primarySharedKey
      }
    }
  }
}

resource pg 'Microsoft.DBforPostgreSQL/flexibleServers@2024-08-01' = {
  name: pgServerName
  location: location
  sku: {
    name: 'Standard_B1ms'
    tier: 'Burstable'
  }
  properties: {
    version: '16'
    administratorLogin: pgAdminUser
    administratorLoginPassword: pgAdminPassword
    storage: { storageSizeGB: 32 }
    backup: { backupRetentionDays: 7 }
    highAvailability: { mode: 'Disabled' }
    authConfig: {
      activeDirectoryAuth: 'Disabled'
      passwordAuth: 'Enabled'
    }
  }
}

resource pgFirewall 'Microsoft.DBforPostgreSQL/flexibleServers/firewallRules@2024-08-01' = {
  parent: pg
  name: 'AllowAzureServices'
  properties: {
    startIpAddress: '0.0.0.0'
    endIpAddress: '0.0.0.0'
  }
}

resource pgDb 'Microsoft.DBforPostgreSQL/flexibleServers/databases@2024-08-01' = {
  parent: pg
  name: pgDatabaseName
  properties: {
    charset: 'UTF8'
    collation: 'en_US.utf8'
  }
}

var databaseUrl = 'postgresql://${pgAdminUser}:${pgAdminPassword}@${pg.properties.fullyQualifiedDomainName}:5432/${pgDatabaseName}?sslmode=require'

resource app 'Microsoft.App/containerApps@2024-03-01' = {
  name: appName
  location: location
  properties: {
    managedEnvironmentId: cae.id
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        targetPort: 8000
        transport: 'auto'
        allowInsecure: false
      }
      registries: [
        {
          server: acrLoginServer
          username: acrUsername
          passwordSecretRef: 'acr-password'
        }
      ]
      secrets: [
        { name: 'acr-password', value: acrPassword }
        { name: 'database-url', value: databaseUrl }
        { name: 'twilio-account-sid', value: twilioAccountSid }
        { name: 'twilio-auth-token', value: twilioAuthToken }
        { name: 'twilio-whatsapp-number', value: twilioWhatsappNumber }
        { name: 'azure-openai-endpoint', value: azureOpenaiEndpoint }
        { name: 'azure-openai-api-key', value: azureOpenaiApiKey }
        { name: 'dashboard-api-key', value: dashboardApiKey }
      ]
    }
    template: {
      containers: [
        {
          name: appName
          image: containerImage
          resources: {
            cpu: json('0.5')
            memory: '1Gi'
          }
          env: [
            { name: 'DATABASE_URL', secretRef: 'database-url' }
            { name: 'TWILIO_ACCOUNT_SID', secretRef: 'twilio-account-sid' }
            { name: 'TWILIO_AUTH_TOKEN', secretRef: 'twilio-auth-token' }
            { name: 'TWILIO_WHATSAPP_NUMBER', secretRef: 'twilio-whatsapp-number' }
            { name: 'AZURE_OPENAI_ENDPOINT', secretRef: 'azure-openai-endpoint' }
            { name: 'AZURE_OPENAI_API_KEY', secretRef: 'azure-openai-api-key' }
            { name: 'AZURE_OPENAI_GPT_DEPLOYMENT', value: azureOpenaiGptDeployment }
            { name: 'AZURE_OPENAI_WHISPER_DEPLOYMENT', value: azureOpenaiWhisperDeployment }
            { name: 'DASHBOARD_API_KEY', secretRef: 'dashboard-api-key' }
          ]
          probes: [
            {
              type: 'Liveness'
              httpGet: { path: '/health', port: 8000 }
              initialDelaySeconds: 40
              periodSeconds: 30
            }
            {
              type: 'Readiness'
              httpGet: { path: '/health', port: 8000 }
              initialDelaySeconds: 15
              periodSeconds: 10
            }
          ]
        }
      ]
      scale: {
        minReplicas: 1
        maxReplicas: 3
      }
    }
  }
  dependsOn: [
    pgDb
    pgFirewall
  ]
}

output fqdn string = app.properties.configuration.ingress.fqdn
output webhookUrl string = 'https://${app.properties.configuration.ingress.fqdn}/freshline/whatsapp/webhook'
output pgFqdn string = pg.properties.fullyQualifiedDomainName
output pgServerName string = pg.name
output containerAppName string = app.name
output environmentName string = cae.name
