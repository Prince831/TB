import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  AlertTriangle,
  FolderOpen,
  Building2,
  ArrowRightLeft,
  Users,
  BarChart3,
  FileText,
  Settings,
  Shield,
  Activity,
  X,
  Plug,
} from 'lucide-react';
import { cn } from './ui/utils';
import { Sheet, SheetContent, SheetTitle, SheetDescription } from './ui/sheet';

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'Alerts', href: '/alerts', icon: AlertTriangle },
  { name: 'Cases', href: '/cases', icon: FolderOpen },
  { name: 'Institutions', href: '/institutions', icon: Building2 },
  { name: 'Integrations', href: '/integrations', icon: Plug },
  { name: 'Transactions', href: '/transactions', icon: ArrowRightLeft },
  { name: 'Entities', href: '/entities', icon: Users },
  { name: 'Analytics', href: '/analytics', icon: BarChart3 },
  { name: 'Rules', href: '/rules', icon: Shield },
  { name: 'Reports', href: '/reports', icon: FileText },
  { name: 'User Management', href: '/users', icon: Users },
  { name: 'System Health', href: '/system', icon: Activity },
  { name: 'Settings', href: '/settings', icon: Settings },
];

interface SidebarProps {
  isMobile?: boolean;
  open?: boolean;
  onClose?: () => void;
}

function SidebarContent({ onItemClick }: { onItemClick?: () => void }) {
  return (
    <>
      <div className="p-6 border-b border-gray-700">
        <div className="flex items-center gap-2">
          <Shield className="h-8 w-8 text-[#00B8D9]" />
          <div>
            <h1 className="tracking-tight">RegMonitor</h1>
            <p className="text-xs text-gray-400">Crypto Compliance</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto p-4">
        <div className="space-y-1">
          {navigation.map((item) => (
            <NavLink
              key={item.name}
              to={item.href}
              onClick={onItemClick}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-3 py-2 rounded-lg transition-colors',
                  isActive
                    ? 'bg-[#0052CC] text-white'
                    : 'text-gray-300 hover:bg-gray-700 hover:text-white'
                )
              }
            >
              <item.icon className="h-5 w-5" />
              <span>{item.name}</span>
            </NavLink>
          ))}
        </div>
      </nav>

      <div className="p-4 border-t border-gray-700">
        <div className="text-xs text-gray-400">
          <p>Version 1.0.0</p>
          <p className="mt-1">© 2025 RegMonitor</p>
        </div>
      </div>
    </>
  );
}

export function Sidebar({ isMobile = false, open = false, onClose }: SidebarProps) {
  // Desktop sidebar
  if (!isMobile) {
    return (
      <div className="w-64 bg-[#172B4D] dark:bg-gray-900 text-white flex flex-col h-screen sticky top-0">
        <SidebarContent />
      </div>
    );
  }

  // Mobile sidebar (Sheet)
  return (
    <Sheet open={open} onOpenChange={onClose}>
      <SheetContent side="left" className="w-64 p-0 bg-[#172B4D] dark:bg-gray-900 text-white border-r-0">
        <SheetTitle className="sr-only">Navigation Menu</SheetTitle>
        <SheetDescription className="sr-only">
          Access all pages and features of the RegMonitor platform
        </SheetDescription>
        <div className="flex flex-col h-full">
          <SidebarContent onItemClick={onClose} />
        </div>
      </SheetContent>
    </Sheet>
  );
}
