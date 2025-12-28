import { useState } from 'react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { mockUsers } from '../utils/mockData';
import { User } from '../types';
import { Plus, Download, UserPlus } from 'lucide-react';

export function UsersPage() {
  const [users] = useState(mockUsers);

  const columns = [
    { key: 'id', header: 'User ID' },
    { key: 'name', header: 'Name' },
    { key: 'email', header: 'Email' },
    {
      key: 'role',
      header: 'Role',
      render: (user: User) => <Badge variant="outline">{user.role}</Badge>,
    },
    {
      key: 'status',
      header: 'Status',
      render: (user: User) => (
        <Badge className={user.status === 'Active' ? 'bg-green-500' : 'bg-gray-500'}>
          {user.status}
        </Badge>
      ),
    },
    {
      key: 'mfaEnabled',
      header: 'MFA',
      render: (user: User) => (
        <Badge variant={user.mfaEnabled ? 'default' : 'secondary'}>
          {user.mfaEnabled ? 'Enabled' : 'Disabled'}
        </Badge>
      ),
    },
    {
      key: 'lastLogin',
      header: 'Last Login',
      render: (user: User) => user.lastLogin ? new Date(user.lastLogin).toLocaleString() : 'Never',
    },
  ];

  const stats = [
    { label: 'Total Users', value: users.length },
    { label: 'Active', value: users.filter(u => u.status === 'Active').length },
    { label: 'Admins', value: users.filter(u => u.role === 'Admin').length },
    { label: 'MFA Enabled', value: users.filter(u => u.mfaEnabled).length },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1>User Management</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Manage platform users and access control
          </p>
        </div>
        <div className="flex gap-2">
          <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90">
            <UserPlus className="h-4 w-4 mr-2" />
            Invite User
          </Button>
          <Button variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        {stats.map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-4">
              <p className="text-sm text-gray-600 dark:text-gray-400">{stat.label}</p>
              <p className="mt-1">{stat.value}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardContent className="p-6">
          <DataTable
            data={users}
            columns={columns}
            searchable
            searchPlaceholder="Search users..."
          />
        </CardContent>
      </Card>
    </div>
  );
}
