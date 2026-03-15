// pages/archive_page/ArchivePage.jsx
// Screen: Archive Page
// Route: /expeditions
// Responsive strategy: divergent (horizontal cards desktop, vertical cards mobile)
// Components: NavBar, StatusElement, PageHeader, FilterBar, ExpeditionCard, JoinCTA

import React, { useState } from "react";
import NavBar from "../../components/global/NavBar/NavBar";
import StatusElement from "../../components/global/StatusElement/StatusElement";
import PageHeader from "./components/PageHeader/PageHeader";
import FilterBar from "./components/FilterBar/FilterBar";
import ExpeditionCard from "../../components/cards/ExpeditionCard/ExpeditionCard";
import JoinCTA from "../../components/global/JoinCTA/JoinCTA";

export default function ArchivePage({
  expeditions = [],
  currentExpedition = {},
  onJoinDiscord = () => {},
}) {
  const [searchQuery, setSearchQuery] = useState("");

  const filteredExpeditions = expeditions.filter((exp) => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      exp.title.toLowerCase().includes(q) ||
      exp.topic.toLowerCase().includes(q) ||
      exp.excerpt.toLowerCase().includes(q)
    );
  });

  return (
    <div className="min-h-screen bg-background">
      <NavBar currentPath="/expeditions" onJoinDiscord={onJoinDiscord} />

      <StatusElement
        mode="collapsed"
        currentPhase={currentExpedition.phase}
        topic={currentExpedition.topic}
        countdown={currentExpedition.countdown}
        expeditionUrl={currentExpedition.url}
      />

      <main className="max-w-[1280px] mx-auto px-24 md:px-48">
        <PageHeader />

        <FilterBar
          visible={true}
          searchQuery={searchQuery}
          onSearchChange={setSearchQuery}
          showTopics={false}
        />

        {/* Cards — divergent layout */}
        <div className="space-y-20 md:space-y-24 pb-48 md:pb-64">
          {filteredExpeditions.map((exp) => (
            <ExpeditionCard
              key={exp.href}
              layout={window.innerWidth >= 768 ? "horizontal" : "vertical"}
              {...exp}
            />
          ))}

          {filteredExpeditions.length === 0 && searchQuery && (
            <div className="py-48 text-center">
              <p className="text-text-secondary">No expeditions match "{searchQuery}"</p>
              <button
                onClick={() => setSearchQuery("")}
                className="mt-12 text-sm text-accent-700 underline underline-offset-2"
              >
                Clear search
              </button>
            </div>
          )}
        </div>
      </main>

      <JoinCTA
        headline="Have a topic you want researched?"
        description="Join the community and propose your next expedition topic."
        onJoinDiscord={onJoinDiscord}
      />
    </div>
  );
}
