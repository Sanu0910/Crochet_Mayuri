import React from "react";
import {
  AbsoluteFill,
  Audio,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { noise2D, noise3D } from "@remotion/noise";
import { evolvePath } from "@remotion/paths";
import { makeStar } from "@remotion/shapes";
import { Trail } from "@remotion/motion-blur";
import type { AdPlan, AdProduct, AdScene } from "./types";
import {
  BRAND,
  Backdrop,
  Finish,
  LightSweep,
  Logo,
  Photo,
  SANS,
  SERIF,
  W,
  H,
  WebsitePill,
} from "./common";
import {
  EASE_IN,
  EASE_IN_OUT,
  EASE_OUT,
  beatPulse,
  lerp,
  localBeats,
} from "./fx";

/**
 * Daily reel, motion-first (tools/daily_reel.py). Same beat-snapped plan as the
 * Showcase ad, but nothing ever stands still:
 *  - everything floats on organic noise (@remotion/noise) and kicks on the beat
 *  - a yarn thread draws itself through the whole reel (@remotion/paths)
 *  - the product card flips in, in 3D, with a motion trail (@remotion/motion-blur)
 *  - sparkle stars burst on the drop (@remotion/shapes)
 *  - scenes change with an iris / diagonal wipe instead of plain cuts
 * Kept light for an 8 GB PC: no live blur on big photos, Trail only on the card.
 */

const SPARKLE = makeStar({ points: 4, innerRadius: 7, outerRadius: 26 });

/** Smooth wandering offset in px; each `seed` wanders on its own. */
export const drift = (seed: string, frame: number, amp: number, speed = 0.012) => ({
  x: noise2D(seed + "x", frame * speed, 0) * amp,
  y: noise2D(seed + "y", 0, frame * speed) * amp,
});

/** Iris (circle) reveal over the first `len` frames of a scene. */
export const iris = (frame: number, len = 12, cx = 50, cy = 50) => {
  const r = lerp(frame, [0, len], [0, 150], EASE_IN_OUT);
  return r >= 150 ? undefined : `circle(${r}% at ${cx}% ${cy}%)`;
};

/** Diagonal wipe reveal over the first `len` frames. */
const diag = (frame: number, len = 10) => {
  const t = lerp(frame, [0, len], [0, 1], EASE_OUT);
  if (t >= 1) return undefined;
  const a = -40 + t * 180;
  return `polygon(0% 0%, ${a}% 0%, ${a - 40}% 100%, 0% 100%)`;
};

/** Soft yarn-coloured dots drifting across the frame, pulsing with the music. */
export const YarnDust: React.FC<{ beats: readonly number[]; count?: number }> = ({
  beats,
  count = 14,
}) => {
  const frame = useCurrentFrame();
  const kick = beatPulse(frame, beats, 10);
  const colours = [
    BRAND.rose,
    BRAND.roseLight,
    BRAND.pollen,
    BRAND.red,
    BRAND.white,
  ];
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: count }, (_, i) => {
        const x = ((noise3D("dx", i, 0, frame * 0.004) + 1) / 2) * W;
        const y = ((noise3D("dy", i, frame * 0.004, 0) + 1) / 2) * H;
        const size = 10 + (i % 5) * 7;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: size,
              height: size,
              borderRadius: "50%",
              background: colours[i % colours.length],
              opacity: 0.35 + 0.25 * kick,
              transform: `scale(${1 + kick * 0.6})`,
              boxShadow: `0 0 ${size}px ${colours[i % colours.length]}`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

/** One long yarn thread that draws itself from start to end of the reel. */
export const LongThread: React.FC<{ total: number }> = ({ total }) => {
  const frame = useCurrentFrame();
  const d =
    "M -40 1650 C 200 1500, 120 1250, 380 1180 S 820 1320, 900 1050 S 640 640, 860 420 S 1140 260, 1120 60";
  const p = lerp(frame, [0, total * 0.92], [0, 1], (t) => t);
  const { strokeDasharray, strokeDashoffset } = evolvePath(p, d);
  const wob = noise2D("thread", frame * 0.02, 0) * 6;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg
        width={W}
        height={H}
        viewBox={`0 0 ${W} ${H}`}
        style={{ transform: `translateY(${wob}px)` }}
      >
        <path
          d={d}
          fill="none"
          stroke={BRAND.red}
          strokeOpacity={0.55}
          strokeWidth={7}
          strokeLinecap="round"
          strokeDasharray={strokeDasharray}
          strokeDashoffset={strokeDashoffset}
        />
      </svg>
    </AbsoluteFill>
  );
};

/** Four-point stars that burst outwards from a point on `at`. */
export const Sparkles: React.FC<{
  at: number;
  cx: number;
  cy: number;
  n?: number;
}> = ({ at, cx, cy, n = 9 }) => {
  const frame = useCurrentFrame();
  if (frame < at || frame > at + 34) return null;
  const t = lerp(frame, [at, at + 30], [0, 1], EASE_OUT);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }, (_, i) => {
        const ang = (i / n) * Math.PI * 2 + 0.4;
        const dist = 120 + (i % 3) * 90;
        const s = (1 - t) * (0.8 + (i % 3) * 0.35);
        return (
          <svg
            key={i}
            width={SPARKLE.width}
            height={SPARKLE.height}
            style={{
              position: "absolute",
              left: cx + Math.cos(ang) * dist * t - SPARKLE.width / 2,
              top: cy + Math.sin(ang) * dist * t - SPARKLE.height / 2,
              transform: `scale(${s}) rotate(${t * 120}deg)`,
            }}
          >
            <path d={SPARKLE.path} fill={i % 2 ? BRAND.pollen : BRAND.white} />
          </svg>
        );
      })}
    </AbsoluteFill>
  );
};

/** Big product-code chip that springs in. */
const CodeChip: React.FC<{ code?: string; at: number; size?: number }> = ({
  code,
  at,
  size = 46,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!code) return null;
  const s = spring({
    frame: frame - at,
    fps,
    config: { damping: 11, stiffness: 160 },
  });
  return (
    <div
      style={{
        display: "inline-block",
        padding: `${size * 0.22}px ${size * 0.6}px`,
        borderRadius: 999,
        background: BRAND.white,
        color: BRAND.red,
        border: `4px solid ${BRAND.red}`,
        fontFamily: "ui-monospace, Menlo, Consolas, monospace",
        fontWeight: 800,
        fontSize: size,
        letterSpacing: "0.05em",
        transform: `scale(${s})`,
        opacity: Math.min(1, s * 1.5),
        boxShadow: "0 18px 40px rgba(200,86,74,0.25)",
      }}
    >
      {code}
    </div>
  );
};

/** Words that spring in one by one with overshoot and a little spin. */
export const PopWords: React.FC<{
  text: string;
  start: number;
  size: number;
  colour?: (i: number) => string;
  stagger?: number;
}> = ({ text, start, size, colour = () => BRAND.ink, stagger = 5 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    // fontSize on the row, so the em-based gap is a real word space (was ~4 px).
    <div
      style={{
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        columnGap: "0.28em",
        rowGap: "0.04em",
        fontSize: size,
      }}
    >
      {text.split(" ").map((w, i) => {
        const s = spring({
          frame: frame - start - i * stagger,
          fps,
          config: { damping: 9, stiffness: 140 },
        });
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              fontSize: "1em",
              color: colour(i),
              transform: `translateY(${(1 - s) * 90}px) scale(${0.4 + 0.6 * s}) rotate(${(1 - s) * (i % 2 ? 14 : -14)}deg)`,
              opacity: Math.min(1, s * 1.6),
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

// ------------------------------------------------------------------ scenes
export const Hook: React.FC<{
  s: AdScene;
  p: AdProduct;
  beats: readonly number[];
}> = ({ s, p, beats }) => {
  const frame = useCurrentFrame();
  const zoom = 1.6 + frame * 0.006 + beatPulse(frame, beats, 8) * 0.05;
  const f = p.focus[0] ?? { x: 0.5, y: 0.5 };
  const out = lerp(frame, [s.duration - 6, s.duration], [1, 0], EASE_IN);
  const d = drift("hk", frame, 20);
  return (
    <AbsoluteFill style={{ opacity: out }}>
      <AbsoluteFill style={{ transform: `translate(${d.x}px, ${d.y}px)` }}>
        <Photo src={p.image} focus={f} zoom={zoom} />
      </AbsoluteFill>
      {/* deep lower shade: the photos are posters, their own "Shop Now" button must not show under the words */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(29,29,31,0.08) 22%, rgba(29,29,31,0.82) 52%, rgba(29,29,31,0.985) 70%)",
        }}
      />
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: 380,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 700,
            lineHeight: 1.04,
            padding: "0 70px",
            textShadow: "0 6px 30px rgba(0,0,0,0.35)",
          }}
        >
          <PopWords
            text={s.text[0] ?? ""}
            start={4}
            size={118}
            colour={() => BRAND.white}
          />
          <div style={{ fontStyle: "italic", marginTop: 14 }}>
            <PopWords
              text={s.text[1] ?? ""}
              start={14}
              size={104}
              colour={() => BRAND.roseLight}
            />
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Reveal: React.FC<{
  s: AdScene;
  p: AdProduct;
  beats: readonly number[];
}> = ({ s, p, beats }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const flip = spring({ frame, fps, config: { damping: 13, stiffness: 90 } });
  const float = drift("card", frame, 18, 0.02);
  const tiltX = noise2D("tx", frame * 0.015, 1) * 6;
  const tiltY = noise2D("ty", 1, frame * 0.015) * 8;
  const kick = beatPulse(frame, beats, 9);
  const exit = lerp(frame, [s.duration - 8, s.duration], [0, 1], EASE_IN);
  const dir = s.direction === "left" ? -1 : 1;
  return (
    <AbsoluteFill style={{ clipPath: iris(frame, 12, 50, 42) }}>
      <Backdrop src={p.image} tintOpacity={0.62} />
      <Trail layers={4} lagInFrames={0.35} trailOpacity={0.5}>
        <AbsoluteFill
          style={{ alignItems: "center", paddingTop: 200, perspective: 1600 }}
        >
          <div
            style={{
              width: 760,
              height: 950,
              borderRadius: 44,
              overflow: "hidden",
              position: "relative",
              boxShadow: `0 ${50 + kick * 20}px 110px rgba(60,25,20,0.35)`,
              transform: `translate(${float.x + exit * dir * 1300}px, ${float.y}px) rotateY(${(1 - flip) * 95 * dir + tiltY}deg) rotateX(${tiltX}deg) scale(${0.85 + 0.15 * flip + kick * 0.025})`,
              border: `10px solid ${BRAND.white}`,
            }}
          >
            <Photo src={p.image} />
            <LightSweep at={14} length={24} />
          </div>
        </AbsoluteFill>
      </Trail>
      <Sparkles at={8} cx={W / 2} cy={680} />
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: 230,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 700,
            color: BRAND.ink,
            padding: "0 60px",
            transform: `translateX(${exit * dir * -900}px)`,
          }}
        >
          <PopWords
            text={s.text[0] ?? p.name}
            start={12}
            size={84}
            stagger={4}
          />
          <div
            style={{
              fontFamily: SANS,
              fontWeight: 600,
              fontSize: 36,
              letterSpacing: "0.18em",
              textTransform: "uppercase",
              color: BRAND.red,
              marginTop: 16,
              opacity: lerp(frame, [22, 32], [0, 1]),
            }}
          >
            {s.text[1]}
          </div>
          <div style={{ marginTop: 22 }}>
            <CodeChip code={p.sku} at={26} size={46} />
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Detail: React.FC<{
  s: AdScene;
  p: AdProduct;
  beats: readonly number[];
}> = ({ s, p, beats }) => {
  const frame = useCurrentFrame();
  const f = p.focus[s.focus ?? 0] ?? p.focus[0] ?? { x: 0.5, y: 0.5 };
  const punch = beatPulse(frame, beats, 7);
  const zoom = 1.9 + frame * 0.008 + punch * 0.12;
  const d = drift("dt", frame, 26, 0.018);
  const label = lerp(frame, [8, 20], [1, 0], EASE_OUT);
  return (
    <AbsoluteFill
      style={{ clipPath: diag(frame, 10), backgroundColor: BRAND.cream }}
    >
      <AbsoluteFill
        style={{
          transform: `translate(${d.x}px, ${d.y}px) rotate(${noise2D("dr", frame * 0.01, 0) * 1.5}deg)`,
        }}
      >
        <Photo src={p.image} focus={f} zoom={zoom} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(0deg, rgba(29,29,31,0.985) 0%, rgba(29,29,31,0.97) 30%, rgba(29,29,31,0.75) 46%, rgba(29,29,31,0) 66%)",
        }}
      />
      <AbsoluteFill
        style={{ justifyContent: "flex-end", padding: "0 80px 300px" }}
      >
        <div style={{ transform: `translateX(${label * -700}px)` }}>
          <div
            style={{
              display: "inline-block",
              background: BRAND.red,
              color: BRAND.white,
              fontFamily: SANS,
              fontWeight: 800,
              fontSize: 46,
              letterSpacing: "0.12em",
              textTransform: "uppercase",
              padding: "12px 26px",
              borderRadius: 14,
              transform: `rotate(-2deg) scale(${1 + punch * 0.05})`,
            }}
          >
            {s.text[0]}
          </div>
          <div
            style={{
              fontFamily: SERIF,
              fontStyle: "italic",
              fontSize: 76,
              color: BRAND.white,
              marginTop: 22,
              textShadow: "0 6px 26px rgba(0,0,0,0.4)",
            }}
          >
            {s.text[1]}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Brand: React.FC<{ s: AdScene; beats: readonly number[] }> = ({
  s,
  beats,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: frame - 2,
    fps,
    config: { damping: 10, stiffness: 120 },
  });
  const roll = lerp(frame, [0, 28], [-260, W / 2 - 60], EASE_OUT);
  const kick = beatPulse(frame, beats, 9);
  const loop = "M 140 1480 C 300 1380, 420 1600, 540 1480 S 780 1380, 940 1480"; // well below the text
  const ev = evolvePath(lerp(frame, [6, 30], [0, 1]), loop);
  return (
    <AbsoluteFill
      style={{
        clipPath: iris(frame, 11, 50, 50),
        backgroundColor: BRAND.cream,
      }}
    >
      <YarnDust beats={beats} count={18} />
      <AbsoluteFill
        style={{
          alignItems: "center",
          justifyContent: "center",
          flexDirection: "column",
          gap: 40,
        }}
      >
        <div
          style={{
            transform: `scale(${pop * (1 + kick * 0.04)}) rotate(${(1 - pop) * -10}deg)`,
          }}
        >
          <Logo kind="full" tone="light" width={780} />
        </div>
        <div
          style={{
            fontFamily: SERIF,
            fontStyle: "italic",
            fontSize: 66,
            color: BRAND.inkSoft,
            textAlign: "center",
            opacity: lerp(frame, [12, 24], [0, 1]),
            transform: `translateY(${lerp(frame, [12, 26], [40, 0])}px)`,
          }}
        >
          {s.text[0]}
        </div>
        <div
          style={{
            fontFamily: SANS,
            fontWeight: 700,
            fontSize: 36,
            letterSpacing: "0.16em",
            textTransform: "uppercase",
            color: BRAND.red,
            opacity: lerp(frame, [20, 30], [0, 1]),
          }}
        >
          {s.text[1]}
        </div>
      </AbsoluteFill>
      <svg
        width={W}
        height={H}
        style={{ position: "absolute", inset: 0, pointerEvents: "none" }}
      >
        <path
          d={loop}
          fill="none"
          stroke={BRAND.red}
          strokeWidth={6}
          strokeLinecap="round"
          strokeDasharray={ev.strokeDasharray}
          strokeDashoffset={ev.strokeDashoffset}
        />
        <g transform={`translate(${roll}, 1480) rotate(${roll * 0.9})`}>
          <circle r={56} fill={BRAND.rose} />
          <path
            d="M -50 -18 Q 0 -60 50 -18 M -54 6 Q 0 -34 54 6 M -46 30 Q 0 -6 46 30"
            stroke={BRAND.white}
            strokeWidth={6}
            fill="none"
          />
        </g>
      </svg>
    </AbsoluteFill>
  );
};

const Cta: React.FC<{
  s: AdScene;
  p: AdProduct;
  plan: AdPlan;
  beats: readonly number[];
}> = ({ s, p, plan, beats }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const kick = beatPulse(frame, beats, 9);
  const badge = spring({ frame, fps, config: { damping: 12, stiffness: 110 } });
  const spin = frame * 0.6;
  return (
    <AbsoluteFill
      style={{ clipPath: iris(frame, 12, 50, 30), backgroundColor: BRAND.red }}
    >
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 32%, ${BRAND.rose} 0%, ${BRAND.red} 62%)`,
        }}
      />
      <YarnDust beats={beats} count={12} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 200 }}>
        <div
          style={{
            position: "relative",
            width: 470,
            height: 470,
            transform: `scale(${badge * (1 + kick * 0.04)})`,
          }}
        >
          <svg
            width={470}
            height={470}
            viewBox="0 0 470 470"
            style={{
              position: "absolute",
              inset: 0,
              transform: `rotate(${spin}deg)`,
            }}
          >
            <circle
              cx={235}
              cy={235}
              r={226}
              fill="none"
              stroke={BRAND.white}
              strokeWidth={5}
              strokeDasharray="14 18"
            />
          </svg>
          <div
            style={{
              position: "absolute",
              inset: 28,
              borderRadius: "50%",
              overflow: "hidden",
              border: `8px solid ${BRAND.white}`,
            }}
          >
            <Photo
              src={p.image}
              focus={p.focus[0]}
              zoom={1.25 + frame * 0.002}
            />
          </div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: 220,
          textAlign: "center",
          gap: 30,
        }}
      >
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 700,
            lineHeight: 1.05,
            padding: "0 60px",
          }}
        >
          <PopWords
            text={s.text[0] ?? ""}
            start={6}
            size={88}
            colour={(i) => (i % 2 ? BRAND.white : "#fff3ee")}
            stagger={4}
          />
        </div>
        <CodeChip code={p.sku} at={16} size={48} />
        <div style={{ opacity: lerp(frame, [18, 28], [0, 1]) }}>
          <WebsitePill
            website={plan.website}
            beats={beats}
            size={44}
            bg={BRAND.white}
            fg={BRAND.red}
          />
        </div>
        <div
          style={{
            fontFamily: SANS,
            fontWeight: 600,
            fontSize: 32,
            color: BRAND.white,
            opacity: lerp(frame, [26, 36], [0, 0.95]),
          }}
        >
          {s.text[2]}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ reel
export const Reel: React.FC<AdPlan> = (plan) => {
  const p = plan.products[0];
  const beatsFor = (s: AdScene) => localBeats(plan.beats, s.from, s.duration);
  return (
    <AbsoluteFill style={{ backgroundColor: BRAND.cream, overflow: "hidden" }}>
      {plan.scenes.map((s, i) => (
        <Sequence
          key={i}
          from={s.from}
          durationInFrames={s.duration}
          name={`${s.kind} ${i}`}
        >
          {s.kind === "hook" ? (
            <Hook s={s} p={p} beats={beatsFor(s)} />
          ) : s.kind === "reveal" ? (
            <Reveal s={s} p={p} beats={beatsFor(s)} />
          ) : s.kind === "detail" ? (
            <Detail s={s} p={p} beats={beatsFor(s)} />
          ) : s.kind === "brand" ? (
            <Brand s={s} beats={beatsFor(s)} />
          ) : s.kind === "cta" ? (
            <Cta s={s} p={p} plan={plan} beats={beatsFor(s)} />
          ) : null}
        </Sequence>
      ))}
      <LongThread total={plan.durationInFrames} />
      <Finish vignette={0.22} />
      {plan.music.src ? (
        <Audio
          src={staticFile(plan.music.src)}
          trimBefore={plan.music.trimBefore}
          volume={(f) =>
            plan.music.volume *
            interpolate(
              f,
              [0, 6, plan.durationInFrames - 36, plan.durationInFrames],
              [0, 1, 1, 0],
              {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              },
            )
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};
