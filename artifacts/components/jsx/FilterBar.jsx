// FilterBar.jsx
// Archive filter bar with search input and topic filter chips
// Search is always visible once the component is shown
// Topic chips hidden at launch, surface when archive grows

import React, { useState } from 'react';

export default function FilterBar({
  topics = ['All', 'Networking', 'Gameplay', 'Rendering', 'AI'],
  activeTopic = 'All',
  onTopicChange = () => {},
  searchQuery = '',
  onSearchChange = () => {},
  showTopics = false,
  visible = false,
}) {
  if (!visible) return null;

  return (
    <div className="space-y-16 pb-24 border-b border-border mb-24">
      {/* Search input */}
      <div className="relative">
        <svg
          className="absolute left-12 top-1/2 -translate-y-1/2 text-text-tertiary"
          width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"
        >
          <circle cx="11" cy="11" r="8" />
          <path d="M21 21l-4.35-4.35" />
        </svg>
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder="Search expeditions..."
          className="w-full pl-40 pr-16 py-12 text-sm bg-surface border border-border rounded-sm
                     text-text-primary placeholder:text-text-tertiary
                     focus:outline-none focus:ring-2 focus:ring-accent/50 focus:border-accent
                     transition-colors duration-200"
        />
      </div>

      {/* Topic chips — hidden until archive has enough content */}
      {showTopics && (
        <div className="flex flex-wrap items-center gap-8">
          {topics.map((topic) => (
            <button
              key={topic}
              onClick={() => onTopicChange(topic)}
              className={"px-16 py-8 rounded-full text-sm font-medium transition-colors duration-200 " + (
                activeTopic === topic
                  ? 'bg-primary text-text-inverse'
                  : 'bg-gray-100 text-text-secondary hover:bg-gray-200 hover:text-text-primary'
              )}
            >
              {topic}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
