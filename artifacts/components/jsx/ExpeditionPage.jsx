// pages/expedition_page/ExpeditionPage.jsx
// Screen: Expedition Page
// Route: /expeditions/:slug
// Responsive strategy: reflow
// Components: NavBar, StatusElement, HeroVideo, ExpeditionHeader, PhaseProgressBar,
//             SquadMetadata, ArticleBody, CodeBlock, VideoEmbed, RelatedExpeditions, JoinCTA

import React from "react";
import NavBar from "../../components/global/NavBar/NavBar";
import StatusElement from "../../components/global/StatusElement/StatusElement";
import HeroVideo from "./components/HeroVideo/HeroVideo";
import ExpeditionHeader from "./components/ExpeditionHeader/ExpeditionHeader";
import PhaseProgressBar from "./components/PhaseProgressBar/PhaseProgressBar";
import SquadMetadata from "./components/SquadMetadata/SquadMetadata";
import ArticleBody from "./components/ArticleBody/ArticleBody";
import RelatedExpeditions from "./components/RelatedExpeditions/RelatedExpeditions";
import JoinCTA from "../../components/global/JoinCTA/JoinCTA";

export default function ExpeditionPage({
  expedition = {},
  currentExpedition = {},
  relatedExpeditions = [],
  onJoinDiscord = () => {},
  onShare = () => {},
}) {
  const {
    title = "Understanding the Replication Graph",
    topic = "Networking",
    outcome = "Chronicle Published",
    outcomeType = "chronicle",
    currentPhase = "Chronicle",
    repoUrl = "https://github.com/example/repo",
    heroVideo = null,
    heroPoster = "/placeholder.jpg",
    squad = [],
    startDate = "Jan 15, 2026",
    endDate = "Feb 12, 2026",
    readTime = "18 min read",
    content = null,
  } = expedition;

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

      <HeroVideo videoSrc={heroVideo} posterSrc={heroPoster} alt={title} />

      <div className="max-w-[720px] mx-auto px-24 md:px-48 py-32 md:py-48">
        <ExpeditionHeader
          title={title}
          topic={topic}
          outcome={outcome}
          outcomeType={outcomeType}
          repoUrl={repoUrl}
          onShare={onShare}
        />

        <PhaseProgressBar currentPhase={currentPhase} />

        <SquadMetadata
          squad={squad}
          startDate={startDate}
          endDate={endDate}
          readTime={readTime}
        />

        <div className="mt-32">
          <ArticleBody>{content}</ArticleBody>
        </div>

        <RelatedExpeditions expeditions={relatedExpeditions} />
      </div>

      <JoinCTA onJoinDiscord={onJoinDiscord} />
    </div>
  );
}
