// HeroSection.jsx
// Landing page opening pitch — headline, supporting copy, primary CTA
// Designed to work below the StatusElement (expanded mode)

import React from 'react';

export default function HeroSection({
  headline = 'Go deeper than the docs.',
  subheadline = 'Collaborative research expeditions into Unreal Engine internals. Small squads. Real code. Lasting resources.',
  ctaLabel = 'Join Discord',
  onJoinDiscord = () => {},
}) {
  return (
    <section className="w-full bg-background py-64 md:py-96">
      <div className="max-w-[800px] mx-auto px-24 md:px-48 text-center">
        <h1 className="font-heading font-black text-4xl md:text-[49px] leading-tight tracking-tighter text-text-primary mb-20">
          {headline}
        </h1>
        <p className="text-lg md:text-xl text-text-secondary leading-relaxed mb-40 max-w-[600px] mx-auto">
          {subheadline}
        </p>
        <button
          onClick={onJoinDiscord}
          className="inline-flex items-center gap-8 bg-primary text-text-inverse font-semibold text-base
                     px-32 py-12 rounded-sm hover:bg-primary-hover transition-colors duration-200
                     focus:outline-none focus:ring-2 focus:ring-accent/50"
        >
          {ctaLabel}
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <path d="M6.5 3.5L11 8l-4.5 4.5" stroke="currentColor" strokeWidth="2" />
          </svg>
        </button>
      </div>
    </section>
  );
}
