// =============================================================================
// Smart City RTI Demo — Azure Bicep Deployment
// Deploys supporting Azure infrastructure for the Fabric Smart City demo
//
// NOTE: Microsoft Fabric Workspace, Lakehouse, and Eventhouse are created
// directly in the Fabric portal (not via Bicep/ARM). This template deploys
// supporting Azure resources:
//   - Resource Group
//   - Azure Monitor Log Analytics Workspace (for operational monitoring)
//   - Azure Key Vault (for storing connection strings and secrets)
//   - Storage Account (for staging seed data CSVs)
// =============================================================================

targetScope = 'subscription'

@description('Azure region for all resources')
param location string = 'eastus'

@description('Environment prefix (e.g. smartcity-demo)')
param projectPrefix string = 'smartcity-demo'

@description('Client city name (used in tags)')
param cityName string = 'Ciudad Ejemplo'

@description('Your email for alert notifications')
param alertEmail string

// -----------------------------------------------------------------------------
// Resource Group
// -----------------------------------------------------------------------------
resource rg 'Microsoft.Resources/resourceGroups@2023-07-01' = {
  name: '${projectPrefix}-rg'
  location: location
  tags: {
    project:     'Smart City RTI Demo'
    city:        cityName
    platform:    'Microsoft Fabric'
    environment: 'demo'
  }
}

// -----------------------------------------------------------------------------
// Log Analytics Workspace (for operational monitoring)
// -----------------------------------------------------------------------------
module logAnalytics 'modules/log-analytics.bicep' = {
  name: 'logAnalytics'
  scope: rg
  params: {
    workspaceName: '${projectPrefix}-law'
    location: location
    retentionDays: 30
  }
}

// -----------------------------------------------------------------------------
// Key Vault (store Eventhouse URI, connection strings)
// -----------------------------------------------------------------------------
module keyVault 'modules/keyvault.bicep' = {
  name: 'keyVault'
  scope: rg
  params: {
    vaultName: '${projectPrefix}-kv'
    location: location
    logAnalyticsWorkspaceId: logAnalytics.outputs.workspaceId
  }
}

// -----------------------------------------------------------------------------
// Storage Account (staging area for seed CSV files)
// -----------------------------------------------------------------------------
module storage 'modules/storage.bicep' = {
  name: 'storage'
  scope: rg
  params: {
    storageAccountName: replace('${projectPrefix}stg', '-', '')
    location: location
    containerNames: [
      'seed-data'
      'exports'
      'backups'
    ]
  }
}

// -----------------------------------------------------------------------------
// Outputs
// -----------------------------------------------------------------------------
output resourceGroupName string = rg.name
output keyVaultName string = keyVault.outputs.vaultName
output storageAccountName string = storage.outputs.accountName
output storageConnectionString string = storage.outputs.connectionStringSecretName
