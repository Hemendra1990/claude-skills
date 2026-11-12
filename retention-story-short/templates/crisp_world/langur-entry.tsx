// Langur-men-short-only entry point (other shorts in Root.tsx may be mid-build in another session).
import React from "react";
import { registerRoot, Composition } from "remotion";
import { LangurSheet } from "./videos/langur/LangurSheet";
import { LangurShort, LANGUR_FRAMES } from "./videos/langur/LangurShort";

const LangurRoot: React.FC = () => <>
  <Composition id="LangurSheet" component={LangurSheet} durationInFrames={1} fps={30} width={2400} height={1350} />
  <Composition id="LangurShort" component={LangurShort} durationInFrames={LANGUR_FRAMES} fps={30} width={1080} height={1920} />
</>;
registerRoot(LangurRoot);
