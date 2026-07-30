@description('Azure region')
param location string = resourceGroup().location

@description('Container image')
param containerImage string

@description('ACR login server')
param acrLoginServer string

@description('ACR username')
param acrUsername string

@secure()
param acrPassword string

@description('Existing Container Apps environment name')
param environmentName string = 'freshline-env'

@description('Backend API base URL (no trailing slash)')
param backendApiUrl string

@secure()
param dashboardApiKey string

@secure()
param dashboardPassword string

@secure()
param dashboardSessionSecret string

@description('Allowed dashboard login email')
param dashboardEmail string = 'freshlineadmin@autothinker.org'

param appName string = 'freshline-dashboard'

resource cae 'Microsoft.App/managedEnvironments@2024-03-01' existing = {
  name: environmentName
}

resource app 'Microsoft.App/containerApps@2024-03-01' = {
  name: appName
  location: location
  properties: {
    managedEnvironmentId: cae.id
    configuration: {
      activeRevisionsMode: 'Single'
      ingress: {
        external: true
        targetPort: 3000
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
        { name: 'dashboard-api-key', value: dashboardApiKey }
        { name: 'dashboard-password', value: dashboardPassword }
        { name: 'dashboard-session-secret', value: dashboardSessionSecret }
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
            { name: 'BACKEND_API_URL', value: backendApiUrl }
            { name: 'DASHBOARD_API_KEY', secretRef: 'dashboard-api-key' }
            { name: 'DASHBOARD_PASSWORD', secretRef: 'dashboard-password' }
            { name: 'DASHBOARD_SESSION_SECRET', secretRef: 'dashboard-session-secret' }
            { name: 'DASHBOARD_EMAIL', value: dashboardEmail }
            { name: 'PORT', value: '3000' }
            { name: 'HOSTNAME', value: '0.0.0.0' }
          ]
          probes: [
            {
              type: 'Liveness'
              httpGet: { path: '/login', port: 3000 }
              initialDelaySeconds: 20
              periodSeconds: 30
            }
            {
              type: 'Readiness'
              httpGet: { path: '/login', port: 3000 }
              initialDelaySeconds: 10
              periodSeconds: 10
            }
          ]
        }
      ]
      scale: {
        minReplicas: 1
        maxReplicas: 2
      }
    }
  }
}

output fqdn string = app.properties.configuration.ingress.fqdn
output url string = 'https://${app.properties.configuration.ingress.fqdn}'
