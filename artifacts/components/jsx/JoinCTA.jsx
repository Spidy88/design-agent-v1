// JoinCTA.jsx
// Join Discord call-to-action section — used as closing CTA on every page
// Full-width section with centered content

import React from 'react';

export default function JoinCTA({
  headline = 'Ready to go deep?',
  description = 'Join a community of developers who take the time to truly understand how Unreal Engine works.',
  buttonLabel = 'Join Discord',
  onJoinDiscord = () => {},
}) {
  return (
    <section className="w-full bg-gray-900 text-text-inverse py-64 md:py-96">
      <div className="max-w-[640px] mx-auto px-24 md:px-48 text-center">
        <h2 className="font-heading font-black text-3xl md:text-4xl tracking-tight mb-16">
          {headline}
        </h2>
        <p className="text-base md:text-lg text-gray-300 leading-relaxed mb-32">
          {description}
        </p>
        <button
          onClick={onJoinDiscord}
          className="inline-flex items-center gap-8 bg-accent text-gray-900 font-semibold text-base
                     px-32 py-12 rounded-sm hover:bg-accent-hover transition-colors duration-200
                     focus:outline-none focus:ring-2 focus:ring-accent/50"
        >
          {buttonLabel}
          <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor">
            <path d="M6.5 3.5L11 8l-4.5 4.5" stroke="currentColor" strokeWidth="2" fill="none" />
          </svg>
        </button>
      </div>
    </section>
  );
}
