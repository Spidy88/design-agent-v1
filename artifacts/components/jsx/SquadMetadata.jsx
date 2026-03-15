// SquadMetadata.jsx
// Metadata bar showing squad members, dates, and reading time

import React from 'react';

export default function SquadMetadata({
  squad = [
    { initials: 'NF', name: 'Nick F.' },
    { initials: 'AK', name: 'Alex K.' },
    { initials: 'JR', name: 'Jordan R.' },
  ],
  startDate = 'Jan 15, 2026',
  endDate = 'Feb 12, 2026',
  readTime = '18 min read',
}) {
  return (
    <div className="flex flex-wrap items-center gap-16 md:gap-24 py-16 border-y border-border">
      {/* Squad avatars */}
      <div className="flex items-center gap-8">
        <div className="flex items-center">
          {squad.map((member, i) => (
            <div
              key={i}
              className="w-[32px] h-[32px] rounded-full bg-gray-200 flex items-center justify-center
                         text-xs font-semibold text-text-secondary -ml-[6px] first:ml-0 border-2 border-surface"
              title={member.name}
            >
              {member.initials}
            </div>
          ))}
        </div>
        <span className="text-sm text-text-secondary">
          {squad.map((m) => m.name).join(', ')}
        </span>
      </div>

      {/* Divider */}
      <div className="hidden md:block w-[1px] h-[20px] bg-border" />

      {/* Dates and read time */}
      <div className="flex items-center gap-12 text-sm text-text-tertiary">
        <span>{startDate} — {endDate}</span>
        <span>·</span>
        <span>{readTime}</span>
      </div>
    </div>
  );
}
