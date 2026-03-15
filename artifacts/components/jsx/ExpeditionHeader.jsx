// ExpeditionHeader.jsx
// Title area with inline quick actions (GitHub repo + share), topic tag, outcome badge

import React from 'react';

export default function ExpeditionHeader({
  title = 'Understanding the Replication Graph',
  topic = 'Networking',
  outcome = 'Chronicle Published',
  outcomeType = 'chronicle',
  repoUrl = 'https://github.com/example/repo',
  onShare = () => {},
}) {
  return (
    <div className="space-y-16">
      {/* Tags row */}
      <div className="flex items-center gap-8 flex-wrap">
        <span className="inline-flex items-center px-12 py-4 rounded-full text-xs font-semibold bg-gray-100 text-text-secondary">
          {topic}
        </span>
        <span className="inline-flex items-center px-12 py-4 rounded-full text-xs font-semibold bg-accent/10 text-accent-700">
          {outcome}
        </span>
      </div>

      {/* Title + quick actions */}
      <div className="flex items-start justify-between gap-16">
        <h1 className="font-heading font-black text-3xl md:text-4xl tracking-tight text-text-primary leading-tight">
          {title}
        </h1>
        <div className="flex items-center gap-8 shrink-0 pt-8">
          {repoUrl && (
            <a
              href={repoUrl}
              target="_blank"
              rel="noopener noreferrer"
              className="p-8 rounded-sm text-text-tertiary hover:text-text-primary hover:bg-gray-100 transition-colors duration-200"
              aria-label="View source code"
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 0C5.37 0 0 5.37 0 12c0 5.31 3.435 9.795 8.205 11.385.6.105.825-.255.825-.57 0-.285-.015-1.23-.015-2.235-3.015.555-3.795-.735-4.035-1.41-.135-.345-.72-1.41-1.23-1.695-.42-.225-1.02-.78-.015-.795.945-.015 1.62.87 1.845 1.23 1.08 1.815 2.805 1.305 3.495.99.105-.78.42-1.305.765-1.605-2.67-.3-5.46-1.335-5.46-5.925 0-1.305.465-2.385 1.23-3.225-.12-.3-.54-1.53.12-3.18 0 0 1.005-.315 3.3 1.23.96-.27 1.98-.405 3-.405s2.04.135 3 .405c2.295-1.56 3.3-1.23 3.3-1.23.66 1.65.24 2.88.12 3.18.765.84 1.23 1.905 1.23 3.225 0 4.605-2.805 5.625-5.475 5.925.435.375.81 1.095.81 2.22 0 1.605-.015 2.895-.015 3.3 0 .315.225.69.825.57A12.02 12.02 0 0024 12c0-6.63-5.37-12-12-12z" />
              </svg>
            </a>
          )}
          <button
            onClick={onShare}
            className="p-8 rounded-sm text-text-tertiary hover:text-text-primary hover:bg-gray-100 transition-colors duration-200"
            aria-label="Share this expedition"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M4 12v8a2 2 0 002 2h12a2 2 0 002-2v-8M16 6l-4-4-4 4M12 2v13" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
