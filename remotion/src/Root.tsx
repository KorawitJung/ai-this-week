import { Composition } from "remotion";
import { NewsClip, clipDuration, FPS } from "./NewsClip";
import spec from "../../content/clips/2026-12-09-1.json";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="NewsClip-2026-12-09-1"
      component={NewsClip}
      durationInFrames={clipDuration(spec)}
      fps={FPS}
      width={1080}
      height={1920}
      defaultProps={{ spec }}
    />
  );
};
