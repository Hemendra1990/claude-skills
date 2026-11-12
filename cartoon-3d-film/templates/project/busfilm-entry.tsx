// Bus-film-only entry point (other videos in Root.tsx may be mid-build in another session).
import React from "react";
import { registerRoot, Composition } from "remotion";
import { BusSheet } from "./videos/busfilm/BusSheet";
import { BusWorld } from "./videos/busfilm/BusWorld";
import { BusFilm, BUS_FRAMES } from "./videos/busfilm/BusFilm";

const BusRoot: React.FC = () => <>
  <Composition id="BusSheet" component={BusSheet} durationInFrames={1} fps={30} width={2400} height={1350} />
  <Composition id="BusFilm" component={BusFilm} durationInFrames={BUS_FRAMES} fps={30} width={1920} height={1080} />
  <Composition id="BusWorld" component={BusWorld} durationInFrames={60} fps={30} width={1920} height={1080} />
</>;
registerRoot(BusRoot);
