import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, Activity, AlertTriangle, FileBarChart } from 'lucide-react';
import { Button } from '../components/ui/button';

const volumeData = [
  { month: 'Jan', volume: 45000 },
  { month: 'Feb', volume: 52000 },
  { month: 'Mar', volume: 48000 },
  { month: 'Apr', volume: 61000 },
  { month: 'May', volume: 55000 },
  { month: 'Jun', volume: 67000 },
];

const assetDistribution = [
  { name: 'BTC', value: 35, color: '#F7931A' },
  { name: 'ETH', value: 30, color: '#627EEA' },
  { name: 'USDT', value: 20, color: '#26A17B' },
  { name: 'XRP', value: 10, color: '#23292F' },
  { name: 'Others', value: 5, color: '#9CA3AF' },
];

const alertTrend = [
  { date: 'Mon', alerts: 12 },
  { date: 'Tue', alerts: 19 },
  { date: 'Wed', alerts: 15 },
  { date: 'Thu', alerts: 22 },
  { date: 'Fri', alerts: 18 },
  { date: 'Sat', alerts: 8 },
  { date: 'Sun', alerts: 6 },
];

const topExchanges = [
  { name: 'Binance', transactions: 145234 },
  { name: 'Coinbase', transactions: 98756 },
  { name: 'Kraken', transactions: 67823 },
  { name: 'Bitfinex', transactions: 45678 },
  { name: 'Gemini', transactions: 34567 },
];

export function AnalyticsPage() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1>Analytics & Reports</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Visualize aggregated insights and generate reports
          </p>
        </div>
        <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90">
          <FileBarChart className="h-4 w-4 mr-2" />
          Generate Report
        </Button>
      </div>

      {/* Transaction Volume */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="h-5 w-5" />
            Transaction Volume Trend
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={volumeData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="volume" fill="#0052CC" />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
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
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {assetDistribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Alert Trend */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertTriangle className="h-5 w-5" />
              Alert Trend (Last 7 Days)
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={alertTrend}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="date" />
                <YAxis />
                <Tooltip />
                <Legend />
                <Line type="monotone" dataKey="alerts" stroke="#FF5630" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Top Exchanges */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Activity className="h-5 w-5" />
            Top 5 Active Exchanges
          </CardTitle>
        </CardHeader>
        <CardContent>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={topExchanges} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis dataKey="name" type="category" />
              <Tooltip />
              <Bar dataKey="transactions" fill="#00B8D9" />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  );
}
