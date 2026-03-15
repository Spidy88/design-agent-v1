// OutcomeBadge.jsx
// Displays the outcome/result type of an expedition

import React from 'react';

const OUTCOME_STYLES = {
  chronicle: 'bg-accent/10 text-accent-700',
  voyage: 'bg-success/10 text-success',
  conclave: 'bg-gray-100 text-text-secondary',
  'in-progress': 'bg-accent/10 text-accent-600',
};

export default function OutcomeBadge({ outcome = 'Chronicle Published', type = 'chronicle' }) {
  const style = OUTCOME_STYLES[type] || OUTCOME_STYLES.chronicle;

  return (
    <span className={"inline-flex items-center px-12 py-4 rounded-full text-xs font-semibold tracking-wide " + style}>
      {outcome}
    </span>
  );
}
