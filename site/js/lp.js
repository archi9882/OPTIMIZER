// 兩變數 LP 的幾何工具與 SVG 繪圖。限制式一律寫成 a·p ≤ b。
const LPG = (() => {
  const X = [0, 8], Y = [0, 10];
  const W = 520, H = 460, L = 50, R = 490, T = 30, B = 420;
  const sx = x => L + (x - X[0]) / (X[1] - X[0]) * (R - L);
  const sy = y => B - (y - Y[0]) / (Y[1] - Y[0]) * (B - T);
  const box = [
    { a: [-1, 0], b: 0 }, { a: [0, -1], b: 0 },
    { a: [1, 0], b: X[1] }, { a: [0, 1], b: Y[1] },
  ];
  const dot = (a, p) => a[0] * p[0] + a[1] * p[1];

  // 所有限制兩兩求交點，留下可行的，依角度排序成凸多邊形。
  function polygon(cons) {
    const all = cons.concat(box), pts = [];
    for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
      const [a1, a2] = all[i].a, [b1, b2] = all[j].a, d = a1 * b2 - a2 * b1;
      if (Math.abs(d) < 1e-12) continue;
      const p = [(all[i].b * b2 - a2 * all[j].b) / d, (a1 * all[j].b - all[i].b * b1) / d];
      if (all.every(c => dot(c.a, p) <= c.b + 1e-9) && !pts.some(q => Math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-7)) pts.push(p);
    }
    const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length, cy = pts.reduce((s, p) => s + p[1], 0) / pts.length;
    return pts.sort((p, q) => Math.atan2(p[1] - cy, p[0] - cx) - Math.atan2(q[1] - cy, q[0] - cx));
  }

  // 可行域頂點（只含原始限制與非負限制，不含畫布邊界）。
  function vertices(cons) {
    return polygon(cons).filter(p => p[0] <= X[1] - 1e-9 && p[1] <= Y[1] - 1e-9);
  }

  function solve(c, cons) {
    const vs = vertices(cons);
    let best = vs[0];
    vs.forEach(v => { if (dot(c, v) > dot(c, best) + 1e-9) best = v; });
    return { vertices: vs, best, z: dot(c, best) };
  }

  // 直線 a·p = b 在畫布內的兩個端點。
  function clip(a, b) {
    const out = [];
    if (Math.abs(a[1]) > 1e-12) [X[0], X[1]].forEach(x => { const y = (b - a[0] * x) / a[1]; if (y >= Y[0] - 1e-9 && y <= Y[1] + 1e-9) out.push([x, y]); });
    if (Math.abs(a[0]) > 1e-12) [Y[0], Y[1]].forEach(y => { const x = (b - a[1] * y) / a[0]; if (x >= X[0] - 1e-9 && x <= X[1] + 1e-9) out.push([x, y]); });
    return out.length >= 2 ? [out[0], out[out.length - 1]] : null;
  }

  const fmt = v => (Math.abs(v - Math.round(v)) < 1e-6 ? String(Math.round(v)) : v.toFixed(2));
  const ptLabel = p => `(${fmt(p[0])}, ${fmt(p[1])})`;
  const path = ps => ps.map((p, i) => `${i ? "L" : "M"}${sx(p[0]).toFixed(1)},${sy(p[1]).toFixed(1)}`).join("") + "Z";

  // opts: cons（要畫的限制）、shade（"region" 或某條限制）、obj {c, z}、points、trail、arrow
  function draw(el, o) {
    let s = `<svg viewBox="0 0 ${W} ${H}" font-family="system-ui, sans-serif">`;
    for (let x = 0; x <= X[1]; x++) s += `<line x1="${sx(x)}" y1="${T}" x2="${sx(x)}" y2="${B}" stroke="#ebe8da"/><text x="${sx(x)}" y="${B + 18}" font-size="12" fill="#8a887d" text-anchor="middle">${x}</text>`;
    for (let y = 0; y <= Y[1]; y += 2) s += `<line x1="${L}" y1="${sy(y)}" x2="${R}" y2="${sy(y)}" stroke="#ebe8da"/><text x="${L - 10}" y="${sy(y) + 4}" font-size="12" fill="#8a887d" text-anchor="end">${y}</text>`;
    s += `<line x1="${L}" y1="${B}" x2="${R}" y2="${B}" stroke="#555"/><line x1="${L}" y1="${B}" x2="${L}" y2="${T}" stroke="#555"/>`;
    s += `<text x="${R}" y="${B + 36}" font-size="13" text-anchor="end" fill="#333">x = 產品 A 產量</text><text x="${L - 36}" y="${T - 10}" font-size="13" fill="#333">y = 產品 B 產量</text>`;
    const cons = o.cons || [];
    if (o.shade === "region" && cons.length) s += `<path d="${path(polygon(cons))}" fill="#e4572e" fill-opacity=".14" stroke="#e4572e" stroke-width="2"/>`;
    else if (o.shade) s += `<path d="${path(polygon([o.shade]))}" fill="${o.shade.color}" fill-opacity=".12"/>`;
    cons.forEach(c => {
      const seg = clip(c.a, c.b);
      if (!seg) return;
      s += `<line x1="${sx(seg[0][0])}" y1="${sy(seg[0][1])}" x2="${sx(seg[1][0])}" y2="${sy(seg[1][1])}" stroke="${c.color}" stroke-width="2.2" stroke-dasharray="${o.dash ? "6 4" : ""}"/>`;
      const lp = seg[0][1] > seg[1][1] ? seg[0] : seg[1];
      s += `<text x="${Math.min(sx(lp[0]) + 14, R - 4)}" y="${Math.max(sy(lp[1]) + 14, T + 12)}" font-size="12.5" fill="${c.color}" text-anchor="${sx(lp[0]) > R - 80 ? "end" : "start"}">${c.label}</text>`;
    });
    if (o.obj) {
      const seg = clip(o.obj.c, o.obj.z);
      if (seg) {
        s += `<line x1="${sx(seg[0][0])}" y1="${sy(seg[0][1])}" x2="${sx(seg[1][0])}" y2="${sy(seg[1][1])}" stroke="#2a6f97" stroke-width="3" stroke-dasharray="10 5"/>`;
        const m = [(seg[0][0] + seg[1][0]) / 2, (seg[0][1] + seg[1][1]) / 2];
        s += `<rect x="${sx(m[0]) + 8}" y="${sy(m[1]) - 24}" width="118" height="22" rx="5" fill="#2a6f97"/><text x="${sx(m[0]) + 67}" y="${sy(m[1]) - 8}" font-size="13" fill="#fff" text-anchor="middle">利潤 z = ${fmt(o.obj.z)}</text>`;
      }
    }
    if (o.arrow) {
      const n = Math.hypot(o.arrow[0], o.arrow[1]), p0 = [1, 1], p1 = [1 + o.arrow[0] / n * 1.6, 1 + o.arrow[1] / n * 1.6];
      s += `<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="#2a6f97"/></marker></defs>`;
      s += `<line x1="${sx(p0[0])}" y1="${sy(p0[1])}" x2="${sx(p1[0])}" y2="${sy(p1[1])}" stroke="#2a6f97" stroke-width="2.5" marker-end="url(#ah)"/><text x="${sx(p1[0]) + 6}" y="${sy(p1[1]) - 4}" font-size="12.5" fill="#2a6f97">利潤增加方向 c</text>`;
    }
    if (o.trail) s += `<polyline points="${o.trail.map(p => `${sx(p[0])},${sy(p[1])}`).join(" ")}" fill="none" stroke="#1d1d1b" stroke-width="2.5" marker-end=""/>`;
    (o.points || []).forEach(pt => {
      s += `<circle cx="${sx(pt.p[0])}" cy="${sy(pt.p[1])}" r="${pt.r || 5}" fill="${pt.color || "#1d1d1b"}" stroke="#fff" stroke-width="1.5"/>`;
      if (pt.label) s += `<text x="${sx(pt.p[0]) + 8}" y="${sy(pt.p[1]) - 8}" font-size="12.5" font-weight="${pt.bold ? 700 : 400}" fill="${pt.color || "#1d1d1b"}">${pt.label}</text>`;
    });
    el.innerHTML = s + "</svg>";
  }

  // 補間動畫：duration 毫秒內 t 從 0 到 1；回傳停止函式。
  function animate(duration, frame, done) {
    let id, t0 = null;
    const tick = ts => {
      if (t0 === null) t0 = ts;
      const t = Math.min(1, (ts - t0) / duration);
      frame(t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
      if (t < 1) id = requestAnimationFrame(tick); else if (done) done();
    };
    id = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(id);
  }

  return { draw, solve, vertices, polygon, animate, dot, fmt, ptLabel };
})();
