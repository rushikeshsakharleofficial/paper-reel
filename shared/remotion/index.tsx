import React from "react";
import {Composition, Still, registerRoot} from "remotion";
import {Cover, Reel} from "./Reel";
import {videos} from "./data";

registerRoot(() => (
  <>
    {videos.map((v) => (
      <React.Fragment key={v.n}>
        <Composition id={`reel${v.n}`} component={({n}: {n: number}) => <Reel data={videos.find((x) => x.n === n)!} />} durationInFrames={v.stills * 2} fps={30} width={1080} height={1920} defaultProps={{n: v.n}} />
        <Still id={`cover${v.n}`} component={({n}: {n: number}) => <Cover data={videos.find((x) => x.n === n)!} />} width={1080} height={1920} defaultProps={{n: v.n}} />
      </React.Fragment>
    ))}
  </>
));
