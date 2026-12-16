// Big-M 課：每個範例與練習的示意圖。用到 js/bigm.js 的 BM。
(() => {
  const { C, svg, t, fmt, rect, line, dot, plot, poly, area, gantt } = FIG;

  // 兩個產品只能選一個（大學生層練習 1）。
  function pickOne() {
    const B = 250, u = 18;
    let s = t(260, 28, "共用一套模具：y_A + y_B ≤ 1", { anchor: "middle", bold: true, size: 14.5 });
    [["產品 A", 6, 4, 120, C.blue], ["產品 B", 9, 3, 400, C.gold]].forEach(([n, cap, p, cx, col]) => {
      s += rect(cx - 45, B - cap * u, 90, cap * u, { fill: "#fff", stroke: col, sw: 2.5 });
      for (let k = 1; k < cap; k++) s += line(cx - 45, B - k * u, cx + 45, B - k * u, { color: C.grid, sw: 1 });
      s += t(cx, B - cap * u - 10, `${n}：最多 ${cap} 件`, { anchor: "middle", bold: true, color: col });
      s += t(cx, B + 22, `每件賺 ${p} 千元`, { anchor: "middle", size: 12.5 });
    });
    s += rect(205, 120, 110, 56, { fill: C.soft, stroke: C.acc, rx: 28 }) + t(260, 144, "開關只能", { anchor: "middle", size: 12.5, color: C.acc, bold: true }) + t(260, 162, "撥向一邊", { anchor: "middle", size: 12.5, color: C.acc, bold: true });
    s += line(205, 148, 172, 148, { color: C.acc, dash: "4 4" }) + line(315, 148, 348, 148, { color: C.acc, dash: "4 4" });
    return svg(520, 290, s);
  }

  // 兩種開機方案的成本長條，f 是未知的開機固定成本（大學生層練習 3）。
  function costBars() {
    const B = 270, k = 3.2, sy = v => B - v * k, F = 18;
    let s = t(260, 26, "兩種方案的總成本（f 還不知道）", { anchor: "middle", bold: true, size: 14.5 });
    const col = (x, name, segs) => {
      let acc = 0;
      segs.forEach(([v, label, c, hatch]) => {
        const y = sy(acc + v);
        s += rect(x, y, 100, sy(acc) - y, { fill: hatch ? "#fff" : c, op: hatch ? 1 : .8, stroke: hatch ? c : "#fff", dash: hatch ? "5 4" : "", rx: 2, sw: hatch ? 2 : 1 });
        s += t(x + 50, (y + sy(acc)) / 2 + 5, label, { anchor: "middle", size: 12.5, bold: true, color: hatch ? c : "#fff" });
        acc += v;
      });
      s += t(x + 50, B + 22, name, { anchor: "middle", bold: true, size: 13 });
    };
    col(110, "開 M1 + M2", [[12, "M1 6 件 × 2", C.blue], [12, "M2 4 件 × 3", C.blue], [F, "f", C.acc, true], [F, "f", C.acc, true]]);
    col(310, "只開 M3", [[50, "M3 10 件 × 5", C.gold], [F, "f", C.acc, true]]);
    s += line(80, B, 440, B, { color: "#555", sw: 1.2 });
    s += t(160, B + 40, "總成本 24 + 2f", { anchor: "middle", size: 12.5, color: C.muted }) + t(360, B + 40, "總成本 50 + f", { anchor: "middle", size: 12.5, color: C.muted });
    return svg(520, 325, s);
  }

  // (y₁, y₂) 平面：兩台機台的開機變數（碩士生層範例 2、練習 1、2）。
  function ySquare(o = {}) {
    const P = plot({ w: 420, h: 380, x: [0, 1.15], y: [0, 1.15], xt: [0, 0.5, 1], yt: [0, 0.5, 1], xl: "y₁（M1 開機）", yl: "y₂（M2 開機）", L: 56, R: 30 });
    let s = P.s;
    s += area([[P.sx(1), P.sy(2 / 3)], [P.sx(1), P.sy(1)], [P.sx(2 / 3), P.sy(1)]], { fill: C.acc, op: .2, stroke: C.acc });
    s += line(P.sx(2 / 3), P.sy(1), P.sx(1), P.sy(2 / 3), { color: C.acc, sw: 2 }) + t(P.sx(0.6), P.sy(1.08), "y₁ + y₂ ≥ 10/6（產能要夠做 10 件）", { anchor: "end", size: 12.5, color: C.acc, bold: true });
    s += line(P.sx(0.62), P.sy(1.06), P.sx(0.8), P.sy(0.88), { color: C.acc, sw: 1, dash: "3 3" });
    [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(([a, b]) => { const ok = a && b; s += dot(P.sx(a), P.sy(b), { r: 7, fill: ok ? C.green : "#fff", stroke: ok ? "#fff" : C.muted }); });
    s += t(P.sx(1) - 14, P.sy(1) - 14, "兩台都開", { size: 12, color: C.green, bold: true, anchor: "end" });
    if (o.frac) s += dot(P.sx(5 / 6), P.sy(5 / 6), { r: 7, fill: C.blue }) + line(P.sx(5 / 6), P.sy(5 / 6), P.sx(0.55), P.sy(0.6), { color: C.blue, sw: 1, dash: "3 3" }) + t(P.sx(0.55) - 4, P.sy(0.6) + 16, "鬆弛解：各開 0.83 台", { anchor: "end", size: 12.5, color: C.blue, bold: true });
    if (o.cut) s += `<circle cx="${P.sx(1)}" cy="${P.sy(1)}" r="16" fill="none" stroke="${C.purple}" stroke-width="2.5" stroke-dasharray="5 3"/>` + t(P.sx(1) + 6, P.sy(0.42), "切割 y₁ + y₂ ≥ 2", { anchor: "end", size: 12.5, color: C.purple, bold: true }) + t(P.sx(1) + 6, P.sy(0.42) + 17, "只留下右上角", { anchor: "end", size: 12.5, color: C.purple, bold: true }) + line(P.sx(1), P.sy(0.48), P.sx(1), P.sy(1) + 18, { color: C.purple, sw: 1, dash: "3 3" });
    return svg(P.w, P.h, s);
  }

  // 析取凸包的下界：C_max ≥ max(兩條線)，對 t 取最小（博士生層範例 2、練習 2）。
  function envelope(p1, p2, o) {
    const lo = Math.min(p1, p2) - 1, hi = p1 + p2 + 1;
    const P = plot({ x: [0, 1], y: [lo, hi], xt: [0, 0.25, 0.5, 0.75, 1], yt: Array.from({ length: hi - lo + 1 }, (_, i) => lo + i), xl: "t（J1 先做的比例）", yl: "C_max 下界（小時）" });
    const f1 = x => p1 + p2 - p2 * x, f2 = x => p2 + p1 * x;   // J1 先做的比例 t：J2 被推後 p1·t；J1 被推後 p2·(1 − t)
    let s = P.s;
    s += line(P.sx(0), P.sy(p1 + p2), P.sx(1), P.sy(p1 + p2), { color: C.green, dash: "7 5" }) + t(P.sx(1) - 4, P.sy(p1 + p2) - 8, `真解 ${p1 + p2}`, { anchor: "end", color: C.green, bold: true, size: 12.5 });
    s += line(P.sx(0), P.sy(o.bigm), P.sx(1), P.sy(o.bigm), { color: C.muted, dash: "7 5" }) + t(P.sx(0) + 6, P.sy(o.bigm) + 18, `Big-M 下界 ${o.bigm}`, { color: C.muted, bold: true, size: 12.5 });
    s += poly([[P.sx(0), P.sy(f1(0))], [P.sx(1), P.sy(f1(1))]], { color: C.blue, sw: 2, dash: "3 4" }) + poly([[P.sx(0), P.sy(f2(0))], [P.sx(1), P.sy(f2(1))]], { color: C.gold, sw: 2, dash: "3 4" });
    s += t(P.sx(0.7), P.sy(f1(0.7)) + 22, `J1 的完工 ${p1 + p2} − ${p2}t`, { anchor: "end", size: 12, color: C.blue, bold: true }) + t(P.sx(0.26), P.sy(f2(0.26)) - 12, `J2 的完工 ${p2} + ${p1}t`, { anchor: "end", size: 12, color: C.gold, bold: true });
    const ts = p1 / (p1 + p2), xs = [0, ts, 1];
    s += poly(xs.map(x => [P.sx(x), P.sy(Math.max(f1(x), f2(x)))]), { color: C.acc, sw: 3.5 });
    if (o.mark) s += dot(P.sx(ts), P.sy(f1(ts)), { r: 7, fill: C.acc }) + line(P.sx(ts), P.sy(f1(ts)) - 8, P.sx(ts), P.sy(f1(ts) + 1.05), { color: C.acc, sw: 1, dash: "3 3" }) + t(P.sx(ts), P.sy(f1(ts) + 1.2), `最低點 t = 3/8，下界 ${f1(ts)}`, { anchor: "middle", size: 12.5, color: C.acc, bold: true });
    else s += t(P.sx(0.5), P.T + 8, "橘線 = 兩條線較高的那條，找它的最低點", { anchor: "middle", size: 12.5, color: C.acc, bold: true });
    return svg(P.w, P.h, s);
  }

  // 倉庫選址的二分圖（博士生層範例 3、練習 3）。
  const COST = [[2, 6, 9, 7], [7, 3, 4, 8], [8, 7, 2, 3]], FIXED = [12, 10, 14];
  function sites(o) {
    const W = [80, 170, 260].map((y, i) => [120, y + 20]), Cu = [60, 140, 220, 300].map(y => [420, y + 10]);
    let s = t(260, 26, o.title, { anchor: "middle", bold: true, size: 14.5 });
    COST.forEach((row, i) => row.forEach((c, j) => {
      const on = o.edge(i, j);
      if (!on && o.hideOff) return;
      const [x1, y1] = W[i], [x2, y2] = Cu[j];
      s += line(x1 + 50, y1, x2 - 40, y2, { color: on ? C.acc : C.line, sw: on ? 3 : 1.2 });
      if (on) { const mx = x1 + 50 + (x2 - 40 - x1 - 50) * .72, my = y1 + (y2 - y1) * .72; s += rect(mx - 12, my - 11, 24, 20, { fill: "#fff", stroke: C.acc, rx: 5 }) + t(mx, my + 4, c, { anchor: "middle", bold: true, size: 12.5, color: C.acc }); }
    }));
    W.forEach(([x, y], i) => {
      const open = o.open ? o.open(i) : null;
      s += rect(x - 50, y - 22, 100, 44, { fill: open ? "#e6f3ea" : "#fff", stroke: open ? C.green : C.ink, sw: 2, rx: 8 }) + t(x, y - 2, `倉庫 ${i + 1}`, { anchor: "middle", bold: true }) + t(x, y + 14, o.wsub ? o.wsub(i) : `固定 ${FIXED[i]}`, { anchor: "middle", size: 11.5, color: C.muted });
    });
    Cu.forEach(([x, y], j) => { s += rect(x - 40, y - 18, 80, 36, { fill: C.soft, stroke: C.muted, rx: 18 }) + t(x, y + 5, `客戶 ${j + 1}`, { anchor: "middle", bold: true, size: 12.5 }); });
    return svg(520, 340, s);
  }

  // 幽靈產量：容差 × M（實務層範例 3、練習 3）。
  function ghost(o) {
    const A = FIG.arrows(["acc", "muted"]);
    let s = A.defs + t(260, 28, o.title, { anchor: "middle", bold: true, size: 14.5 });
    const card = (x, top, label, val, col) => rect(x - 75, top, 150, 64, { fill: "#fff", stroke: col, sw: 2, rx: 10 }) + t(x, top + 24, label, { anchor: "middle", size: 12, color: C.muted }) + t(x, top + 48, val, { anchor: "middle", size: 17, bold: true, color: col });
    s += card(90, 70, "solver 回報的 y", o.y, C.blue) + t(178, 108, "×", { anchor: "middle", size: 22, bold: true }) + card(265, 70, "M", o.M, C.gold) + t(352, 108, "=", { anchor: "middle", size: 22, bold: true }) + card(440, 70, "x 最多可以是", o.x, C.acc);
    s += t(90, 160, o.yNote, { anchor: "middle", size: 12, color: C.blue }) + t(440, 160, o.xNote, { anchor: "middle", size: 12, color: C.acc });
    if (o.fix) s += rect(40, 190, 440, 70, { fill: "#e6f3ea", stroke: C.green, rx: 10 }) + t(260, 218, "修法：M 改成產能 8 → x ≤ 8 × 0.000007 = 0.000056 件", { anchor: "middle", size: 13, bold: true, color: C.green }) + t(260, 242, "或改用指示限制，再加一條檢查「y = 0 的機台產量必須是 0」", { anchor: "middle", size: 12.5, color: C.green });
    return svg(520, o.fix ? 280 : 180, s);
  }

  FIG.render({
    // ---------- 大學生層練習 ----------
    "bm-e1": () => pickOne(),
    "bm-e2": el => BM.drawPlane(el, { cap: 8, M: 20, region: true }),
    "bm-e3": () => costBars(),

    // ---------- 碩士生層範例 ----------
    "bm-g-hull": el => BM.drawPlane(el, { cap: 8, M: 8, region: true }),
    "bm-g-cut": () => ySquare({ frac: true, cut: true }),
    "bm-g-seq": () => gantt({
      rows: ["LP 鬆弛", "真正排程"], T: 9, title: "z = 0.5 時，兩張工單可以疊在一起",
      bars: [
        { r: 0, s: 1, e: 4, label: "J1（3h）", color: C.blue, lanes: 2, lane: 0, op: .75 },
        { r: 0, s: 0, e: 5, label: "J2（5h）", color: C.gold, lanes: 2, lane: 1, op: .75 },
        { r: 1, s: 0, e: 3, label: "J1（3h）", color: C.blue },
        { r: 1, s: 3, e: 8, label: "J2（5h）", color: C.gold },
      ],
      marks: [{ at: 5, label: "鬆弛下界 5", color: C.muted, left: true }, { at: 8, label: "真解 8" }],
    }),
    // ---------- 碩士生層練習 ----------
    "bm-g1": () => ySquare({}),
    "bm-g2": () => ySquare({ cut: true }),
    "bm-g3": () => gantt({
      rows: ["J1 先做"], T: 11, title: "真正的排程：一台機台一次只能做一張",
      bars: [{ r: 0, s: 0, e: 4, label: "J1（4h）", color: C.blue }, { r: 0, s: 4, e: 10, label: "J2（6h）", color: C.gold }],
      marks: [{ at: 10, label: "真解 10", left: true }],
    }),

    // ---------- 博士生層 ----------
    "bm-d-env": () => envelope(3, 5, { bigm: 5, mark: true }),
    "bm-d-site": () => sites({ title: "最佳解：只開倉庫 2", edge: i => i === 1, open: i => i === 1 }),
    "bm-d1": () => {
      const L = 110, sx = v => L + v * 52, rows = [["M1", 2, 6], ["M2", 3, 6], ["M3", 5, 10]];
      let s = t(270, 26, "每件「全包成本」= 變動成本 + 固定成本 ÷ 產能（f = 10）", { anchor: "middle", bold: true, size: 14 });
      for (let v = 0; v <= 7; v++) s += line(sx(v), 44, sx(v), 230, { color: C.grid, sw: 1 }) + t(sx(v), 248, v, { anchor: "middle", size: 11.5, color: "#8a887d" });
      rows.forEach(([n, c, cap], i) => {
        const y = 60 + i * 58, sh = 10 / cap;
        s += t(L - 12, y + 25, `${n}（產能 ${cap}）`, { anchor: "end", bold: true, size: 12.5 });
        s += rect(sx(0), y, sx(c) - sx(0), 38, { fill: C.blue, op: .8, rx: 3 }) + t((sx(0) + sx(c)) / 2, y + 24, `變動 ${c}`, { anchor: "middle", size: 12, color: "#fff", bold: true });
        s += rect(sx(c), y, sx(c + sh) - sx(c), 38, { fill: C.gold, op: .8, rx: 3 }) + t((sx(c) + sx(c + sh)) / 2, y + 24, fmt(sh), { anchor: "middle", size: 12, color: "#fff", bold: true });
        s += t(sx(c + sh) + 8, y + 24, `≈ ${(c + sh).toFixed(2)}`, { size: 12.5, bold: true });
      });
      s += t(sx(7), 272, "千元／件", { anchor: "end", size: 12, color: C.muted });
      return svg(540, 285, s);
    },
    "bm-d2": () => envelope(4, 6, { bigm: 6, mark: false }),
    "bm-d3": () => sites({
      title: "LP 鬆弛：每個客戶找最便宜的倉庫", edge: (i, j) => COST[i][j] === Math.min(...COST.map(r => r[j])), hideOff: false,
      wsub: i => `y${"₁₂₃"[i]} = 服務數 ÷ 4`,
    }),

    // ---------- 實務層 ----------
    "bm-p-m": () => {
      const B = 250, sy = v => B - v * 4.2;
      let s = t(260, 26, "M = 兩種上限取比較小的那個（示意數字）", { anchor: "middle", bold: true, size: 14.5 });
      let acc = 0;
      [[30, "加工時間總和 30h", C.blue], [5, "換線 5h", C.gold]].forEach(([v, n, col]) => { const y = sy(acc + v); s += rect(110, y, 100, sy(acc) - y, { fill: col, op: .8, rx: 2 }) + t(160, (y + sy(acc)) / 2 + 5, n, { anchor: "middle", size: 12, bold: true, color: "#fff" }); acc += v; });
      s += rect(290, sy(40), 100, B - sy(40), { fill: C.grey, op: .7, rx: 2 }) + t(340, sy(20) + 5, "工作日曆 40h", { anchor: "middle", size: 12.5, bold: true, color: "#fff" });
      s += line(90, sy(35), 540, sy(35), { color: C.acc, dash: "7 5" }) + t(540, sy(35) - 8, "M = min(35, 40) = 35", { anchor: "end", size: 13, bold: true, color: C.acc });
      s += t(160, B + 22, "這週真的要做的", { anchor: "middle", size: 12.5, bold: true }) + t(340, B + 22, "機台最多能開多久", { anchor: "middle", size: 12.5, bold: true }) + line(80, B, 540, B, { color: "#555", sw: 1.2 });
      return svg(560, 290, s);
    },
    "bm-p-scale": () => {
      const P = plot({ x: [0, 3], y: [10, 1e5], log: true, yt: [10, 100, 1000, 10000, 100000], yf: y => (y >= 1e4 ? `${y / 1e4} 萬` : String(y)), xt: [], yl: "排序變數 z 的個數（每格 ×10）", L: 70 });
      let s = P.s;
      [[0.5, 10, 45, "MILP", C.green], [1.5, 50, 1225, "CP-SAT", C.blue], [2.5, 300, 44850, "Tabu", C.acc]].forEach(([x, n, z, m, col]) => {
        const y = P.sy(z);
        s += rect(P.sx(x) - 40, y, 80, P.B - y, { fill: col, op: .82, rx: 3 }) + t(P.sx(x), y - 8, z.toLocaleString("en-US"), { anchor: "middle", bold: true, color: col });
        s += t(P.sx(x), P.B + 20, `${n} 張工單`, { anchor: "middle", bold: true, size: 12.5 }) + t(P.sx(x), P.B + 38, `建議：${m}`, { anchor: "middle", size: 12, color: col });
      });
      return svg(P.w, P.h + 10, s);
    },
    "bm-p-ghost": () => ghost({ title: "看起來是 0，乘上大 M 就不是 0", y: "0.000007", M: "1,000,000", x: "7 件", yNote: "比容差小 → 當成 0", xNote: "沒開機卻生產 7 件", fix: true }),
    "bm-p1": () => {
      const n = 6, cx = 260, cy = 165, r = 110, pts = Array.from({ length: n }, (_, i) => [cx + r * Math.cos(-Math.PI / 2 + i * 2 * Math.PI / n), cy + r * Math.sin(-Math.PI / 2 + i * 2 * Math.PI / n)]);
      let s = t(260, 26, "6 張工單：每兩張一條線 = 一個排序開關", { anchor: "middle", bold: true, size: 14.5 });
      pts.forEach((a, i) => pts.forEach((b, j) => { if (j > i) s += line(a[0], a[1], b[0], b[1], { color: C.blue, sw: 1.6 }); }));
      pts.forEach((p, i) => { s += dot(p[0], p[1], { r: 15, fill: C.gold }) + t(p[0], p[1] + 5, `J${i + 1}`, { anchor: "middle", size: 11.5, bold: true, color: "#fff" }); });
      s += t(260, 310, "6 張已經有 15 條線；工單變多，線的數量長得比工單快得多", { anchor: "middle", size: 12.5, color: C.muted });
      return svg(520, 325, s);
    },
    "bm-p2": () => {
      const L = 80, sx = h => L + h * 11, y = 80;
      let s = t(270, 26, "把這週的工作排成一條，和工作日曆比長短", { anchor: "middle", bold: true, size: 14.5 });
      let x = 0;
      [[3, "3h"], [1, "換"], [5, "5h"], [1, "換"], [2, "2h"], [1, "換"], [6, "6h"]].forEach(([h, n]) => {
        const job = n !== "換";
        s += rect(sx(x), y, sx(x + h) - sx(x) - 1, 40, { fill: job ? C.blue : C.gold, op: .82, rx: 3 }) + t((sx(x) + sx(x + h)) / 2, y + 25, n, { anchor: "middle", size: job ? 12 : 10, bold: true, color: "#fff" });
        x += h;
      });
      s += t(L - 10, y + 25, "要做的", { anchor: "end", bold: true, size: 12.5 });
      s += rect(sx(0), 150, sx(40) - sx(0), 40, { fill: C.grey, op: .6, rx: 3 }) + t((sx(0) + sx(40)) / 2, 175, "工作日曆 40 小時", { anchor: "middle", bold: true, size: 12.5, color: "#fff" }) + t(L - 10, 175, "能開的", { anchor: "end", bold: true, size: 12.5 });
      for (let h = 0; h <= 40; h += 5) s += t(sx(h), 214, h, { anchor: "middle", size: 11.5, color: "#8a887d" });
      s += t(sx(40), 234, "小時", { anchor: "end", size: 12, color: C.muted }) + t(280, 256, "藍色 = 加工，黃色 = 兩張之間最多 1 小時的換線", { anchor: "middle", size: 12, color: C.muted });
      return svg(560, 268, s);
    },
    "bm-p3": () => ghost({ title: "容差 × M = 漏洞有多大", y: "0.00001", M: "1,000,000", x: "？件", yNote: "容差：比這小就當成 0", xNote: "最多被偷偷排幾件？" }),
  });
})();
