// Dijkstra 課：每個範例與練習的示意圖。用到課程頁面裡的 NODES、EDGES、G、RUN、BEST、NEG、JN、JE。
(() => {
  const { C, svg, t, fmt, rect, line, dot, plot, poly, area, gantt, boxes, heat } = FIG;
  const ALL = new Set(NODES.map(n => n.id));
  const FIN = RUN.trace[RUN.trace.length - 1];
  const withEdge = (match, patch, edges = EDGES) => edges.map(e => (match(e) ? { ...e, ...patch } : e));
  const isEdge = (a, b) => e => (e.u === a && e.v === b) || (e.u === b && e.v === a);
  const named = names => NODES.map(n => ({ ...n, name: names[n.id] !== undefined ? names[n.id] : n.name }));

  // 兩張工單、兩台機台的甘特圖（實務層範例 2、3）。
  const J1 = C.blue, J2 = C.gold;
  const ganttJ1First = () => gantt({
    rows: ["M1", "M2"], T: 11, title: "兩台機台都是 J1 先做（橘框 = 關鍵路徑）",
    bars: [
      { r: 0, s: 0, e: 3, label: "J1（3h）", color: J1, crit: true },
      { r: 0, s: 3, e: 5, label: "J2（2h）", color: J2, crit: true },
      { r: 1, s: 3, e: 5, label: "J1（2h）", color: J1 },
      { r: 1, s: 5, e: 9, label: "J2（4h）", color: J2, crit: true },
    ],
    marks: [{ at: 9, label: "完工 9 小時", left: true }],
  });

  // 前後關係圖：方塊是工序，實線箭頭 = 同一張工單的下一道，虛線箭頭 = 同一台機台排在後面。
  const dag = transfer => boxes({
    w: 520, h: 300, title: "J2 先做：誰要等誰？",
    nodes: [
      { id: "a", x: 110, y: 90, label: "J2 在 M1", sub: "2 小時", color: J2 },
      { id: "b", x: 110, y: 220, label: "J1 在 M1", sub: "3 小時", color: J1 },
      { id: "c", x: 400, y: 90, label: "J2 在 M2", sub: "4 小時", color: J2 },
      { id: "d", x: 400, y: 220, label: "J1 在 M2", sub: "2 小時", color: J1 },
    ],
    links: [
      { u: "a", v: "c", label: transfer ? "同工單 +1 搬運" : "同工單", color: "ink" },
      { u: "b", v: "d", label: transfer ? "同工單 +1 搬運" : "同工單", color: "ink", dy: 28 },
      { u: "a", v: "b", label: "同機台", color: "muted", dash: "6 4", dx: -34 },
      { u: "c", v: "d", label: "同機台", color: "muted", dash: "6 4", dx: 34 },
    ],
    notes: [{ x: 260, y: 290, s: "實線：同一張工單的下一道工序　虛線：同一台機台排在後面" }],
  });

  // 時間與耗電的 Pareto 前緣（博士生層範例 2）。
  function pareto() {
    const P = plot({ x: [12, 16], y: [0, 15], xt: [12, 13, 14, 15, 16], yt: [0, 5, 10, 15], xl: "時間（分鐘）", yl: "耗電" });
    const pts = [[13, 13, "S–B–A–C–D–T"], [14, 11, "S–A–C–D–T"], [15, 5, "S–B–D–T"]];
    let s = P.s + area([[P.sx(12), P.sy(0)], [P.sx(12), P.sy(10)], [P.sx(16), P.sy(10)], [P.sx(16), P.sy(0)]], { fill: C.green, op: .1 });
    s += line(P.sx(12), P.sy(10), P.sx(16), P.sy(10), { color: C.green, dash: "7 5" }) + t(P.sx(12) + 8, P.sy(10) + 20, "電量上限 R = 10（綠色區域內才可行）", { color: C.green, bold: true });
    s += poly(pts.map(p => [P.sx(p[0]), P.sy(p[1])]), { color: C.grey, dash: "4 4", sw: 2 });
    pts.forEach(([x, y, name], i) => {
      const ok = y <= 10;
      s += dot(P.sx(x), P.sy(y), { r: ok ? 8 : 6.5, fill: ok ? C.acc : C.blue });
      s += t(P.sx(x) + (i === 2 ? -12 : 12), P.sy(y) + (i === 2 ? -12 : 5), `(${x} 分, ${y} 電) ${name}`, { size: 12, color: ok ? C.acc : C.blue, bold: ok, anchor: i === 2 ? "end" : "start" });
    });
    s += t(P.sx(15) - 12, P.sy(5) + 22, "上限 10 以內只剩這張 → 15 分鐘", { anchor: "end", size: 12, color: C.acc });
    return svg(P.w, P.h, s);
  }

  // 陣列版 vs 堆積版的比較次數（碩士生層範例 3），縱軸是對數刻度。
  function opsChart() {
    const P = plot({ x: [0, 4], y: [1, 1e9], log: true, yt: [1, 1e2, 1e4, 1e6, 1e8], yf: y => (y === 1 ? "1" : `10<tspan dy="-6" font-size="9">${Math.log10(y)}</tspan>`), yl: "比較次數（每格 ×100）", B: 56 });
    const groups = [{ x: 1, name: "本課小圖 V=6, E=9", a: 36, h: 39 }, { x: 3, name: "廠區路網 V=10,000, E=40,000", a: 1e8, h: 6.6e5 }];
    let s = P.s;
    const lab = v => (v >= 1e8 ? `${fmt(v / 1e8)} 億` : v >= 1e4 ? `${fmt(v / 1e4)} 萬` : fmt(v));
    groups.forEach(g => {
      [[g.a, "陣列 V²", C.acc, -34], [g.h, "堆積 (V+E)logV", C.blue, 4]].forEach(([v, n, col, dx]) => {
        const x = P.sx(g.x) + dx, y = P.sy(v);
        s += rect(x, y, 30, P.B - y, { fill: col, op: .85, rx: 3 }) + t(x + 15, y - 6, lab(v), { anchor: "middle", size: 12, bold: true, color: col });
      });
      s += t(P.sx(g.x), P.B + 20, g.name, { anchor: "middle", size: 12.5, bold: true });
    });
    s += rect(P.L + 12, P.T - 4, 12, 12, { fill: C.acc, rx: 2 }) + t(P.L + 30, P.T + 7, "陣列版", { size: 12 }) + rect(P.L + 90, P.T - 4, 12, 12, { fill: C.blue, rx: 2 }) + t(P.L + 108, P.T + 7, "堆積版（heapq）", { size: 12 });
    return svg(P.w, P.h, s);
  }

  // Bellman–Ford：5 輪 × 18 條有向弧的格子（碩士生層練習 3）。
  function bfGrid() {
    const cols = 18, rows = 5, cw = 22, L = 84, T = 58;
    let s = t(L + cols * cw / 2, 26, "每一格 = 鬆弛一條有向弧一次", { anchor: "middle", bold: true, size: 14 });
    s += t(L + cols * cw / 2, 46, "← 9 條雙向走道 = 18 條有向弧 →", { anchor: "middle", size: 12, color: C.muted });
    for (let r = 0; r < rows; r++) {
      s += t(L - 10, T + r * cw + 15, `第 ${r + 1} 輪`, { anchor: "end", size: 12 });
      for (let c = 0; c < cols; c++) s += rect(L + c * cw + 2, T + r * cw + 2, cw - 4, cw - 4, { fill: r % 2 ? C.blue : C.green, op: .55, rx: 3 });
    }
    s += t(L + cols * cw / 2, T + rows * cw + 26, "最多跑 V − 1 = 5 輪（每輪把 18 條弧全部檢查一次）", { anchor: "middle", size: 12.5, color: C.muted });
    return svg(L + cols * cw + 20, T + rows * cw + 40, s);
  }

  // 負權重反例：Dijkstra 太早蓋章（碩士生層範例 1）。
  const negFrames = [
    { opts: { dist: { S: 0, A: 2, B: 3 }, done: new Set(["S"]), cur: "S", title: "第 1 輪：從 S 出發，A = 2、B = 3" }, cap: "S 先確定。往外看：A 暫定 2，B 暫定 3。" },
    { opts: { dist: { S: 0, A: 2, B: 3 }, done: new Set(["S", "A"]), cur: "A", title: "第 2 輪：A 的 2 最小，蓋章！" }, cap: "A 被蓋章為 2，Dijkstra 從此不再改它。" },
    { opts: { dist: { S: 0, A: 2, B: 3 }, done: new Set(["S", "A", "B"]), cur: "B", relax: { edge: 2, ok: false }, title: "第 3 輪：B → A 只要 3 + (−2) = 1" }, cap: "處理 B 才發現 S → B → A 只要 1，比 2 還快，可是 A 已經蓋章，<b>來不及改</b>。" },
    { opts: { dist: { S: 0, A: 1, B: 3 }, path: ["S", "B", "A"], title: "真正最短：S → B → A = 1" }, cap: "負數的路會「倒賺」時間，所以「先到」不代表「最快」。這就是 Dijkstra 要求權重 ≥ 0 的原因。" },
  ];

  FIG.render({
    // ---------- 大學生層練習 ----------
    "dj-e1": el => GR.draw(el, { nodes: NODES, edges: withEdge(isEdge("C", "D"), { label: "✕", color: C.grey, dash: true }) },
      { dist: { S: 0, B: 2, A: 3, C: 8, D: Infinity, T: Infinity }, done: new Set(["S", "B", "A", "C"]), title: "C–D 封閉（虛線），前 4 個點不受影響" }),
    "dj-e2": el => GR.draw(el, { nodes: NODES, edges: withEdge(isEdge("A", "C"), { w: 7, color: C.gold }) }, { title: "A–C 從 5 分鐘變 7 分鐘（黃色）" }),
    "dj-e3": el => GR.draw(el, { nodes: NODES, edges: withEdge(isEdge("A", "B"), { label: "w" }, withEdge(isEdge("S", "A"), { color: C.blue })) },
      { path: ["S", "B", "A"], title: "到 A 的兩種走法：2 + w 對上 4" }),

    // ---------- 碩士生層範例 ----------
    "dj-g-neg": el => createStepper(el.appendChild(document.createElement("div")), negFrames, (sc, f) => GR.draw(sc, NEG, f.opts), { interval: 1600 }),
    "dj-g-cert": el => GR.draw(el, G, { dist: FIN.dist, done: ALL, path: BEST, title: "橘色每一段都剛好「d 差 = 走道時間」" }),
    "dj-g-ops": () => opsChart(),
    // ---------- 碩士生層練習 ----------
    "dj-g1": el => GR.draw(el, NEG, { title: "只能順著箭頭走；B → A 是 −2" }),
    "dj-g2": el => GR.draw(el, G, { dist: FIN.dist, done: ALL, title: "用每個點的 d，逐條檢查 9 條走道" }),
    "dj-g3": () => bfGrid(),

    // ---------- 博士生層 ----------
    "dj-d-pareto": () => pareto(),
    "dj-d1": el => GR.draw(el, { nodes: JN, edges: JE.map(e => (e.u === "A" && e.v === "C" ? { ...e, w: -4 } : e)) }, { title: "A → C 改成回充 4 單位（−4）" }),
    "dj-d2": el => {
      const energy = { "A|S": 2, "B|S": 3, "A|B": 1, "A|C": 6, "B|C": 2, "B|D": 1, "C|D": 2, "C|T": 3, "D|T": 1 };
      const k = e => [e.u, e.v].sort().join("|");
      GR.draw(el, { nodes: NODES, edges: EDGES.map(e => ({ ...e, label: `${e.w}/${energy[k(e)]}` })) }, { title: "邊上：時間（分）/ 耗電" });
    },
    "dj-d3": el => GR.draw(el, G, { path: BEST, title: "第 1 短：S → B → A → C → D → T = 13 分鐘" }),

    // ---------- 實務層 ----------
    "dj-p-matrix-graph": el => GR.draw(el, { nodes: named({ S: "M1 機台", C: "M2 機台", T: "M3 機台" }), edges: EDGES }, { title: "機台放在 S、C、T 三個路口" }),
    "dj-p-matrix": () => heat({ labels: ["M1", "M2", "M3"], vals: [[0, 8, 13], [8, 0, 5], [13, 5, 0]], title: "搬運時間矩陣（分鐘）" }),
    "dj-p-gantt": () => ganttJ1First(),
    "dj-p-gantt-tr": () => gantt({
      rows: ["M1", "搬運中", "M2"], T: 11, title: "M1 → M2 要搬運 1 小時（虛線框）",
      bars: [
        { r: 0, s: 0, e: 3, label: "J1（3h）", color: J1, crit: true },
        { r: 0, s: 3, e: 5, label: "J2（2h）", color: J2, crit: true },
        { r: 1, s: 3, e: 4, label: "J1", ghost: true },
        { r: 1, s: 5, e: 6, label: "J2", ghost: true },
        { r: 2, s: 4, e: 6, label: "J1（2h）", color: J1 },
        { r: 2, s: 6, e: 10, label: "J2（4h）", color: J2, crit: true },
      ],
      marks: [{ at: 9, label: "原本 9", color: C.muted, left: true }, { at: 10, label: "完工 10" }],
    }),
    "dj-p1": el => GR.draw(el, { nodes: named({ S: "", A: "M1 機台", D: "M2 機台", T: "" }), edges: EDGES }, { title: "M1 在 A、M2 在 D：最快要走幾分鐘？" }),
    "dj-p2": () => dag(false),
    "dj-p3": () => dag(true),
  });
})();
