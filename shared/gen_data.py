"""Writes shared/remotion/data.ts for every film in films.json that has audio timings."""
import json, os, wave
F = json.load(open("films.json"))
done = [n for n in sorted(F, key=int) if os.path.exists(f"shared/audio/v{n}.caps.json")]
out = [f'import c{n} from "../audio/v{n}.caps.json";' for n in done]
out += ['export type Cap = {w: string; s: number; e: number; who: string; turn: number; y?: number};',
        'export type Overlay = {kind: "big" | "chip" | "note" | "warn"; text: string; sub?: string; from: number; to: number; y: number};',
        'export type VideoData = {n: number; caps: Cap[]; keywords: RegExp; overlays: Overlay[]; seconds: number; stills: number; cover: {lines: string[]; hot: number; size: number; tag: string}};',
        'export const videos: VideoData[] = [']
for n in done:
    w = wave.open(f"shared/audio/v{n}.wav")
    stills = round((w.getnframes() / w.getframerate() + .5) * 15)  # same length as the Blender render
    c = F[n]["cover"]
    cover = {"lines": c, "hot": len(c) - 1, "size": int(min(140, 1500 / max(map(len, c)))), "tag": F[n]["title"].upper()}
    words = "|".join(F[n].get("keywords", [])) or "(?!)"
    out.append(f"  {{n: {n}, caps: c{n}, stills: {stills}, seconds: {stills} / 15, keywords: /{words}/i, overlays: [], cover: {json.dumps(cover)}}},")
open("shared/remotion/data.ts", "w").write("\n".join(out + ["];", ""]))
