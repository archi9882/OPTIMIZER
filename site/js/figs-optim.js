// 最佳化器演進課：每個範例與練習的示意圖。需要 figs.js 與 optim.js。
(() => {
  const { C, svg, t, rect, line, dot, arrows, plot, poly, area, boxes, render } = FIG;
  const MU = OPT.algos.muon.color, AW = OPT.algos.adamw.color;
  const range = (a, b, n) => Array.from({ length: n + 1 }, (_, i) => a + (b - a) * i / n);
  const curve = (P, xs, f, o) => poly(xs.map(x => [P.sx(x), P.sy(f(x))]), o);

  // 倍率圖：|1 − ηλ|
  function rate(o) {
    const P = plot({ x: [0, o.xmax], y: [0, 1.3], xt: o.xt, yt: [0, 0.5, 1], xf: v => v, xl: "學習率 η", yl: "每步誤差剩幾倍", w: 540 });
    const xs = range(0, o.xmax, 400), steep = x => Math.abs(1 - o.L * x), flat = x => Math.abs(1 - x), clip = f => x => Math.min(1.3, f(x));
    let s = P.s + line(P.L, P.sy(1), P.R, P.sy(1), { color: "#c0392b", dash: "6 4", sw: 1.6 }) + t(P.L + 8, P.sy(1) - 8, "倍率 1：不會變好", { color: "#c0392b", size: 12.5 });
    if (o.best) s += curve(P, xs, clip(x => Math.max(steep(x), flat(x))), { color: C.ink, sw: 7 });
    s += curve(P, xs, flat, { color: C.blue }) + curve(P, xs.filter(x => steep(x) <= 1.3), steep, { color: C.acc });
    s += t(P.sx(1 / o.L), P.sy(flat(1 / o.L)) + 22, "平的方向，曲率 1", { color: C.blue, bold: true, size: 12.5, anchor: "middle" }) + t(P.sx(1 / o.L), P.sy(0.5), `陡的方向，曲率 ${o.L}`, { color: C.acc, bold: true, size: 12.5, anchor: "middle" });
    if (o.best) s += dot(P.sx(2 / 21), P.sy(19 / 21), { fill: C.acc }) + t(P.sx(2 / 21) + 4, P.sy(19 / 21) + 26, "最佳 η ≈ 0.095", { bold: true });
    if (o.ask) s += line(P.sx(2 / o.L), P.sy(1), P.sx(2 / o.L), P.B, { color: C.muted, dash: "4 4", sw: 1.5 }) + dot(P.sx(2 / o.L), P.sy(1), { fill: C.acc }) + t(P.sx(2 / o.L), P.B + 18, "?", { anchor: "middle", bold: true, size: 18, color: C.acc });
    return svg(P.w, P.h, s);
  }

  // 範例 1 的反例：C 是大梯度；ams = true 時分母只增不減
  function reddi(c, T, ams) {
    const b2 = 1 / (1 + c * c), xs = [0];
    let x = 0, v = 0, vh = 0;
    for (let k = 1; k <= T; k++) {
      const g = k % 3 === 1 ? c : -1;
      v = b2 * v + (1 - b2) * g * g; vh = ams ? Math.max(vh, v) : v;
      x = Math.min(1, Math.max(-1, x - 0.1 / Math.sqrt(k) * g / Math.sqrt(vh)));
      xs.push(x);
    }
    return xs;
  }

  // 需求預測網路的參數方塊
  function net(ask) {
    const G = [["輸入層", 70, "權重", ask ? "24 × 256" : "二維", AW, 56, 120], ["隱藏層", 235, "權重", ask ? "256 × 256" : "二維大矩陣", MU, 130, 130], ["輸出層", 420, "權重", ask ? "256 × 1" : "二維", AW, 70, 50]];
    let s = t(280, 24, ask ? "每一塊有幾個參數？" : "哪些參數交給誰", { anchor: "middle", bold: true, size: 14.5 });
    G.forEach(([n, x, a, b, col, w, h], i) => {
      const cy = 120, bw = 88;
      s += rect(x - w / 2 + 20, cy - h / 2, w, h, { fill: col, op: .85 }) + t(x + 20, cy - h / 2 - 8, `${a} ${b}`, { anchor: "middle", bold: true, size: 12.5, color: col });
      s += rect(x - bw / 2 + 20, 208, bw, 24, { fill: AW, op: .85 }) + t(x + 20, 225, `偏差${ask ? ` ${i < 2 ? 256 : 1}` : ""}`, { anchor: "middle", size: 12.5, color: "#fff", bold: true }) + t(x + 20, 256, n, { anchor: "middle", bold: true });
    });
    s += rect(150, 276, 16, 16, { fill: MU, op: .85, rx: 3 }) + t(172, 289, "Muon") + rect(250, 276, 16, 16, { fill: AW, op: .85, rx: 3 }) + t(272, 289, "AdamW");
    return svg(560, 304, s);
  }

  const cosine = k => (k < 100 ? k / 100 : 0.5 * (1 + Math.cos(Math.PI * (k - 100) / 900)));

  render({
    "op-e1": () => {
      const A = arrows(), P = plot({ x: [-1, 6], y: [0, 10], xt: [0, 1, 2, 3, 4, 5], yt: [0, 3, 6, 9], xl: "參數 w", yl: "損失 (w − 3)²" });
      const L = w => (w - 3) ** 2;
      return svg(P.w, P.h, A.defs + P.s + curve(P, range(-0.1, 6, 120), L, { color: C.blue }) + line(P.sx(0), P.sy(9), P.sx(0.6), P.sy(9), { color: C.acc, sw: 3, marker: A.m("acc") }) + t(P.sx(0.6) + 10, P.sy(9) + 5, "第 1 步往右", { color: C.acc, bold: true }) + dot(P.sx(0), P.sy(9), { fill: C.muted, r: 7 }) + t(P.sx(3), P.sy(0) - 4, "★", { anchor: "middle", size: 20, color: C.gold }));
    },
    "op-e2": () => {
      const P = plot({ x: [0, 50], y: [0, 12], xt: [0, 10, 20, 30, 40, 50], xl: "第幾步", yl: "每步長度（GD = 1）" });
      return svg(P.w, P.h, P.s + line(P.L, P.sy(10), P.R, P.sy(10), { color: C.muted, dash: "6 4" }) + t(P.L - 8, P.sy(10) + 6, "?", { anchor: "end", size: 20, bold: true, color: C.acc }) + t(P.L - 8, P.sy(1) + 5, "1", { anchor: "end", size: 12, color: C.muted }) + curve(P, range(1, 50, 49), k => (1 - 0.9 ** k) / 0.1, { color: C.blue }) + line(P.sx(1), P.sy(1), P.R, P.sy(1), { color: C.muted, sw: 3 }) + t(P.sx(26), P.sy(7.6), "Momentum", { color: C.blue, bold: true }) + t(P.sx(40), P.sy(1) - 10, "GD", { color: C.muted, bold: true }));
    },
    "op-e3": () => {
      const B = 230, h = v => 170 * v, x0 = 40;
      let s = t(270, 26, "AdaGrad 每一步的長度（梯度都是 2）", { anchor: "middle", bold: true, size: 14.5 });
      range(1, 8, 7).forEach((k, i) => { const v = 1 / Math.sqrt(k), x = x0 + i * 48; s += rect(x, B - h(v), 34, h(v), { fill: C.gold, op: .85, rx: 3 }) + t(x + 17, B + 18, `第 ${k} 步`, { anchor: "middle", size: 11.5, color: C.muted }); });
      s += t(x0 + 17, B - h(1) - 6, "1", { anchor: "middle", bold: true }) + t(442, B - 8, "……", { anchor: "middle", color: C.muted, size: 18 }) + rect(474, B - 60, 40, 60, { stroke: C.acc, dash: "6 4", rx: 3 }) + t(494, B - 22, "?", { anchor: "middle", size: 22, bold: true, color: C.acc }) + t(494, B + 18, "第 100 步", { anchor: "middle", size: 11.5, color: C.muted }) + line(28, B, 524, B, { color: "#555", sw: 1.2 });
      return svg(540, 262, s);
    },
    "op-g-rate": () => rate({ L: 20, xmax: 0.12, xt: [0, 0.03, 0.06, 0.09, 0.12], best: true }),
    "op-g1": () => rate({ L: 40, xmax: 0.065, xt: [0], ask: true }),
    "op-g-kappa": () => {
      const P = plot({ x: [0, 4], y: [1, 1e5], log: true, xt: [0, 1, 2, 3, 4], xf: v => (10 ** v).toLocaleString(), yt: [1, 10, 100, 1e3, 1e4, 1e5], yf: v => v.toLocaleString(), xl: "條件數 κ", yl: "縮到千分之一要幾步", L: 72 });
      const n = r => Math.max(1, Math.log(1000) / -Math.log(r)), k = v => 10 ** v, xs = range(0.15, 4, 200);
      return svg(P.w, P.h, P.s + curve(P, xs, v => n((k(v) - 1) / (k(v) + 1)), { color: C.muted }) + curve(P, xs, v => n((Math.sqrt(k(v)) - 1) / (Math.sqrt(k(v)) + 1)), { color: C.blue }) + t(P.sx(2.9), P.sy(n(0.9975)) - 22, "GD", { anchor: "end", bold: true, color: C.muted }) + t(P.sx(3), P.sy(30), "重球法（Momentum）", { bold: true, color: C.blue, anchor: "middle" }) + line(P.sx(Math.log10(20)), P.T, P.sx(Math.log10(20)), P.B, { color: C.gold, dash: "5 4", sw: 1.6 }) + t(P.sx(Math.log10(20)) + 6, P.T + 12, "本課山谷 κ = 20", { size: 12.5, color: C.gold, bold: true }));
    },
    "op-g-bias": () => {
      const P = plot({ x: [0, 100], y: [0, 1.15], xt: [0, 25, 50, 75, 100], yt: [0, 0.5, 1], xl: "第幾步 t", yl: "移動平均（真正的值是 1）" }), xs = range(0, 100, 100);
      return svg(P.w, P.h, P.s + line(P.L, P.sy(1), P.R, P.sy(1), { color: C.ink, dash: "6 4" }) + t(P.R, P.sy(1) - 8, "修正後 = 真正的梯度", { anchor: "end", bold: true, size: 12.5 }) + curve(P, xs, k => 1 - 0.9 ** k, { color: C.acc }) + curve(P, xs, k => 1 - 0.999 ** k, { color: C.purple }) + t(P.sx(20), P.sy(0.76), "β = 0.9，沒修正", { color: C.acc, bold: true }) + t(P.sx(58), P.sy(0.14), "β = 0.999，沒修正", { color: C.purple, bold: true }));
    },
    "op-g2": () => {
      const B = 220, H = 165;
      let s = t(270, 24, "每走一步，誤差剩多少（κ = 9）", { anchor: "middle", bold: true, size: 14.5 });
      for (let i = 0; i < 5; i++) {
        const x = 40 + i * 98, v = 0.8 ** i;
        s += rect(x, B - H * v, 36, H * v, { fill: C.grey, rx: 3 }) + t(x + 18, B - H * v - 6, v.toFixed(2), { anchor: "middle", size: 12, bold: true, color: C.muted });
        s += i ? rect(x + 41, B - 60, 36, 60, { stroke: C.blue, dash: "5 4", rx: 3 }) + t(x + 59, B - 24, "?", { anchor: "middle", size: 18, bold: true, color: C.blue }) : rect(x + 41, B - H, 36, H, { fill: C.blue, op: .85, rx: 3 });
        s += t(x + 38, B + 18, i ? `第 ${i} 步` : "起點", { anchor: "middle", size: 12, color: C.muted });
      }
      s += line(28, B, 520, B, { color: "#555", sw: 1.2 }) + rect(180, 250, 14, 14, { fill: C.grey, rx: 3 }) + t(200, 262, "GD") + rect(270, 250, 14, 14, { fill: C.blue, op: .85, rx: 3 }) + t(290, 262, "重球法（框高未照比例）");
      return svg(540, 274, s);
    },
    "op-g3": () => boxes({
      w: 540, h: 230, title: "第一步，沒有偏差修正時",
      nodes: [{ id: "g", x: 70, y: 125, w: 100, label: "梯度 g" }, { id: "m", x: 250, y: 75, w: 150, label: "m = 0.1 g", sub: "分子，乘 (1 − 0.9)", color: C.acc }, { id: "v", x: 250, y: 175, w: 150, label: "v = 0.001 g²", sub: "乘 (1 − 0.999)", color: C.purple }, { id: "s", x: 450, y: 125, w: 130, label: "m / √v = ?", sub: "幾倍學習率", color: C.ink, dash: "6 4" }],
      links: [{ u: "g", v: "m" }, { u: "g", v: "v" }, { u: "m", v: "s", color: "acc" }, { u: "v", v: "s", label: "先開根號", dx: 24, dy: 22 }],
    }),
    "op-d-reddi": () => {
      const T = 3000, P = plot({ x: [0, T], y: [-1.15, 1.15], xt: [0, 1000, 2000, 3000], yt: [-1, 0, 1], xl: "第幾輪", yl: "x 的位置" });
      const draw = (xs, col) => poly(xs.filter((_, i) => i % 6 === 0).map((x, i) => [P.sx(i * 6), P.sy(x)]), { color: col, sw: 2.5 });
      return svg(P.w, P.h, P.s + line(P.L, P.sy(-1), P.R, P.sy(-1), { color: C.green, dash: "6 4" }) + t(P.R, P.sy(-1) - 8, "最佳選擇 x = −1", { anchor: "end", color: C.green, bold: true }) + draw(reddi(3, T, false), C.acc) + draw(reddi(3, T, true), C.green) + t(P.sx(1500), P.sy(1) + 24, "Adam：走到最差的 +1", { color: C.acc, bold: true, anchor: "middle" }) + t(P.sx(1100), P.sy(-0.45), "AMSGrad", { color: C.green, bold: true }));
    },
    "op-d-norm": () => {
      const A = arrows(["muted", "blue"]), mk = `<defs><marker id="opmu" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="${MU}"/></marker></defs>`, R = 80;
      const one = (cx, title, shape, p, col, marker, lab, dy) => {
        const cy = 165, u = [3 / Math.sqrt(10), 1 / Math.sqrt(10)];
        return t(cx, 28, title, { anchor: "middle", bold: true, size: 14 }) + shape(cx, cy, col) + line(cx - 105, cy, cx + 125, cy, { color: C.line, sw: 1 }) + line(cx, cy + 100, cx, cy - 112, { color: C.line, sw: 1 })
          + line(cx, cy, cx + u[0] * 125, cy - u[1] * 125, { color: C.muted, dash: "5 4", marker: A.m("muted") }) + `<line x1="${cx}" y1="${cy}" x2="${cx + p[0] * R}" y2="${cy - p[1] * R}" stroke="${col}" stroke-width="4" marker-end="url(#${marker})"/>` + t(cx + p[0] * R + 4, cy - p[1] * R + dy, lab, { bold: true, color: col, size: 12.5, anchor: "middle" });
      };
      return svg(560, 285, A.defs + mk + one(140, "Frobenius 尺（GD）", (x, y, c) => `<circle cx="${x}" cy="${y}" r="${R}" fill="${c}" fill-opacity=".13" stroke="${c}"/>`, [3 / Math.sqrt(10), 1 / Math.sqrt(10)], C.blue, A.m("blue"), "(0.95, 0.32)", 44)
        + one(410, "譜範數尺（Muon）", (x, y, c) => `<rect x="${x - R}" y="${y - R}" width="${2 * R}" height="${2 * R}" fill="${c}" fill-opacity=".13" stroke="${c}"/>`, [1, 1], MU, "opmu", "(1, 1)", -10));
    },
    "op-d1": () => {
      const M = 130, k = 18;
      let s = t(260, 24, "一個循環的三個梯度", { anchor: "middle", bold: true, size: 14.5 }) + line(60, M, 460, M, { color: "#555", sw: 1.2 });
      [[5, "第 1 輪：5x"], [-1, "第 2 輪：−x"], [-1, "第 3 輪：−x"]].forEach(([g, n], i) => { const x = 95 + i * 130, col = g > 0 ? C.acc : C.blue; s += rect(x, g > 0 ? M - g * k : M, 70, Math.abs(g) * k, { fill: col, op: .85, rx: 3 }) + t(x + 35, g > 0 ? M - g * k - 6 : M + 36, g > 0 ? "+5" : "−1", { anchor: "middle", bold: true, color: col }) + t(x + 35, 192, n, { anchor: "middle", size: 12.5 }); });
      return svg(520, 212, s);
    },
    "op-d2": () => {
      const P = plot({ x: [0, 1.2], y: [0, 1.3], xt: [0, 0.2, 0.4, 0.6, 0.8, 1, 1.2], yt: [0, 0.5, 1], xl: "這一次的 σ", yl: "下一次的 σ" }), xs = range(0, 1.2, 160);
      return svg(P.w, P.h, P.s + line(P.sx(0), P.sy(0), P.sx(1.2), P.sy(1.2), { color: C.grey, dash: "5 4" }) + curve(P, xs, OPT.nsStep, { color: MU }) + dot(P.sx(0.01), P.sy(OPT.nsStep(0.01)), { fill: C.ink }) + t(P.sx(0.03), P.sy(0.02) - 4, "起點 σ = 0.01", { bold: true, size: 12.5 }) + t(P.sx(0.62), P.sy(0.52), "斜線：不變", { color: C.muted, size: 12.5 }));
    },
    "op-d3": () => {
      // G = [[3,0],[4,5]] 作用在單位圓；長短軸由 GGᵀ 的特徵向量決定
      const k = 17, cx = 260, cy = 150, pts = range(0, 2 * Math.PI, 120).map(a => { const x = Math.cos(a), y = Math.sin(a); return [cx + k * 3 * x, cy - k * (4 * x + 5 * y)]; });
      const th = 0.5 * Math.atan2(2 * 12, 9 - 41), s1 = Math.sqrt(45), s2 = Math.sqrt(5), ax = (a, s, lab, col, dx, dy) => { const X = cx + k * s * Math.cos(a), Y = cy - k * s * Math.sin(a); return line(cx, cy, X, Y, { color: col, sw: 3 }) + t(X + dx, Y + dy, lab, { bold: true, color: col, anchor: "middle" }); };
      return svg(520, 300, t(260, 22, "G 把虛線圓變成橢圓", { anchor: "middle", bold: true, size: 14.5 }) + area(pts, { fill: MU, op: .12, stroke: MU }) + `<circle cx="${cx}" cy="${cy}" r="${k}" fill="none" stroke="${C.muted}" stroke-dasharray="3 3"/>` + ax(th, s1, "σ₁", C.acc, 14, -4) + ax(th - Math.PI / 2, s2, "σ₂", C.blue, 14, 10));
    },
    "op-p-flow": () => boxes({
      w: 560, h: 220, title: "兩種「最佳化」在 APS-lite 裡的分工",
      nodes: [{ id: "erp", x: 65, y: 80, w: 100, label: "ERP 訂單", sub: "過去 3 年", color: C.muted, fill: C.soft }, { id: "nn", x: 210, y: 80, w: 120, label: "預測模型", sub: "AdamW 訓練", color: AW }, { id: "d", x: 350, y: 80, w: 100, label: "需求預測", sub: "每週幾件", color: C.muted, fill: C.soft }, { id: "s", x: 488, y: 80, w: 110, label: "MILP 排程", sub: "solver 求解", color: C.acc }, { id: "c", x: 488, y: 175, w: 110, label: "產能、交期", color: C.muted, fill: C.soft }],
      links: [{ u: "erp", v: "nn" }, { u: "nn", v: "d" }, { u: "d", v: "s" }, { u: "c", v: "s", label: "硬性限制", dx: -42, dy: 8 }],
    }),
    "op-p-group": () => net(false),
    "op-p2": () => net(true),
    "op-p-lr": () => {
      const S = OPT.surfaces.valley, P = plot({ x: [0, 40], y: [0.01, 1000], log: true, xt: [0, 10, 20, 30, 40], yt: [0.01, 1, 100], yf: v => v, xl: "第幾步", yl: "損失" });
      const c = (lr, col) => poly(OPT.run("gd", S, { lr, steps: 40 }).map(S.f).map((v, i) => [i, v]).filter(q => q[1] >= 0.01 && q[1] <= 1000).map(([i, v]) => [P.sx(i), P.sy(v)]), { color: col });
      return svg(P.w, P.h, P.s + c(0.01, C.blue) + c(0.09, C.green) + c(0.105, "#c0392b") + t(P.R, P.sy(26), "太小 0.01", { anchor: "end", color: C.blue, bold: true }) + t(P.sx(24), P.sy(0.06), "剛好 0.09", { anchor: "end", color: C.green, bold: true }) + t(P.sx(21), P.sy(420), "太大 0.105", { color: "#c0392b", bold: true }));
    },
    "op-p1": () => {
      const b = (x, n, sub, ask) => rect(x, 60, 130, 90, ask ? { stroke: AW, dash: "6 4" } : { fill: C.grey }) + t(x + 65, 100, n, { anchor: "middle", bold: true, size: 15 }) + t(x + 65, 124, sub, { anchor: "middle", size: 13, color: ask ? AW : C.ink });
      return svg(520, 200, t(260, 28, "100 萬個參數，每個 4 bytes", { anchor: "middle", bold: true, size: 14.5 }) + b(30, "參數 w", "4 MB") + b(195, "方向平均 m", "? MB", true) + b(360, "大小平均 v", "? MB", true) + t(342, 180, "AdamW 額外要記的", { anchor: "middle", color: AW, bold: true }));
    },
    "op-p3": () => {
      const P = plot({ x: [0, 1000], y: [0, 1.1], xt: [0, 100, 400, 700, 1000], yt: [0, 1], yf: v => (v ? "0.001" : "0"), xl: "訓練步數", yl: "學習率" });
      return svg(P.w, P.h, P.s + curve(P, range(0, 1000, 500), cosine, { color: C.blue }) + line(P.sx(700), P.B, P.sx(700), P.sy(cosine(700)), { color: C.acc, dash: "5 4" }) + dot(P.sx(700), P.sy(cosine(700)), { fill: C.acc }) + t(P.sx(700) + 12, P.sy(cosine(700)) - 8, "?", { size: 20, bold: true, color: C.acc }) + t(P.sx(100) + 8, P.sy(1) - 6, "暖身結束", { size: 12.5, color: C.muted }));
    },
  });
})();
