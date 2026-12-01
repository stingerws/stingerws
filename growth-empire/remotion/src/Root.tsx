import { Composition } from "remotion";
import { StoryCaptions, type StoryProps } from "./StoryCaptions";

export const FPS = 30;

const defaultProps: StoryProps = {
  brand: "الملف الأسود",
  accent: "#f0b44c",
  srt: "demo.srt",
  voice: "demo-voice.m4a",
  musicVolume: 0.12,
  durationInSeconds: 23,
};

export const RemotionRoot = () => {
  return (
    <Composition
      id="StoryCaptions"
      component={StoryCaptions}
      fps={FPS}
      width={1080}
      height={1920}
      durationInFrames={Math.ceil(defaultProps.durationInSeconds * FPS)}
      defaultProps={defaultProps}
      calculateMetadata={({ props }) => ({
        durationInFrames: Math.ceil(props.durationInSeconds * FPS),
      })}
    />
  );
};
