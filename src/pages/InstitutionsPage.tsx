import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'motion/react';
import { Card, CardContent } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { DataTable } from '../components/DataTable';
import { mockInstitutions } from '../utils/mockData';
import { Institution } from '../types';
import { Plus, Download, Building2, Eye, TrendingUp, Activity, ArrowUpRight } from 'lucide-react';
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

export function InstitutionsPage() {
  const navigate = useNavigate();
  const [institutions, setInstitutions] = useState(mockInstitutions);
  const [isInviteDialogOpen, setIsInviteDialogOpen] = useState(false);

  const columns = [
    {
      key: 'name',
      header: 'Institution',
      render: (inst: Institution) => (
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-50 dark:bg-blue-900/20 rounded-lg">
            <Building2 className="h-4 w-4 text-blue-500" />
          </div>
          <div>
            <p className="font-medium">{inst.name}</p>
            <p className="text-xs text-muted-foreground">{inst.license}</p>
          </div>
        </div>
      ),
    },
    { key: 'country', header: 'Country' },
    {
      key: 'status',
      header: 'Status',
      render: (inst: Institution) => (
        <Badge
          className={
            inst.status === 'Active'
              ? 'bg-green-500 hover:bg-green-600'
              : inst.status === 'Pending'
              ? 'bg-yellow-500 hover:bg-yellow-600'
              : 'bg-gray-500 hover:bg-gray-600'
          }
        >
          <Activity className="h-3 w-3 mr-1" />
          {inst.status}
        </Badge>
      ),
    },
    {
      key: 'transactionsToday',
      header: 'Tx Today',
      render: (inst: Institution) => (
        <div className="flex items-center gap-2">
          <TrendingUp className="h-4 w-4 text-green-500" />
          <span className="font-medium">{inst.transactionsToday.toLocaleString()}</span>
        </div>
      ),
    },
    { key: 'integrationType', header: 'Integration' },
    {
      key: 'onboardedAt',
      header: 'Onboarded',
      render: (inst: Institution) => new Date(inst.onboardedAt).toLocaleDateString(),
    },
    {
      key: 'actions',
      header: 'Actions',
      render: (inst: Institution) => (
        <Button
          variant="ghost"
          size="sm"
          onClick={() => navigate(`/institutions/${inst.id}`)}
          className="hover:bg-blue-50 dark:hover:bg-blue-900/20"
        >
          <Eye className="h-4 w-4 mr-2" />
          View Details
        </Button>
      ),
    },
  ];

  const stats = [
    { label: 'Total Institutions', value: institutions.length },
    { label: 'Active', value: institutions.filter(i => i.status === 'Active').length },
    { label: 'Pending', value: institutions.filter(i => i.status === 'Pending').length },
    { label: 'Total Tx Today', value: institutions.reduce((sum, i) => sum + i.transactionsToday, 0).toLocaleString() },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl">Institutions Portal</h1>
          <p className="text-muted-foreground mt-1">
            Monitor and manage registered trading institutions in real-time
          </p>
        </div>
        <div className="flex gap-2">
          <Dialog open={isInviteDialogOpen} onOpenChange={setIsInviteDialogOpen}>
            <DialogTrigger asChild>
              <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90">
                <Plus className="h-4 w-4 mr-2" />
                <span className="hidden sm:inline">Invite Institution</span>
                <span className="sm:hidden">Invite</span>
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>Invite Institution</DialogTitle>
                <DialogDescription>
                  Send a registration invitation to a new institution
                </DialogDescription>
              </DialogHeader>
              <div className="space-y-4 mt-4">
                <div className="space-y-2">
                  <Label htmlFor="inst-name">Institution Name</Label>
                  <Input id="inst-name" placeholder="Enter institution name" />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="inst-email">Contact Email</Label>
                  <Input id="inst-email" type="email" placeholder="contact@institution.com" />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="inst-country">Country</Label>
                  <Input id="inst-country" placeholder="Country" />
                </div>
                <div className="flex justify-end gap-2 pt-4">
                  <Button variant="outline" onClick={() => setIsInviteDialogOpen(false)}>
                    Cancel
                  </Button>
                  <Button className="bg-[#0052CC] hover:bg-[#0052CC]/90" onClick={() => setIsInviteDialogOpen(false)}>
                    Send Invitation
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

      {/* Stats - Better mobile responsive */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
        {stats.map((stat, index) => {
          // Different gradient for each stat
          const gradients = ['gradient-primary', 'gradient-success', 'gradient-warning', 'gradient-danger'];
          const gradient = gradients[index % 4];
          
          return (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: index * 0.1 }}
            >
              <Card className={`card-hover ${gradient} border-0 h-full`}>
                <CardContent className="p-4 sm:p-6 text-white">
                  <p className="text-xs sm:text-sm opacity-90 mb-2 line-clamp-1">{stat.label}</p>
                  <h3 className="text-xl sm:text-2xl lg:text-3xl mb-1">{stat.value}</h3>
                  <p className="text-xs opacity-80 flex items-center">
                    <ArrowUpRight className="h-3 w-3 mr-1" />
                    <span className="hidden sm:inline">Live monitoring</span>
                    <span className="sm:hidden">Live</span>
                  </p>
                </CardContent>
              </Card>
            </motion.div>
          );
        })}
      </div>

      {/* Institutions Table */}
      <Card>
        <CardContent className="p-6">
          <DataTable
            data={institutions}
            columns={columns}
            searchable
            searchPlaceholder="Search institutions..."
          />
        </CardContent>
      </Card>

      {/* Active Institutions Grid */}
      <div>
        <h2 className="text-2xl mb-4">Active Institutions</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {institutions.filter(i => i.status === 'Active').map((inst, index) => (
            <motion.div
              key={inst.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.1 }}
            >
              <Card 
                className="card-hover cursor-pointer group"
                onClick={() => navigate(`/institutions/${inst.id}`)}
              >
                <CardContent className="p-6">
                  <div className="flex items-start justify-between mb-4">
                    <div className="p-3 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl shadow-lg">
                      <Building2 className="h-6 w-6 text-white" />
                    </div>
                    <Badge className="bg-green-500 hover:bg-green-600 animate-pulse-subtle">
                      <Activity className="h-3 w-3 mr-1" />
                      Live
                    </Badge>
                  </div>
                  <h3 className="mb-2 group-hover:text-blue-500 transition-colors">{inst.name}</h3>
                  <p className="text-sm text-muted-foreground mb-4">
                    {inst.country} • {inst.license}
                  </p>
                  <div className="space-y-3 pt-3 border-t">
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted-foreground">Transactions Today</span>
                      <span className="font-medium flex items-center gap-1">
                        <TrendingUp className="h-3 w-3 text-green-500" />
                        {inst.transactionsToday.toLocaleString()}
                      </span>
                    </div>
                    <div className="flex items-center justify-between text-sm">
                      <span className="text-muted-foreground">Integration</span>
                      <Badge variant="outline">{inst.integrationType}</Badge>
                    </div>
                  </div>
                  <Button 
                    className="w-full mt-4 bg-blue-500 hover:bg-blue-600 group-hover:shadow-lg transition-all"
                    onClick={(e) => {
                      e.stopPropagation();
                      navigate(`/institutions/${inst.id}`);
                    }}
                  >
                    <Eye className="h-4 w-4 mr-2" />
                    View Live Data
                  </Button>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </motion.div>
  );
}
