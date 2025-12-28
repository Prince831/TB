import { useState } from 'react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { mockEntities } from '../utils/mockData';
import { Entity } from '../types';
import { Download, Users } from 'lucide-react';

export function EntitiesPage() {
  const [entities] = useState(mockEntities);

  const getRiskBadge = (score: number) => {
    if (score > 70) return <Badge className="bg-red-500">High Risk</Badge>;
    if (score > 40) return <Badge className="bg-yellow-500">Medium Risk</Badge>;
    return <Badge className="bg-green-500">Low Risk</Badge>;
  };

  const columns = [
    { key: 'id', header: 'Entity ID' },
    { key: 'name', header: 'Name' },
    {
      key: 'type',
      header: 'Type',
      render: (e: Entity) => <Badge variant="outline">{e.type}</Badge>,
    },
    {
      key: 'kycStatus',
      header: 'KYC Status',
      render: (e: Entity) => (
        <Badge
          className={
            e.kycStatus === 'Verified'
              ? 'bg-green-500'
              : e.kycStatus === 'Pending'
              ? 'bg-yellow-500'
              : 'bg-red-500'
          }
        >
          {e.kycStatus}
        </Badge>
      ),
    },
    {
      key: 'riskScore',
      header: 'Risk Score',
      render: (e: Entity) => getRiskBadge(e.riskScore),
    },
    { key: 'country', header: 'Country' },
    { key: 'linkedEntities', header: 'Linked Entities' },
    { key: 'totalTransactions', header: 'Transactions' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1>Entity Profiles</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Unified view of users, institutions, and addresses
          </p>
        </div>
        <Button variant="outline" size="sm" className="sm:size-default w-fit">
          <Download className="h-4 w-4 sm:mr-2" />
          <span className="hidden sm:inline">Export</span>
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4">
            <p className="text-sm text-gray-600 dark:text-gray-400">Total Entities</p>
            <p className="mt-1">{entities.length}</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-sm text-gray-600 dark:text-gray-400">Verified</p>
            <p className="mt-1 text-green-500">
              {entities.filter(e => e.kycStatus === 'Verified').length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-sm text-gray-600 dark:text-gray-400">Pending KYC</p>
            <p className="mt-1 text-yellow-500">
              {entities.filter(e => e.kycStatus === 'Pending').length}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4">
            <p className="text-sm text-gray-600 dark:text-gray-400">High Risk</p>
            <p className="mt-1 text-red-500">
              {entities.filter(e => e.riskScore > 70).length}
            </p>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardContent className="p-6">
          <DataTable
            data={entities}
            columns={columns}
            searchable
            searchPlaceholder="Search entities..."
          />
        </CardContent>
      </Card>
    </div>
  );
}
