import { useState, useEffect } from 'react';
import { motion } from 'motion/react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Activity, Building2, AlertTriangle, TrendingUp, Database, Wifi, Eye } from 'lucide-react';
import { LineChart, Line, AreaChart, Area, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { mockAlerts, mockCases, mockInstitutions, mockTransactions } from '../utils/mockData';
import { AlertBadge } from '../components/AlertBadge';
import { Badge } from '../components/ui/badge';
import { Button } from '../components/ui/button';
import { useNavigate } from 'react-router-dom';
import { MockWebSocket } from '../utils/api';
import { StatsCard } from '../components/StatsCard';

const alertData = [
  { name: 'Critical', value: mockAlerts.filter(a => a.severity === 'Critical').length, color: '#FF5630' },
  { name: 'Warning', value: mockAlerts.filter(a => a.severity === 'Warning').length, color: '#FFAB00' },
  { name: 'Info', value: mockAlerts.filter(a => a.severity === 'Info').length, color: '#0052CC' },
];

const networkData = [
  { time: '00:00', latency: 120 },
  { time: '04:00', latency: 95 },
  { time: '08:00', latency: 145 },
  { time: '12:00', latency: 110 },
  { time: '16:00', latency: 85 },
  { time: '20:00', latency: 130 },
  { time: '24:00', latency: 100 },
];

export function DashboardPage() {
  const navigate = useNavigate();
  const [recentTransactions, setRecentTransactions] = useState(mockTransactions);

  useEffect(() => {
    // Simulate WebSocket connection for real-time updates
    const ws = new MockWebSocket();
    
    ws.on('transaction', (newTx: any) => {
      setRecentTransactions(prev => [newTx, ...prev].slice(0, 10));
    });

    return () => ws.close();
  }, []);

  const stats = [
    {
      title: 'Active Institutions',
      value: mockInstitutions.filter(i => i.status === 'Active').length,
      total: mockInstitutions.length,
      icon: Building2,
      color: 'text-blue-500',
      bgColor: 'bg-blue-50 dark:bg-blue-900/20',
    },
    {
      title: 'Open Alerts',
      value: mockAlerts.filter(a => a.status === 'Open').length,
      total: mockAlerts.length,
      icon: AlertTriangle,
      color: 'text-red-500',
      bgColor: 'bg-red-50 dark:bg-red-900/20',
    },
    {
      title: 'Active Cases',
      value: mockCases.filter(c => c.status !== 'Closed').length,
      total: mockCases.length,
      icon: Activity,
      color: 'text-yellow-500',
      bgColor: 'bg-yellow-50 dark:bg-yellow-900/20',
    },
    {
      title: 'Transactions Today',
      value: '324K',
      total: '+12%',
      icon: TrendingUp,
      color: 'text-green-500',
      bgColor: 'bg-green-50 dark:bg-green-900/20',
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      <div>
        <h1 className="text-3xl">Regulatory Dashboard</h1>
        <p className="text-muted-foreground mt-1">Real-time monitoring and compliance oversight</p>
      </div>

      {/* Stats Grid - Better mobile responsive */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <StatsCard
          title="Active Institutions"
          value={mockInstitutions.filter(i => i.status === 'Active').length}
          subtitle={`${mockInstitutions.length} total institutions`}
          icon={Building2}
          trend={{ value: 8.3, isPositive: true }}
          gradient="gradient-primary"
          delay={0}
          onClick={() => navigate('/institutions')}
        />
        <StatsCard
          title="Open Alerts"
          value={mockAlerts.filter(a => a.status === 'Open').length}
          subtitle={`${mockAlerts.length} total alerts`}
          icon={AlertTriangle}
          trend={{ value: 12.5, isPositive: false }}
          gradient="gradient-danger"
          delay={0.1}
          onClick={() => navigate('/alerts')}
        />
        <StatsCard
          title="Active Cases"
          value={mockCases.filter(c => c.status !== 'Closed').length}
          subtitle={`${mockCases.length} total cases`}
          icon={Activity}
          trend={{ value: 5.2, isPositive: true }}
          gradient="gradient-warning"
          delay={0.2}
          onClick={() => navigate('/cases')}
        />
        <StatsCard
          title="Transactions Today"
          value="324K"
          subtitle="Live transaction monitoring"
          icon={TrendingUp}
          trend={{ value: 12, isPositive: true }}
          gradient="gradient-success"
          delay={0.3}
          onClick={() => navigate('/transactions')}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Alert Summary */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.4 }}
        >
          <Card className="card-hover">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <div className="p-2 bg-red-50 dark:bg-red-900/20 rounded-lg">
                  <AlertTriangle className="h-5 w-5 text-red-500" />
                </div>
                Alert Summary
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                  <Pie
                    data={alertData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {alertData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
              <div className="mt-4 grid grid-cols-3 gap-2">
                {alertData.map((alert) => (
                  <div key={alert.name} className="text-center p-2 rounded-lg bg-muted">
                    <p className="text-2xl" style={{ color: alert.color }}>{alert.value}</p>
                    <p className="text-xs text-muted-foreground mt-1">{alert.name}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Network Latency */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: 0.5 }}
        >
          <Card className="card-hover">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <div className="p-2 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                  <Wifi className="h-5 w-5 text-blue-500" />
                </div>
                Network Performance
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={networkData}>
                  <defs>
                    <linearGradient id="latencyGradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#0052CC" stopOpacity={0.3} />
                      <stop offset="95%" stopColor="#0052CC" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                  <XAxis dataKey="time" />
                  <YAxis />
                  <Tooltip />
                  <Area
                    type="monotone"
                    dataKey="latency"
                    stroke="#0052CC"
                    fill="url(#latencyGradient)"
                    strokeWidth={2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Live Data Feed */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center gap-2">
              <Database className="h-5 w-5" />
              Live Transaction Feed
              <Badge variant="outline" className="ml-2">
                <span className="w-2 h-2 bg-green-500 rounded-full mr-2 animate-pulse"></span>
                Live
              </Badge>
            </CardTitle>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {recentTransactions.slice(0, 5).map((tx) => (
              <div
                key={tx.id}
                className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 cursor-pointer transition-colors"
                onClick={() => navigate(`/transactions`)}
              >
                <div className="flex items-center gap-4">
                  <div className={`w-2 h-2 rounded-full ${tx.riskScore > 70 ? 'bg-red-500' : tx.riskScore > 40 ? 'bg-yellow-500' : 'bg-green-500'}`} />
                  <div>
                    <p className="text-sm">{tx.id}</p>
                    <p className="text-xs text-gray-500">{tx.hash.slice(0, 20)}...</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="text-sm">
                    {tx.amount.toFixed(4)} {tx.asset}
                  </p>
                  <p className="text-xs text-gray-500">{tx.source}</p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Recent Cases */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>Recent Cases</CardTitle>
            <a href="/cases" className="text-sm text-[#0052CC] hover:underline">View all</a>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {mockCases.map((c) => (
              <div
                key={c.id}
                className="flex items-center justify-between p-3 bg-gray-50 dark:bg-gray-800 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 cursor-pointer transition-colors"
                onClick={() => navigate(`/cases`)}
              >
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <p className="text-sm">{c.id}</p>
                    <AlertBadge severity={c.priority} />
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">{c.title}</p>
                </div>
                <div className="text-right">
                  <Badge variant={c.status === 'Open' ? 'destructive' : c.status === 'Under Review' ? 'default' : 'secondary'}>
                    {c.status}
                  </Badge>
                  <p className="text-xs text-gray-500 mt-1">{c.assignee}</p>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Institution Status */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6 }}
      >
        <Card className="card-hover">
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <div className="p-2 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
                  <Building2 className="h-5 w-5 text-blue-500" />
                </div>
                Active Institutions
              </CardTitle>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => navigate('/institutions')}
                className="text-blue-500 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20"
              >
                View All
              </Button>
            </div>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {mockInstitutions.filter(i => i.status === 'Active').map((inst, index) => (
                <motion.div
                  key={inst.id}
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: 0.7 + index * 0.1 }}
                  whileHover={{ scale: 1.02, transition: { duration: 0.2 } }}
                >
                  <div
                    className="p-4 border rounded-lg hover:border-blue-500 hover:shadow-md cursor-pointer transition-all group"
                    onClick={() => navigate(`/institutions/${inst.id}`)}
                  >
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center gap-2">
                        <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse-subtle" />
                        <p className="font-medium group-hover:text-blue-500 transition-colors">
                          {inst.name}
                        </p>
                      </div>
                      <Badge className="bg-green-500 hover:bg-green-600">Live</Badge>
                    </div>
                    <p className="text-xs text-muted-foreground mb-3">{inst.country} • {inst.license}</p>
                    <div className="flex items-center justify-between pt-3 border-t">
                      <span className="text-xs text-muted-foreground">Tx Today</span>
                      <span className="font-medium text-sm">
                        {inst.transactionsToday.toLocaleString()}
                      </span>
                    </div>
                    <Button
                      size="sm"
                      className="w-full mt-3 bg-blue-500 hover:bg-blue-600 opacity-0 group-hover:opacity-100 transition-opacity"
                      onClick={(e) => {
                        e.stopPropagation();
                        navigate(`/institutions/${inst.id}`);
                      }}
                    >
                      <Eye className="h-3 w-3 mr-2" />
                      Monitor Live
                    </Button>
                  </div>
                </motion.div>
              ))}
            </div>
          </CardContent>
        </Card>
      </motion.div>
    </motion.div>
  );
}
