import React from "react";
import { Composition } from "remotion";
import { StickFilm, filmMetadata, type FilmProps } from "./stick/Film";
import { PoseSheet } from "./stick/PoseSheet";

const EMPTY: FilmProps = { plan: { fps: 30, frames: 30, width: 1920, height: 1080, backgrounds: {}, cast: {}, shots: [] } };

export const Root: React.FC = () => (
  <>
    <Composition id="StickFilm" component={StickFilm} defaultProps={EMPTY} calculateMetadata={filmMetadata} durationInFrames={30} fps={30} width={1920} height={1080} />
    <Composition id="PoseSheet" component={PoseSheet} durationInFrames={60} fps={30} width={1920} height={1080} />
  </>
);
