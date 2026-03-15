// PageHeader.jsx
// Simple page-level header with title and description
// Used at the top of archive page (and potentially other list pages)

import React from 'react';

export default function PageHeader({
  title = 'Expeditions',
  description = 'Every expedition we've completed — research, code, and insights from the Unreal Engine source.',
}) {
  return (
    <div className="py-48 md:py-64">
      <h1 className="font-heading font-black text-3xl md:text-4xl tracking-tight text-text-primary mb-12">
        {title}
      </h1>
      {description && (
        <p className="text-base md:text-lg text-text-secondary leading-relaxed max-w-[600px]">
          {description}
        </p>
      )}
    </div>
  );
}
