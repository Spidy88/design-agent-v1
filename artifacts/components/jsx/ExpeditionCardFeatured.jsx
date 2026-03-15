// ExpeditionCardFeatured.jsx
// Variant C: Full-width featured hero card with image overlay
// Used for landing page showcase or featured expedition slot at top of archive
// Only use for a single card — not a list format

import React from 'react';

export default function ExpeditionCardFeatured({
  title = 'Understanding the Replication Graph',
  topic = 'Networking',
  outcome = 'Chronicle Published',
  excerpt = 'A deep dive into how Unreal Engine's Replication Graph optimizes network relevancy for large-scale multiplayer games.',
  thumbnail = '/placeholder.jpg',
  squad = ['NF', 'AK', 'JR'],
  date = 'Feb 2026',
  readTime = '18 min read',
  href = '/expeditions/replication-graph',
}) {
  return (
    <a href={href} className="group block relative rounded-md overflow-hidden" style={{ height: '400px' }}>
      {/* Background image */}
      <img src={thumbnail} alt={title} className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
      <div className="absolute inset-0 bg-gradient-to-t from-gray-900 via-gray-900/60 to-transparent" />

      {/* Content anchored to bottom */}
      <div className="absolute bottom-0 left-0 right-0 p-24 md:p-40">
        <div className="flex items-center gap-8 mb-8 md:mb-12">
          <span className="text-xs font-semibold uppercase tracking-wide text-accent">{topic}</span>
          <span className="text-xs text-gray-400">·</span>
          <span className="text-xs text-gray-400">{outcome}</span>
        </div>
        <h3 className="font-heading font-black text-2xl md:text-3xl text-text-inverse leading-snug mb-8 md:mb-12 group-hover:text-accent-300 transition-colors duration-200">
          {title}
        </h3>
        <p className="text-sm md:text-base text-gray-300 leading-normal max-w-[600px] mb-16 md:mb-20 line-clamp-2">
          {excerpt}
        </p>
        <div className="flex items-center gap-12 md:gap-16">
          <div className="flex items-center gap-4">
            {squad.map((member, i) => (
              <div
                key={i}
                className="w-[28px] h-[28px] md:w-[32px] md:h-[32px] rounded-full bg-gray-700 flex items-center justify-center
                           text-xs font-medium text-gray-300 -ml-[4px] md:-ml-[6px] first:ml-0 border-2 border-gray-800"
              >
                {member}
              </div>
            ))}
          </div>
          <span className="text-xs md:text-sm text-gray-400">{date} · {readTime}</span>
        </div>
      </div>
    </a>
  );
}
