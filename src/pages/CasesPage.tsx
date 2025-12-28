import { useState } from 'react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { AlertBadge } from '../components/AlertBadge';
import { mockCases } from '../utils/mockData';
import { Case } from '../types';
import { Plus, Download, FileText } from 'lucide-react';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../components/ui/select';

export function CasesPage() {
  const [cases, setCases] = useState(mockCases);
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);

  const columns = [
    { key: 'id', header: 'Case ID' },
    { key: 'title', header: 'Title' },
    {
      key: 'status',
      header: 'Status',
      render: (c: Case) => (
        <Badge variant={c.status === 'Open' ? 'destructive' : c.status === 'Under Review' ? 'default' : 'secondary'}>
          {c.status}
        </Badge>
      ),
    },
    {
      key: 'priority',
      header: 'Priority',
      render: (c: Case) => <AlertBadge severity={c.priority} />,
    },
    { key: 'assignee', header: 'Assignee' },
    {
      key: 'alertCount',
      header: 'Alerts',
      render: (c: Case) => <Badge variant="outline">{c.alertCount}</Badge>,
    },
    {
      key: 'createdAt',
      header: 'Created',
      render: (c: Case) => new Date(c.createdAt).toLocaleDateString(),
    },
    {
      key: 'updatedAt',
      header: 'Last Updated',
      render: (c: Case) => new Date(c.updatedAt).toLocaleDateString(),
    },
  ];

  const stats = [
    { label: 'Total Cases', value: cases.length, color: 'text-blue-500' },
    { label: 'Open', value: cases.filter(c => c.status === 'Open').length, color: 'text-red-500' },
    { label: 'Under Review', value: cases.filter(c => c.status === 'Under Review').length, color: 'text-yellow-500' },
    { label: 'Closed', value: cases.filter(c => c.status === 'Closed').length, color: 'text-green-500' },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1>Cases & Investigations</h1>
          <p className="text-gray-600 dark:text-gray-400 mt-1">
            Track and manage compliance investigations
          </p>
        </div>
        <div className="flex gap-2">
          <Dialog open={isCreateDialogOpen} onOpenChange={setIsCreateDialogOpen}>
            <DialogTrigger asChild>
              <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90">
                <Plus className="h-4 w-4 mr-2" />
                <span className="hidden sm:inline">Create Case</span>
                <span className="sm:hidden">New</span>
              </Button>
            </DialogTrigger>
            <DialogContent className="sm:max-w-xl">
              <DialogHeader>
                <DialogTitle>Create New Case</DialogTitle>
                <DialogDescription>
                  Create a new investigation case from alerts or manual entry
                </DialogDescription>
              </DialogHeader>
              <div className="space-y-4 mt-4">
                <div className="space-y-2">
                  <Label htmlFor="title">Case Title</Label>
                  <Input id="title" placeholder="Enter case title" />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="description">Description</Label>
                  <Textarea id="description" placeholder="Describe the investigation" rows={4} />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="priority">Priority</Label>
                    <Select>
                      <SelectTrigger id="priority">
                        <SelectValue placeholder="Select priority" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="Critical">Critical</SelectItem>
                        <SelectItem value="Warning">Warning</SelectItem>
                        <SelectItem value="Info">Info</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="assignee">Assignee</Label>
                    <Select>
                      <SelectTrigger id="assignee">
                        <SelectValue placeholder="Assign to" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="john">John Doe</SelectItem>
                        <SelectItem value="jane">Jane Smith</SelectItem>
                        <SelectItem value="mike">Mike Johnson</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
                <div className="flex justify-end gap-2 pt-4">
                  <Button variant="outline" onClick={() => setIsCreateDialogOpen(false)}>
                    Cancel
                  </Button>
                  <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90" onClick={() => setIsCreateDialogOpen(false)}>
                    Create Case
                  </Button>
                </div>
              </div>
            </DialogContent>
          </Dialog>
          <Button variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        {stats.map((stat) => (
          <Card key={stat.label}>
            <CardContent className="p-3 sm:p-4">
              <p className="text-xs sm:text-sm text-gray-600 dark:text-gray-400 line-clamp-1">{stat.label}</p>
              <p className={`mt-1 text-lg sm:text-2xl ${stat.color}`}>{stat.value}</p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Cases Table */}
      <Card>
        <CardContent className="p-6">
          <DataTable
            data={cases}
            columns={columns}
            searchable
            searchPlaceholder="Search cases..."
          />
        </CardContent>
      </Card>
    </div>
  );
}
