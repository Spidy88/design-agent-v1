// RelatedExpeditions.jsx
// Section showing 2-3 related expeditions at the end of an article
// Uses ExpeditionCard in vertical layout

import React from 'react';

export default function RelatedExpeditions({
  expeditions = [
    {
      title: 'NetDriver Deep Dive',
      topic: 'Networking',
      outcome: 'Chronicle Published',
      excerpt: 'How Unreal Engine manages network connections at the lowest level.',
      thumbnail: '/placeholder.jpg',
      squad: ['NF', 'AK'],
      date: 'Jan 2026',
      readTime: '14 min read',
      href: '/expeditions/netdriver-deep-dive',
    },
    {
      title: 'Character Movement Internals',
      topic: 'Gameplay',
      outcome: 'Voyage Complete',
      excerpt: 'Understanding the prediction and correction pipeline in UCharacterMovementComponent.',
      thumbnail: '/placeholder.jpg',
      squad: ['JR', 'ML'],
      date: 'Dec 2025',
      readTime: '22 min read',
      href: '/expeditions/character-movement',
    },
  ],
}) {
  if (!expeditions.length) return null;

  return (
    <section className="py-48 border-t border-border">
      <h2 className="font-heading font-black text-2xl tracking-tight text-text-primary mb-24">
        Related expeditions
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-24">
        {expeditions.map((exp) => (
          <a key={exp.href} href={exp.href} className="group block bg-surface rounded-md border border-border hover:shadow-md transition-all duration-200 overflow-hidden">
            <div className="aspect-[16/9] overflow-hidden bg-gray-100">
              <img src={exp.thumbnail} alt={exp.title} className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
            </div>
            <div className="p-20 space-y-12">
              <div className="flex items-center gap-8">
                <span className="text-xs font-semibold uppercase tracking-wide text-accent">{exp.topic}</span>
                <span className="text-xs text-text-tertiary">·</span>
                <span className="text-xs text-text-tertiary">{exp.outcome}</span>
              </div>
              <h3 className="font-heading font-bold text-lg text-text-primary leading-snug group-hover:text-accent transition-colors duration-200">
                {exp.title}
              </h3>
              <p className="text-sm text-text-secondary leading-normal line-clamp-2">{exp.excerpt}</p>
            </div>
          </a>
        ))}
      </div>
    </section>
  );
}
