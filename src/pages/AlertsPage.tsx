import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { AlertBadge } from '../components/AlertBadge';
import { mockAlerts } from '../utils/mockData';
import { Alert, AlertStatus } from '../types';
import { Filter, Download, CheckCircle, UserPlus, X } from 'lucide-react';
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from '../components/ui/sheet';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';
import { MockWebSocket } from '../utils/api';

export function AlertsPage() {
  const [alerts, setAlerts] = useState<Alert[]>(mockAlerts);
  const [selectedAlert, setSelectedAlert] = useState<Alert | null>(null);
  const [filterSeverity, setFilterSeverity] = useState<string>('all');
  const [filterStatus, setFilterStatus] = useState<string>('all');

  useEffect(() => {
    // Simulate real-time alert updates
    const ws = new MockWebSocket();
    
    ws.on('alert', (newAlert: Alert) => {
      setAlerts(prev => [newAlert, ...prev]);
    });

    return () => ws.close();
  }, []);

  const filteredAlerts = alerts.filter(alert => {
    if (filterSeverity !== 'all' && alert.severity !== filterSeverity) return false;
    if (filterStatus !== 'all' && alert.status !== filterStatus) return false;
    return true;
  });

  const columns = [
    { key: 'id', header: 'Alert ID' },
    { key: 'ruleName', header: 'Rule Name' },
    { key: 'source', header: 'Source' },
    { key: 'asset', header: 'Asset' },
    {
      key: 'severity',
      header: 'Severity',
      render: (alert: Alert) => <AlertBadge severity={alert.severity} />,
    },
    {
      key: 'status',
      header: 'Status',
      render: (alert: Alert) => (
        <Badge variant={alert.status === 'Open' ? 'destructive' : alert.status === 'Assigned' ? 'default' : 'secondary'}>
          {alert.status}
        </Badge>
      ),
    },
    {
      key: 'time',
      header: 'Time',
      render: (alert: Alert) => new Date(alert.time).toLocaleString(),
    },
  ];

  const handleStatusChange = (alertId: string, newStatus: AlertStatus) => {
    setAlerts(prev => prev.map(alert =>
      alert.id === alertId ? { ...alert, status: newStatus } : alert
    ));
    if (selectedAlert?.id === alertId) {
      setSelectedAlert({ ...selectedAlert, status: newStatus });
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1>Alerts Center</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Monitor and triage system alerts in real-time
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" className="sm:size-default">
            <Download className="h-4 w-4 sm:mr-2" />
            <span className="hidden sm:inline">Export</span>
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">Total Alerts</p>
            <p className="mt-1 text-lg sm:text-2xl">{alerts.length}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">Critical</p>
            <p className="mt-1 text-lg sm:text-2xl text-red-500">
              {alerts.filter(a => a.severity === 'Critical').length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">Open</p>
            <p className="mt-1 text-lg sm:text-2xl text-yellow-500">
              {alerts.filter(a => a.status === 'Open').length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">Resolved</p>
            <p className="mt-1 text-lg sm:text-2xl text-green-500">
              {alerts.filter(a => a.status === 'Resolved').length}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="p-4">
          <div className="flex flex-col sm:flex-row items-start sm:items-center gap-4">
            <Filter className="h-5 w-5 text-gray-400 hidden sm:block" />
            <div className="flex flex-col sm:flex-row gap-4 w-full sm:w-auto">
              <Select value={filterSeverity} onValueChange={setFilterSeverity}>
                <SelectTrigger className="w-full sm:w-40">
                  <SelectValue placeholder="Severity" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Severities</SelectItem>
                  <SelectItem value="Critical">Critical</SelectItem>
                  <SelectItem value="Warning">Warning</SelectItem>
                  <SelectItem value="Info">Info</SelectItem>
                </SelectContent>
              </Select>
              <Select value={filterStatus} onValueChange={setFilterStatus}>
                <SelectTrigger className="w-full sm:w-40">
                  <SelectValue placeholder="Status" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Statuses</SelectItem>
                  <SelectItem value="Open">Open</SelectItem>
                  <SelectItem value="Assigned">Assigned</SelectItem>
                  <SelectItem value="Resolved">Resolved</SelectItem>
                </SelectContent>
              </Select>
              {(filterSeverity !== 'all' || filterStatus !== 'all') && (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => {
                    setFilterSeverity('all');
                    setFilterStatus('all');
                  }}
                >
                  Clear filters
                </Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Alerts Table */}
      <Card>
        <CardContent className="p-6">
          <DataTable
            data={filteredAlerts}
            columns={columns}
            onRowClick={setSelectedAlert}
            searchable
            searchPlaceholder="Search alerts..."
          />
        </CardContent>
      </Card>

      {/* Alert Detail Sheet */}
      <Sheet open={!!selectedAlert} onOpenChange={() => setSelectedAlert(null)}>
        <SheetContent className="w-full sm:max-w-xl">
          <SheetHeader>
            <SheetTitle>Alert Details</SheetTitle>
            <SheetDescription>{selectedAlert?.id}</SheetDescription>
          </SheetHeader>
          
          {selectedAlert && (
            <div className="space-y-6 mt-6">
              <div>
                <h3 className="mb-3">Information</h3>
                <div className="space-y-3">
                  <div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">Rule Name</p>
                    <p>{selectedAlert.ruleName}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">Source</p>
                    <p>{selectedAlert.source}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">Asset</p>
                    <p>{selectedAlert.asset}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">Severity</p>
                    <AlertBadge severity={selectedAlert.severity} />
                  </div>
                  <div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">Status</p>
                    <Badge variant={selectedAlert.status === 'Open' ? 'destructive' : selectedAlert.status === 'Assigned' ? 'default' : 'secondary'}>
                      {selectedAlert.status}
                    </Badge>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600 dark:text-gray-400">Time</p>
                    <p>{new Date(selectedAlert.time).toLocaleString()}</p>
                  </div>
                  {selectedAlert.description && (
                    <div>
                      <p className="text-sm text-gray-600 dark:text-gray-400">Description</p>
                      <p>{selectedAlert.description}</p>
                    </div>
                  )}
                </div>
              </div>

              <div className="space-y-2">
                <h3>Actions</h3>
                <div className="flex flex-col gap-2">
                  {selectedAlert.status === 'Open' && (
                    <>
                      <Button
                        className="w-full justify-start"
                        variant="outline"
                        onClick={() => handleStatusChange(selectedAlert.id, 'Assigned')}
                      >
                        <UserPlus className="h-4 w-4 mr-2" />
                        Assign to Investigator
                      </Button>
                      <Button
                        className="w-full justify-start"
                        variant="outline"
                        onClick={() => handleStatusChange(selectedAlert.id, 'Resolved')}
                      >
                        <CheckCircle className="h-4 w-4 mr-2" />
                        Mark as Resolved
                      </Button>
                    </>
                  )}
                  {selectedAlert.status === 'Assigned' && (
                    <Button
                      className="w-full justify-start"
                      variant="outline"
                      onClick={() => handleStatusChange(selectedAlert.id, 'Resolved')}
                    >
                      <CheckCircle className="h-4 w-4 mr-2" />
                      Mark as Resolved
                    </Button>
                  )}
                  <Button variant="outline" className="w-full justify-start">
                    Create Case from Alert
                  </Button>
                </div>
              </div>

              {selectedAlert.relatedTransactions && (
                <div>
                  <h3 className="mb-3">Related Transactions</h3>
                  <div className="space-y-2">
                    {selectedAlert.relatedTransactions.map(txId => (
                      <div key={txId} className="p-2 bg-gray-100 dark:bg-gray-800 rounded text-sm">
                        {txId}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </SheetContent>
      </Sheet>
    </div>
  );
}
