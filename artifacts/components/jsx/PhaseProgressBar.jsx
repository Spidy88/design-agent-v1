// PhaseProgressBar.jsx
// Variant C: Contained dark bar showing expedition phase journey
// Desktop: all phase names inline with arrows, current in accent
// Mobile: segmented bar with current phase label

import React from 'react';

const PHASES = ['Announcement', 'Team', 'Expedition', 'Returns', 'Conclave', 'Voyage', 'Chronicle'];

export default function PhaseProgressBar({ currentPhase = 'Chronicle', completedPhases = [] }) {
  const currentIndex = PHASES.indexOf(currentPhase);

  const isCompleted = (phase, i) => {
    if (completedPhases.length > 0) return completedPhases.includes(phase);
    return i <= currentIndex;
  };

  const isCurrent = (phase) => phase === currentPhase;

  return (
    <div className="w-full py-24">
      {/* Desktop: inline phase names in dark container */}
      <div className="hidden md:block bg-gray-900 rounded-md px-32 py-20">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-24">
            {PHASES.map((phase, i) => (
              <React.Fragment key={phase}>
                <span
                  className={"text-xs font-medium " + (
                    isCurrent(phase)
                      ? 'font-bold text-accent'
                      : isCompleted(phase, i)
                      ? 'text-gray-300'
                      : 'text-gray-600'
                  )}
                >
                  {phase}
                </span>
                {i < PHASES.length - 1 && (
                  <span className="text-gray-700">→</span>
                )}
              </React.Fragment>
            ))}
          </div>
          <span className="text-xs text-gray-500 font-mono">
            {currentIndex + 1}/{PHASES.length}
          </span>
        </div>
      </div>

      {/* Mobile: segmented bar in dark container */}
      <div className="md:hidden bg-gray-900 rounded-md px-20 py-16">
        <div className="flex items-center gap-4 mb-8">
          {PHASES.map((phase, i) => (
            <div
              key={phase}
              className={"h-[3px] flex-1 rounded-full " + (
                isCurrent(phase)
                  ? 'bg-accent'
                  : isCompleted(phase, i)
                  ? 'bg-gray-300'
                  : 'bg-gray-700'
              )}
            />
          ))}
        </div>
        <div className="flex items-center justify-between">
          <span className="text-xs font-bold text-accent">{currentPhase}</span>
          <span className="text-xs text-gray-500 font-mono">{currentIndex + 1}/{PHASES.length}</span>
        </div>
      </div>
    </div>
  );
}
