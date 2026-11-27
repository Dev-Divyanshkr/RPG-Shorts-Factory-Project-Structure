import React from "react";
import { Composition } from "remotion";
import { RpgScene, StoryData } from "./RpgScene";
import rawStory from "./story.json";

const story = rawStory as StoryData;

const totalDurationInFrames = Math.max(
  30,
  story.scenes.reduce((acc, scene) => acc + Math.max(30, scene.durationInFrames), 0)
);

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="RpgShort"
      component={RpgScene}
      durationInFrames={totalDurationInFrames}
      fps={story.fps || 30}
      width={story.width || 1080}
      height={story.height || 1920}
      defaultProps={{ story }}
    />
  );
};
