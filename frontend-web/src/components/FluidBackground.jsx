import { useEffect, useRef } from "react";

import { FluidBackgroundRenderer } from "../design/FluidBackgroundRenderer.js";

export default function FluidBackground({
  speed = FluidBackgroundRenderer.DEFAULT_SPEED,
}) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) {
      return undefined;
    }

    const renderer = new FluidBackgroundRenderer(canvas, { speed });
    renderer.start();

    return () => {
      renderer.stop();
    };
  }, [speed]);

  return (
    <canvas
      ref={canvasRef}
      className="fluid-background-canvas"
      aria-hidden="true"
    />
  );
}
