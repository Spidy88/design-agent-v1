// VideoEmbed.jsx
// Full-width inline video embed within expedition articles
// Supports direct video files — plays inline with controls

import React from 'react';

export default function VideoEmbed({
  src = '/placeholder-video.mp4',
  poster = '/placeholder.jpg',
  title = 'Demo video',
  caption = null,
}) {
  return (
    <figure className="my-32">
      <div className="w-full aspect-video rounded-md overflow-hidden bg-gray-900 border border-border">
        <video
          controls
          playsInline
          poster={poster}
          className="w-full h-full object-cover"
          aria-label={title}
        >
          <source src={src} type="video/mp4" />
          Your browser does not support the video tag.
        </video>
      </div>
      {caption && (
        <figcaption className="mt-8 text-sm text-text-tertiary text-center">
          {caption}
        </figcaption>
      )}
    </figure>
  );
}
