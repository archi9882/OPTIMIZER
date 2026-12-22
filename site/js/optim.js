// 最佳化器演進課的核心：七種最佳化器、三個損失曲面、軌跡模擬與 SVG 繪圖。
// 數字和 notebooks/optimizers.ipynb、notebooks/exercises/optimizers/ 的 numpy 版一致。
const OPT = (() => {
  const EPS = 1e-8, B1 = 0.9, B2 = 0.999;
  // Muon 官方實作的 Newton–Schulz 係數（σ → aσ + bσ³ + cσ⁵），五次迭代
  const NS = [3.4445, -4.775, 2.0315];
  const nsStep = s => NS[0] * s + NS[1] * s ** 3 + NS[2] * s ** 5;
  // 對角矩陣 diag(v) 的正交化：先除以 Frobenius 範數，再對每個奇異值跑多項式
  const orth = (v, n = 5) => {
    const f = Math.hypot(...v) + 1e-12;
    return v.map(x => { let s = x / f; for (let i = 0; i < n; i++) s = nsStep(s); return s; });
  };
  const zeros = () => [0, 0];
  const adam = (s, g) => {
    s.t = (s.t || 0) + 1; s.m = s.m || zeros(); s.v = s.v || zeros();
    return g.map((gi, i) => {
      s.m[i] = B1 * s.m[i] + (1 - B1) * gi;
      s.v[i] = B2 * s.v[i] + (1 - B2) * gi * gi;
      return (s.m[i] / (1 - B1 ** s.t)) / (Math.sqrt(s.v[i] / (1 - B2 ** s.t)) + EPS);
    });
  };

  // dir(state, g, w) 回傳這一步的方向 d，更新一律是 w ← w − lr · d
  const algos = {
    gd: { name: "GD", year: 1847, color: "#6b6a63", lr: 0.09, dir: (s, g) => g },
    momentum: { name: "Momentum", year: 1964, color: "#2a6f97", lr: 0.03, dir: (s, g) => (s.v = (s.v || zeros()).map((v, i) => 0.8 * v + g[i])) },
    adagrad: { name: "AdaGrad", year: 2011, color: "#c98a12", lr: 1, dir: (s, g) => { s.G = (s.G || zeros()).map((v, i) => v + g[i] * g[i]); return g.map((x, i) => x / (Math.sqrt(s.G[i]) + EPS)); } },
    rmsprop: { name: "RMSProp", year: 2012, color: "#3d8b5f", lr: 0.25, dir: (s, g) => { s.v = (s.v || zeros()).map((v, i) => 0.9 * v + 0.1 * g[i] * g[i]); return g.map((x, i) => x / (Math.sqrt(s.v[i]) + EPS)); } },
    adam: { name: "Adam", year: 2014, color: "#e4572e", lr: 0.4, dir: (s, g) => adam(s, g) },
    adamw: { name: "AdamW", year: 2017, color: "#8e44ad", lr: 0.4, wd: 0.05, dir: (s, g, w) => adam(s, g).map((d, i) => d + 0.05 * w[i]) },
    muon: { name: "Muon", year: 2024, color: "#b0215f", lr: 0.25, dir: (s, g) => { s.v = (s.v || zeros()).map((v, i) => 0.9 * v + g[i]); return orth(s.v); } },
  };
  const ORDER = Object.keys(algos);

  const surfaces = {
    valley: { name: "狹長山谷", x: [-9.2, 3.2], y: [-2.75, 2.75], start: [-8, 1.6], min: [0, 0], scale: 1, steps: 80,
      f: ([x, y]) => 0.5 * (x * x + 20 * y * y), g: ([x, y]) => [x, 20 * y], levels: [0.5, 2, 5, 10, 18, 30, 46, 70, 100] },
    curve: { name: "彎曲山谷", x: [-2.6, 2.6], y: [-0.85, 3.1], start: [-1.5, 2.4], min: [1, 1], scale: 0.1, steps: 200,
      lr: { gd: 0.015, momentum: 0.008, adagrad: 0.5, rmsprop: 0.05, adam: 0.2, adamw: 0.2, muon: 0.06 },
      f: ([x, y]) => 0.5 * (1 - x) ** 2 + 5 * (y - x * x) ** 2, g: ([x, y]) => [-(1 - x) - 20 * x * (y - x * x), 10 * (y - x * x)], levels: [0.1, 0.4, 1, 2.5, 6, 14, 30, 60, 120] },
    saddle: { name: "鞍點", x: [-4.4, 4.4], y: [-3.1, 3.1], start: [-3.6, 0.02], min: [0, 2], min2: [0, -2], scale: 0.4, steps: 100,
      f: ([x, y]) => 0.5 * x * x + 0.125 * (y * y - 4) ** 2 / 2, g: ([x, y]) => [x, 0.25 * y * (y * y - 4)], levels: [0.08, 0.3, 0.6, 0.95, 1.05, 1.6, 2.6, 4, 6, 8.5] },
  };

  // 每個曲面的預設學習率：有專屬表就用表，否則用預設值乘上曲面的比例
  const lrOf = (id, surf) => (surf.lr ? surf.lr[id] : algos[id].lr * surf.scale);

  function run(id, surf, o = {}) {
    const A = algos[id], s = {}, lr = o.lr ?? lrOf(id, surf) * (o.mult || 1);
    let w = (o.start || surf.start).slice();
    const path = [w];
    for (let k = 0; k < (o.steps || 60); k++) {
      const d = A.dir(s, surf.g(w), w);
      w = w.map((x, i) => x - lr * d[i]);
      if (!w.every(v => Math.abs(v) < 1e4)) { path.diverged = true; break; }
      path.push(w);
    }
    return path;
  }
  // ---------- 繪圖 ----------
  const C = { ink: "#1d1d1b", muted: "#6b6a63", line: "#c9c5b3", grid: "#ebe8da", acc: "#e4572e", blue: "#2a6f97", green: "#3d8b5f", gold: "#c98a12", soft: "#f2f0e4" };
  const FONT = "Noto Sans TC, PingFang TC, Microsoft JhengHei, system-ui, sans-serif";
  const svg = (w, h, body) => `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" font-family="${FONT}">${body}</svg>`;
  const text = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-size="${o.size || 14}" fill="${o.color || C.ink}" text-anchor="${o.anchor || "start"}" font-weight="${o.bold ? 700 : 400}"${o.halo ? ' stroke="#fbfaf3" stroke-width="4" paint-order="stroke"' : ""}>${s}</text>`;
  const seg = (x1, y1, x2, y2, o = {}) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${o.color || C.ink}" stroke-width="${o.sw || 1.5}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ""} stroke-linecap="round"/>`;
  const poly = (pts, o = {}) => `<polyline points="${pts.map(p => p.map(v => v.toFixed(1)).join(",")).join(" ")}" fill="none" stroke="${o.color}" stroke-width="${o.sw || 2.5}" stroke-linejoin="round" stroke-linecap="round" opacity="${o.op ?? 1}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ""}/>`;
  let uid = 0;

  // 等高線（marching squares），同一個曲面與大小只算一次
  const cache = {};
  function contour(key, box) {
    const id = `${key}|${box.x},${box.y},${box.w},${box.h}`;
    if (cache[id]) return cache[id];
    const S = surfaces[key], nx = 110, ny = 64;
    const sx = x => box.x + (x - S.x[0]) / (S.x[1] - S.x[0]) * box.w, sy = y => box.y + box.h - (y - S.y[0]) / (S.y[1] - S.y[0]) * box.h;
    const gx = i => S.x[0] + (S.x[1] - S.x[0]) * i / nx, gy = j => S.y[0] + (S.y[1] - S.y[0]) * j / ny;
    const v = Array.from({ length: ny + 1 }, (_, j) => Array.from({ length: nx + 1 }, (_, i) => S.f([gx(i), gy(j)])));
    let s = `<rect x="${box.x}" y="${box.y}" width="${box.w}" height="${box.h}" rx="8" fill="#fffdf6" stroke="${C.line}"/>`;
    S.levels.forEach((L, k) => {
      let d = "";
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
        const c = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], hit = [];
        for (let e = 0; e < 4; e++) {
          const [a, b] = [c[e], c[(e + 1) % 4]], va = v[a[1]][a[0]], vb = v[b[1]][b[0]];
          if ((va < L) !== (vb < L)) { const t = (L - va) / (vb - va); hit.push([sx(gx(a[0] + t * (b[0] - a[0]))), sy(gy(a[1] + t * (b[1] - a[1])))]); }
        }
        for (let h = 0; h + 1 < hit.length; h += 2) d += `M${hit[h].map(n => n.toFixed(1))}L${hit[h + 1].map(n => n.toFixed(1))}`;
      }
      s += `<path d="${d}" fill="none" stroke="${C.blue}" stroke-opacity="${(0.62 - 0.05 * k).toFixed(2)}" stroke-width="1.2"/>`;
    });
    [S.min, S.min2].filter(Boolean).forEach(m => { s += text(sx(m[0]), sy(m[1]) + 6, "★", { anchor: "middle", size: 18, color: C.gold }); });
    return (cache[id] = { s, sx, sy, box });
  }

  // 在等高線上畫多條軌跡。paths: [{ id, pts, dash, op }]，只畫到第 k 步
  function trails(P, paths, k) {
    const cid = `optclip${++uid}`, b = P.box;
    let s = `<clipPath id="${cid}"><rect x="${b.x}" y="${b.y}" width="${b.w}" height="${b.h}" rx="8"/></clipPath><g clip-path="url(#${cid})">`;
    paths.forEach(p => {
      const pts = p.pts.slice(0, k + 1).map(w => [P.sx(w[0]), P.sy(w[1])]), col = p.color || algos[p.id].color, end = pts[pts.length - 1];
      s += poly(pts, { color: col, sw: p.sw || 2.5, dash: p.dash, op: p.op });
      if (!p.dash) pts.forEach((q, i) => { if (i < 60) s += `<circle cx="${q[0].toFixed(1)}" cy="${q[1].toFixed(1)}" r="2.2" fill="${col}"/>`; });
      s += `<circle cx="${end[0].toFixed(1)}" cy="${end[1].toFixed(1)}" r="6.5" fill="${col}" stroke="#fff" stroke-width="2"/>`;
    });
    return s + "</g>";
  }

  // 小折線圖。series: [{ data: [y...], color, label, dash }]
  function chart(o) {
    const { x, y, w, h } = o.box, L = x + 46, R = x + w - 8, T = y + 26, B = y + h - 22;
    const lg = v => (o.log ? Math.log10(Math.max(v, o.y[0])) : v), y0 = lg(o.y[0]), y1 = lg(o.y[1]);
    const sx = i => L + i / o.n * (R - L), sy = v => B - (Math.min(Math.max(lg(v), y0), y1) - y0) / (y1 - y0) * (B - T);
    let s = text(x + 2, y + 14, o.title, { bold: true, size: 14 });
    o.yt.forEach(v => { s += seg(L, sy(v), R, sy(v), { color: C.grid, sw: 1 }) + text(L - 6, sy(v) + 4, v, { anchor: "end", size: 12, color: C.muted }); });
    s += seg(L, B, R, B, { color: "#777", sw: 1 }) + text(R, B + 17, `第幾步（共 ${o.n} 步）`, { anchor: "end", size: 12, color: C.muted });
    const k = o.k ?? o.n;
    o.series.forEach(q => { s += poly(q.data.slice(0, k + 1).map((v, i) => [sx(i), sy(v)]), { color: q.color, dash: q.dash }); });
    let lx = L + 4;
    o.series.forEach(q => { s += seg(lx, B + 13, lx + 20, B + 13, { color: q.color, sw: 3, dash: q.dash }) + text(lx + 26, B + 17, q.label, { size: 12.5, color: q.color, bold: true }); lx += 44 + [...q.label].reduce((a, c) => a + (c.charCodeAt(0) > 255 ? 13 : 7.5), 0); });
    return s;
  }

  // 用 requestAnimationFrame 播放 0..1；回傳取消函式
  function animate(ms, fn) {
    let id, t0 = null;
    const tick = now => { t0 = t0 ?? now; const t = Math.min(1, (now - t0) / ms); fn(t); if (t < 1) id = requestAnimationFrame(tick); };
    id = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(id);
  }

  // 梯度固定是 1 時，每一步的步長是預設學習率的幾倍
  const unitStep = {
    gd: () => 1, adagrad: t => 1 / Math.sqrt(t), rmsprop: t => 1 / Math.sqrt(1 - 0.9 ** t), adam: () => 1,
  };

  // 一種方法的場景：上面是山谷軌跡（虛線是前一代），下面是一張小圖
  function methodScene(scene, id, prev, bottom, steps = 40) {
    const S = surfaces.valley, P = contour("valley", { x: 10, y: 34, w: 540, h: 240 });
    const paths = [prev && { id: prev, pts: run(prev, S, { steps }), dash: "5 5", op: 0.75, sw: 2 }, { id, pts: run(id, S, { steps }) }].filter(Boolean);
    const box = { x: 10, y: 290, w: 540, h: 170 };
    const draw = k => {
      let s = text(12, 22, `狹長山谷：從左上走到 ★`, { bold: true, size: 14 }), lx = 548;
      paths.slice().reverse().forEach(p => { const A = algos[p.id]; s += text(lx, 22, `${p.dash ? "- - " : "● "}${A.name}`, { anchor: "end", size: 14, bold: true, color: A.color }); lx -= 40 + A.name.length * 9; });
      s += P.s + trails(P, paths, k);
      if (bottom === "loss") s += chart({ box, title: "高度（損失）隨步數下降，越低越好", n: steps, k, log: true, y: [0.001, 100], yt: [0.01, 1, 100], series: paths.map(p => ({ data: p.pts.map(S.f), color: algos[p.id].color, label: algos[p.id].name, dash: p.dash && "5 5" })) });
      else {
        const ids = [prev, id], n = steps;
        s += chart({ box, title: "坡度一直是 1 時，每步走幾倍學習率", n, k, y: [0, 3.4], yt: [0, 1, 2, 3], series: ids.map((d, i) => ({ data: Array.from({ length: n + 1 }, (_, t) => unitStep[d](t + 1)), color: algos[d].color, label: algos[d].name, dash: i ? null : "5 5" })) });
      }
      scene.innerHTML = svg(560, 470, s);
    };
    return animate(3200, t => draw(Math.round(t * steps)));
  }

  // AdamW：兩個參數初始都是 1，資料梯度只是正負交替的雜訊（平均 0），理想上只有權重衰減在作用
  function decay(decoupled, noise, o = {}) {
    const lr = 0.01, wd = 0.1, out = [1];
    let w = 1, m = 0, v = 0;
    for (let t = 1; t <= (o.steps || 300); t++) {
      const g = (t % 2 ? noise : -noise) + (decoupled ? 0 : wd * w);
      m = B1 * m + (1 - B1) * g; v = B2 * v + (1 - B2) * g * g;
      w -= lr * ((m / (1 - B1 ** t)) / (Math.sqrt(v / (1 - B2 ** t)) + EPS) + (decoupled ? wd * w : 0));
      out.push(w);
    }
    return out;
  }
  function decayScene(scene) {
    const n = 300, D = [[false, 10], [false, 0.1], [true, 10], [true, 0.1]].map(a => decay(...a, { steps: n }));
    const mk = (y, title, a, b, k) => chart({ box: { x: 10, y, w: 540, h: 205 }, title, n, k, y: [0, 1.05], yt: [0, 0.5, 1], series: [{ data: a, color: C.acc, label: "梯度大的參數" }, { data: b, color: C.blue, label: "梯度小的參數", dash: "7 5" }] });
    return animate(2600, t => { const k = Math.round(t * n); scene.innerHTML = svg(560, 470, text(12, 22, "兩個參數都從 1 開始，看「衰減」把它們拉低多少", { bold: true }) + mk(38, "Adam + L2：同樣的衰減，效果差很多", D[0], D[1], k) + mk(256, "AdamW：兩個參數公平地一起變小", D[2], D[3], k)); });
  }

  // Muon：矩陣把單位圓變成橢圓；正交化之後變回接近圓
  const SIG0 = (() => { const v = [1, 0.15], f = Math.hypot(...v); return v.map(x => x / f); })();
  const nsFrames = (n = 5) => { const out = [SIG0]; for (let i = 0; i < n; i++) out.push(out[i].map(nsStep)); return out; };
  function ellipse(cx, cy, R, sig, col, o = {}) {
    const [a, b] = sig.map(v => v * R), rot = `rotate(-28 ${cx} ${cy})`;
    return `<circle cx="${cx}" cy="${cy}" r="${R}" fill="none" stroke="${C.line}" stroke-width="1.5" stroke-dasharray="5 5"/><g transform="${rot}"><ellipse cx="${cx}" cy="${cy}" rx="${a}" ry="${b}" fill="${col}" fill-opacity=".14" stroke="${col}" stroke-width="3.5"/>${seg(cx - a, cy, cx + a, cy, { color: col, sw: 3 })}${seg(cx, cy - b, cx, cy + b, { color: col, sw: 3 })}</g>${o.label ? text(cx, cy + R + 28, o.label, { anchor: "middle", bold: true, color: col }) : ""}`;
  }
  function sigmaBars(x, y, sig, col) {
    const B = y + 150, k = 120;
    let s = seg(x, B - k, x + 170, B - k, { color: C.muted, dash: "5 4", sw: 1.2 }) + text(x + 174, B - k + 4, "1", { size: 13, color: C.muted }) + seg(x, B, x + 170, B, { color: "#777", sw: 1 });
    sig.forEach((v, i) => { const X = x + 20 + i * 80; s += `<rect x="${X}" y="${B - v * k}" width="50" height="${v * k}" rx="4" fill="${col}" fill-opacity="${i ? 0.55 : 0.9}"/>` + text(X + 25, B - v * k - 7, v.toFixed(2), { anchor: "middle", bold: true, halo: true }) + text(X + 25, B + 18, i ? "短的方向" : "長的方向", { anchor: "middle", size: 12.5, color: C.muted }); });
    return s;
  }
  function nsScene(scene, i, sig) {
    const col = algos.muon.color;
    scene.innerHTML = svg(560, 330, text(12, 24, i ? `正交化第 ${i} 次` : "還沒正交化的更新量", { bold: true, size: 15 }) + text(548, 24, "虛線圓 = 目標：每個方向都一樣長", { anchor: "end", size: 13, color: C.muted })
      + ellipse(160, 170, 110, sig, col) + sigmaBars(335, 80, sig, col) + text(420, 62, "兩個方向的長度（奇異值）", { anchor: "middle", bold: true, size: 13.5 }));
  }
  function muonScene(scene) {
    const F = nsFrames();
    let i = 0, timer;
    const show = () => { nsScene(scene, i, F[i]); if (i++ < 5) timer = setTimeout(show, i === 1 ? 1400 : 900); };
    show();
    return () => clearTimeout(timer);
  }

  return { algos, ORDER, surfaces, run, lrOf, orth, nsStep, NS, C, svg, text, seg, poly, contour, trails, chart, animate, unitStep, methodScene, decay, decayScene, nsFrames, nsScene, muonScene, ellipse };
})();
