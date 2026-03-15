// NavBar.jsx
// Global navigation — responsive
// Desktop: horizontal bar with logo, Expeditions link, Join Discord CTA
// Mobile: slim top bar (logo + CTA) + bottom tab bar (auto-hides on scroll down)

import React, { useState, useEffect, useRef } from 'react';

export default function NavBar({ currentPath = '/', onJoinDiscord = () => {} }) {
  const [bottomBarVisible, setBottomBarVisible] = useState(true);
  const lastScrollY = useRef(0);

  useEffect(() => {
    const handleScroll = () => {
      const currentY = window.scrollY;
      if (currentY > lastScrollY.current && currentY > 100) {
        setBottomBarVisible(false); // scrolling down
      } else {
        setBottomBarVisible(true); // scrolling up
      }
      lastScrollY.current = currentY;
    };

    window.addEventListener('scroll', handleScroll, { passive: true });
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const links = [
    { label: 'Home', href: '/', icon: 'home' },
    { label: 'Expeditions', href: '/expeditions', icon: 'expeditions' },
  ];

  return (
    <>
      {/* Top bar — shared across breakpoints */}
      <nav className="w-full bg-surface border-b border-border">
        <div className="max-w-[1280px] mx-auto px-24 md:px-48 flex items-center justify-between h-[64px]">
          {/* Logo */}
          <a href="/" className="font-heading font-black text-xl text-text-primary tracking-tight">
            <span className="hidden md:inline">Unreal Expeditions</span>
            <span className="md:hidden">Unreal Expeditions</span>
          </a>

          {/* Desktop: links + CTA */}
          <div className="hidden md:flex items-center gap-32">
            <a
              href="/expeditions"
              className={"text-sm font-medium transition-colors duration-200 " + (
                currentPath === '/expeditions'
                  ? 'text-text-primary'
                  : 'text-text-secondary hover:text-text-primary'
              )}
            >
              Expeditions
            </a>
            <button
              onClick={onJoinDiscord}
              className="bg-primary text-text-inverse text-sm font-semibold px-20 py-8 rounded-sm
                         hover:bg-primary-hover transition-colors duration-200
                         focus:outline-none focus:ring-2 focus:ring-accent/50"
            >
              Join Discord
            </button>
          </div>

          {/* Mobile: CTA only */}
          <button
            onClick={onJoinDiscord}
            className="md:hidden bg-primary text-text-inverse text-xs font-semibold px-16 py-8 rounded-sm"
          >
            Join Discord
          </button>
        </div>
      </nav>

      {/* Mobile bottom tab bar — auto-hides on scroll down */}
      <nav
        className={"md:hidden fixed bottom-0 left-0 right-0 bg-surface border-t border-border z-50
                     transition-transform duration-200 " + (bottomBarVisible ? 'translate-y-0' : 'translate-y-full')}
      >
        <div className="flex items-center justify-around h-[56px]">
          {links.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className={"flex flex-col items-center gap-2 min-w-[64px] py-8 " + (
                currentPath === link.href
                  ? 'text-text-primary'
                  : 'text-text-tertiary'
              )}
            >
              {link.icon === 'home' ? (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M3 12l9-9 9 9M5 10v10a1 1 0 001 1h3a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1h3a1 1 0 001-1V10" />
                </svg>
              ) : (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
                </svg>
              )}
              <span className={"text-[10px] " + (currentPath === link.href ? 'font-semibold' : 'font-medium')}>
                {link.label}
              </span>
            </a>
          ))}
        </div>
      </nav>
    </>
  );
}
