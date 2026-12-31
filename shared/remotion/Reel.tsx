import React from "react";
import {AbsoluteFill, Audio, Img, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";
import "@fontsource/fraunces/900.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/800.css";
import type {Cap, VideoData} from "./data";

const navy = "#101522", mint = "#44E3B3", cream = "#F5F0E6", amber = "#FFC36C", red = "#e5533d";
const paper: React.CSSProperties = {
  background: cream, color: navy, borderRadius: 14,
  boxShadow: "0 14px 0 -6px rgba(0,0,0,.25), 0 18px 34px rgba(0,0,0,.4)",
};
const grain = "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence baseFrequency='.8' numOctaves='3'/></filter><rect width='300' height='300' filter='url(%23n)' opacity='.10'/></svg>\")";

/** 3-7 words per card, split on speaker change and sentence end. */
export const group = (caps: Cap[]) => {
  const out: Cap[][] = [];
  let cur: Cap[] = [];
  caps.forEach((c, i) => {
    cur.push(c);
    const next = caps[i + 1];
    const sentence = /[.?!…]$/.test(c.w);
    const clause = /[,:]$/.test(c.w);
    const left = caps.slice(i + 1).findIndex((x) => /[.?!…]$/.test(x.w) || x.turn !== c.turn) + 1;
    if (!next || next.turn !== c.turn || (sentence && cur.length >= 3) || cur.length >= 6 ||
        (clause && cur.length >= 3) || (cur.length >= 4 && left > 2 && cur.join("").length > 22)) {
      out.push(cur);
      cur = [];
    }
  });
  return out;
};

const Captions: React.FC<{data: VideoData; t: number}> = ({data, t}) => {
  const groups = group(data.caps);
  let i = -1;
  groups.forEach((g, k) => { if (t >= g[0].s - 0.05) i = k; });
  const g = groups[i];
  if (!g || t > g[g.length - 1].e + 0.45) return null;
  const meera = g[0].who === "Meera";
  const pop = Math.min(1, (t - g[0].s + 0.05) / 0.12);
  return (
    <div style={{position: "absolute", top: g[0].y ?? 1415, left: 70, right: 130, display: "flex", justifyContent: "center"}}>
      <div style={{...paper, padding: "30px 30px 22px", transform: `scale(${0.92 + 0.08 * pop}) rotate(${i % 2 ? 0.7 : -0.7}deg)`, position: "relative", maxWidth: 860}}>
        <div style={{position: "absolute", top: -24, left: meera ? 26 : undefined, right: meera ? undefined : 26, background: meera ? mint : amber, color: navy, font: "800 26px Inter", padding: "6px 18px", borderRadius: 8, letterSpacing: 1}}>
          {g[0].who.toUpperCase()}
        </div>
        <div style={{font: "800 52px/1.28 Inter", textAlign: "center"}}>
          {g.map((c, k) => {
            const key = data.keywords.test(c.w);
            const now = t >= c.s - 0.03 && t < (g[k + 1]?.s ?? c.e + 0.3);
            return (
              <React.Fragment key={k}>
                <span style={{background: now ? (meera ? mint : amber) : "transparent", color: key && !now ? "#0b7a5a" : navy, borderRadius: 8, padding: "0 4px", textDecoration: key ? `underline 7px ${amber}` : "none", textUnderlineOffset: 8}}>{c.w}</span>{" "}
              </React.Fragment>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export const Reel: React.FC<{data: VideoData}> = ({data}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const still = Math.min(Math.floor(frame / 2), data.stills - 1);
  return (
    <AbsoluteFill style={{background: navy}}>
      <Img style={{width: "100%", height: "100%"}} src={staticFile(`frames/v${data.n}/f${String(still).padStart(4, "0")}.png`)} />
      <AbsoluteFill style={{backgroundImage: grain, mixBlendMode: "multiply"}} />
      {data.overlays.filter((o) => t >= o.from && t < o.to).map((o, i) => {
        const s = spring({frame: frame - Math.round(o.from * fps), fps, config: {damping: 13, mass: 0.6}});
        const common: React.CSSProperties = {position: "absolute", left: 60, right: 60, top: o.y, display: "flex", justifyContent: "center", transform: `translateY(${(1 - s) * -40}px) scale(${0.85 + 0.15 * s})`, opacity: Math.min(1, s * 2)};
        if (o.kind === "big") return (
          <div key={o.text} style={common}>
            <div style={{...paper, padding: "22px 44px 26px", textAlign: "center", transform: "rotate(-1.2deg)"}}>
              <div style={{font: "900 108px Fraunces", color: navy, lineHeight: 1.05}}>{o.text}</div>
              {o.sub && <div style={{font: "800 30px Inter", color: "#9a3b2a", marginTop: 8}}>{o.sub}</div>}
            </div>
          </div>
        );
        const warn = o.kind === "warn";
        return (
          <div key={o.text} style={common}>
            <div style={{...paper, background: warn ? red : o.kind === "note" ? "rgba(16,21,34,.82)" : cream, color: warn ? "#fff" : o.kind === "note" ? cream : navy, font: `${o.kind === "note" ? 600 : 800} ${o.kind === "note" ? 26 : 34}px/1.35 Inter`, padding: o.kind === "note" ? "10px 20px" : "18px 28px", textAlign: "center", maxWidth: 900}}>
              {o.text}
              {o.sub && <div style={{font: "600 27px Inter", marginTop: 4}}>{o.sub}</div>}
            </div>
          </div>
        );
      })}
      <Captions data={data} t={t} />
      <div style={{position: "absolute", top: 70, right: 46, font: "800 26px Inter", color: cream, opacity: 0.6}}>@sysupdate</div>
      <Audio src={staticFile(`audio/v${data.n}.mix.wav`)} />
    </AbsoluteFill>
  );
};

export const Cover: React.FC<{data: VideoData}> = ({data}) => (
  <AbsoluteFill style={{background: navy}}>
    <Img style={{width: "100%", height: "100%"}} src={staticFile(`covers/v${data.n}.png`)} />
    <AbsoluteFill style={{backgroundImage: grain, mixBlendMode: "multiply"}} />
    <div style={{position: "absolute", top: 1290, left: 60, right: 60, ...paper, padding: "40px 30px 46px", transform: "rotate(-1.5deg)", textAlign: "center"}}>
      {data.cover.lines.map((l, i) => (
        <div key={l} style={{font: `900 ${data.cover.size}px/1.08 Fraunces`, color: i === data.cover.hot ? "#c2402c" : navy}}>{l}</div>
      ))}
    </div>
    <div style={{position: "absolute", top: 1250, left: 0, right: 0, display: "flex", justifyContent: "center"}}>
      <div style={{background: mint, color: navy, font: "800 34px Inter", padding: "12px 26px", borderRadius: 10}}>{data.cover.tag}</div>
    </div>
  </AbsoluteFill>
);
