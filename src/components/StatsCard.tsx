import { motion } from 'motion/react';
import { Card, CardContent } from './ui/card';
import { LucideIcon } from 'lucide-react';

interface StatsCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: {
    value: number;
    isPositive: boolean;
  };
  gradient?: string;
  delay?: number;
  onClick?: () => void;
}

export function StatsCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  gradient = 'gradient-primary',
  delay = 0,
  onClick,
}: StatsCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.5 }}
      whileHover={{ y: -4, transition: { duration: 0.2 } }}
      className="min-w-0" // Prevent overflow on mobile
    >
      <Card
        className={`card-hover cursor-pointer overflow-hidden ${gradient} border-0 text-white h-full`}
        onClick={onClick}
      >
        <CardContent className="p-4 sm:p-6 relative">
          {/* Background decoration - hidden on mobile */}
          <div className="hidden sm:block absolute top-0 right-0 w-24 sm:w-32 h-24 sm:h-32 opacity-10">
            <Icon className="w-full h-full" />
          </div>

          {/* Content */}
          <div className="relative z-10">
            <div className="flex items-start justify-between mb-3 sm:mb-4">
              <div className="p-2 sm:p-3 bg-white/10 backdrop-blur-sm rounded-lg sm:rounded-xl">
                <Icon className="h-4 w-4 sm:h-6 sm:w-6" />
              </div>
              {trend && (
                <div className={`flex items-center gap-1 text-xs sm:text-sm ${
                  trend.isPositive ? 'text-white/90' : 'text-white/70'
                }`}>
                  <motion.span
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: delay + 0.3 }}
                  >
                    {trend.isPositive ? '↑' : '↓'} {Math.abs(trend.value)}%
                  </motion.span>
                </div>
              )}
            </div>
            
            <motion.h3
              className="text-xl sm:text-2xl lg:text-3xl mb-1 break-words"
              initial={{ opacity: 0, scale: 0.5 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: delay + 0.2, type: 'spring' }}
            >
              {value}
            </motion.h3>
            
            <p className="text-xs sm:text-sm opacity-90 line-clamp-1">{title}</p>
            
            {subtitle && (
              <p className="text-xs opacity-70 mt-1 sm:mt-2 line-clamp-1 hidden sm:block">{subtitle}</p>
            )}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
}
