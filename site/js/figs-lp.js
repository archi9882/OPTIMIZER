// LP 最佳頂點課：每個範例與練習的示意圖。用到課程頁面裡的 C1、C2、C3、CONS、c、sol、vtx、ACC。
(() => {
  const { C, svg, t, fmt, rect, line, dot, plot, poly, area, boxes } = FIG;
  const pt = (p, label, color, bold) => ({ p, label, color: color || C.ink, bold, r: bold ? 7 : 5 });

  // 「工時價值 vs 利潤」長條：左邊是產品的利潤，右邊是它用掉的工時乘上價格。segs: [{ label, v, color, unknown }]
  function cover(items, title) {
    const w = 580, h = 330, B = 270, T = 60, top = 6.5, sy = v => B - v / top * (B - T);
    let s = t(w / 2, 26, title, { anchor: "middle", bold: true, size: 14.5 });
    for (let v = 0; v <= 6; v += 1) s += line(50, sy(v), w - 20, sy(v), { color: C.grid, sw: 1 }) + t(42, sy(v) + 4, v, { anchor: "end", size: 11.5, color: "#8a887d" });
    s += t(44, T - 12, "千元", { anchor: "end", size: 11.5, color: C.muted });
    items.forEach((it, i) => {
      const x0 = 80 + i * 250;
      s += rect(x0, sy(it.profit), 56, B - sy(it.profit), { fill: C.green, op: .85, rx: 3 }) + t(x0 + 28, sy(it.profit) - 6, `利潤 ${it.profit}`, { anchor: "middle", bold: true, color: C.green, size: 12.5 });
      let acc = 0;
      it.segs.forEach(sg => {
        const y1 = sy(acc + sg.v), hh = sy(acc) - y1;
        s += sg.unknown ? rect(x0 + 70, y1, 56, hh, { fill: "#fff", stroke: C.acc, dash: "5 4", rx: 3 }) + t(x0 + 98, y1 + hh / 2 + 5, "?", { anchor: "middle", bold: true, size: 16, color: C.acc })
          : hh > 0.5 ? rect(x0 + 70, y1, 56, hh, { fill: sg.color, op: .8, rx: 3 }) : "";
        s += t(x0 + 132, hh > 0.5 ? y1 + hh / 2 + 4 : sy(acc) - 2, sg.label, { size: 11.5, color: sg.unknown ? C.acc : sg.color });
        acc += sg.v;
      });
      s += line(x0 - 6, B, x0 + 132, B, { color: "#555", sw: 1.2 }) + t(x0 + 63, B + 22, it.name, { anchor: "middle", bold: true, size: 13.5 });
    });
    return svg(w, h, s);
  }

  // 影子價格的適用範圍：最大利潤 z 隨烤漆產能 b₃ 的變化。
  const zOf = b => (b <= 12 ? 2.5 * b : b <= 24 ? b + 18 : 42);
  function zCurve(o = {}) {
    const P = plot({ x: [0, 30], y: [0, 48], xt: [0, 6, 12, 18, 24, 30], yt: [0, 12, 24, 36, 48], xl: "烤漆產能 b₃（小時）", yl: "最大利潤 z（千元）" });
    let s = P.s;
    if (o.band) s += area([[P.sx(12), P.T], [P.sx(24), P.T], [P.sx(24), P.B], [P.sx(12), P.B]], { fill: C.gold, op: .13 }) + t(P.sx(18), P.T + 16, "影子價格 = 1 的範圍", { anchor: "middle", color: "#9a6a0c", bold: true, size: 12.5 });
    const pts = [0, 12, 24, 30].map(b => [P.sx(b), P.sy(zOf(b))]);
    s += poly(pts, { color: C.blue, sw: 3.5 });
    if (o.slopes) s += t(P.sx(6) + 6, P.sy(15) - 8, "斜率 2.5", { size: 12, color: C.blue }) + t(P.sx(20.5) - 8, P.sy(38.5) - 12, "斜率 1", { size: 12, color: C.blue }) + t(P.sx(27), P.sy(42) - 10, "斜率 0", { size: 12, color: C.blue, anchor: "middle" });
    if (o.wrong) s += poly([[P.sx(24), P.sy(42)], [P.sx(30), P.sy(48)]], { color: C.acc, sw: 2, dash: "6 5" }) + t(P.sx(30) - 4, P.sy(42) + 20, "以為一直漲？", { anchor: "end", color: C.acc, size: 12 });
    s += dot(P.sx(18), P.sy(36), { fill: C.ink }) + t(P.sx(18) + 8, P.sy(36) + 18, "現在：18 小時、z = 36", { size: 12 });
    if (o.kink) s += dot(P.sx(24), P.sy(42), { fill: C.acc, r: 7 }) + t(P.sx(24) - 6, P.sy(42) - 12, "從這裡開始變平：b₃ = ?", { anchor: "end", size: 12.5, color: C.acc, bold: true });
    return svg(P.w, P.h, s);
  }

  // 加班的收益與成本（實務層練習 3）。
  function overtime() {
    const P = plot({ x: [18, 30], y: [0, 13], xt: [18, 20, 22, 24, 26, 28, 30], yt: [0, 2, 4, 6, 8, 10, 12], xl: "烤漆產能 b₃（小時）", yl: "比 18 小時多出的金額（千元）" });
    let s = P.s;
    s += poly([[P.sx(18), P.sy(0)], [P.sx(30), P.sy(12)]], { color: C.grey, sw: 2, dash: "6 5" }) + t(P.sx(29.6), P.sy(12) + 18, "誤算：影子價格 × 加班時數", { anchor: "end", size: 12, color: C.muted });
    s += poly([[P.sx(18), P.sy(0)], [P.sx(24), P.sy(6)], [P.sx(30), P.sy(6)]], { color: C.blue, sw: 3.5 }) + t(P.sx(25), P.sy(6) - 10, "真正多賺的利潤", { size: 12.5, color: C.blue, bold: true });
    s += poly([[P.sx(18), P.sy(0)], [P.sx(30), P.sy(7.2)]], { color: C.acc, sw: 3 }) + t(P.sx(25), P.sy(4.2) + 22, "加班費 0.6 × 時數", { size: 12.5, color: C.acc, bold: true });
    s += line(P.sx(30), P.T, P.sx(30), P.B, { color: C.ink, sw: 1.2, dash: "3 4" });
    return svg(P.w, P.h, s);
  }

  // Klee–Minty：n = 2（正方形）與 n = 3（立方體）上，Dantzig 規則走過每一個角。
  function kleeMinty() {
    const A = FIG.arrows(["acc"]);
    let s = A.defs;
    const draw = (verts, edges, path, ox, title) => {
      s += t(ox + 110, 28, title, { anchor: "middle", bold: true, size: 14 });
      edges.forEach(([a, b]) => { s += line(verts[a][0] + ox, verts[a][1], verts[b][0] + ox, verts[b][1], { color: C.line, sw: 2 }); });
      path.forEach((v, i) => {
        if (i) {
          const a = verts[path[i - 1]], b = verts[v], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), k = 10 / L;
          s += line(a[0] + ox + dx * k, a[1] + dy * k, b[0] + ox - dx * k, b[1] - dy * k, { color: C.acc, sw: 3, marker: A.m("acc") });
        }
      });
      path.forEach((v, i) => { const p = verts[v]; s += dot(p[0] + ox, p[1], { r: 9, fill: i === 0 ? C.ink : i === path.length - 1 ? C.green : C.acc }) + t(p[0] + ox, p[1] + 4, i, { anchor: "middle", size: 11, color: "#fff", bold: true }); });
    };
    const sq = { "00": [30, 260], "10": [190, 250], "11": [175, 120], "01": [45, 90] };
    draw(sq, [["00", "10"], ["10", "11"], ["11", "01"], ["01", "00"]], ["00", "10", "11", "01"], 0, "n = 2：走 3 步");
    const cube = {};
    for (const a of [0, 1]) for (const b of [0, 1]) for (const c of [0, 1]) cube[`${a}${b}${c}`] = [20 + a * 140 + c * 62, 280 - b * 130 - c * 70];
    const ce = [];
    Object.keys(cube).forEach(k => [0, 1, 2].forEach(i => { if (k[i] === "0") ce.push([k, k.slice(0, i) + "1" + k.slice(i + 1)]); }));
    draw(cube, ce, ["000", "100", "110", "010", "011", "111", "101", "001"], 270, "n = 3：走 7 步");
    s += t(260, 318, "數字 = 第幾次樞紐；黑點出發，綠點是最佳解。每個角都被走過一次。", { anchor: "middle", size: 12, color: C.muted });
    return svg(520, 330, s);
  }

  FIG.render({
    // ---------- 大學生層練習 ----------
    "lp-e1": el => {
      const c1 = { ...C1, b: 1, label: "工站 1：x ≤ 1（維修中）" }, cons = [c1, C2, C3];
      LPG.draw(el, { cons, shade: "region", points: LPG.vertices(cons).map(p => pt(p, "")) });
    },
    "lp-e2": el => LPG.draw(el, { cons: [C1, C2, C3, { a: [3, 2], b: 19, color: "#9b98a8", label: "烤漆加到 19 小時" }], shade: "region",
      points: [pt([2, 6], "原本最佳 (2, 6)", ACC, true), pt([7 / 3, 6], "", C.blue)], trail: [[2, 6], [7 / 3, 6]] }),
    "lp-e3": el => LPG.draw(el, { cons: CONS, shade: "region", obj: { c, z: 36 }, dash: true, trail: [[2, 6], [4, 3]], points: [pt([2, 6], "(2, 6)", ACC, true), pt([4, 3], "(4, 3)", C.ink, true)] }),

    // ---------- 碩士生層範例 ----------
    "lp-g-dual": () => cover([
      { name: "產品 A（1 件）", profit: 3, segs: [{ label: "A 線 1h × 0", v: 0, color: C.green }, { label: "烤漆 3h × 1 = 3", v: 3, color: C.purple }] },
      { name: "產品 B（1 件）", profit: 5, segs: [{ label: "B 線 2h × 1.5 = 3", v: 3, color: C.gold }, { label: "烤漆 2h × 1 = 2", v: 2, color: C.purple }] },
    ], "工時標價 u = (0, 1.5, 1)：用掉的工時值多少錢？"),
    "lp-g-cs": el => LPG.draw(el, { cons: CONS, shade: "region", trail: [[2, 6], [4, 6]], points: [pt([2, 6], "最佳 (2, 6)", ACC, true), pt([4, 6], "A 線上限：還剩 2 小時", C.green)] }),
    "lp-g-count": el => LPG.draw(el, { cons: CONS, shade: "region", points: sol.vertices.map(p => pt(p, LPG.ptLabel(p), C.green)) }),
    // ---------- 碩士生層練習 ----------
    "lp-g1": () => cover([
      { name: "產品 B（1 件）", profit: 6, segs: [{ label: "B 線 2h × u₂", v: 4, unknown: true }, { label: "烤漆 2h × 1 = 2", v: 2, color: C.purple }] },
    ], "B 的利潤變 6：工時價值要剛好補滿"),
    "lp-g2": el => LPG.draw(el, { cons: CONS }),
    "lp-g3": () => {
      const L = 60, B = 260, sx = h => L + h * 12.5, sy = v => B - v * 60;
      const parts = [[0, 4, 3, "A 線", C.green], [4, 16, 2.5, "B 線", C.gold], [16, 34, 0, "烤漆", C.purple]];
      let s = t(260, 26, "租金 = 工時（寬）× 每小時價格（高）", { anchor: "middle", bold: true, size: 14.5 });
      for (let v = 0; v <= 3; v += 1) s += line(L, sy(v), sx(34), sy(v), { color: C.grid, sw: 1 }) + t(L - 8, sy(v) + 4, v, { anchor: "end", size: 11.5, color: "#8a887d" });
      parts.forEach(([a, b, u, n, col]) => {
        s += rect(sx(a) + 1, sy(u), sx(b) - sx(a) - 2, B - sy(u), { fill: col, op: .7, rx: 2 });
        s += t((sx(a) + sx(b)) / 2, B + 20, `${n} ${b - a}h`, { anchor: "middle", size: 12, bold: true }) + t((sx(a) + sx(b)) / 2, (u ? sy(u) : B) - 8, `價格 ${u}`, { anchor: "middle", size: 12, color: col, bold: true });
      });
      s += line(L, B, sx(34), B, { color: "#555", sw: 1.2 }) + t(L - 4, 52, "千元／小時", { size: 11.5, color: C.muted });
      return svg(520, 300, s);
    },

    // ---------- 博士生層 ----------
    "lp-d-degen": el => LPG.draw(el, { cons: [C1, C2, C3, { a: [1, 1], b: 8, color: "#2a6f97", label: "包裝線：x + y ≤ 8" }], shade: "region", points: [pt([2, 6], "三條線擠在 (2, 6)", ACC, true)] }),
    "lp-d1": () => boxes({
      w: 520, h: 250, title: "基底有 4 個位置",
      nodes: [
        { id: "x", x: 80, y: 80, w: 90, label: "x = 2", sub: "一定在", color: C.green, fill: "#e6f3ea" },
        { id: "y", x: 200, y: 80, w: 90, label: "y = 6", sub: "一定在", color: C.green, fill: "#e6f3ea" },
        { id: "s1", x: 320, y: 80, w: 90, label: "s₁ = 2", sub: "一定在", color: C.green, fill: "#e6f3ea" },
        { id: "q", x: 440, y: 80, w: 90, label: "？", sub: "挑一個", color: C.acc, dash: "6 4" },
        { id: "s2", x: 160, y: 200, w: 110, label: "s₂ = 0", sub: "B 線沒剩", color: C.grey },
        { id: "s3", x: 300, y: 200, w: 110, label: "s₃ = 0", sub: "烤漆沒剩", color: C.grey },
        { id: "s4", x: 440, y: 200, w: 110, label: "s₄ = 0", sub: "包裝沒剩", color: C.grey },
      ],
      links: [{ u: "s2", v: "q", dash: "5 4" }, { u: "s3", v: "q", dash: "5 4" }, { u: "s4", v: "q", dash: "5 4" }],
    }),
    "lp-d2": () => kleeMinty(),
    "lp-d3": () => {
      const P = plot({ x: [0, 0.01], y: [0, 0.05], xt: [0, 0.002, 0.004, 0.006, 0.008, 0.01], yt: [0, 0.01, 0.02, 0.03, 0.04, 0.05], xf: x => String(+x.toFixed(3)), yf: y => String(+y.toFixed(2)), xl: "μ（推力大小）", yl: "對偶間隙（離最佳值最多差多少）", L: 70 });
      let s = P.s + poly([[P.sx(0), P.sy(0)], [P.sx(0.01), P.sy(0.05)]], { color: C.blue, sw: 3.5 }) + t(P.sx(0.0085), P.sy(0.0425) + 22, "間隙 = m · μ", { size: 12.5, color: C.blue, bold: true });
      s += line(P.sx(0), P.sy(0.01), P.sx(0.01), P.sy(0.01), { color: C.acc, dash: "7 5" }) + t(P.sx(0.01) - 4, P.sy(0.01) - 8, "目標：差距 ≤ 0.01 千元", { anchor: "end", size: 12.5, color: C.acc, bold: true });
      return svg(P.w, P.h, s);
    },

    // ---------- 實務層 ----------
    "lp-p-erp": () => boxes({
      w: 540, h: 300, title: "數字從 ERP 來，答案寫回報表",
      nodes: [
        { id: "cal", x: 92, y: 85, w: 150, label: "工作日曆", sub: "班別工時、保養、OEE", color: C.muted, fill: C.soft },
        { id: "rout", x: 92, y: 215, w: 150, label: "製程途程", sub: "每件用幾小時", color: C.muted, fill: C.soft },
        { id: "cap", x: 272, y: 85, w: 150, label: "可用工時 cap", sub: "(工時 − 保養) × OEE", color: C.blue },
        { id: "cons", x: 272, y: 215, w: 150, label: "每站一條限制", sub: "Σ 工時 × 產量 ≤ cap", color: C.blue },
        { id: "m", x: 450, y: 150, w: 140, label: "solver 求解", sub: "產量 x、影子價格 Pi", color: C.acc },
        { id: "rep", x: 450, y: 260, w: 140, h: 40, label: "報表（依工站）", color: C.green },
      ],
      links: [{ u: "cal", v: "cap" }, { u: "cap", v: "cons" }, { u: "rout", v: "cons" }, { u: "cons", v: "m", color: "blue" }, { u: "m", v: "rep", color: "green" }],
    }),
    "lp-p-range": () => zCurve({ band: true, slopes: true }),
    "lp-p-perf": () => {
      const P = plot({ x: [0, 1], y: [0, 1], xl: "速度 →", yl: "能不能解釋（影子價格與範圍）", L: 40, B: 46 });
      let s = P.s + t(P.sx(0.02), P.B - 8, "慢", { size: 11.5, color: C.muted }) + t(P.sx(0.98), P.B - 8, "快", { anchor: "end", size: 11.5, color: C.muted }) + t(P.L + 6, P.sy(0.95), "能", { size: 11.5, color: C.muted }) + t(P.L + 6, P.sy(0.14), "不能", { size: 11.5, color: C.muted });
      [[0.3, 0.8, "barrier + crossover", "每週大型計畫", C.blue], [0.78, 0.72, "dual simplex 暖啟動", "業務即時 what-if", C.green], [0.85, 0.2, "barrier，Crossover=0", "超大型、只要數字", C.acc]].forEach(([x, y, a, b, col]) => {
        s += dot(P.sx(x), P.sy(y), { r: 9, fill: col }) + t(P.sx(x), P.sy(y) - 26, a, { anchor: "middle", bold: true, size: 12.5, color: col }) + t(P.sx(x), P.sy(y) - 12, b, { anchor: "middle", size: 11.5, color: C.muted });
      });
      return svg(P.w, P.h, s);
    },
    "lp-p1": () => {
      const B = 250, sy = v => B - v * 2.4, bars = [["一週班別工時", 80, "5 天 × 2 班 × 8h"], ["扣掉保養", 76, "− 4 小時"], ["乘上稼動率", null, "× 85%"]];
      let s = t(260, 26, "可用工時是怎麼一步步算出來的", { anchor: "middle", bold: true, size: 14.5 });
      bars.forEach(([n, v, note], i) => {
        const x = 60 + i * 160, top = v === null ? sy(76 * .85) : sy(v);
        s += v === null ? rect(x, top, 90, B - top, { fill: "#fff", stroke: C.acc, dash: "6 4", rx: 4 }) + t(x + 45, (top + B) / 2 + 6, "?", { anchor: "middle", size: 22, bold: true, color: C.acc })
          : rect(x, top, 90, B - top, { fill: i ? C.blue : C.grey, op: .85, rx: 4 }) + t(x + 45, top - 8, `${v} 小時`, { anchor: "middle", bold: true, size: 13 });
        s += t(x + 45, B + 20, n, { anchor: "middle", bold: true, size: 12.5 }) + t(x + 45, B + 38, note, { anchor: "middle", size: 12, color: C.muted });
      });
      return svg(520, 300, s);
    },
    "lp-p2": () => zCurve({ kink: true, wrong: true }),
    "lp-p3": () => overtime(),
  });
})();
