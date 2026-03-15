// ArticleBody.jsx
// Renders the main article content for an expedition
// Supports rich content: headings, paragraphs, images, lists, blockquotes
// Code blocks and videos are separate components composed alongside this

import React from 'react';

export default function ArticleBody({ children }) {
  return (
    <article className="prose-ue max-w-none">
      <div className="space-y-24
        [&>h2]:font-heading [&>h2]:font-black [&>h2]:text-2xl [&>h2]:md:text-3xl [&>h2]:text-text-primary [&>h2]:tracking-tight [&>h2]:mt-48 [&>h2]:mb-16
        [&>h3]:font-heading [&>h3]:font-bold [&>h3]:text-xl [&>h3]:text-text-primary [&>h3]:tracking-tight [&>h3]:mt-40 [&>h3]:mb-12
        [&>p]:text-base [&>p]:text-text-secondary [&>p]:leading-relaxed
        [&>ul]:text-base [&>ul]:text-text-secondary [&>ul]:leading-relaxed [&>ul]:list-disc [&>ul]:pl-24 [&>ul]:space-y-8
        [&>ol]:text-base [&>ol]:text-text-secondary [&>ol]:leading-relaxed [&>ol]:list-decimal [&>ol]:pl-24 [&>ol]:space-y-8
        [&>blockquote]:border-l-[3px] [&>blockquote]:border-accent [&>blockquote]:pl-20 [&>blockquote]:py-4 [&>blockquote]:text-text-secondary [&>blockquote]:italic
        [&>img]:w-full [&>img]:rounded-md [&>img]:my-32
        [&_a]:text-accent-700 [&_a]:underline [&_a]:underline-offset-2 [&_a]:hover:text-accent-600
        [&_strong]:font-semibold [&_strong]:text-text-primary
        [&_code]:font-mono [&_code]:text-sm [&_code]:bg-gray-100 [&_code]:px-4 [&_code]:py-2 [&_code]:rounded-xs
      ">
        {children}
      </div>
    </article>
  );
}
