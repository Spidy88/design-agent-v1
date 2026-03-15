// CodeBlock.jsx
// Syntax-highlighted code block for expedition articles
// Horizontally scrollable on mobile, with language label and copy button

import React, { useState } from 'react';

export default function CodeBlock({
  code = '// Example code
FReplicationGraphNode* Node = GraphDriver->GetNodeForActor(Actor);',
  language = 'cpp',
  filename = null,
}) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(code);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (e) {
      // Fallback: no-op
    }
  };

  return (
    <div className="my-24 rounded-md border border-border overflow-hidden bg-gray-900">
      {/* Header bar */}
      <div className="flex items-center justify-between px-16 py-8 bg-gray-800 border-b border-gray-700">
        <div className="flex items-center gap-8">
          {filename && (
            <span className="text-xs font-mono text-gray-400">{filename}</span>
          )}
          <span className="text-xs font-mono text-gray-500 uppercase">{language}</span>
        </div>
        <button
          onClick={handleCopy}
          className="text-xs text-gray-400 hover:text-gray-200 transition-colors duration-200 font-mono"
        >
          {copied ? 'Copied!' : 'Copy'}
        </button>
      </div>

      {/* Code content */}
      <div className="overflow-x-auto">
        <pre className="p-16 text-sm font-mono leading-relaxed text-gray-100 whitespace-pre">
          <code>{code}</code>
        </pre>
      </div>
    </div>
  );
}
