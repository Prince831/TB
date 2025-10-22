import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { IntegrationArchitectureDiagram } from '../components/IntegrationArchitectureDiagram';
import { mockIntegrations } from '../utils/mockData';
import { Integration, IntegrationStatus, SUPPORTED_PROVIDERS } from '../types/integrations';
import { 
  Plus, 
  RefreshCw, 
  CheckCircle, 
  XCircle, 
  AlertCircle, 
  Clock,
  Shield,
  Lock,
  Eye,
  Activity,
  BookOpen
} from 'lucide-react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '../components/ui/dialog';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';

export function IntegrationsPage() {
  const [integrations, setIntegrations] = useState<Integration[]>(mockIntegrations);
  const [selectedIntegration, setSelectedIntegration] = useState<Integration | null>(null);
  const [isAddDialogOpen, setIsAddDialogOpen] = useState(false);

  const getStatusIcon = (status: IntegrationStatus) => {
    switch (status) {
      case 'active':
        return <CheckCircle className="h-4 w-4 text-green-500" />;
      case 'inactive':
        return <XCircle className="h-4 w-4 text-gray-400" />;
      case 'error':
        return <AlertCircle className="h-4 w-4 text-red-500" />;
      case 'pending':
        return <Clock className="h-4 w-4 text-yellow-500" />;
    }
  };

  const getStatusBadge = (status: IntegrationStatus) => {
    const variants: Record<IntegrationStatus, 'default' | 'secondary' | 'destructive' | 'outline'> = {
      active: 'default',
      inactive: 'secondary',
      error: 'destructive',
      pending: 'outline'
    };

    return (
      <Badge variant={variants[status]}>
        {status.charAt(0).toUpperCase() + status.slice(1)}
      </Badge>
    );
  };

  const columns = [
    { 
      key: 'institutionName', 
      header: 'Institution',
      render: (integration: Integration) => (
        <div>
          <p>{integration.institutionName}</p>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            {integration.institutionId}
          </p>
        </div>
      )
    },
    {
      key: 'provider',
      header: 'Provider',
      render: (integration: Integration) => (
        <div>
          <p>{integration.provider.name}</p>
          <Badge variant="outline" className="text-xs mt-1">
            {integration.provider.type}
          </Badge>
        </div>
      )
    },
    {
      key: 'status',
      header: 'Status',
      render: (integration: Integration) => (
        <div className="flex items-center gap-2">
          {getStatusIcon(integration.status)}
          {getStatusBadge(integration.status)}
        </div>
      )
    },
    {
      key: 'accessLevel',
      header: 'Access Level',
      render: (integration: Integration) => (
        <div className="flex items-center gap-2">
          <Lock className="h-4 w-4 text-blue-500" />
          <span className="text-sm">Read Only</span>
        </div>
      )
    },
    {
      key: 'lastSync',
      header: 'Last Sync',
      render: (integration: Integration) => (
        <span className="text-sm">
          {integration.lastSync 
            ? new Date(integration.lastSync).toLocaleString()
            : 'Never'
          }
        </span>
      )
    },
    {
      key: 'stats',
      header: 'Success Rate',
      render: (integration: Integration) => {
        const successRate = integration.stats.totalRequests > 0
          ? ((integration.stats.successfulRequests / integration.stats.totalRequests) * 100).toFixed(2)
          : '0';
        return (
          <div>
            <p className="text-sm">{successRate}%</p>
            <p className="text-xs text-gray-500 dark:text-gray-400">
              {integration.stats.totalRequests.toLocaleString()} requests
            </p>
          </div>
        );
      }
    },
  ];

  const activeIntegrations = integrations.filter(i => i.status === 'active').length;
  const totalRequests = integrations.reduce((sum, i) => sum + i.stats.totalRequests, 0);
  const avgSuccessRate = integrations.length > 0
    ? (integrations.reduce((sum, i) => {
        return sum + (i.stats.totalRequests > 0 
          ? (i.stats.successfulRequests / i.stats.totalRequests) * 100 
          : 0);
      }, 0) / integrations.length).toFixed(1)
    : '0';

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1>API Integrations</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Read-only connections to institution APIs - No write or execute permissions
          </p>
        </div>
        <Dialog open={isAddDialogOpen} onOpenChange={setIsAddDialogOpen}>
          <DialogTrigger asChild>
            <Button>
              <Plus className="h-4 w-4 mr-2" />
              Add Integration
            </Button>
          </DialogTrigger>
          <DialogContent className="sm:max-w-[600px]">
            <DialogHeader>
              <DialogTitle>Add New Integration</DialogTitle>
              <DialogDescription>
                Configure a new read-only API integration with an institution
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 mt-4">
              <div>
                <Label>Institution</Label>
                <Input placeholder="Select or enter institution name" className="mt-1" />
              </div>
              <div>
                <Label>Provider</Label>
                <Select>
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select API provider" />
                  </SelectTrigger>
                  <SelectContent>
                    {SUPPORTED_PROVIDERS.map((provider) => (
                      <SelectItem key={provider.id} value={provider.id}>
                        {provider.name} ({provider.type})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
                <div className="flex items-start gap-3">
                  <Shield className="h-5 w-5 text-blue-600 dark:text-blue-400 mt-0.5" />
                  <div className="text-sm">
                    <p className="text-blue-900 dark:text-blue-100 mb-1">
                      <strong>Read-Only Access Policy</strong>
                    </p>
                    <p className="text-blue-700 dark:text-blue-300">
                      All integrations are configured with read-only permissions. 
                      The platform can only retrieve data and cannot execute trades, 
                      transfers, or modify any data on the external system.
                    </p>
                  </div>
                </div>
              </div>
              <div className="flex justify-end gap-2 mt-6">
                <Button variant="outline" onClick={() => setIsAddDialogOpen(false)}>
                  Cancel
                </Button>
                <Button onClick={() => setIsAddDialogOpen(false)}>
                  Continue to Configuration
                </Button>
              </div>
            </div>
          </DialogContent>
        </Dialog>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Active Integrations</p>
                <p className="mt-1">{activeIntegrations}</p>
              </div>
              <Activity className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Total Providers</p>
                <p className="mt-1">{SUPPORTED_PROVIDERS.length}</p>
              </div>
              <Shield className="h-8 w-8 text-blue-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Total API Requests</p>
                <p className="mt-1">{totalRequests.toLocaleString()}</p>
              </div>
              <RefreshCw className="h-8 w-8 text-purple-500" />
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Avg Success Rate</p>
                <p className="mt-1">{avgSuccessRate}%</p>
              </div>
              <CheckCircle className="h-8 w-8 text-green-500" />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Main Content Tabs */}
      <Tabs defaultValue="integrations" className="space-y-6">
        <TabsList className="grid w-full grid-cols-3 max-w-[600px]">
          <TabsTrigger value="integrations">
            <Activity className="h-4 w-4 mr-2" />
            Integrations
          </TabsTrigger>
          <TabsTrigger value="providers">
            <Shield className="h-4 w-4 mr-2" />
            Providers
          </TabsTrigger>
          <TabsTrigger value="architecture">
            <BookOpen className="h-4 w-4 mr-2" />
            Architecture
          </TabsTrigger>
        </TabsList>

        {/* Integrations Tab */}
        <TabsContent value="integrations" className="space-y-6">
          {/* Security Notice */}
          <Card className="border-blue-200 dark:border-blue-800 bg-blue-50 dark:bg-blue-900/20">
            <CardContent className="p-4">
              <div className="flex items-start gap-3">
                <Lock className="h-5 w-5 text-blue-600 dark:text-blue-400 mt-0.5 flex-shrink-0" />
                <div>
                  <p className="text-sm">
                    <strong className="text-blue-900 dark:text-blue-100">Read-Only Integration Architecture:</strong>{' '}
                    <span className="text-blue-700 dark:text-blue-300">
                      This platform operates with read-only API access to all connected institutions. 
                      We can only retrieve account balances, transaction history, and user data. 
                      No write operations (trades, transfers, withdrawals) are permitted, ensuring your 
                      institution's data security and compliance with regulatory requirements.
                    </span>
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Integrations Table */}
          <Card>
            <CardHeader>
              <CardTitle>Active Integrations</CardTitle>
              <CardDescription>
                Configured API connections to institution systems
              </CardDescription>
            </CardHeader>
            <CardContent>
              <DataTable
                data={integrations}
                columns={columns}
                onRowClick={setSelectedIntegration}
                searchable
                searchPlaceholder="Search integrations..."
              />
            </CardContent>
          </Card>
        </TabsContent>

        {/* Supported Providers Tab */}
        <TabsContent value="providers" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Supported Integration Providers</CardTitle>
              <CardDescription>
                Pre-configured providers available for integration
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {SUPPORTED_PROVIDERS.map((provider) => (
                  <Card key={provider.id} className="border-gray-200 dark:border-gray-700">
                    <CardContent className="p-4">
                      <div className="flex items-start justify-between mb-3">
                        <div>
                          <h3 className="mb-1">{provider.name}</h3>
                          <Badge variant="outline" className="text-xs">
                            {provider.type}
                          </Badge>
                        </div>
                        <Lock className="h-5 w-5 text-blue-500" />
                      </div>
                      <p className="text-sm text-gray-600 dark:text-gray-400 mb-3">
                        {provider.description}
                      </p>
                      <div className="space-y-2">
                        <div className="flex items-center justify-between text-xs">
                          <span className="text-gray-600 dark:text-gray-400">Auth Method:</span>
                          <Badge variant="secondary" className="text-xs">
                            {provider.authMethod.replace('_', ' ').toUpperCase()}
                          </Badge>
                        </div>
                        <div className="flex items-center justify-between text-xs">
                          <span className="text-gray-600 dark:text-gray-400">Endpoints:</span>
                          <span>{provider.supportedEndpoints.length} available</span>
                        </div>
                      </div>
                      <details className="mt-3">
                        <summary className="text-xs text-blue-600 dark:text-blue-400 cursor-pointer hover:underline">
                          View Available Endpoints
                        </summary>
                        <div className="mt-2 space-y-1 pl-2">
                          {provider.supportedEndpoints.map((endpoint, idx) => (
                            <div key={idx} className="text-xs text-gray-600 dark:text-gray-400 flex items-start gap-2">
                              <Eye className="h-3 w-3 mt-0.5 flex-shrink-0 text-green-500" />
                              <div>
                                <p className="text-gray-800 dark:text-gray-200">{endpoint.name}</p>
                                <p className="text-gray-500">{endpoint.description}</p>
                              </div>
                            </div>
                          ))}
                        </div>
                      </details>
                    </CardContent>
                  </Card>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Architecture Tab */}
        <TabsContent value="architecture" className="space-y-6">
          <IntegrationArchitectureDiagram />
        </TabsContent>
      </Tabs>

      {/* Integration Detail Dialog */}
      <Dialog open={!!selectedIntegration} onOpenChange={() => setSelectedIntegration(null)}>
        <DialogContent className="sm:max-w-[700px]">
          <DialogHeader>
            <DialogTitle>Integration Details</DialogTitle>
            <DialogDescription>
              {selectedIntegration?.institutionName} - {selectedIntegration?.provider.name}
            </DialogDescription>
          </DialogHeader>
          
          {selectedIntegration && (
            <div className="space-y-6 mt-4">
              {/* Status & Info */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label className="text-sm text-gray-600 dark:text-gray-400">Status</Label>
                  <div className="mt-1">{getStatusBadge(selectedIntegration.status)}</div>
                </div>
                <div>
                  <Label className="text-sm text-gray-600 dark:text-gray-400">Access Level</Label>
                  <div className="mt-1 flex items-center gap-2">
                    <Lock className="h-4 w-4 text-blue-500" />
                    <Badge variant="secondary">Read Only</Badge>
                  </div>
                </div>
                <div>
                  <Label className="text-sm text-gray-600 dark:text-gray-400">Provider Type</Label>
                  <p className="mt-1">{selectedIntegration.provider.type}</p>
                </div>
                <div>
                  <Label className="text-sm text-gray-600 dark:text-gray-400">Sync Interval</Label>
                  <p className="mt-1">{selectedIntegration.config.syncInterval} minutes</p>
                </div>
              </div>

              {/* Statistics */}
              <div>
                <h3 className="mb-3">API Usage Statistics</h3>
                <div className="grid grid-cols-3 gap-4">
                  <div className="bg-gray-100 dark:bg-gray-800 rounded-lg p-3">
                    <p className="text-sm text-gray-600 dark:text-gray-400">Total Requests</p>
                    <p className="mt-1">{selectedIntegration.stats.totalRequests.toLocaleString()}</p>
                  </div>
                  <div className="bg-green-100 dark:bg-green-900/20 rounded-lg p-3">
                    <p className="text-sm text-gray-600 dark:text-gray-400">Successful</p>
                    <p className="mt-1 text-green-600 dark:text-green-400">
                      {selectedIntegration.stats.successfulRequests.toLocaleString()}
                    </p>
                  </div>
                  <div className="bg-red-100 dark:bg-red-900/20 rounded-lg p-3">
                    <p className="text-sm text-gray-600 dark:text-gray-400">Failed</p>
                    <p className="mt-1 text-red-600 dark:text-red-400">
                      {selectedIntegration.stats.failedRequests.toLocaleString()}
                    </p>
                  </div>
                </div>
                {selectedIntegration.stats.lastError && (
                  <div className="mt-3 p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg">
                    <p className="text-sm text-red-900 dark:text-red-100">
                      <strong>Last Error:</strong> {selectedIntegration.stats.lastError}
                    </p>
                  </div>
                )}
              </div>

              {/* Enabled Endpoints */}
              <div>
                <h3 className="mb-3">Enabled Endpoints (Read-Only)</h3>
                <div className="space-y-2">
                  {selectedIntegration.config.enabledEndpoints.map((endpoint, idx) => {
                    const endpointDetails = selectedIntegration.provider.supportedEndpoints.find(
                      e => e.name === endpoint
                    );
                    return (
                      <div key={idx} className="flex items-start gap-3 p-3 bg-gray-100 dark:bg-gray-800 rounded-lg">
                        <Eye className="h-4 w-4 text-blue-500 mt-0.5 flex-shrink-0" />
                        <div className="flex-1">
                          <div className="flex items-center justify-between">
                            <p className="text-sm">{endpoint}</p>
                            <Badge variant="outline" className="text-xs">GET</Badge>
                          </div>
                          {endpointDetails && (
                            <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                              {endpointDetails.description}
                            </p>
                          )}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Documentation Link */}
              <div className="bg-gray-100 dark:bg-gray-800 rounded-lg p-4">
                <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">Provider Documentation</p>
                <a 
                  href={selectedIntegration.provider.documentationUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm text-blue-600 dark:text-blue-400 hover:underline"
                >
                  {selectedIntegration.provider.documentationUrl}
                </a>
              </div>

              {/* Actions */}
              <div className="flex gap-2 justify-end pt-4 border-t">
                <Button variant="outline">
                  <RefreshCw className="h-4 w-4 mr-2" />
                  Test Connection
                </Button>
                <Button variant="outline">
                  View Audit Log
                </Button>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}
