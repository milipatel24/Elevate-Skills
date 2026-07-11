// src/components/common/Card.tsx
import React from 'react';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
  icon?: React.ReactNode;
  onClick?: () => void;
}

const Card: React.FC<CardProps> = ({ children, className = '', title, icon, onClick }) => {
  return (
    <div
      onClick={onClick}
      className={`rounded-xl border border-slate-200 bg-white p-6 shadow-sm transition-shadow hover:shadow-md ${
        onClick ? 'cursor-pointer' : ''
      } ${className}`}
    >
      {(title || icon) && (
        <div className="mb-4 flex items-center gap-3">
          {icon && <span>{icon}</span>}
          {title && <h3 className="text-lg font-semibold text-slate-900">{title}</h3>}
        </div>
      )}
      {children}
    </div>
  );
};

export default Card;
