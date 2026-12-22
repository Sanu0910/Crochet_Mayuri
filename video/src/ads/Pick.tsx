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
import { noise2D } from "@remotion/noise";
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
  WebsitePill,
} from "./common";
import { EASE_IN, beatPulse, beatIndex, lerp, localBeats } from "./fx";
import {
  Hook,
  LongThread,
  PopWords,
  Sparkles,
  YarnDust,
  drift,
  iris,
} from "./Reel";

/**
 * "Pick one" reel (tools/daily_reel.py and the weekly gift ad): an
 * interactive format built for comments. A hook, then 3-4 pieces one by one,
 * each with a big number, then all of them side by side while a pointer taps
 * through them on the beat, then "Comment 1, 2 or 3". The caption lists the
 * pieces as "1️⃣ Name", so tools/comment_replies.py DMs the link for the
 * number someone comments.
 */

const Num: React.FC<{
  n: number;
  size: number;
  at?: number;
  kick?: number;
}> = ({ n, size, at = 0, kick = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({
    frame: frame - at,
    fps,
    config: { damping: 9, stiffness: 170 },
  });
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: "50%",
        background: BRAND.red,
        border: `${Math.round(size * 0.07)}px solid ${BRAND.white}`,
        color: BRAND.white,
        fontFamily: SANS,
        fontWeight: 800,
        fontSize: size * 0.56,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: `0 ${14 + kick * 10}px ${36 + kick * 20}px rgba(200,86,74,0.45)`,
        transform: `scale(${s * (1 + kick * 0.12)}) rotate(${(1 - s) * -90}deg)`,
      }}
    >
      {n}
    </div>
  );
};

/** Little progress row at the top: where we are in the line-up. */
const Dots: React.FC<{ count: number; active: number }> = ({
  count,
  active,
}) => (
  <div style={{ display: "flex", gap: 18, justifyContent: "center" }}>
    {Array.from({ length: count }, (_, i) => (
      <div
        key={i}
        style={{
          width: i === active ? 74 : 22,
          height: 22,
          borderRadius: 999,
          background: i <= active ? BRAND.red : "rgba(29,29,31,0.18)",
        }}
      />
    ))}
  </div>
);

const Option: React.FC<{
  s: AdScene;
  p: AdProduct;
  index: number;
  count: number;
  beats: readonly number[];
}> = ({ s, p, index, count, beats }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const side = index % 2 ? -1 : 1;
  const land = spring({ frame, fps, config: { damping: 14, stiffness: 120 } });
  const out = lerp(frame, [s.duration - 6, s.duration], [0, 1], EASE_IN);
  const float = drift(`opt${index}`, frame, 14, 0.02);
  const kick = beatPulse(frame, beats, 9);
  const tilt =
    noise2D(`tilt${index}`, frame * 0.02, 0) * 3 + (1 - land) * 14 * side;
  const x = (1 - land) * 1100 * side - out * 1100 * side + float.x;
  return (
    <AbsoluteFill>
      <Backdrop src={p.image} tintOpacity={0.5} />
      <YarnDust beats={beats} count={8} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 120 }}>
        <Dots count={count} active={index} />
      </AbsoluteFill>
      <AbsoluteFill>
        <Trail layers={4} lagInFrames={0.6} trailOpacity={0.3}>
          <AbsoluteFill
            style={{
              alignItems: "center",
              justifyContent: "center",
              paddingBottom: 130,
            }}
          >
            <div
              style={{
                position: "relative",
                width: 820,
                height: 1025,
                transform: `translate(${x}px, ${float.y}px) rotate(${tilt}deg) scale(${1 + kick * 0.025})`,
              }}
            >
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  borderRadius: 44,
                  overflow: "hidden",
                  border: `10px solid ${BRAND.white}`,
                  boxShadow: "0 40px 90px rgba(60,30,20,0.35)",
                }}
              >
                <Photo src={p.image} zoom={1.02 + frame * 0.0012} />
                <LightSweep at={10} />
              </div>
              <div style={{ position: "absolute", left: -46, top: -46 }}>
                <Num n={index + 1} size={190} at={4} kick={kick} />
              </div>
            </div>
          </AbsoluteFill>
        </Trail>
      </AbsoluteFill>
      <Sparkles at={8} cx={W / 2 - 330} cy={300} n={8} />
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: 150,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 700,
            padding: "0 60px",
            lineHeight: 1.02,
          }}
        >
          <PopWords text={p.name} start={6} size={76} stagger={3} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** All pieces side by side; a pointer taps through them on the beat. */
const Lineup: React.FC<{
  s: AdScene;
  plan: AdPlan;
  beats: readonly number[];
}> = ({ s, plan, beats }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const n = plan.products.length;
  const cols = n === 4 ? 2 : n;
  const cw = n === 4 ? 430 : 316;
  const ch = Math.round(cw * 1.25);
  const gap = n === 4 ? 40 : 26;
  // the pointer starts tapping once every card has landed
  const settled = 10 + n * 4;
  const step = beatIndex(
    frame,
    beats.filter((b) => b >= settled),
  );
  const active = frame < settled || step < 0 ? -1 : step % n;
  const kick = beatPulse(frame, beats, 10);
  const pos = (i: number) => ({
    x: (W - (cols * cw + (cols - 1) * gap)) / 2 + (i % cols) * (cw + gap),
    y: (n === 4 ? 470 : 760) + Math.floor(i / cols) * (ch + gap),
  });
  const target = pos(Math.max(0, active));
  return (
    <AbsoluteFill
      style={{ clipPath: iris(frame, 10), backgroundColor: BRAND.cream }}
    >
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 40%, #fffaf6 0%, ${BRAND.cream} 70%, ${BRAND.creamDeep} 100%)`,
        }}
      />
      <YarnDust beats={beats} count={10} />
      <AbsoluteFill
        style={{
          alignItems: "center",
          paddingTop: n === 4 ? 170 : 420,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 700,
            lineHeight: 1.02,
            padding: "0 60px",
          }}
        >
          <PopWords text={s.text[0] ?? ""} start={2} size={104} stagger={4} />
        </div>
      </AbsoluteFill>
      {plan.products.map((p, i) => {
        const { x, y } = pos(i);
        const pop = spring({
          frame: frame - 4 - i * 4,
          fps,
          config: { damping: 11, stiffness: 140 },
        });
        const on = i === active;
        return (
          <div
            key={p.id}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: cw,
              height: ch,
              transform: `scale(${pop * (on ? 1.06 + kick * 0.03 : 0.96)}) rotate(${(i - (n - 1) / 2) * 2}deg)`,
              opacity: Math.min(1, pop * 1.5) * (active < 0 || on ? 1 : 0.72),
            }}
          >
            <div
              style={{
                position: "absolute",
                inset: 0,
                borderRadius: 30,
                overflow: "hidden",
                border: `${on ? 10 : 7}px solid ${on ? BRAND.red : BRAND.white}`,
                boxShadow: on
                  ? "0 30px 70px rgba(200,86,74,0.4)"
                  : "0 20px 50px rgba(60,30,20,0.25)",
              }}
            >
              <Photo src={p.image} focus={p.focus[0]} />
            </div>
            <div style={{ position: "absolute", left: -26, top: -26 }}>
              <Num
                n={i + 1}
                size={n === 4 ? 112 : 104}
                at={6 + i * 4}
                kick={on ? kick : 0}
              />
            </div>
          </div>
        );
      })}
      {active >= 0 ? (
        <div
          style={{
            position: "absolute",
            left: target.x + cw * 0.58,
            top: target.y + ch * 0.62,
            fontSize: 120,
            transform: `scale(${1 - kick * 0.18}) rotate(-12deg)`,
            filter: "drop-shadow(0 10px 18px rgba(0,0,0,0.25))",
          }}
        >
          👆
        </div>
      ) : null}
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: n === 4 ? 150 : 520,
          textAlign: "center",
        }}
      >
        <div
          style={{
            fontFamily: SANS,
            fontWeight: 700,
            fontSize: 54,
            color: BRAND.white,
            background: BRAND.ink,
            padding: "22px 46px",
            borderRadius: 999,
            transform: `scale(${lerp(frame, [12, 22], [0.6, 1]) * (1 + kick * 0.04)})`,
            opacity: lerp(frame, [12, 20], [0, 1]),
          }}
        >
          {s.text[1]}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const PickCta: React.FC<{
  s: AdScene;
  plan: AdPlan;
  beats: readonly number[];
}> = ({ s, plan, beats }) => {
  const frame = useCurrentFrame();
  const kick = beatPulse(frame, beats, 9);
  const n = plan.products.length;
  return (
    <AbsoluteFill
      style={{ clipPath: iris(frame, 12, 50, 40), backgroundColor: BRAND.red }}
    >
      <AbsoluteFill
        style={{
          background: `radial-gradient(circle at 50% 38%, ${BRAND.rose} 0%, ${BRAND.red} 64%)`,
        }}
      />
      <YarnDust beats={beats} count={12} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 230, gap: 60 }}>
        <Logo
          kind="short"
          tone="mono-white"
          width={300}
          style={{ opacity: lerp(frame, [0, 10], [0, 1]) }}
        />
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 700,
            textAlign: "center",
            lineHeight: 1.04,
            padding: "0 60px",
          }}
        >
          <PopWords
            text={s.text[0] ?? ""}
            start={6}
            size={110}
            colour={() => BRAND.white}
            stagger={4}
          />
        </div>
        <div style={{ display: "flex", gap: 34 }}>
          {plan.products.map((p, i) => (
            <div
              key={p.id}
              style={{ position: "relative", width: 170, height: 170 }}
            >
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  borderRadius: "50%",
                  overflow: "hidden",
                  border: `7px solid ${BRAND.white}`,
                  transform: `scale(${lerp(frame, [14 + i * 3, 24 + i * 3], [0, 1])})`,
                }}
              >
                <Photo src={p.image} focus={p.focus[0]} zoom={1.3} />
              </div>
              <div style={{ position: "absolute", right: -18, bottom: -18 }}>
                <Num
                  n={i + 1}
                  size={n === 4 ? 70 : 78}
                  at={18 + i * 3}
                  kick={kick}
                />
              </div>
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          justifyContent: "flex-end",
          alignItems: "center",
          paddingBottom: 520,
          gap: 34,
        }}
      >
        <div
          style={{
            fontFamily: SANS,
            fontWeight: 600,
            fontSize: 44,
            color: BRAND.white,
            textAlign: "center",
            padding: "0 80px",
            opacity: lerp(frame, [22, 32], [0, 1]),
          }}
        >
          {s.text[1]}
        </div>
        <div style={{ opacity: lerp(frame, [26, 36], [0, 1]) }}>
          <WebsitePill
            website={plan.website}
            beats={beats}
            size={44}
            bg={BRAND.white}
            fg={BRAND.red}
          />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Pick: React.FC<AdPlan> = (plan) => {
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
            <Hook s={s} p={plan.products[s.product ?? 0]} beats={beatsFor(s)} />
          ) : s.kind === "option" ? (
            <Option
              s={s}
              p={plan.products[s.product ?? 0]}
              index={s.product ?? 0}
              count={plan.products.length}
              beats={beatsFor(s)}
            />
          ) : s.kind === "lineup" ? (
            <Lineup s={s} plan={plan} beats={beatsFor(s)} />
          ) : s.kind === "cta" ? (
            <PickCta s={s} plan={plan} beats={beatsFor(s)} />
          ) : null}
        </Sequence>
      ))}
      <LongThread total={plan.durationInFrames} />
      <Finish vignette={0.2} />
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
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" },
            )
          }
        />
      ) : null}
    </AbsoluteFill>
  );
};
