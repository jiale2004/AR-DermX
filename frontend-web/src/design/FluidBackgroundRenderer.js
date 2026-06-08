/**
 * Full-screen WebGL fluid field: dual-tone Perlin FBM with slow vortex warp.
 * Colors: sage #9AB17A, cream #E4DFB5. Default motion speed: 0.6.
 */
export class FluidBackgroundRenderer {
  static DEEP_BLUE = [154 / 255, 177 / 255, 122 / 255];
  static MINT_GREEN = [228 / 255, 223 / 255, 181 / 255];
  static DEFAULT_SPEED = 0.6;

  #canvas = null;
  #gl = null;
  #program = null;
  #uniforms = {};
  #animationFrame = 0;
  #startTime = 0;
  #speed = FluidBackgroundRenderer.DEFAULT_SPEED;
  #reducedMotion = false;
  #resizeObserver = null;

  constructor(canvas, options = {}) {
    this.#canvas = canvas;
    this.#speed = options.speed ?? FluidBackgroundRenderer.DEFAULT_SPEED;
    this.#reducedMotion =
      options.reducedMotion ??
      window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  }

  start() {
    if (this.#program) {
      return;
    }

    const gl =
      this.#canvas.getContext("webgl2", {
        alpha: false,
        antialias: false,
        depth: false,
        stencil: false,
        powerPreference: "low-power",
      }) ||
      this.#canvas.getContext("webgl", {
        alpha: false,
        antialias: false,
        depth: false,
        stencil: false,
        powerPreference: "low-power",
      });

    if (!gl || gl.isContextLost()) {
      return;
    }

    this.#gl = gl;
    this.#program = this.#createProgram(gl);
    if (!this.#program) {
      return;
    }

    this.#uniforms = {
      uTime: gl.getUniformLocation(this.#program, "uTime"),
      uResolution: gl.getUniformLocation(this.#program, "uResolution"),
      uSpeed: gl.getUniformLocation(this.#program, "uSpeed"),
      uDeepBlue: gl.getUniformLocation(this.#program, "uDeepBlue"),
      uMint: gl.getUniformLocation(this.#program, "uMint"),
    };

    this.#setupGeometry(gl);
    this.#resize();
    this.#resizeObserver = new ResizeObserver(() => this.#resize());
    this.#resizeObserver.observe(this.#canvas);
    this.#startTime = performance.now();
    this.#tick();
  }

  stop() {
    if (this.#animationFrame) {
      cancelAnimationFrame(this.#animationFrame);
      this.#animationFrame = 0;
    }
    this.#resizeObserver?.disconnect();
    this.#resizeObserver = null;
    // Do not call WEBGL_lose_context here: React StrictMode remounts the
    // canvas in dev, and a lost context cannot be recreated on the same element.
    this.#gl = null;
    this.#program = null;
  }

  setSpeed(speed) {
    this.#speed = speed;
  }

  #resize() {
    if (!this.#canvas || !this.#gl) {
      return;
    }

    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.floor(this.#canvas.clientWidth * dpr);
    const height = Math.floor(this.#canvas.clientHeight * dpr);

    if (width < 1 || height < 1) {
      return;
    }

    if (this.#canvas.width !== width || this.#canvas.height !== height) {
      this.#canvas.width = width;
      this.#canvas.height = height;
      this.#gl.viewport(0, 0, width, height);
    }
  }

  #tick = () => {
    this.#animationFrame = requestAnimationFrame(this.#tick);
    this.#draw();
  };

  #draw() {
    const gl = this.#gl;
    if (!gl || !this.#program) {
      return;
    }

    const elapsed = (performance.now() - this.#startTime) * 0.001;
    const time = this.#reducedMotion ? 0 : elapsed;

    gl.useProgram(this.#program);
    gl.uniform1f(this.#uniforms.uTime, time);
    gl.uniform1f(this.#uniforms.uSpeed, this.#speed);
    gl.uniform2f(
      this.#uniforms.uResolution,
      this.#canvas.width,
      this.#canvas.height,
    );
    gl.uniform3fv(this.#uniforms.uDeepBlue, FluidBackgroundRenderer.DEEP_BLUE);
    gl.uniform3fv(this.#uniforms.uMint, FluidBackgroundRenderer.MINT_GREEN);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
  }

  #setupGeometry(gl) {
    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]),
      gl.STATIC_DRAW,
    );
    const position = gl.getAttribLocation(this.#program, "aPosition");
    gl.enableVertexAttribArray(position);
    gl.vertexAttribPointer(position, 2, gl.FLOAT, false, 0, 0);
  }

  #createProgram(gl) {
    const vertexSource = `
      attribute vec2 aPosition;
      void main() {
        gl_Position = vec4(aPosition, 0.0, 1.0);
      }
    `;

    const fragmentSource = `
      precision highp float;

      uniform float uTime;
      uniform float uSpeed;
      uniform vec2 uResolution;
      uniform vec3 uDeepBlue;
      uniform vec3 uMint;

      vec3 permute(vec3 x) {
        return mod(((x * 34.0) + 1.0) * x, 289.0);
      }

      float snoise(vec2 v) {
        const vec4 C = vec4(
          0.211324865405187,
          0.366025403784439,
          -0.577350269189626,
          0.024390243902439
        );
        vec2 i = floor(v + dot(v, C.yy));
        vec2 x0 = v - i + dot(i, C.xx);
        vec2 i1 = (x0.x > x0.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
        vec4 x12 = x0.xyxy + C.xxzz;
        x12.xy -= i1;
        i = mod(i, 289.0);
        vec3 p = permute(
          permute(i.y + vec3(0.0, i1.y, 1.0)) + i.x + vec3(0.0, i1.x, 1.0)
        );
        vec3 m = max(
          0.5 - vec3(
            dot(x0, x0),
            dot(x12.xy, x12.xy),
            dot(x12.zw, x12.zw)
          ),
          0.0
        );
        m = m * m;
        m = m * m;
        vec3 x = 2.0 * fract(p * C.www) - 1.0;
        vec3 h = abs(x) - 0.5;
        vec3 ox = floor(x + 0.5);
        vec3 a0 = x - ox;
        m *= 1.79284291400159 - 0.85373472095314 * (a0 * a0 + h * h);
        vec3 g;
        g.x = a0.x * x0.x + h.x * x0.y;
        g.yz = a0.yz * x12.xz + h.yz * x12.yw;
        return 130.0 * dot(m, g);
      }

      float fbm(vec2 p) {
        float value = 0.0;
        float amplitude = 0.5;
        mat2 rot = mat2(0.8, 0.6, -0.6, 0.8);
        for (int i = 0; i < 5; i++) {
          value += amplitude * snoise(p);
          p = rot * p * 2.02 + vec2(17.3, 9.1);
          amplitude *= 0.5;
        }
        return value;
      }

      void main() {
        vec2 uv = gl_FragCoord.xy / uResolution;
        vec2 centered = (uv - 0.5) * vec2(uResolution.x / uResolution.y, 1.0);

        float swirl = uTime * uSpeed * 0.18;
        float c = cos(swirl);
        float s = sin(swirl);
        vec2 spun = mat2(c, -s, s, c) * centered;
        float radius = length(spun);

        vec2 flow = spun;
        flow += vec2(
          fbm(spun * 1.35 + vec2(uTime * uSpeed * 0.07, 0.0)),
          fbm(spun * 1.35 + vec2(4.2, uTime * uSpeed * 0.09))
        ) * 0.42;

        float dunes = fbm(flow * 1.55 + vec2(uTime * uSpeed * 0.05, -uTime * uSpeed * 0.04));
        dunes = dunes * 0.5 + 0.5;

        float chroma = smoothstep(0.22, 0.78, dunes);
        chroma += 0.08 * sin(radius * 6.0 - uTime * uSpeed * 0.35);
        chroma = clamp(chroma, 0.0, 1.0);

        vec3 color = mix(uDeepBlue, uMint, chroma);
        color *= 1.0 - 0.12 * radius;
        color = pow(color, vec3(0.96));

        gl_FragColor = vec4(color, 1.0);
      }
    `;

    const vertexShader = this.#compileShader(gl, gl.VERTEX_SHADER, vertexSource);
    const fragmentShader = this.#compileShader(
      gl,
      gl.FRAGMENT_SHADER,
      fragmentSource,
    );

    if (!vertexShader || !fragmentShader) {
      return null;
    }

    const program = gl.createProgram();
    gl.attachShader(program, vertexShader);
    gl.attachShader(program, fragmentShader);
    gl.linkProgram(program);

    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      return null;
    }

    return program;
  }

  #compileShader(gl, type, source) {
    const shader = gl.createShader(type);
    if (!shader) {
      return null;
    }
    gl.shaderSource(shader, source);
    gl.compileShader(shader);

    if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
      gl.deleteShader(shader);
      return null;
    }

    return shader;
  }
}
