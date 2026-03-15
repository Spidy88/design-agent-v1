// HeroSectionLayered.jsx
// Variant E: Full-width graphic zone with headline overlaid
// Works with placeholder gradient at launch, transforms when imagery lands

import React from 'react';

export default function HeroSectionLayered({
  headline = 'Go deeper than the docs.',
  subheadline = 'Collaborative research expeditions into Unreal Engine internals. Small squads. Real code. Lasting resources.',
  ctaLabel = 'Join Discord',
  onJoinDiscord = () => {},
  backgroundImage = null,
}) {
  return (
    <section className="w-full relative" style={{ minHeight: '520px' }}>
      {/* Background: image or fallback gradient */}
      {backgroundImage ? (
        <img
          src={backgroundImage}
          alt=""
          className="absolute inset-0 w-full h-full object-cover"
          aria-hidden="true"
        />
      ) : (
        <div className="absolute inset-0 bg-gradient-to-br from-gray-900 via-gray-800 to-gray-900" />
      )}
      {/* Gradient scrim for text legibility */}
      <div className="absolute inset-0 bg-gradient-to-t from-gray-900 via-gray-900/80 to-gray-900/40" />

      {/* Content — anchored to bottom */}
      <div className="relative max-w-[1280px] mx-auto px-24 md:px-48 flex flex-col justify-end h-full pb-48 md:pb-64 pt-96 md:pt-128">
        <h1 className="font-heading font-black text-[36px] md:text-[64px] leading-[0.95] tracking-tighter text-text-inverse mb-16 md:mb-20 max-w-[700px]">
          {headline}
        </h1>
        <p className="text-base md:text-xl text-gray-300 leading-relaxed mb-32 md:mb-40 max-w-[500px]">
          {subheadline}
        </p>
        <div>
          <button
            onClick={onJoinDiscord}
            className="inline-flex items-center gap-8 bg-accent text-gray-900 font-semibold text-base
                       px-32 py-12 rounded-sm hover:bg-accent-hover transition-colors duration-200
                       focus:outline-none focus:ring-2 focus:ring-accent/50
                       w-full md:w-auto justify-center md:justify-start"
          >
            {ctaLabel}
            <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
              <path d="M6.5 3.5L11 8l-4.5 4.5" stroke="currentColor" strokeWidth="2" />
            </svg>
          </button>
        </div>
      </div>
    </section>
  );
}
