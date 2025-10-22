import { Badge } from './ui/badge';
import { AlertSeverity } from '../types';

interface AlertBadgeProps {
  severity: AlertSeverity;
}

export function AlertBadge({ severity }: AlertBadgeProps) {
  const variants = {
    Critical: 'bg-red-500 hover:bg-red-600 text-white',
    Warning: 'bg-yellow-500 hover:bg-yellow-600 text-white',
    Info: 'bg-blue-500 hover:bg-blue-600 text-white',
  };

  return (
    <Badge className={variants[severity]}>
      {severity}
    </Badge>
  );
}
