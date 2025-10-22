import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'motion/react';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Progress } from '../components/ui/progress';
import { ScrollArea } from '../components/ui/scroll-area';
import { useCurrency } from '../contexts/CurrencyContext';
import {
  ArrowLeft,
  Activity,
  TrendingUp,
  Users,
  DollarSign,
  AlertTriangle,
  CheckCircle2,
  XCircle,
  Clock,
  Wallet,
  BarChart3,
  Shield,
  Server,
  Zap,
  Eye,
  RefreshCw,
  Download,
  ExternalLink,
  ArrowUpRight,
  ArrowDownRight,
} from 'lucide-react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts';
import { mockInstitutions } from '../utils/mockData';

export function InstitutionDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { formatAmount } = useCurrency();
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [institution] = useState(mockInstitutions.find(i => i.id === id));

  // Mock real-time data
  const [realTimeData, setRealTimeData] = useState({
    activeUsers: 2547,
    ordersPerSecond: 127,
    avgResponseTime: 45,
    systemLoad: 68,
    totalVolume24h: 145678234,
    volumeChange: 12.5,
    successRate: 99.8,
    pendingOrders: 1234,
    completedToday: 15234,
    failedToday: 12,
  });

  // Trading volume data (last 24 hours)
  const volumeData = Array.from({ length: 24 }, (_, i) => ({
    time: `${i}:00`,
    volume: Math.random() * 10000000 + 5000000,
    trades: Math.floor(Math.random() * 500 + 200),
  }));

  // Order book data
  const [orderBook, setOrderBook] = useState({
    bids: Array.from({ length: 15 }, (_, i) => ({
      price: 50000 - i * 50,
      amount: Math.random() * 2,
      total: (50000 - i * 50) * (Math.random() * 2),
    })),
    asks: Array.from({ length: 15 }, (_, i) => ({
      price: 50050 + i * 50,
      amount: Math.random() * 2,
      total: (50050 + i * 50) * (Math.random() * 2),
    })),
  });

  // Recent transactions
  const recentTransactions = Array.from({ length: 20 }, (_, i) => ({
    id: `TX-${50000 + i}`,
    type: Math.random() > 0.5 ? 'buy' : 'sell',
    asset: ['BTC', 'ETH', 'USDT', 'BNB'][Math.floor(Math.random() * 4)],
    amount: Math.random() * 10,
    price: Math.random() * 50000 + 20000,
    time: new Date(Date.now() - Math.random() * 3600000).toISOString(),
    status: ['completed', 'pending', 'failed'][Math.floor(Math.random() * 10) > 8 ? 2 : Math.floor(Math.random() * 2)],
  }));

  // Asset distribution
  const assetDistribution = [
    { name: 'BTC', value: 35, color: '#F7931A' },
    { name: 'ETH', value: 28, color: '#627EEA' },
    { name: 'USDT', value: 20, color: '#26A17B' },
    { name: 'BNB', value: 10, color: '#F3BA2F' },
    { name: 'Others', value: 7, color: '#8993A4' },
  ];

  // Compliance metrics
  const complianceMetrics = [
    { label: 'KYC Completion', value: 98.5, status: 'success' },
    { label: 'AML Screening', value: 100, status: 'success' },
    { label: 'Transaction Monitoring', value: 99.2, status: 'success' },
    { label: 'Risk Assessment', value: 95.8, status: 'warning' },
  ];

  // System health
  const systemHealth = [
    { service: 'Trading Engine', status: 'online', uptime: 99.99, latency: 12 },
    { service: 'Order Matching', status: 'online', uptime: 99.95, latency: 8 },
    { service: 'Wallet Service', status: 'online', uptime: 100, latency: 15 },
    { service: 'API Gateway', status: 'degraded', uptime: 98.5, latency: 45 },
    { service: 'Risk Engine', status: 'online', uptime: 99.8, latency: 22 },
  ];

  // Simulate real-time updates
  useEffect(() => {
    const interval = setInterval(() => {
      setRealTimeData(prev => ({
        ...prev,
        activeUsers: prev.activeUsers + Math.floor(Math.random() * 20 - 10),
        ordersPerSecond: Math.max(50, prev.ordersPerSecond + Math.floor(Math.random() * 20 - 10)),
        avgResponseTime: Math.max(20, prev.avgResponseTime + Math.floor(Math.random() * 10 - 5)),
        systemLoad: Math.min(100, Math.max(30, prev.systemLoad + Math.floor(Math.random() * 10 - 5))),
      }));

      // Update order book
      setOrderBook({
        bids: Array.from({ length: 15 }, (_, i) => ({
          price: 50000 - i * 50,
          amount: Math.random() * 2,
          total: (50000 - i * 50) * (Math.random() * 2),
        })),
        asks: Array.from({ length: 15 }, (_, i) => ({
          price: 50050 + i * 50,
          amount: Math.random() * 2,
          total: (50050 + i * 50) * (Math.random() * 2),
        })),
      });
    }, 2000);

    return () => clearInterval(interval);
  }, []);

  const handleRefresh = () => {
    setIsRefreshing(true);
    setTimeout(() => setIsRefreshing(false), 1000);
  };

  if (!institution) {
    return (
      <div className="flex items-center justify-center h-[60vh]">
        <div className="text-center">
          <h2>Institution not found</h2>
          <Button onClick={() => navigate('/institutions')} className="mt-4">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Institutions
          </Button>
        </div>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-start gap-4">
          <Button
            variant="outline"
            size="icon"
            onClick={() => navigate('/institutions')}
            className="mt-1"
          >
            <ArrowLeft className="h-4 w-4" />
          </Button>
          <div>
            <div className="flex items-center gap-3 mb-2">
              <h1 className="text-3xl">{institution.name}</h1>
              <Badge className="bg-green-500 hover:bg-green-600">
                <Activity className="h-3 w-3 mr-1 animate-pulse-subtle" />
                Live
              </Badge>
            </div>
            <div className="flex flex-wrap items-center gap-4 text-sm text-muted-foreground">
              <span className="flex items-center gap-1">
                <Server className="h-4 w-4" />
                {institution.country}
              </span>
              <span className="flex items-center gap-1">
                <Shield className="h-4 w-4" />
                {institution.license}
              </span>
              <span className="flex items-center gap-1">
                <Zap className="h-4 w-4" />
                {institution.integrationType}
              </span>
            </div>
          </div>
        </div>
        <div className="flex gap-2">
          <Button
            variant="outline"
            onClick={handleRefresh}
            disabled={isRefreshing}
          >
            <RefreshCw className={`h-4 w-4 mr-2 ${isRefreshing ? 'animate-spin' : ''}`} />
            Refresh
          </Button>
          <Button variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.1 }}
        >
          <Card className="card-hover border-l-4 border-l-blue-500">
            <CardContent className="p-4 sm:p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs sm:text-sm text-muted-foreground mb-1">Active Users</p>
                  <h3 className="text-xl sm:text-2xl mb-1">{realTimeData.activeUsers.toLocaleString()}</h3>
                  <p className="text-xs text-green-600 dark:text-green-400 flex items-center">
                    <ArrowUpRight className="h-3 w-3 mr-1" />
                    <span className="hidden sm:inline">+8.3% from yesterday</span>
                    <span className="sm:hidden">+8.3%</span>
                  </p>
                </div>
                <div className="p-2 sm:p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg sm:rounded-xl">
                  <Users className="h-5 w-5 sm:h-6 sm:w-6 text-blue-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="card-hover border-l-4 border-l-green-500">
            <CardContent className="p-4 sm:p-6">
              <div className="flex items-center justify-between">
                <div className="min-w-0 flex-1">
                  <p className="text-xs sm:text-sm text-muted-foreground mb-1">24h Volume</p>
                  <h3 className="text-xl sm:text-2xl mb-1 truncate">{formatAmount(realTimeData.totalVolume24h)}</h3>
                  <p className="text-xs text-green-600 dark:text-green-400 flex items-center">
                    <ArrowUpRight className="h-3 w-3 mr-1" />
                    +{realTimeData.volumeChange}%
                  </p>
                </div>
                <div className="p-2 sm:p-3 bg-green-50 dark:bg-green-900/20 rounded-lg sm:rounded-xl flex-shrink-0 ml-2">
                  <DollarSign className="h-5 w-5 sm:h-6 sm:w-6 text-green-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.3 }}
        >
          <Card className="card-hover border-l-4 border-l-purple-500">
            <CardContent className="p-4 sm:p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs sm:text-sm text-muted-foreground mb-1">Orders/Second</p>
                  <h3 className="text-xl sm:text-2xl mb-1">{realTimeData.ordersPerSecond}</h3>
                  <p className="text-xs text-muted-foreground">
                    <span className="hidden sm:inline">Avg response: </span>
                    {realTimeData.avgResponseTime}ms
                  </p>
                </div>
                <div className="p-2 sm:p-3 bg-purple-50 dark:bg-purple-900/20 rounded-lg sm:rounded-xl">
                  <TrendingUp className="h-5 w-5 sm:h-6 sm:w-6 text-purple-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.4 }}
        >
          <Card className="card-hover border-l-4 border-l-orange-500">
            <CardContent className="p-4 sm:p-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-xs sm:text-sm text-muted-foreground mb-1">Success Rate</p>
                  <h3 className="text-xl sm:text-2xl mb-1">{realTimeData.successRate}%</h3>
                  <p className="text-xs text-muted-foreground">
                    {realTimeData.failedToday} <span className="hidden sm:inline">failed today</span>
                    <span className="sm:hidden">failed</span>
                  </p>
                </div>
                <div className="p-2 sm:p-3 bg-orange-50 dark:bg-orange-900/20 rounded-lg sm:rounded-xl">
                  <BarChart3 className="h-5 w-5 sm:h-6 sm:w-6 text-orange-500" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      </div>

      {/* Main Content Tabs */}
      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList className="grid w-full grid-cols-2 lg:grid-cols-5">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="trading">Trading Activity</TabsTrigger>
          <TabsTrigger value="compliance">Compliance</TabsTrigger>
          <TabsTrigger value="system">System Health</TabsTrigger>
          <TabsTrigger value="audit">Audit Log</TabsTrigger>
        </TabsList>

        {/* Overview Tab */}
        <TabsContent value="overview" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
            {/* Trading Volume Chart */}
            <Card className="lg:col-span-2">
              <CardHeader>
                <CardTitle>Trading Volume (24h)</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <AreaChart data={volumeData}>
                    <defs>
                      <linearGradient id="volumeGradient" x1="0" y1="0" x2="0" y2="1">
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
                      dataKey="volume"
                      stroke="#0052CC"
                      fill="url(#volumeGradient)"
                      strokeWidth={2}
                    />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>

            {/* Asset Distribution */}
            <Card>
              <CardHeader>
                <CardTitle>Asset Distribution</CardTitle>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={300}>
                  <PieChart>
                    <Pie
                      data={assetDistribution}
                      cx="50%"
                      cy="50%"
                      innerRadius={60}
                      outerRadius={100}
                      paddingAngle={5}
                      dataKey="value"
                    >
                      {assetDistribution.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
                <div className="mt-4 space-y-2">
                  {assetDistribution.map((asset) => (
                    <div key={asset.name} className="flex items-center justify-between text-sm">
                      <div className="flex items-center gap-2">
                        <div
                          className="w-3 h-3 rounded-full"
                          style={{ backgroundColor: asset.color }}
                        />
                        <span>{asset.name}</span>
                      </div>
                      <span className="font-medium">{asset.value}%</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Order Book */}
          <Card>
            <CardHeader>
              <CardTitle>Live Order Book (BTC/USDT)</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {/* Bids */}
                <div>
                  <h4 className="text-sm mb-3 text-green-600 dark:text-green-400">Bids</h4>
                  <ScrollArea className="h-[300px]">
                    <div className="space-y-1">
                      {orderBook.bids.map((bid, i) => (
                        <motion.div
                          key={i}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: i * 0.02 }}
                          className="grid grid-cols-3 gap-2 text-sm p-2 hover:bg-green-50 dark:hover:bg-green-900/10 rounded"
                        >
                          <span className="text-green-600 dark:text-green-400">
                            {formatAmount(bid.price)}
                          </span>
                          <span className="text-right">{bid.amount.toFixed(4)}</span>
                          <span className="text-right text-muted-foreground">
                            {formatAmount(bid.total)}
                          </span>
                        </motion.div>
                      ))}
                    </div>
                  </ScrollArea>
                </div>

                {/* Asks */}
                <div>
                  <h4 className="text-sm mb-3 text-red-600 dark:text-red-400">Asks</h4>
                  <ScrollArea className="h-[300px]">
                    <div className="space-y-1">
                      {orderBook.asks.map((ask, i) => (
                        <motion.div
                          key={i}
                          initial={{ opacity: 0, x: 20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: i * 0.02 }}
                          className="grid grid-cols-3 gap-2 text-sm p-2 hover:bg-red-50 dark:hover:bg-red-900/10 rounded"
                        >
                          <span className="text-red-600 dark:text-red-400">
                            {formatAmount(ask.price)}
                          </span>
                          <span className="text-right">{ask.amount.toFixed(4)}</span>
                          <span className="text-right text-muted-foreground">
                            {formatAmount(ask.total)}
                          </span>
                        </motion.div>
                      ))}
                    </div>
                  </ScrollArea>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Trading Activity Tab */}
        <TabsContent value="trading" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Recent Transactions</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[600px]">
                <div className="space-y-2">
                  {recentTransactions.map((tx, i) => (
                    <motion.div
                      key={tx.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className="flex items-center justify-between p-4 rounded-lg border hover:bg-accent/50 transition-colors"
                    >
                      <div className="flex items-center gap-4">
                        <div
                          className={`p-2 rounded-lg ${
                            tx.type === 'buy'
                              ? 'bg-green-50 dark:bg-green-900/20'
                              : 'bg-red-50 dark:bg-red-900/20'
                          }`}
                        >
                          {tx.type === 'buy' ? (
                            <ArrowUpRight className="h-5 w-5 text-green-600 dark:text-green-400" />
                          ) : (
                            <ArrowDownRight className="h-5 w-5 text-red-600 dark:text-red-400" />
                          )}
                        </div>
                        <div>
                          <p className="font-medium">{tx.id}</p>
                          <p className="text-sm text-muted-foreground">
                            {tx.amount.toFixed(4)} {tx.asset} @ {formatAmount(tx.price)}
                          </p>
                        </div>
                      </div>
                      <div className="text-right">
                        <Badge
                          className={
                            tx.status === 'completed'
                              ? 'bg-green-500 hover:bg-green-600'
                              : tx.status === 'pending'
                              ? 'bg-yellow-500 hover:bg-yellow-600'
                              : 'bg-red-500 hover:bg-red-600'
                          }
                        >
                          {tx.status}
                        </Badge>
                        <p className="text-xs text-muted-foreground mt-1">
                          {new Date(tx.time).toLocaleTimeString()}
                        </p>
                      </div>
                    </motion.div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        {/* Compliance Tab */}
        <TabsContent value="compliance" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {complianceMetrics.map((metric, i) => (
              <motion.div
                key={metric.label}
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: i * 0.1 }}
              >
                <Card>
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between mb-3">
                      <h4>{metric.label}</h4>
                      {metric.status === 'success' ? (
                        <CheckCircle2 className="h-5 w-5 text-green-500" />
                      ) : (
                        <AlertTriangle className="h-5 w-5 text-yellow-500" />
                      )}
                    </div>
                    <div className="space-y-2">
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-muted-foreground">Completion Rate</span>
                        <span className="font-medium">{metric.value}%</span>
                      </div>
                      <Progress value={metric.value} className="h-2" />
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        </TabsContent>

        {/* System Health Tab */}
        <TabsContent value="system" className="space-y-4">
          <div className="space-y-3">
            {systemHealth.map((service, i) => (
              <motion.div
                key={service.service}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.1 }}
              >
                <Card>
                  <CardContent className="p-6">
                    <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                      <div className="flex items-center gap-4">
                        <div
                          className={`p-3 rounded-lg ${
                            service.status === 'online'
                              ? 'bg-green-50 dark:bg-green-900/20'
                              : service.status === 'degraded'
                              ? 'bg-yellow-50 dark:bg-yellow-900/20'
                              : 'bg-red-50 dark:bg-red-900/20'
                          }`}
                        >
                          <Server className={`h-6 w-6 ${
                            service.status === 'online'
                              ? 'text-green-500'
                              : service.status === 'degraded'
                              ? 'text-yellow-500'
                              : 'text-red-500'
                          }`} />
                        </div>
                        <div>
                          <h4 className="mb-1">{service.service}</h4>
                          <Badge
                            className={
                              service.status === 'online'
                                ? 'bg-green-500 hover:bg-green-600'
                                : service.status === 'degraded'
                                ? 'bg-yellow-500 hover:bg-yellow-600'
                                : 'bg-red-500 hover:bg-red-600'
                            }
                          >
                            {service.status}
                          </Badge>
                        </div>
                      </div>
                      <div className="flex gap-8 text-sm">
                        <div>
                          <p className="text-muted-foreground mb-1">Uptime</p>
                          <p className="font-medium">{service.uptime}%</p>
                        </div>
                        <div>
                          <p className="text-muted-foreground mb-1">Latency</p>
                          <p className="font-medium">{service.latency}ms</p>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        </TabsContent>

        {/* Audit Log Tab */}
        <TabsContent value="audit" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Recent API Activity</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[500px]">
                <div className="space-y-2">
                  {Array.from({ length: 30 }, (_, i) => ({
                    timestamp: new Date(Date.now() - i * 60000).toISOString(),
                    endpoint: ['/api/orders', '/api/balances', '/api/transactions', '/api/users'][
                      Math.floor(Math.random() * 4)
                    ],
                    method: 'GET',
                    status: Math.random() > 0.95 ? 500 : 200,
                    duration: Math.floor(Math.random() * 200 + 20),
                  })).map((log, i) => (
                    <div
                      key={i}
                      className="flex items-center justify-between p-3 rounded-lg border text-sm hover:bg-accent/50 transition-colors"
                    >
                      <div className="flex items-center gap-4 flex-1">
                        <Clock className="h-4 w-4 text-muted-foreground" />
                        <span className="text-muted-foreground w-32">
                          {new Date(log.timestamp).toLocaleTimeString()}
                        </span>
                        <Badge variant="outline">{log.method}</Badge>
                        <code className="text-xs bg-muted px-2 py-1 rounded">
                          {log.endpoint}
                        </code>
                      </div>
                      <div className="flex items-center gap-4">
                        <span className="text-muted-foreground">{log.duration}ms</span>
                        <Badge
                          className={
                            log.status === 200
                              ? 'bg-green-500 hover:bg-green-600'
                              : 'bg-red-500 hover:bg-red-600'
                          }
                        >
                          {log.status}
                        </Badge>
                      </div>
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </motion.div>
  );
}
