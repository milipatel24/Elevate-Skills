// src/components/common/StatusBadge.tsx
import React from 'react';

type StatusVariant =
  | 'draft'
  | 'pending_approval'
  | 'published'
  | 'changes_requested'
  | 'rejected'
  | 'pending_update'
  | 'active'
  | 'inactive'
  | 'success'
  | 'warning'
  | 'error'
  | 'info';

interface StatusBadgeProps {
  status: StatusVariant;
  label?: string;
  className?: string;
}

const variantStyles: Record<StatusVariant, string> = {
  draft: 'bg-slate-100 text-slate-700 ring-slate-300',
  pending_approval: 'bg-amber-50 text-amber-700 ring-amber-300',
  published: 'bg-emerald-50 text-emerald-700 ring-emerald-300',
  changes_requested: 'bg-orange-50 text-orange-700 ring-orange-300',
  rejected: 'bg-red-50 text-red-700 ring-red-300',
  pending_update: 'bg-sky-50 text-sky-700 ring-sky-300',
  active: 'bg-emerald-50 text-emerald-700 ring-emerald-300',
  inactive: 'bg-slate-100 text-slate-600 ring-slate-300',
  success: 'bg-emerald-50 text-emerald-700 ring-emerald-300',
  warning: 'bg-amber-50 text-amber-700 ring-amber-300',
  error: 'bg-red-50 text-red-700 ring-red-300',
  info: 'bg-blue-50 text-blue-700 ring-blue-300',
};

const labelMap: Record<StatusVariant, string> = {
  draft: 'Draft',
  pending_approval: 'Pending Approval',
  published: 'Published',
  changes_requested: 'Changes Requested',
  rejected: 'Rejected',
  pending_update: 'Pending Update',
  active: 'Active',
  inactive: 'Inactive',
  success: 'Success',
  warning: 'Warning',
  error: 'Error',
  info: 'Info',
};

const StatusBadge: React.FC<StatusBadgeProps> = ({ status, label, className = '' }) => {
  const displayLabel = label || labelMap[status] || status;

  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset ${
        variantStyles[status] || variantStyles.info
      } ${className}`}
    >
      {displayLabel}
    </span>
  );
};

export default StatusBadge;
