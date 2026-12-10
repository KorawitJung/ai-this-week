import React from "react";
import {
  AbsoluteFill, Img, Sequence, interpolate, spring, staticFile,
  useCurrentFrame, useVideoConfig,
} from "remotion";

import { loadFont } from "@remotion/google-fonts/NotoSansThai";
loadFont("normal", { weights: ["700", "900"], subsets: ["thai", "latin"] });

// Same structure and timing as pipeline/make_clip.py: hook, 3 cards, beats, takeaway.
export const FPS = 30;
const SEC = { hook: 3, card: 3, beat: 3.3, close: 4 };
const LIME = "#c8f560", CREAM = "#f4f1e8", INK = "#111";
const FONT = '"Noto Sans Thai", "Leelawadee UI", sans-serif';

type Image = { kind: string; file: string; credit: string; label: string };
export type Spec = {
  id: string;
  story: { title_th: string };
  hook: string;
  cards: { head: string; text: string }[];
  beats: string[];
  takeaway: string;
  images: Image[];
};

const f = (s: number) => Math.round(s * FPS);
export const clipDuration = (s: Spec) =>
  f(SEC.hook) + f(SEC.card) * s.cards.length + f(SEC.beat) * s.beats.length + f(SEC.close);

const box: React.CSSProperties = {
  border: `6px solid ${INK}`, borderRadius: 26, boxShadow: `9px 9px 0 ${INK}`, background: "#fff",
};

// *word* becomes a lime highlight.
const Marked: React.FC<{ text: string }> = ({ text }) => (
  <>
    {text.split(/(\*[^*]+\*)/).map((part, i) =>
      part.startsWith("*") ? (
        <span key={i} style={{ background: LIME, padding: "0 12px", borderRadius: 10 }}>{part.slice(1, -1)}</span>
      ) : (
        <React.Fragment key={i}>{part}</React.Fragment>
      ),
    )}
  </>
);

const Chrome: React.FC<{ id: string }> = ({ id }) => {
  const tag: React.CSSProperties = {
    font: `900 27px/1 ${FONT}`, padding: "14px 20px", border: `4px solid ${INK}`, borderRadius: 14,
  };
  return (
    <>
      <div style={{ position: "absolute", top: 84, left: 80, right: 80, display: "flex", justifyContent: "space-between" }}>
        <span style={{ ...tag, background: LIME }}>ข่าว AI</span>
        <span style={{ ...tag, background: INK, color: CREAM }}>{id.slice(0, 10)}</span>
      </div>
      <div style={{
        position: "absolute", right: 80, bottom: 100, font: `900 30px/1 ${FONT}`,
        background: INK, color: LIME, padding: "14px 24px", borderRadius: 999,
      }}>AI สัปดาห์นี้</div>
    </>
  );
};

// One picture with its count, credit and fixed label; slow push-in for its whole time on screen.
const Picture: React.FC<{ spec: Spec; index: number; style: React.CSSProperties; length: number }> = ({ spec, index, style, length }) => {
  const frame = useCurrentFrame();
  const im = spec.images[index];
  const p = Math.min(1, frame / length);
  const small: React.CSSProperties = { position: "absolute", font: `900 22px/1.2 ${FONT}`, borderRadius: 10, padding: "8px 12px" };
  return (
    <div style={{ ...box, position: "absolute", overflow: "hidden", ...style }}>
      <Img
        src={staticFile(`${spec.id}/${im.file}`)}
        style={{
          width: "100%", height: "100%", objectFit: "cover",
          transform: `scale(${1.03 + 0.08 * p}) translateX(${(index % 2 ? -1 : 1) * 18 * p}px)`,
        }}
      />
      <span style={{ ...small, left: 14, top: 14, background: INK, color: "#fff" }}>{index + 1}/{spec.images.length}</span>
      <span style={{ ...small, right: 14, top: 14, background: "rgba(255,255,255,.92)", border: `3px solid ${INK}` }}>{im.credit}</span>
      <span style={{ ...small, left: 16, bottom: 16, background: im.kind === "gemini" ? "#ffd54a" : LIME, border: `4px solid ${INK}` }}>{im.label}</span>
    </div>
  );
};

const Pop: React.FC<{ children: React.ReactNode; delay?: number; style?: React.CSSProperties }> = ({ children, delay = 0, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: frame - delay, fps, config: { damping: 14 } });
  return <div style={{ ...style, opacity: s, transform: `translateY(${(1 - s) * 40}px)` }}>{children}</div>;
};

const Title: React.FC<{ text: string }> = ({ text }) => {
  const cut = text.indexOf(" ");
  return (
    <div style={{ position: "absolute", top: 180, left: 80, right: 80, font: `900 50px/1.25 ${FONT}` }}>
      <span style={{ background: LIME, border: `5px solid ${INK}`, borderRadius: 14, padding: "0 14px" }}>
        {cut > 0 ? text.slice(0, cut) : text}
      </span>{" "}
      {cut > 0 ? text.slice(cut + 1) : ""}
    </div>
  );
};

const Hook: React.FC<{ spec: Spec }> = ({ spec }) => (
  <AbsoluteFill>
    <Picture spec={spec} index={0} length={f(SEC.hook)} style={{ left: 80, right: 80, top: 200, height: 900 }} />
    <Pop delay={4} style={{ position: "absolute", left: 80, right: 80, top: 1160, font: `900 92px/1.22 ${FONT}` }}>
      <Marked text={spec.hook} />
    </Pop>
  </AbsoluteFill>
);

const Card: React.FC<{ spec: Spec; upTo: number }> = ({ spec, upTo }) => (
  <div style={{ position: "absolute", left: 80, right: 80, top: 1120, display: "flex", gap: 22 }}>
    {spec.cards.map((c, j) => (
      <div key={j} style={{ ...box, flex: 1, padding: "22px 20px", minHeight: 440, opacity: j <= upTo ? 1 : 0.18 }}>
        <div style={{ display: "inline-block", font: `900 30px/1.2 ${FONT}`, background: INK, color: LIME, padding: "8px 14px", borderRadius: 10, marginBottom: 16 }}>{c.head}</div>
        <div style={{ font: `900 36px/1.35 ${FONT}` }}><Marked text={c.text} /></div>
      </div>
    ))}
  </div>
);

const Beat: React.FC<{ text: string }> = ({ text }) => {
  const frame = useCurrentFrame();
  const y = interpolate(frame, [0, 6], [24, 0], { extrapolateRight: "clamp" });
  return (
    <div style={{
      ...box, position: "absolute", left: 80, right: 80, bottom: 200, minHeight: 220,
      padding: "30px 36px", display: "flex", alignItems: "center",
      font: `900 58px/1.35 ${FONT}`, transform: `translateY(${y}px)`,
    }}>
      <span><Marked text={text} /></span>
    </div>
  );
};

const Close: React.FC<{ spec: Spec }> = ({ spec }) => (
  <AbsoluteFill>
    <Pop style={{ ...box, position: "absolute", left: 80, right: 80, top: 460, padding: "56px 50px", font: `900 84px/1.3 ${FONT}` }}>
      <Marked text={spec.takeaway} />
    </Pop>
    <Pop delay={10} style={{ position: "absolute", left: 80, right: 80, top: 1140, font: `700 40px/1.5 ${FONT}`, color: "#333" }}>
      {spec.images.some((i) => i.kind === "gemini") ? 'ภาพที่มีป้าย "ภาพสร้างด้วย AI" ไม่ใช่ภาพเหตุการณ์จริง · ' : ""}
      ที่มาของข่าวและภาพอยู่ในแคปชัน
    </Pop>
  </AbsoluteFill>
);

export const NewsClip: React.FC<{ spec: Spec }> = ({ spec }) => {
  const frame = useCurrentFrame();
  const total = clipDuration(spec);
  const hook = f(SEC.hook), card = f(SEC.card), beat = f(SEC.beat);
  const cardsEnd = hook + card * spec.cards.length;
  const storyEnd = cardsEnd + beat * spec.beats.length;
  // Pictures 2..N run evenly through the cards and the story, one at a time.
  const rest = spec.images.length - 1;
  const slot = (storyEnd - hook) / rest;
  return (
    <AbsoluteFill style={{ background: CREAM, color: INK, fontFamily: FONT }}>
      <Sequence name="Hook" durationInFrames={hook}><Hook spec={spec} /></Sequence>

      <Sequence name="Title" from={hook} durationInFrames={storyEnd - hook}><Title text={spec.story.title_th} /></Sequence>
      {Array.from({ length: rest }, (_, n) => (
        <Sequence key={n} name={`Picture ${n + 2}`} from={Math.round(hook + n * slot)} durationInFrames={Math.round(slot)}>
          <Picture spec={spec} index={n + 1} length={Math.round(slot)}
            style={{ left: 80, right: 80, top: 400, height: frame < cardsEnd ? 680 : 900 }} />
        </Sequence>
      ))}
      {spec.cards.map((_, j) => (
        <Sequence key={j} name={`Card ${j + 1}`} from={hook + j * card} durationInFrames={card}>
          <Pop style={{ position: "absolute", inset: 0 }}><Card spec={spec} upTo={j} /></Pop>
        </Sequence>
      ))}
      {spec.beats.map((b, k) => (
        <Sequence key={k} name={`Beat ${k + 1}`} from={cardsEnd + k * beat} durationInFrames={beat}>
          <Beat text={b} />
        </Sequence>
      ))}

      <Sequence name="Takeaway" from={storyEnd}><Close spec={spec} /></Sequence>
      <Chrome id={spec.id} />
      <div style={{ position: "absolute", left: 0, bottom: 0, height: 14, background: INK, width: `${(frame / total) * 100}%` }} />
    </AbsoluteFill>
  );
};
