// pages/landing_page/LandingPage.jsx
// Screen: Landing Page
// Route: /
// Responsive strategy: reflow
// Components: NavBar, StatusElement, HeroSection, HowItWorks, ExpeditionCardFeatured, JoinCTA

import React from "react";
import NavBar from "../../components/global/NavBar/NavBar";
import StatusElement from "../../components/global/StatusElement/StatusElement";
import HeroSection from "./components/HeroSection/HeroSection";
import HowItWorks from "./components/HowItWorks/HowItWorks";
import ExpeditionCardFeatured from "../../components/cards/ExpeditionCardFeatured/ExpeditionCardFeatured";
import JoinCTA from "../../components/global/JoinCTA/JoinCTA";

export default function LandingPage({
  currentExpedition = {
    topic: "Unreal Engine Replication Graph",
    phase: "Expedition",
    countdown: "4 days remaining",
    url: "/expeditions/replication-graph",
  },
  featuredExpedition = {
    title: "Understanding the Replication Graph",
    topic: "Networking",
    outcome: "Chronicle Published",
    excerpt: "A deep dive into how Unreal Engine's Replication Graph optimizes network relevancy for large-scale multiplayer games.",
    thumbnail: "/placeholder.jpg",
    squad: ["NF", "AK", "JR"],
    date: "Feb 2026",
    readTime: "18 min read",
    href: "/expeditions/replication-graph",
  },
  onJoinDiscord = () => {},
}) {
  return (
    <div className="min-h-screen bg-background">
      <NavBar currentPath="/" onJoinDiscord={onJoinDiscord} />

      <StatusElement
        mode="expanded"
        currentPhase={currentExpedition.phase}
        topic={currentExpedition.topic}
        countdown={currentExpedition.countdown}
        expeditionUrl={currentExpedition.url}
      />

      <HeroSection onJoinDiscord={onJoinDiscord} />

      <HowItWorks />

      {/* Expedition Showcase */}
      <section className="w-full bg-background py-64 md:py-96">
        <div className="max-w-[1280px] mx-auto px-24 md:px-48">
          <div className="text-center mb-32 md:mb-48">
            <h2 className="font-heading font-black text-3xl md:text-4xl tracking-tight text-text-primary mb-12">
              Latest expedition
            </h2>
            <p className="text-base text-text-secondary">See what we've been researching.</p>
          </div>
          <ExpeditionCardFeatured {...featuredExpedition} />
        </div>
      </section>

      <JoinCTA onJoinDiscord={onJoinDiscord} />
    </div>
  );
}
