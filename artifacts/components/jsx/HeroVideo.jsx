// HeroVideo.jsx
// Full-width looping hero video clip at the top of expedition pages
// Falls back to a static image if no video provided

import React from 'react';

export default function HeroVideo({
  videoSrc = null,
  posterSrc = '/placeholder.jpg',
  alt = 'Expedition hero',
}) {
  return (
    <div className="w-full aspect-[21/9] md:aspect-[3/1] bg-gray-900 overflow-hidden relative">
      {videoSrc ? (
        <video
          autoPlay
          loop
          muted
          playsInline
          poster={posterSrc}
          className="w-full h-full object-cover"
        >
          <source src={videoSrc} type="video/mp4" />
        </video>
      ) : (
        <img src={posterSrc} alt={alt} className="w-full h-full object-cover" />
      )}
      {/* Gradient overlay for text legibility if needed */}
      <div className="absolute inset-0 bg-gradient-to-t from-gray-900/40 to-transparent" />
    </div>
  );
}
