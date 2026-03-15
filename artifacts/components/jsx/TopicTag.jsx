// TopicTag.jsx
// Topic/category tag for expeditions

import React from 'react';

export default function TopicTag({ label = 'Networking', href = '#' }) {
  return (
    <a
      href={href}
      className="inline-flex items-center px-12 py-4 rounded-full text-xs font-semibold
                 bg-gray-100 text-text-secondary hover:bg-gray-200 hover:text-text-primary
                 transition-colors duration-200"
    >
      {label}
    </a>
  );
}
