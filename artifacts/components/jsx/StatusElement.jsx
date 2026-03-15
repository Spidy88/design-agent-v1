// StatusElement.jsx
// Expedition status indicator — shows current phase, countdown, topic
// Two modes: expanded (visual weight, on-page) and collapsed (slim sub-header)

import React from 'react';

const PHASES = ['Announcement', 'Team', 'Expedition', 'Returns', 'Conclave', 'Voyage', 'Chronicle'];

export default function StatusElement({
  mode = 'expanded',
  currentPhase = 'Expedition',
  topic = 'Unreal Engine Replication Graph',
  countdown = '4 days remaining',
  expeditionUrl = '/expeditions/replication-graph',
}) {
  const phaseIndex = PHASES.indexOf(currentPhase);

  if (mode === 'collapsed') {
    return (
      <div className="w-full bg-gray-900 text-text-inverse">
        <div className="max-w-[1280px] mx-auto px-24 md:px-48 flex items-center justify-between h-[40px]">
          <div className="flex items-center gap-12 text-xs font-medium">
            <span className="text-accent font-semibold uppercase tracking-wide">{currentPhase}</span>
            <span className="text-gray-400">·</span>
            <a href={expeditionUrl} className="text-gray-300 hover:text-text-inverse transition-colors truncate max-w-[200px] md:max-w-none">
              {topic}
            </a>
          </div>
          <span className="text-xs text-gray-400 hidden sm:block">{countdown}</span>
        </div>
      </div>
    );
  }

  return (
    <div className="w-full bg-gray-900 text-text-inverse py-32 md:py-40">
      <div className="max-w-[1280px] mx-auto px-24 md:px-48">
        <p className="text-xs font-semibold uppercase tracking-wider text-accent mb-12">
          Current Expedition
        </p>
        <a href={expeditionUrl} className="block group">
          <h2 className="font-heading font-black text-2xl md:text-3xl tracking-tight mb-16 group-hover:text-accent transition-colors duration-200">
            {topic}
          </h2>
        </a>

        {/* Phase progress */}
        <div className="flex items-center gap-4 mb-12">
          {PHASES.map((phase, i) => (
            <div
              key={phase}
              className={}
            />
          ))}
        </div>

        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-gray-300">
            Phase: <span className="text-text-inverse">{currentPhase}</span>
          </span>
          <span className="text-sm text-gray-400">{countdown}</span>
        </div>
      </div>
    </div>
  );
}
