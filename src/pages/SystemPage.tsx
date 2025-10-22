import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { mockSystemServices } from '../utils/mockData';
import { Activity, Server, Database, Cpu, HardDrive, RefreshCw } from 'lucide-react';
import { Progress } from '../components/ui/progress';

export function SystemPage() {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'Online':
        return 'bg-green-500';
      case 'Degraded':
        return 'bg-yellow-500';
      case 'Offline':
        return 'bg-red-500';
      default:
        return 'bg-gray-500';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1>System Health & Monitoring</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Operational visibility and system performance
          </p>
        </div>
        <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90">
          <RefreshCw className="h-4 w-4 mr-2" />
          Trigger Health Check
        </Button>
      </div>

      {/* Overall Status */}
      <Card>
        <CardContent className="p-6">
          <div className="flex items-center gap-4">
            <div className="p-4 bg-green-50 dark:bg-green-900/20 rounded-xl">
              <Activity className="h-8 w-8 text-green-500" />
            </div>
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400">Overall System Status</p>
              <div className="flex items-center gap-2 mt-1">
                <Badge className="bg-green-500">Operational</Badge>
                <span className="text-sm text-gray-500">All critical systems online</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Service Status */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Server className="h-5 w-5" />
            Service Status
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {mockSystemServices.map((service) => (
              <div
                key={service.name}
                className="flex items-center justify-between p-4 bg-gray-50 dark:bg-gray-800 rounded-lg"
              >
                <div className="flex items-center gap-4 flex-1">
                  <div className={`w-3 h-3 rounded-full ${getStatusColor(service.status)}`} />
                  <div className="flex-1">
                    <p>{service.name}</p>
                    <div className="flex items-center gap-4 mt-1 text-sm text-gray-500">
                      <span>Uptime: {service.uptime}%</span>
                      <span>Latency: {service.latency}ms</span>
                    </div>
                    <Progress value={service.uptime} className="h-1 mt-2" />
                  </div>
                </div>
                <Badge className={getStatusColor(service.status)}>
                  {service.status}
                </Badge>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Resource Usage */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl">
                <Cpu className="h-6 w-6 text-blue-500" />
              </div>
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">CPU Usage</p>
                <p className="mt-1">45%</p>
              </div>
            </div>
            <Progress value={45} className="h-2" />
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-3 bg-green-50 dark:bg-green-900/20 rounded-xl">
                <Database className="h-6 w-6 text-green-500" />
              </div>
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Memory Usage</p>
                <p className="mt-1">62%</p>
              </div>
            </div>
            <Progress value={62} className="h-2" />
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-3 bg-purple-50 dark:bg-purple-900/20 rounded-xl">
                <HardDrive className="h-6 w-6 text-purple-500" />
              </div>
              <div>
                <p className="text-sm text-gray-600 dark:text-gray-400">Storage Usage</p>
                <p className="mt-1">38%</p>
              </div>
            </div>
            <Progress value={38} className="h-2" />
          </CardContent>
        </Card>
      </div>

      {/* Recent Logs */}
      <Card>
        <CardHeader>
          <CardTitle>Recent System Logs</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {[
              { time: '10:35:22', level: 'INFO', message: 'Database backup completed successfully' },
              { time: '10:30:15', level: 'WARNING', message: 'High memory usage detected on ETH node' },
              { time: '10:25:08', level: 'INFO', message: 'API Gateway health check passed' },
              { time: '10:20:03', level: 'INFO', message: 'Message queue processing normal' },
              { time: '10:15:45', level: 'ERROR', message: 'Temporary connection timeout to BTC node (recovered)' },
            ].map((log, index) => (
              <div key={index} className="flex items-start gap-3 p-3 bg-gray-50 dark:bg-gray-800 rounded text-sm font-mono">
                <span className="text-gray-500">{log.time}</span>
                <Badge
                  variant="outline"
                  className={
                    log.level === 'ERROR'
                      ? 'text-red-500 border-red-500'
                      : log.level === 'WARNING'
                      ? 'text-yellow-500 border-yellow-500'
                      : 'text-blue-500 border-blue-500'
                  }
                >
                  {log.level}
                </Badge>
                <span className="flex-1">{log.message}</span>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
