// HowItWorks.jsx
// Variant X: Alternating feature blocks with illustration zones per phase
// Full explainer treatment for the landing page
// Each phase gets two-column layout: oversized number + title / description + graphic
// Sides alternate for visual rhythm. Stacks vertically on mobile.

import React from 'react';

const PHASES = [
  {
    number: '01',
    name: 'Announcement',
    description: "A topic drops in the community. It's specific, scoped, and immediately interesting — something every UE developer has wondered about but never had time to properly investigate. The clock starts ticking.",
  },
  {
    number: '02',
    name: 'Team',
    description: 'Developers opt in and self-organize into a small squad. Each member brings different experience levels and perspectives. The diversity is the point — experts explain, newcomers ask the questions everyone else is afraid to.',
  },
  {
    number: '03',
    name: 'Expedition',
    description: 'The squad goes deep. Source code gets cracked open, test projects get spun up, assumptions get challenged. This is the core — hands-on collaborative research into how Unreal Engine actually works under the hood.',
  },
  {
    number: '04',
    name: 'Returns',
    description: 'Each member shares what they found — raw findings, code snippets, diagrams, insights. The unfiltered truth of what they discovered in the engine.',
  },
  {
    number: '05',
    name: 'Conclave',
    description: 'The squad meets to synthesize findings. Individual discoveries become shared understanding. Disagreements surface and get resolved with evidence.',
  },
  {
    number: '06',
    name: 'Voyage',
    description: 'Raw findings get distilled into a polished, permanent learning resource. Code examples get cleaned up, diagrams get refined, the narrative arc gets shaped.',
  },
  {
    number: '07',
    name: 'Chronicle',
    description: 'Published to the archive. A lasting contribution to the Unreal Engine community — the kind of resource that didn't exist before and now always will.',
  },
];

export default function HowItWorks({
  phaseImages = {},
}) {
  return (
    <section className="w-full bg-surface py-64 md:py-96">
      <div className="max-w-[1280px] mx-auto px-24 md:px-48">
        {/* Section header */}
        <div className="text-center mb-48 md:mb-80">
          <h2 className="font-heading font-black text-3xl md:text-4xl tracking-tight text-text-primary mb-12">
            How an expedition works
          </h2>
          <p className="text-base text-text-secondary max-w-[480px] mx-auto">
            Seven phases. One team. A resource that lasts.
          </p>
        </div>

        {/* Phase blocks */}
        <div className="space-y-48 md:space-y-80">
          {PHASES.map((phase, i) => {
            const isReversed = i % 2 === 1;
            const image = phaseImages[phase.number];

            return (
              <div
                key={phase.number}
                className={"flex flex-col md:flex-row items-center gap-32 md:gap-64" + (isReversed ? ' md:flex-row-reverse' : '')}
              >
                {/* Text */}
                <div className="flex-1">
                  <div className="flex items-baseline gap-12 md:gap-16 mb-12 md:mb-16">
                    <span className="font-heading font-black text-4xl md:text-[64px] leading-none text-gray-200">
                      {phase.number}
                    </span>
                    <h3 className="font-heading font-black text-xl md:text-2xl text-text-primary tracking-tight">
                      {phase.name}
                    </h3>
                  </div>
                  <p className="text-sm md:text-base text-text-secondary leading-relaxed md:max-w-[440px]">
                    {phase.description}
                  </p>
                </div>

                {/* Graphic zone */}
                <div className="w-full md:w-[400px] shrink-0">
                  {image ? (
                    <img
                      src={image}
                      alt={phase.name + ' illustration'}
                      className="w-full rounded-md"
                    />
                  ) : (
                    <div className="w-full aspect-[16/10] rounded-md bg-gray-100 border border-border flex items-center justify-center">
                      <span className="text-xs text-text-tertiary font-mono">Illustration zone</span>
                    </div>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
