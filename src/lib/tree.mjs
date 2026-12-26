// The tree of the home page, grown from the corpus. Every author is a leaf with
// a place in the crown, next to the others of the same school, and the wood
// grows from the trunk until it reaches them all (space colonisation, Runions
// et al. 2007), thick where many twigs meet. Roots grow the same way towards
// the precursors. Everything is computed at build time from a fixed seed: the
// same data always gives the same tree, and a new author simply adds a leaf.
import fs from 'node:fs';
import path from 'node:path';

const r1 = (n) => Math.round(n * 10) / 10;

/** Small seeded generator (mulberry32). */
function rng(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Day-theme pigments: the drawing keeps its colours in both themes, like a cut-out. */
let pigments;
export function pigment(token) {
  if (!pigments) {
    const { color } = JSON.parse(fs.readFileSync(path.join(process.cwd(), 'design/tokens.json'), 'utf8'));
    pigments = Object.fromEntries(color.tokens.map((t) => [t.name, t.value.light]));
  }
  let v = pigments[token];
  while (v?.startsWith('{')) v = pigments[v.slice(1, -1)];
  return v ?? '#3d5a2a';
}
function mix(hex, other, k) {
  const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const [a, b] = [p(hex), p(other)];
  return `#${a.map((v, i) => Math.round(v + (b[i] - v) * k).toString(16).padStart(2, '0')).join('')}`;
}

const TAU = Math.PI * 2;
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

/** Smooth path through points (Catmull-Rom), closed or open. */
function smooth(pts, closed = false) {
  const n = pts.length;
  const at = (i) => (closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))]);
  let d = `M${r1(pts[0][0])} ${r1(pts[0][1])}`;
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const [p0, p1, p2, p3] = [at(i - 1), at(i), at(i + 1), at(i + 2)];
    d += `C${r1(p1[0] + (p2[0] - p0[0]) / 6)} ${r1(p1[1] + (p2[1] - p0[1]) / 6)} ${r1(p2[0] - (p3[0] - p1[0]) / 6)} ${r1(p2[1] - (p3[1] - p1[1]) / 6)} ${r1(p2[0])} ${r1(p2[1])}`;
  }
  return closed ? `${d}Z` : d;
}

/** Points along a curve, one step apart: the main limbs, before the growth. `sway` makes them wander. */
function curve([a, b, c], rand, sway = 0, step = 9) {
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]) + Math.hypot(c[0] - b[0], c[1] - b[1]);
  const n = Math.max(2, Math.round(len / step));
  const nx = -(c[1] - a[1]) / Math.hypot(c[0] - a[0], c[1] - a[1]);
  const ny = (c[0] - a[0]) / Math.hypot(c[0] - a[0], c[1] - a[1]);
  const [p1, p2, f] = sway ? [rand() * TAU, rand() * TAU, 1.1 + rand() * 0.6] : [0, 0, 1];
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    const w = sway * Math.min(1, t * 3) * (Math.sin(p1 + t * TAU * f) + 0.4 * Math.sin(p2 + t * TAU * f * 2.6));
    return [0, 1].map((k) => (1 - t) ** 2 * a[k] + 2 * (1 - t) * t * b[k] + t * t * c[k] + (k ? ny : nx) * w);
  });
}

/**
 * Grows wood from `seeds` until every target is reached. `seeds` is a list of
 * chains of points: the first is the trunk, the others fork from the nearest
 * node already there, or stand alone when `apart` is set. Returns the nodes,
 * each with its parent, its children and its thickness.
 */
function grow(seeds, targets, { apart = false, step = 9, reach = 190, kill = 13, pull = () => [0, 0], habit = 0.55, rand, tipWidth = 1.5, power = 2.35 }) {
  const nodes = [];
  const add = (x, y, parent) => {
    const n = { x, y, parent, kids: [], i: nodes.length };
    parent?.kids.push(n);
    nodes.push(n);
    return n;
  };
  for (const chain of seeds) {
    const [x0, y0] = chain[0];
    let last = nodes.length && !apart ? nodes.reduce((a, b) => (Math.hypot(b.x - x0, b.y - y0) < Math.hypot(a.x - x0, a.y - y0) ? b : a)) : null;
    for (const [x, y] of last ? chain.slice(1) : chain) last = add(x, y, last);
  }
  const left = targets.map((t) => ({ ...t, node: null }));
  for (let round = 0; round < 900; round++) {
    const open = left.filter((t) => !t.node);
    if (!open.length) break;
    const pulls = new Map();
    for (const t of open) {
      let best = null;
      let bd = Infinity;
      for (const n of nodes) {
        const d = dist(n, t);
        if (d < bd) [bd, best] = [d, n];
      }
      if (bd <= kill) {
        t.node = best;
        continue;
      }
      if (bd > reach && round < 60) continue;
      const v = pulls.get(best) ?? { x: 0, y: 0 };
      v.x += (t.x - best.x) / bd;
      v.y += (t.y - best.y) / bd;
      pulls.set(best, v);
    }
    let grown = 0;
    for (const [n, v] of pulls) {
      const back = n.parent ? { x: n.x - n.parent.x, y: n.y - n.parent.y } : { x: 0, y: 0 };
      const bl = Math.hypot(back.x, back.y) || 1;
      const l = Math.hypot(v.x, v.y) || 1;
      // the pull of the light, the habit of the wood, and the hand that shakes
      let dx = v.x / l + (back.x / bl) * habit + pull(n)[0] + (rand() - 0.5) * 0.5;
      let dy = v.y / l + (back.y / bl) * habit + pull(n)[1] + (rand() - 0.5) * 0.5;
      const dl = Math.hypot(dx, dy) || 1;
      const x = n.x + (dx / dl) * step;
      const y = n.y + (dy / dl) * step;
      if (n.kids.some((k) => Math.hypot(k.x - x, k.y - y) < step * 0.35)) continue;
      add(x, y, n);
      grown++;
    }
    if (!grown && pulls.size) for (const t of open) if (!t.node) t.node = nodes.reduce((a, b) => (dist(b, t) < dist(a, t) ? b : a));
  }
  // Pipe model: the section of a limb is the sum of the sections it feeds.
  for (const n of [...nodes].reverse()) n.w = n.kids.length ? Math.pow(n.kids.reduce((a, k) => a + Math.pow(k.w, power), 0), 1 / power) : tipWidth;
  for (const t of left) t.node ??= nodes.at(-1);
  // Ease the kinks of the growth once for all, so that every fork still meets.
  for (let pass = 0; pass < 3; pass++) {
    const eased = nodes.map((n) => {
      if (!n.parent || !n.kids.length) return [n.x, n.y];
      const k = n.kids.reduce((a, b) => (b.w > a.w ? b : a));
      return [(n.parent.x + 2 * n.x + k.x) / 4, (n.parent.y + 2 * n.y + k.y) / 4];
    });
    nodes.forEach((n, i) => ([n.x, n.y] = eased[i]));
  }
  return { nodes, reached: left };
}

/** The wood as tapering outlines, one per run between a fork and a tip. */
function limbs(nodes, rand, widen = () => 1) {
  const out = [];
  const roots = nodes.filter((n) => !n.parent);
  const stack = roots.map((n) => [n]);
  while (stack.length) {
    const run = stack.pop();
    let n = run.at(-1);
    while (n.kids.length) {
      const kids = [...n.kids].sort((a, b) => b.w - a.w);
      for (const k of kids.slice(1)) stack.push([n, k]);
      n = kids[0];
      run.push(n);
    }
    if (run.length < 2) continue;
    const line = run.map((p) => ({ x: p.x, y: p.y, w: p.w }));
    // a twig leaves its branch at its own width, not at the width of the branch
    if (run[0].parent || run[0].kids.length > 1) line[0].w = Math.min(line[0].w, line[1].w * 1.2);
    const side = (s) =>
      line.map((p, i) => {
        const a = line[Math.max(0, i - 1)];
        const b = line[Math.min(line.length - 1, i + 1)];
        const l = Math.hypot(b.x - a.x, b.y - a.y) || 1;
        const w = (p.w * widen(p) * (0.93 + rand() * 0.14)) / 2;
        return [p.x - ((b.y - a.y) / l) * w * s, p.y + ((b.x - a.x) / l) * w * s];
      });
    out.push({ d: smooth([...side(1), ...side(-1).reverse()], true), w: line[0].w });
  }
  return out;
}

/** One painted leaf: blade, shaded half, midrib. */
function leaf(x, y, ang, len, base, rand) {
  const w = len * (0.3 + rand() * 0.1);
  const bend = (rand() - 0.5) * len * 0.34;
  const rot = (u, v) => [x + u * Math.cos(ang) - v * Math.sin(ang), y + u * Math.sin(ang) + v * Math.cos(ang)];
  const p = (u, v) => rot(u, v).map(r1).join(' ');
  const s = p(len * 0.12, 0);
  const tip = p(len, bend);
  const up = `C${p(len * 0.26, -w)} ${p(len * 0.66, -w * 0.92 + bend * 0.4)} ${tip}`;
  const down = `C${p(len * 0.7, w * 0.72 + bend * 0.6)} ${p(len * 0.3, w * 0.95)} ${s}`;
  const c = rot(len * 0.55, bend * 0.4);
  return {
    cx: r1(c[0]),
    cy: r1(c[1]),
    blade: `M${s}${up}${down}Z`,
    half: `M${s}${down.replace(/^C(\S+ \S+) (\S+ \S+) .*$/, (_, a, b) => `C${b} ${a} ${tip}`)}Q${p(len * 0.55, bend * 0.25)} ${s}Z`,
    rib: `M${p(-len * 0.02, 0)}Q${p(len * 0.5, bend * 0.2)} ${p(len * 0.84, bend * 0.76)}`,
    fill: mix(base, rand() > 0.5 ? '#f6ecd2' : '#e9d9a8', 0.18 + rand() * 0.34),
    shade: mix(base, '#2a2219', 0.04 + rand() * 0.14),
    line: mix(base, '#2a2219', 0.52),
  };
}

/** `n` points inside `inside`, as far from each other and from `taken` as chance allows. */
function scatter(n, sample, taken, rand, tries = 90) {
  const out = [];
  for (let i = 0; i < n; i++) {
    let best = null;
    let bd = -1;
    for (let k = 0; k < tries; k++) {
      const q = sample();
      let d = Infinity;
      for (const o of taken) d = Math.min(d, dist(o, q));
      for (const o of out) d = Math.min(d, dist(o, q) * 1.0);
      if (d > bd) [bd, best] = [d, q];
    }
    out.push(best);
    taken.push(best);
  }
  return out;
}

export const CROWN = { w: 1400, h: 820, x: 700 };
export const ROOTS = { w: 1400, h: 290, x: 700 };
/** Width of the trunk where it meets the ground, shared by the two drawings. */
const FOOT = 104;

export function growCrown(branches, grafts) {
  const rand = rng(1973);
  const { x: X, h: H } = CROWN;
  const heart = { x: X, y: H - 300 };
  // Outline of the crown: wide, a little uneven, lower on the sides.
  const hull = (a) => {
    const wob = 1 + 0.05 * Math.sin(a * 5 + 1) + 0.035 * Math.sin(a * 9 + 4);
    return { rx: 500 * wob, ry: (Math.sin(a) > 0 ? 400 : 120) * wob };
  };
  // Room in the crown follows the number of leaves of each school.
  const room = branches.map((b) => 2.4 + b.authors.length);
  const total = room.reduce((a, v) => a + v, 0);
  const from = Math.PI + 0.24;
  const span = Math.PI + 0.48;
  const taken = [];
  let acc = 0;
  const schools = branches.map((b, i) => {
    const a0 = from - (acc / total) * span;
    acc += room[i];
    const a1 = from - (acc / total) * span;
    const pad = (a0 - a1) * 0.1;
    const sample = () => {
      const a = a0 - pad - rand() * (a0 - a1 - 2 * pad);
      const { rx, ry } = hull(a);
      const r = Math.sqrt(0.07 + rand() * 0.93);
      return { x: heart.x + Math.cos(a) * rx * r, y: heart.y - Math.sin(a) * ry * r };
    };
    const spots = scatter(b.authors.length, sample, taken, rand);
    return { b, spots, mid: (a0 + a1) / 2 };
  });
  const targets = schools.flatMap((s, k) => s.spots.map((p) => ({ ...p, k })));

  // The habit of the tree: a trunk, and main limbs leaving it one after the
  // other, left and right, before the growth fills the crown.
  const top = H - 268;
  const trunkLine = curve([[X, H + 26], [X + 16, H - 130], [X - 8, top]]);
  const main = [
    [162, 176, 250],
    [20, 190, 262],
    [137, 214, 236],
    [46, 226, 240],
    [112, 250, 206],
    [71, 262, 214],
  ].map(([deg, up, len]) => {
    const a = (deg / 360) * TAU;
    const y = H - up;
    const end = [X + Math.cos(a) * len * 1.08, y - 26 - Math.sin(a) * len * 0.9];
    return curve([[X + 2, y], [X + Math.cos(a) * len * 0.36, y - 44 - Math.sin(a) * len * 0.18], end], rand, 9);
  });
  const crown = grow([trunkLine, ...main], targets, { rand, pull: () => [0, -0.06], reach: 200, tipWidth: 1.8, power: 2.05 });
  // Old wood is stouter than the twigs it feeds, and the foot widens.
  const base = crown.nodes[0].w;
  const stout = (w) => 1 + w / 14;
  const foot = FOOT / (base * stout(base));
  const wood = limbs(crown.nodes, rand, (p) => stout(p.w) * (1 + Math.max(0, foot - 1) * Math.pow(Math.max(0, 1 - (H + 10 - p.y) / 110), 2)));

  // Leaves sit at the end of their twig and look where it was going.
  const dress = (reached, authors, token) =>
    reached.map((t, i) => {
      const n = t.node;
      const back = n.parent?.parent ?? n.parent ?? n;
      const ang = Math.atan2(n.y - back.y, n.x - back.x) + (rand() - 0.5) * 0.9;
      return { author: authors[i], ...leaf(n.x, n.y, ang, 36 + rand() * 13, pigment(token), rand) };
    });
  const groups = schools.map((s, k) => {
    const leaves = dress(crown.reached.filter((t) => t.k === k), s.b.authors, s.b.token);
    const { rx, ry } = hull(s.mid);
    const c = Math.cos(s.mid);
    const side = Math.abs(c) < 0.5 ? 'middle' : c < 0 ? 'end' : 'start';
    return { b: s.b, leaves, side, dir: Math.sign(c) || 1, label: { x: heart.x + c * (rx + 34), y: heart.y - Math.sin(s.mid) * (ry + 34) + 6 }, tint: pigment(s.b.token) };
  });

  // Grafts: young shoots bound to the trunk.
  const spots = [
    { y: H - 122, dir: -1, len: 176, rise: 34 },
    { y: H - 132, dir: 1, len: 190, rise: 40 },
    { y: H - 62, dir: 1, len: 150, rise: 24 },
  ];
  const shoots = grafts.map((b, i) => {
    const s = spots[i % spots.length];
    const n = b.authors.length;
    const x0 = X + s.dir * 12;
    const pts = b.authors.map((_, j) => {
      const t = 0.42 + (0.58 * j) / Math.max(1, n - 1);
      return { x: x0 + s.dir * s.len * t, y: s.y - s.rise * t + (j === n - 1 ? 0 : (j % 2 ? 1 : -1) * (20 + rand() * 9)) };
    });
    const g = grow([[[x0, s.y + 8], [x0 + s.dir * 20, s.y + 4], [x0 + s.dir * 40, s.y - 2]]], pts, { rand, reach: 400, kill: 8, step: 8, tipWidth: 1.6, power: 2 });
    wood.push(...limbs(g.nodes, rand, (p) => 1.25));
    const leaves = dress(g.reached, b.authors, b.token);
    const outer = s.dir < 0 ? Math.min(...leaves.map((l) => l.cx)) : Math.max(...leaves.map((l) => l.cx));
    return { b, leaves, side: s.dir < 0 ? 'end' : 'start', dir: s.dir, label: { x: outer + s.dir * 34, y: s.y - s.rise + 5 }, tint: pigment(b.token), tape: { x: r1(X + s.dir * 20), y: r1(s.y + 5), rot: r1(s.dir * 7 - 80) } };
  });

  settle([...groups, ...shoots]);
  const stains = [...groups, ...shoots].flatMap((g) => g.leaves.map((l) => ({ x: l.cx, y: l.cy, r: r1(40 + rand() * 22), tint: g.tint })));
  return { wood, stains, boughs: groups, shoots };
}

/** Pushes the names outwards until they touch neither a leaf nor each other. */
function settle(groups) {
  const leaves = groups.flatMap((g) => g.leaves);
  const size = (g) => Math.max(g.b.name.en.length, g.b.name.fr.length) * 8.9;
  const box = (g) => {
    const w = size(g);
    const x = g.side === 'middle' ? g.label.x - w / 2 : g.side === 'end' ? g.label.x - w : g.label.x;
    return { x0: x - 8, x1: x + w + 8, y0: g.label.y - 21, y1: g.label.y + 10 };
  };
  const done = [];
  const heart = { x: CROWN.x, y: CROWN.h - 300 };
  for (const g of [...groups].sort((a, b) => Math.abs(b.label.x - heart.x) - Math.abs(a.label.x - heart.x))) {
    const clash = () => {
      const b = box(g);
      return leaves.some((l) => l.cx > b.x0 - 15 && l.cx < b.x1 + 15 && l.cy > b.y0 - 13 && l.cy < b.y1 + 13) || done.some((o) => o.x0 < b.x1 && o.x1 > b.x0 && o.y0 < b.y1 && o.y1 > b.y0);
    };
    const v = { x: g.label.x - heart.x, y: g.label.y - heart.y };
    const l = Math.hypot(v.x, v.y) || 1;
    for (let i = 0; i < 50 && clash(); i++) {
      g.label.x += g.side === 'middle' ? (v.x / l) * 2 : g.dir * 3;
      g.label.y += g.side === 'middle' ? -4 : (v.y / l) * 2.5;
    }
    // no name leaves the sheet
    const b = box(g);
    if (b.x0 < 0) g.label.x -= b.x0;
    if (b.x1 > CROWN.w) g.label.x -= b.x1 - CROWN.w;
    done.push(box(g));
    g.label = { x: r1(g.label.x), y: r1(g.label.y) };
  }
}

export function growRoots(groups) {
  const rand = rng(1866);
  const { x: X, w: W, h: H } = ROOTS;
  const mid = (groups.length - 1) / 2;
  const taken = [];
  const families = groups.map((g, j) => {
    const k = (j - mid) / mid;
    const cx = W / 2 + k * (W / 2 - 100);
    const deep = H - 84 - Math.abs(k) * 30;
    const sample = () => ({ x: cx + (rand() - 0.5) * 180 + k * 24, y: 70 + rand() * (H - 70 - 72) });
    return { g, k, cx, deep, pts: scatter(g.authors.length + 4, sample, taken, rand) };
  });
  const targets = families.flatMap((f) => f.pts);
  const main = families.map(({ k, cx, deep }) => {
    const x0 = X + k * FOOT * 0.42;
    const a = Math.abs(k);
    return curve([[x0, -12], [X + k * 190 + (k ? 0 : 14), 62 + (1 - a) * 50], [X + (cx - X) * 0.95 + (k ? 0 : -12), deep - a * 26]], rand, 8 + a * 6);
  });
  const r = grow(main, targets, { apart: true, rand, pull: (n) => [0.75 * Math.sign(n.x - X) * Math.min(1, Math.abs(n.x - X) / 160) * (Math.abs(n.x - X) > X - 110 ? -0.6 : 1), 0.12], habit: 0.9, reach: 130, kill: 17, tipWidth: 1.4, power: 2 });
  const wood = limbs(r.nodes, rand, (p) => 1.15 + 4.6 * Math.pow(Math.max(0, 1 - Math.hypot(p.x - X, p.y) / 360), 2));
  const half = FOOT / 2;
wood.push({ d: `M${X - half} -20L${X - half} 0C${X - half} 10 ${X - 30} 20 ${X - 8} 24L${X + 8} 24C${X + 30} 20 ${X + half} 10 ${X + half} 0L${X + half} -20Z`, w: FOOT });
  // Mycelium: hair-thin threads from one root tip to its neighbours.
  const tips = r.reached.map((t) => t.node).filter((n, i, a) => a.indexOf(n) === i);
  const threads = [];
  tips.forEach((p, i) => {
    const near = tips.filter((q, j) => j > i).sort((a, b) => dist(a, p) - dist(b, p)).slice(0, 2);
    for (const q of near) {
      if (dist(p, q) > 150) continue;
      const bow = (rand() - 0.5) * 44;
      threads.push(`M${r1(p.x)} ${r1(p.y)}C${r1(p.x + (q.x - p.x) * 0.3)} ${r1(p.y + bow)} ${r1(p.x + (q.x - p.x) * 0.7)} ${r1(q.y + bow)} ${r1(q.x)} ${r1(q.y)}`);
    }
  });
  return { wood, threads, tips: tips.map((n) => [r1(n.x), r1(n.y)]), roots: families.map((f) => ({ g: f.g, label: { x: r1(f.cx), y: H - 24 } })) };
}
