import { useState } from 'react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { mockTransactions } from '../utils/mockData';
import { Transaction } from '../types';
import { Download, Eye } from 'lucide-react';
import { useCurrency } from '../contexts/CurrencyContext';

export function TransactionsPage() {
  const [transactions] = useState(mockTransactions);

  const getRiskBadge = (score: number) => {
    if (score > 70) return <Badge className="bg-red-500">High Risk</Badge>;
    if (score > 40) return <Badge className="bg-yellow-500">Medium Risk</Badge>;
    return <Badge className="bg-green-500">Low Risk</Badge>;
  };

  const columns = [
    { key: 'id', header: 'Transaction ID' },
    {
      key: 'hash',
      header: 'Hash',
      render: (tx: Transaction) => (
        <code className="text-xs bg-gray-100 dark:bg-gray-800 px-2 py-1 rounded">
          {tx.hash.slice(0, 16)}...
        </code>
      ),
    },
    {
      key: 'type',
      header: 'Type',
      render: (tx: Transaction) => <Badge variant="outline">{tx.type}</Badge>,
    },
    {
      key: 'asset',
      header: 'Asset',
      render: (tx: Transaction) => <span>{tx.asset}</span>,
    },
    {
      key: 'amount',
      header: 'Amount',
      render: (tx: Transaction) => `${tx.amount.toFixed(4)} ${tx.asset}`,
    },
    { key: 'source', header: 'Source' },
    {
      key: 'riskScore',
      header: 'Risk',
      render: (tx: Transaction) => getRiskBadge(tx.riskScore),
    },
    {
      key: 'timestamp',
      header: 'Time',
      render: (tx: Transaction) => new Date(tx.timestamp).toLocaleString(),
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1>Transaction Explorer</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Deep analysis of trades, deposits, withdrawals, and transfers
          </p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" className="sm:size-default">
            <Download className="h-4 w-4 sm:mr-2" />
            <span className="hidden sm:inline">Export</span>
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">Total Transactions</p>
            <p className="mt-1 text-lg sm:text-2xl">{transactions.length}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">High Risk</p>
            <p className="mt-1 text-lg sm:text-2xl text-red-500">
              {transactions.filter(t => t.riskScore > 70).length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">Medium Risk</p>
            <p className="mt-1 text-lg sm:text-2xl text-yellow-500">
              {transactions.filter(t => t.riskScore > 40 && t.riskScore <= 70).length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-3 sm:p-4">
            <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400">Low Risk</p>
            <p className="mt-1 text-lg sm:text-2xl text-green-500">
              {transactions.filter(t => t.riskScore <= 40).length}
            </p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardContent className="p-6">
          <DataTable
            data={transactions}
            columns={columns}
            searchable
            searchPlaceholder="Search by hash, address, or ID..."
          />
        </CardContent>
      </Card>
    </div>
  );
}
