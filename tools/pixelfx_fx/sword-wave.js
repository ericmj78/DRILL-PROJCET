// The crescent shading and speed-line recipes are adapted from Sprite Fusion's open-source slash and energy effects
// (https://www.spritefusion.com/pixel-art-vfx/slash), MIT License, Copyright (c) 2026 Hugo Duprez.
import { fit, clamp, TAU, WHITE } from "../../core/index.js";
import { swing, smear, glowAlong } from "../melee/_lib.js";
import { beat, wake, spark } from "./_lib.js";

export const meta = {
  name: "Sword wave",
  desc: "A standing crescent of blade light flies flat out: a white-hot rim cooling to cyan inside, a shimmer on the edge, two afterimages, speed lines and sparks off both horns.",
  tags: ["projectile", "slash", "sword", "wave", "crescent", "directional", "loop"],
  size: [136, 76],
  origin: [100, 38],
  duration: 0.4,
  loop: true,
  fps: 30,
  bg: "sky",
  options: { palette: ["#0b1a3a", "#173f86", "#2a78c8", "#4fb4ee", "#9be3ff", "#dff7ff", "#ffffff"], radius: 30, width: 9, speed: 260, seed: 3 },
};

const HORN = 1.18;   // the crescent spans this many radians each side of straight ahead

// one crescent: a lens-shaped band on the right side of a circle, rim at x = dx
function crescent(p, C, R, W, dx, t, D, dim) {
  const s = swing({ cx: dx - R, cy: 0, R, sy: 1, rot: 0, a0: -HORN, dir: 1 }), span = 2 * HORN, n = C.length;
  smear(p, s, 0, span, W, (u, r, out) => {
    const v = u / span, w = W * Math.pow(Math.sin(Math.PI * v), 0.7);
    if (w < 0.45) return;
    const q = (R - r) / w;
    if (q < 0 || q > 1) return;
    // a shimmer runs along the edge and back: one step brighter where it passes
    const shine = Math.sin(TAU * (v * 1.4 - t / D)) > 0.55 ? 1 : 0;
    const ci = q < 0.2 ? dim : Math.round(q * (n - 2) * 0.8 + dim + 0.3 - shine);
    out.c = C[n - 1 - clamp(ci, 0, n - 1)];
    out.a = Math.min(1, Math.sin(Math.PI * v) / 0.25);   // only the horn tips dissolve
  });
  return s;
}

export function draw(p, t, o) {
  const C = fit(o.palette, 7), R = o.radius, W = o.width, V = o.speed, S = o.seed, D = meta.duration, left = -meta.origin[0] + 2;
  const breathe = 1 + 0.12 * Math.sin((TAU * t) / D);

  // speed lines peeling back off the crescent's body, cooling as they stretch
  beat(t, D, 10, S + 4, (r) => r.range(0.12, 0.24), (age, life, r) => {
    const k = age / life, y = r.range(-0.85, 0.85) * R * Math.sin(HORN), x0 = -4 - Math.abs(y) * 0.45 - age * r.range(200, 300), len = r.range(8, 20) * (0.5 + k);
    if (x0 - len < left) return;
    p.line(x0, y, x0 - len, y, k < 0.35 ? C[5] : k < 0.7 ? C[4] : C[3], (u) => (u < 0.6 ? 1 : (1 - u) / 0.4));
  });

  // two afterimages a beat behind: thin solid slivers in darker steps, no white rim
  crescent(p, C, R * 0.95, W * 0.3, -16, t, D, 3);
  crescent(p, C, R * 0.97, W * 0.45, -8, t, D, 2);
  // the blade light itself
  const s = crescent(p, C, R, W * breathe, 0, t, D, 0);

  // sparks shed off both horns, left behind in the air
  const SP = [WHITE, C[5], C[4], C[3]];
  beat(t, D, 14, S, (r) => r.range(0.12, 0.3), (age, life, r) => {
    const side = r.chance(0.5) ? -1 : 1, a = side * HORN * r.range(0.7, 1), x0 = Math.cos(a) * R - R, y0 = Math.sin(a) * R;
    const v = r.range(40, 120), [x, y, vx, vy] = wake(x0, y0, -v * 0.4, side * v, age, V * 0.5, 3, 40);
    if (x > left + 6 && Math.abs(y) < 36) spark(p, x, y, vx, vy, 1 - age / life, SP, 0.45, 0.014, 6);
  });

  // light: along the edge, a soft cold pool, a hot glint riding the shimmer
  glowAlong(p, s, R - W * 0.4, 0, 2 * HORN, 6 + W, C[3], 0.2, 0, 0.3);
  p.glow(-4, 0, 34, C[3], 0.3);
  const g = s.a0 + 2 * HORN * (0.5 + 0.45 * Math.sin((TAU * t) / D));
  p.glow(Math.cos(g) * R - R, Math.sin(g) * R, 6, C[6], 0.45);
}
