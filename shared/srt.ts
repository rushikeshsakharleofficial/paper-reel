import {writeFileSync} from "node:fs";
import {videos} from "./remotion/data";
import {group} from "./remotion/Reel";

const stamp = (s: number) => new Date(Math.round(s * 1000)).toISOString().slice(11, 23).replace(".", ",");
const [n, out] = process.argv.slice(2);
const g = group(videos.find((v) => v.n === Number(n))!.caps);
writeFileSync(out, g.map((c, i) => {
  const end = Math.min(c[c.length - 1].e + 0.3, g[i + 1]?.[0].s ?? Infinity);
  return `${i + 1}\n${stamp(c[0].s)} --> ${stamp(end)}\n${c.map((x) => x.w).join(" ")}\n`;
}).join("\n"));
