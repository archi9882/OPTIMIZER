// Big-M 課程的 SVG 場景：機台啟用長條圖、(x, y) 鬆弛平面、最小批量數線、兩工單甘特圖。
const BM = (() => {
  const W = 520, H = 460, ACC = "#e4572e", BLUE = "#2a6f97", GREEN = "#3d8b5f", GOLD = "#c98a12", GREY = "#b9b5a2";
  const svg = body => `<svg viewBox="0 0 ${W} ${H}" font-family="system-ui, sans-serif">${body}</svg>`;
  const txt = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-size="${o.size || 12.5}" fill="${o.color || "#333"}" text-anchor="${o.anchor || "start"}" font-weight="${o.bold ? 700 : 400}">${s}</text>`;
  const fmt = v => (Math.abs(v - Math.round(v)) < 1e-6 ? String(Math.round(v)) : v.toFixed(v < 1 ? 3 : 1));

  // ---------- 範例 1：機台啟用 ----------
  const MACHINES = [
    { id: "M1", cap: 6, c: 2 },
    { id: "M2", cap: 6, c: 3 },
    { id: "M3", cap: 10, c: 5 },
  ];
  const DEMAND = 10;

  // 機台少，直接列舉所有開機組合；給定組合後，產量從便宜的機台開始填（就是那個 LP 的最佳解）。
  function planMachines(f) {
    let best = null;
    for (let mask = 1; mask < 1 << MACHINES.length; mask++) {
      const on = MACHINES.filter((_, i) => mask >> i & 1);
      if (on.reduce((s, m) => s + m.cap, 0) < DEMAND) continue;
      let left = DEMAND, varCost = 0;
      const x = {};
      on.slice().sort((a, b) => a.c - b.c).forEach(m => { x[m.id] = Math.min(m.cap, left); left -= x[m.id]; varCost += m.c * x[m.id]; });
      const used = on.filter(m => x[m.id] > 0);
      const total = f * used.length + varCost;
      if (!best || total < best.total - 1e-9) best = { on: used.map(m => m.id), x, total, fixed: f * used.length, varCost };
    }
    return best;
  }

  function drawMachines(el, o = {}) {
    const plan = o.plan, B = 360, top = 80, unit = (B - top) / 10;
    let s = txt(W / 2, 36, o.title || `本週需求 ${DEMAND} 件，三台機台可以開`, { size: 15, anchor: "middle", bold: true });
    MACHINES.forEach((m, i) => {
      const cx = 110 + i * 150, w = 70, on = plan && plan.on.includes(m.id), x = plan ? plan.x[m.id] || 0 : 0;
      s += `<rect x="${cx - w / 2}" y="${B - m.cap * unit}" width="${w}" height="${m.cap * unit}" rx="6" fill="#fff" stroke="${on ? GREEN : GREY}" stroke-width="2" stroke-dasharray="${on || !plan ? "" : "5 4"}"/>`;
      if (on) s += `<rect x="${cx - w / 2}" y="${B - x * unit}" width="${w}" height="${x * unit}" rx="6" fill="${GREEN}" fill-opacity=".75"/>` + txt(cx, B - x * unit + 20, `${x} 件`, { color: "#fff", anchor: "middle", bold: true, size: 14 });
      s += txt(cx, B - m.cap * unit - 12, m.id, { anchor: "middle", bold: true, size: 15 });
      if (plan) s += `<rect x="${cx - 34}" y="${B + 10}" width="68" height="24" rx="12" fill="${on ? GREEN : "#ecebe1"}"/>` + txt(cx, B + 27, on ? "y = 1 開機" : "y = 0 關機", { anchor: "middle", color: on ? "#fff" : "#6b6a63", size: 12 });
      s += txt(cx, B + 54, `產能 ${m.cap}・每件 ${m.c} 千元`, { anchor: "middle", size: 12, color: "#6b6a63" });
      if (o.f !== undefined) s += txt(cx, B + 72, `開機固定成本 ${o.f}`, { anchor: "middle", size: 12, color: ACC });
    });
    s += `<line x1="30" y1="${B}" x2="${W - 30}" y2="${B}" stroke="#555"/>`;
    el.innerHTML = svg(s);
  }

  // ---------- 鬆弛平面：橫軸 x（產量），縱軸 y（開機變數） ----------
  const PX = [0, 12], PL = 70, PR = 480, PT = 70, PB = 380;
  const px = x => PL + (x - PX[0]) / (PX[1] - PX[0]) * (PR - PL);
  const py = y => PB - y * (PB - PT);

  // o: cap、M、region（畫 LP 鬆弛區）、opt（標出鬆弛最佳點）、integer（畫整數可行解）
  function drawPlane(el, o) {
    const cap = o.cap || 8, M = o.M;
    let s = "";
    for (let x = 0; x <= PX[1]; x += 2) s += `<line x1="${px(x)}" y1="${PT}" x2="${px(x)}" y2="${PB}" stroke="#ebe8da"/>` + txt(px(x), PB + 18, x, { anchor: "middle", color: "#8a887d", size: 12 });
    [0, 0.5, 1].forEach(y => { s += `<line x1="${PL}" y1="${py(y)}" x2="${PR}" y2="${py(y)}" stroke="#ebe8da"/>` + txt(PL - 10, py(y) + 4, y, { anchor: "end", color: "#8a887d", size: 12 }); });
    s += `<line x1="${PL}" y1="${PB}" x2="${PR}" y2="${PB}" stroke="#555"/><line x1="${PL}" y1="${PB}" x2="${PL}" y2="${PT - 20}" stroke="#555"/>`;
    s += txt(PR, PB + 38, "x = 產量（件）", { anchor: "end", size: 13 }) + txt(PL - 50, PT - 42, "y = 開機（0 或 1）", { size: 13 });
    s += `<line x1="${px(cap)}" y1="${PT - 10}" x2="${px(cap)}" y2="${PB}" stroke="${GOLD}" stroke-width="2" stroke-dasharray="6 4"/>` + txt(px(cap) + 6, PT - 14, `產能 x ≤ ${cap}`, { color: GOLD });
    if (o.region && M) {
      const k = Math.min(cap, M), poly = [[0, 0], [k, k / M], [k, 1], [0, 1]];
      if (M < cap) poly.splice(2, 1); // M 比產能小：右上角被切掉（M 太小會誤殺可行解）
      s += `<path d="${poly.map((p, i) => `${i ? "L" : "M"}${px(p[0])},${py(p[1])}`).join("")}Z" fill="${ACC}" fill-opacity=".14" stroke="${ACC}" stroke-width="1.5"/>`;
      const xe = Math.min(PX[1], M);
      s += `<line x1="${px(0)}" y1="${py(0)}" x2="${px(xe)}" y2="${py(xe / M)}" stroke="${BLUE}" stroke-width="2.2"/>` + txt(px(xe * .5) + 8, py(xe * .5 / M) + 18, `x = M·y（M = ${fmt(M)}）`, { color: BLUE });
    }
    if (o.integer !== false) {
      s += `<line x1="${px(0)}" y1="${py(1)}" x2="${px(Math.min(cap, M || cap))}" y2="${py(1)}" stroke="${GREEN}" stroke-width="6" stroke-linecap="round"/>`;
      s += `<circle cx="${px(0)}" cy="${py(0)}" r="7" fill="${GREEN}" stroke="#fff" stroke-width="2"/>`;
      s += txt(px(0) + 10, py(0) - 10, "y = 0：只能 x = 0", { color: GREEN, bold: true }) + txt(px(0) + 10, py(1) - 12, `y = 1：0 ≤ x ≤ ${Math.min(cap, M || cap)}`, { color: GREEN, bold: true });
    }
    if (o.opt && M) {
      const p = [Math.min(cap, M), Math.min(cap, M) / M];
      s += `<circle cx="${px(p[0])}" cy="${py(p[1])}" r="7" fill="${ACC}" stroke="#fff" stroke-width="2"/>` + txt(px(p[0]) + (p[1] > .85 ? -10 : 10), py(p[1]) + (p[1] > .85 ? 22 : -10), `鬆弛解 (${fmt(p[0])}, ${fmt(p[1])})`, { color: ACC, bold: true, anchor: p[1] > .85 ? "end" : "start" });
    }
    el.innerHTML = svg(s);
  }

  // ---------- 範例 2：最小批量數線 ----------
  function drawBatch(el, o) {
    const L = o.L, U = o.U, X0 = 60, X1 = 470, sx = x => X0 + x / 10 * (X1 - X0);
    const row = (y, label, lo, hi, color, note) => {
      let s = `<line x1="${X0}" y1="${y}" x2="${X1}" y2="${y}" stroke="#555"/>`;
      for (let x = 0; x <= 10; x++) s += `<line x1="${sx(x)}" y1="${y - 4}" x2="${sx(x)}" y2="${y + 4}" stroke="#555"/>` + txt(sx(x), y + 20, x, { anchor: "middle", color: "#8a887d", size: 11.5 });
      s += txt(X0, y - 30, label, { bold: true, size: 13.5 });
      if (hi > lo + 1e-9) s += `<line x1="${sx(lo)}" y1="${y}" x2="${sx(hi)}" y2="${y}" stroke="${color}" stroke-width="9" stroke-linecap="round"/>`;
      else s += `<circle cx="${sx(lo)}" cy="${y}" r="7" fill="${color}"/>`;
      if (note) s += txt(X1, y - 30, note, { anchor: "end", color, size: 12.5 });
      return s;
    };
    let s = txt(W / 2, 36, `${L}·y ≤ x ≤ ${U}·y：不做，或至少做 ${L} 件`, { size: 15, anchor: "middle", bold: true });
    s += row(120, "y = 0（不生產）", 0, 0, GREEN, "x = 0");
    s += row(220, "y = 1（生產）", L, U, GREEN, `${L} ≤ x ≤ ${U}`);
    if (o.y !== undefined) s += row(330, `LP 鬆弛 y = ${o.y.toFixed(2)}`, L * o.y, U * o.y, ACC, `${fmt(L * o.y)} ≤ x ≤ ${fmt(U * o.y)}`);
    if (o.y !== undefined && o.y > 0 && o.y < 1) s += txt(W / 2, 410, "y 不是 0 也不是 1：Branch and Bound 會在這裡分支", { anchor: "middle", color: ACC, size: 13 });
    el.innerHTML = svg(s);
  }

  // ---------- 範例 3：兩張工單排序 ----------
  // J1 加工 3 小時、J2 加工 5 小時，同一台機台。z = 1 表示 J1 先做。
  const JOBS = [{ id: "J1", p: 3, color: BLUE }, { id: "J2", p: 5, color: GOLD }];
  function sequence(z) { return z ? { S1: 0, S2: 3 } : { S1: 5, S2: 0 }; }
  function checkSeq(z, M) {
    const { S1, S2 } = sequence(z);
    return [
      { f: `S1 + 3 ≤ S2 + M(1 − z)`, lhs: S1 + 3, rhs: S2 + M * (1 - z), active: z === 1 },
      { f: `S2 + 5 ≤ S1 + M·z`, lhs: S2 + 5, rhs: S1 + M * z, active: z === 0 },
    ].map(c => Object.assign(c, { ok: c.lhs <= c.rhs + 1e-9 }));
  }

  function drawGantt(el, o) {
    const z = o.z, M = o.M, { S1, S2 } = sequence(z), X0 = 70, X1 = 480, sx = t => X0 + t / 12 * (X1 - X0), Y = 120;
    let s = txt(W / 2, 36, `單一機台，z = ${z}：${z ? "J1 先做" : "J2 先做"}`, { size: 15, anchor: "middle", bold: true });
    for (let t = 0; t <= 12; t++) s += `<line x1="${sx(t)}" y1="${Y - 20}" x2="${sx(t)}" y2="${Y + 70}" stroke="#ebe8da"/>` + txt(sx(t), Y + 88, t, { anchor: "middle", color: "#8a887d", size: 11.5 });
    s += txt(X0 - 10, Y + 30, "機台", { anchor: "end", size: 13 }) + txt(X1, Y + 106, "時間（小時）", { anchor: "end", size: 12.5, color: "#6b6a63" });
    [[JOBS[0], S1], [JOBS[1], S2]].forEach(([j, S]) => {
      s += `<rect x="${sx(S)}" y="${Y}" width="${sx(S + j.p) - sx(S)}" height="50" rx="6" fill="${j.color}" fill-opacity=".85"/>` + txt((sx(S) + sx(S + j.p)) / 2, Y + 30, `${j.id}（${j.p}h）`, { anchor: "middle", color: "#fff", bold: true, size: 13.5 });
    });
    s += txt(X0, Y + 136, `完工時間 makespan = 8，M = ${fmt(M)}`, { size: 13, color: "#6b6a63" });
    checkSeq(z, M).forEach((c, i) => {
      if (o.hideStatus) { s += txt(44, 300 + i * 70 + 10, `${i ? "②" : "①"} ${c.f}　→　？`, { size: 13.5, bold: true }); return; }
      const y0 = 300 + i * 70, col = !c.ok ? ACC : c.active ? GREEN : GREY;
      s += `<rect x="30" y="${y0 - 24}" width="${W - 60}" height="58" rx="8" fill="#fff" stroke="${col}" stroke-width="1.8"/>`;
      s += txt(44, y0, `${i ? "②" : "①"} ${c.f}`, { size: 13.5, bold: true });
      s += txt(44, y0 + 22, `${fmt(c.lhs)} ≤ ${fmt(c.rhs)}`, { size: 13 });
      s += txt(W - 44, y0 + 22, !c.ok ? "✗ 不成立：合法排程被誤殺" : c.active ? "✓ 生效：真正在限制先後" : "✓ 被 M 關掉：永遠成立", { size: 13, anchor: "end", color: col, bold: true });
    });
    el.innerHTML = svg(s);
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

  return { MACHINES, DEMAND, planMachines, drawMachines, drawPlane, drawBatch, drawGantt, checkSeq, animate, fmt };
})();
