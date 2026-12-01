import React, { useEffect, useState } from "react";
import { AbsoluteFill, interpolate, staticFile, useCurrentFrame, useDelayRender, useVideoConfig } from "remotion";
import { Audio, Video } from "@remotion/media";
import { loadFont } from "@remotion/fonts";
import { parseSrt, type Caption } from "@remotion/captions";
import { KaraokeCaptions } from "./Captions";

export type StoryProps = {
  brand: string;
  accent: string;
  /** SRT file in public/ */
  srt: string;
  /** Voice-over audio in public/ (optional) */
  voice?: string;
  /** Background music in public/ (optional) */
  music?: string;
  musicVolume: number;
  /** Base motion-graphic video in public/ (optional). Render it WITHOUT burned-in captions. */
  baseVideo?: string;
  /** Volume of the base video's own audio (its music), 0-1 */
  baseVolume?: number;
  /** Hide the brand name and progress bar (use when the base video already draws them) */
  hideChrome?: boolean;
  durationInSeconds: number;
};

export const StoryCaptions: React.FC<StoryProps> = ({ brand, accent, srt, voice, music, musicVolume, baseVideo, baseVolume, hideChrome }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const { delayRender, continueRender, cancelRender } = useDelayRender();
  const [handle] = useState(() => delayRender("fonts and captions"));
  const [captions, setCaptions] = useState<Caption[] | null>(null);

  useEffect(() => {
    Promise.all([
      loadFont({ family: "CairoLocal", url: staticFile("fonts/cairo-arabic-900-normal.woff2"), weight: "900" }),
      loadFont({ family: "CairoLocal", url: staticFile("fonts/cairo-arabic-700-normal.woff2"), weight: "700" }),
      loadFont({ family: "CairoLocal", url: staticFile("fonts/cairo-latin-900-normal.woff2"), weight: "900", unicodeRange: "U+0000-00FF,U+2190-21FF" }),
      fetch(staticFile(srt))
        .then((r) => r.text())
        .then((input) => setCaptions(parseSrt({ input }).captions)),
    ])
      .then(() => continueRender(handle))
      .catch((e) => cancelRender(e));
  }, [srt, handle, continueRender, cancelRender]);

  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, #2a1218 0%, #120709 55%, #040203 100%)" }}>
      {baseVideo ? <Video src={staticFile(baseVideo)} volume={baseVolume ?? 1} style={{ width: "100%", height: "100%" }} /> : null}
      {music ? <Audio src={staticFile(music)} volume={musicVolume} /> : null}
      {voice ? <Audio src={staticFile(voice)} /> : null}

      {hideChrome ? null : (
      <div
        dir="rtl"
        lang="ar"
        style={{
          position: "absolute",
          top: 150,
          width: "100%",
          textAlign: "center",
          fontFamily: "CairoLocal, sans-serif",
          fontWeight: 900,
          fontSize: 40,
          color: accent,
        }}
      >
        {brand}
      </div>
      )}
      {hideChrome ? null : (
      <div style={{ position: "absolute", top: 118, left: 100, width: 880, height: 8, background: "rgba(255,255,255,0.15)" }}>
        <div
          style={{
            height: "100%",
            background: accent,
            width: interpolate(frame, [0, durationInFrames], [0, 880], { extrapolateRight: "clamp" }),
          }}
        />
      </div>
      )}

      {captions ? <KaraokeCaptions captions={captions} accent={accent} /> : null}
    </AbsoluteFill>
  );
};
