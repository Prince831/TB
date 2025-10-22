import { useState } from 'react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { AlertBadge } from '../components/AlertBadge';
import { mockRules } from '../utils/mockData';
import { Rule } from '../types';
import { Plus, Download, Shield } from 'lucide-react';
import { Switch } from '../components/ui/switch';

export function RulesPage() {
  const [rules, setRules] = useState(mockRules);

  const toggleRule = (ruleId: string) => {
    setRules(prev => prev.map(rule =>
      rule.id === ruleId ? { ...rule, enabled: !rule.enabled } : rule
    ));
  };

  const columns = [
    { key: 'id', header: 'Rule ID' },
    { key: 'name', header: 'Rule Name' },
    {
      key: 'category',
      header: 'Category',
      render: (rule: Rule) => <Badge variant="outline">{rule.category}</Badge>,
    },
    {
      key: 'severity',
      header: 'Severity',
      render: (rule: Rule) => <AlertBadge severity={rule.severity} />,
    },
    { key: 'conditions', header: 'Conditions' },
    {
      key: 'enabled',
      header: 'Status',
      render: (rule: Rule) => (
        <div className="flex items-center gap-2">
          <Switch
            checked={rule.enabled}
            onCheckedChange={() => toggleRule(rule.id)}
          />
          <span className="text-sm">{rule.enabled ? 'Enabled' : 'Disabled'}</span>
        </div>
      ),
    },
    {
      key: 'createdAt',
      header: 'Created',
      render: (rule: Rule) => new Date(rule.createdAt).toLocaleDateString(),
    },
  ];

  const stats = [
    { label: 'Total Rules', value: rules.length },
    { label: 'Enabled', value: rules.filter(r => r.enabled).length },
    { label: 'Disabled', value: rules.filter(r => !r.enabled).length },
    { label: 'Critical', value: rules.filter(r => r.severity === 'Critical').length },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1>Rules Engine</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Define, manage, and simulate detection rules
          </p>
        </div>
        <div className="flex gap-2">
          <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90">
            <Plus className="h-4 w-4 mr-2" />
            Create Rule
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
            data={rules}
            columns={columns}
            searchable
            searchPlaceholder="Search rules..."
          />
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl">
                <Shield className="h-6 w-6 text-blue-500" />
              </div>
              <h3>Transactional</h3>
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Rules based on transaction amounts, frequencies, and patterns
            </p>
            <p className="mt-4">
              {rules.filter(r => r.category === 'Transactional').length} rules
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-3 bg-yellow-50 dark:bg-yellow-900/20 rounded-xl">
                <Shield className="h-6 w-6 text-yellow-500" />
              </div>
              <h3>Behavioral</h3>
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Rules based on user behavior and trading patterns
            </p>
            <p className="mt-4">
              {rules.filter(r => r.category === 'Behavioral').length} rules
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <div className="flex items-center gap-3 mb-4">
              <div className="p-3 bg-red-50 dark:bg-red-900/20 rounded-xl">
                <Shield className="h-6 w-6 text-red-500" />
              </div>
              <h3>Structural</h3>
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Rules based on entity relationships and network structures
            </p>
            <p className="mt-4">
              {rules.filter(r => r.category === 'Structural').length} rules
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
