// ExpeditionCard.jsx
// Card for displaying expedition summaries in archive and showcase contexts
// Two variants via layout prop: horizontal (archive desktop) and vertical (mobile/showcase)

import React from 'react';

export default function ExpeditionCard({
  layout = 'horizontal',
  title = 'Understanding the Replication Graph',
  topic = 'Networking',
  outcome = 'Chronicle Published',
  excerpt = 'A deep dive into how Unreal Engine's Replication Graph optimizes network relevancy for large-scale multiplayer.',
  thumbnail = '/placeholder.jpg',
  squad = ['NF', 'AK', 'JR'],
  date = 'Feb 2026',
  readTime = '18 min read',
  href = '/expeditions/replication-graph',
}) {
  if (layout === 'vertical') {
    return (
      <a href={href} className="group block bg-surface rounded-md border border-border hover:shadow-md transition-all duration-200 overflow-hidden">
        <div className="aspect-[16/9] overflow-hidden bg-gray-100">
          <img src={thumbnail} alt={title} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
        </div>
        <div className="p-20 space-y-12">
          <div className="flex items-center gap-8">
            <span className="text-xs font-semibold uppercase tracking-wide text-accent">{topic}</span>
            <span className="text-xs text-text-tertiary">·</span>
            <span className="text-xs text-text-tertiary">{outcome}</span>
          </div>
          <h3 className="font-heading font-bold text-lg text-text-primary leading-snug line-clamp-2 group-hover:text-accent transition-colors duration-200">
            {title}
          </h3>
          <p className="text-sm text-text-secondary leading-normal line-clamp-2">{excerpt}</p>
          <div className="flex items-center justify-between pt-8 border-t border-border">
            <div className="flex items-center gap-4">
              {squad.map((member, i) => (
                <div key={i} className="w-[28px] h-[28px] rounded-full bg-gray-200 flex items-center justify-center text-xs font-medium text-text-secondary -ml-[4px] first:ml-0 border-2 border-surface">
                  {member}
                </div>
              ))}
            </div>
            <span className="text-xs text-text-tertiary">{date} · {readTime}</span>
          </div>
        </div>
      </a>
    );
  }

  // Horizontal layout (archive desktop)
  return (
    <a href={href} className="group flex bg-surface rounded-md border border-border hover:shadow-md transition-all duration-200 overflow-hidden">
      <div className="w-[280px] shrink-0 overflow-hidden bg-gray-100">
        <img src={thumbnail} alt={title} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
      </div>
      <div className="flex-1 p-24 flex flex-col justify-between">
        <div className="space-y-12">
          <div className="flex items-center gap-8">
            <span className="text-xs font-semibold uppercase tracking-wide text-accent">{topic}</span>
            <span className="text-xs text-text-tertiary">·</span>
            <span className="text-xs text-text-tertiary">{outcome}</span>
          </div>
          <h3 className="font-heading font-bold text-xl text-text-primary leading-snug group-hover:text-accent transition-colors duration-200">
            {title}
          </h3>
          <p className="text-sm text-text-secondary leading-normal line-clamp-3">{excerpt}</p>
        </div>
        <div className="flex items-center justify-between pt-16">
          <div className="flex items-center gap-4">
            {squad.map((member, i) => (
              <div key={i} className="w-[28px] h-[28px] rounded-full bg-gray-200 flex items-center justify-center text-xs font-medium text-text-secondary -ml-[4px] first:ml-0 border-2 border-surface">
                {member}
              </div>
            ))}
          </div>
          <span className="text-xs text-text-tertiary">{date} · {readTime}</span>
        </div>
      </div>
    </a>
  );
}
