// src/components/instructor/StatusSummaryCard.tsx
import React from 'react';
import Card from '@/components/common/Card';
import StatusBadge from '@/components/common/StatusBadge';

interface StatusSummaryCardProps {
  status: string;
  count: number;
  icon: React.ReactNode;
  color: string;
  bgColor: string;
}

const StatusSummaryCard: React.FC<StatusSummaryCardProps> = ({
  status,
  count,
  icon,
  color,
  bgColor,
}) => {
  return (
    <Card className="flex items-center gap-4">
      <div
        className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-lg ${bgColor} ${color}`}
      >
        {icon}
      </div>
      <div className="min-w-0">
        <StatusBadge status={status as any} className="mb-1" />
        <p className="text-2xl font-bold text-slate-900">{count}</p>
      </div>
    </Card>
  );
};

export default StatusSummaryCard;
