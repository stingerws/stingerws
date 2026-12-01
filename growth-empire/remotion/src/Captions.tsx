import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { Caption } from "@remotion/captions";

// Rule from remotion-markup/arabic-text.md: set dir="rtl" + lang on the element,
// animate WORDS (never letters), load an Arabic font, no letterSpacing.
const RTL = /[֐-ࣿיִ-﷿ﹰ-﻿]/;
const isRtl = (words: string[]) => words.filter((w) => RTL.test(w)).length > words.length / 2;

type Word = { text: string; startMs: number; endMs: number; line: number };

// Spread each cue's time across its words by length (an SRT has no word timings).
const toWords = (cue: Caption): Word[] => {
  const lines = cue.text.split("\n").map((l) => l.trim()).filter(Boolean);
  const all = lines.flatMap((l, line) => l.split(/\s+/).filter(Boolean).map((text) => ({ text, line })));
  const total = all.reduce((a, w) => a + w.text.length + 1, 0) || 1;
  const span = cue.endMs - cue.startMs;
  let t = cue.startMs;
  return all.map((w) => {
    const d = span * ((w.text.length + 1) / total);
    const out = { ...w, startMs: t, endMs: t + d };
    t += d;
    return out;
  });
};

export const KaraokeCaptions: React.FC<{ captions: Caption[]; accent: string }> = ({ captions, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const ms = (frame / fps) * 1000;
  const cue = captions.find((c) => ms >= c.startMs && ms < c.endMs);
  if (!cue) return null;

  const words = toWords(cue);
  const rtl = isRtl(words.map((w) => w.text));
  const lines = Array.from(new Set(words.map((w) => w.line)));
  const cueFrame = frame - Math.round((cue.startMs / 1000) * fps);

  return (
    <div
      dir={rtl ? "rtl" : "ltr"}
      lang={rtl ? "ar" : "en"}
      style={{
        position: "absolute",
        left: 50,
        right: 50,
        top: 1290,
        padding: "26px 30px",
        borderRadius: 36,
        backgroundColor: "rgba(0,0,0,0.62)",
        fontFamily: "CairoLocal, sans-serif",
        fontWeight: 900,
        fontSize: 56,
        lineHeight: 1.5,
        textAlign: "center",
        opacity: interpolate(cueFrame, [0, 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
        translate: interpolate(cueFrame, [0, 8], ["0px 24px", "0px 0px"], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
          easing: Easing.bezier(0.16, 1, 0.3, 1),
        }),
      }}
    >
      {lines.map((line) => (
        <div key={line}>
          {words
            .filter((w) => w.line === line)
            .map((w, i) => {
              const active = ms >= w.startMs && ms < w.endMs;
              const spoken = ms >= w.endMs;
              return (
                <span
                  key={`${line}-${i}`}
                  style={{
                    display: "inline-block",
                    marginInline: 8,
                    color: active ? accent : "#ffffff",
                    opacity: spoken || active ? 1 : 0.55,
                    scale: active ? 1.12 : 1,
                  }}
                >
                  {w.text}
                </span>
              );
            })}
        </div>
      ))}
    </div>
  );
};
