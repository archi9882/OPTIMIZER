// 每個範例與練習旁的靜態示意圖：座標圖、長條、甘特圖、方塊流程圖、熱度矩陣。
// HTML 裡放 <div class="fig-svg" data-fig="名稱"></div>，再呼叫 FIG.render({ 名稱: el => ... })。
// 圖只畫題目的「情境」，不把練習的答案畫出來。
const FIG = (() => {
  const C = { ink: "#1d1d1b", muted: "#6b6a63", line: "#c9c5b3", grid: "#ebe8da", paper: "#fffdf6", acc: "#e4572e", blue: "#2a6f97", green: "#3d8b5f", gold: "#c98a12", purple: "#8e44ad", grey: "#b9b5a2", soft: "#f2f0e4" };
  const FONT = "Noto Sans TC, PingFang TC, Microsoft JhengHei, system-ui, sans-serif";
  let uid = 0;

  const svg = (w, h, body) => `<svg viewBox="0 0 ${w} ${h}" xmlns="http://www.w3.org/2000/svg" font-family="${FONT}">${body}</svg>`;
  const t = (x, y, s, o = {}) => `<text x="${x}" y="${y}" font-size="${o.size || 13}" fill="${o.color || C.ink}" text-anchor="${o.anchor || "start"}" font-weight="${o.bold ? 700 : 400}"${o.italic ? ' font-style="italic"' : ""}>${s}</text>`;
  const fmt = v => (Math.abs(v - Math.round(v)) < 1e-6 ? String(Math.round(v)) : String(Math.round(v * 100) / 100));
  const rect = (x, y, w, h, o = {}) => `<rect x="${x}" y="${y}" width="${Math.max(0, w)}" height="${Math.max(0, h)}" rx="${o.rx ?? 5}" fill="${o.fill || "#fff"}" fill-opacity="${o.op ?? 1}" stroke="${o.stroke || "none"}" stroke-width="${o.sw || 1.5}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ""}/>`;
  const line = (x1, y1, x2, y2, o = {}) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${o.color || C.ink}" stroke-width="${o.sw || 2}"${o.dash ? ` stroke-dasharray="${o.dash}"` : ""}${o.marker ? ` marker-end="url(#${o.marker})"` : ""} stroke-linecap="round"/>`;
  const dot = (x, y, o = {}) => `<circle cx="${x}" cy="${y}" r="${o.r || 6}" fill="${o.fill || C.ink}" stroke="${o.stroke || "#fff"}" stroke-width="${o.sw || 2}"/>`;

  // 每張圖自己一組箭頭 marker，避免隱藏分頁裡的同名 id 互相引用。
  function arrows(colors = ["ink", "acc", "blue", "green", "muted", "gold"]) {
    const id = `fa${++uid}`;
    const defs = `<defs>${colors.map(c => `<marker id="${id}-${c}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="11" markerHeight="11" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${C[c]}"/></marker>`).join("")}</defs>`;
    return { defs, m: c => `${id}-${c}` };
  }

  // 座標軸：回傳換算函式與格線字串。log: true 時 y 軸用 10 的次方刻度。
  function plot(o) {
    const w = o.w || 520, h = o.h || 340, L = o.L ?? 62, R = w - (o.R ?? 24), T = o.T ?? 34, B = h - (o.B ?? 50);
    const [x0, x1] = o.x, [y0, y1] = o.y;
    const sx = x => L + (x - x0) / (x1 - x0) * (R - L);
    const sy = o.log ? y => B - (Math.log10(y) - Math.log10(y0)) / (Math.log10(y1) - Math.log10(y0)) * (B - T) : y => B - (y - y0) / (y1 - y0) * (B - T);
    let s = "";
    (o.xt || []).forEach(x => { s += line(sx(x), T, sx(x), B, { color: C.grid, sw: 1 }) + t(sx(x), B + 18, o.xf ? o.xf(x) : fmt(x), { anchor: "middle", color: "#8a887d", size: 12 }); });
    (o.yt || []).forEach(y => { s += line(L, sy(y), R, sy(y), { color: C.grid, sw: 1 }) + t(L - 8, sy(y) + 4, o.yf ? o.yf(y) : fmt(y), { anchor: "end", color: "#8a887d", size: 12 }); });
    s += line(L, B, R, B, { color: "#555", sw: 1.2 }) + line(L, B, L, T - 6, { color: "#555", sw: 1.2 });
    if (o.xl) s += t(R, B + 38, o.xl, { anchor: "end", size: 13 });
    if (o.yl) s += t(L - 4, T - 14, o.yl, { size: 13 });
    return { sx, sy, s, L, R, T, B, w, h };
  }
  const poly = (pts, o = {}) => `<polyline points="${pts.map(p => p.join(",")).join(" ")}" fill="none" stroke="${o.color || C.blue}" stroke-width="${o.sw || 3}" stroke-linejoin="round"${o.dash ? ` stroke-dasharray="${o.dash}"` : ""}/>`;
  const area = (pts, o = {}) => `<path d="${pts.map((p, i) => `${i ? "L" : "M"}${p[0]},${p[1]}`).join("")}Z" fill="${o.fill || C.acc}" fill-opacity="${o.op ?? .14}" stroke="${o.stroke || "none"}" stroke-width="1.5"/>`;

  // 甘特圖。rows: ["M1", "M2"]；bars: [{ r, s, e, label, color, crit, ghost, lane }]；marks: [{ at, label, color }]
  function gantt(o) {
    const w = o.w || 520, rows = o.rows, rh = o.rh || 46, L = o.L || 92, R = w - 24, top = o.title ? 70 : 36;
    const T = o.T, sx = x => L + x / T * (R - L), h = top + rows.length * (rh + 18) + 52;
    let s = o.title ? t(w / 2, 28, o.title, { anchor: "middle", bold: true, size: 14.5 }) : "";
    for (let x = 0; x <= T; x += o.step || 1) s += line(sx(x), top - 6, sx(x), top + rows.length * (rh + 18) - 8, { color: C.grid, sw: 1 }) + t(sx(x), top + rows.length * (rh + 18) + 10, x, { anchor: "middle", color: "#8a887d", size: 11.5 });
    s += t(R, top + rows.length * (rh + 18) + 32, o.unit || "時間（小時）", { anchor: "end", size: 12, color: C.muted });
    rows.forEach((r, i) => { s += t(L - 10, top + i * (rh + 18) + rh / 2 + 5, r, { anchor: "end", bold: true, size: 13 }); });
    o.bars.forEach(b => {
      const lanes = b.lanes || 1, lh = rh / lanes, y = top + b.r * (rh + 18) + (b.lane || 0) * lh, x = sx(b.s), bw = sx(b.e) - sx(b.s);
      if (b.ghost) s += rect(x, y + 4, bw, lh - 8, { fill: "#fff", stroke: C.muted, dash: "4 3", sw: 1.3 }) + t(x + bw / 2, y + lh / 2 + 4, b.label, { anchor: "middle", size: 11.5, color: C.muted });
      else s += rect(x, y + 2, bw, lh - 4, { fill: b.color || C.blue, op: b.op ?? .88, stroke: b.crit ? C.acc : "none", sw: 3 }) + t(x + bw / 2, y + lh / 2 + 5, b.label, { anchor: "middle", size: lanes > 1 ? 12 : 13, color: "#fff", bold: true });
    });
    (o.marks || []).forEach(m => { s += line(sx(m.at), top - 14, sx(m.at), top + rows.length * (rh + 18) - 6, { color: m.color || C.acc, sw: 2, dash: "6 4" }) + t(sx(m.at) + (m.left ? -6 : 6), top - 14, m.label, { color: m.color || C.acc, bold: true, size: 12.5, anchor: m.left ? "end" : "start" }); });
    return svg(w, h, s);
  }

  // 方塊與箭頭。nodes: [{ id, x, y, w, h, label, sub, color, fill, round }]（x, y 是中心）；links: [{ u, v, label, color, dash, bend }]
  function boxes(o) {
    const A = arrows(), pos = {};
    let s = A.defs + (o.title ? t(o.w / 2, 26, o.title, { anchor: "middle", bold: true, size: 14.5 }) : "");
    o.nodes.forEach(n => { pos[n.id] = { ...n, w: n.w || 110, h: n.h || 46 }; });
    const edgePt = (n, tx, ty) => {
      const dx = tx - n.x, dy = ty - n.y, sx = Math.abs(dx) / (n.w / 2 + 4), sy = Math.abs(dy) / (n.h / 2 + 4), k = Math.max(sx, sy) || 1;
      return [n.x + dx / k, n.y + dy / k];
    };
    (o.links || []).forEach(l => {
      const a = pos[l.u], b = pos[l.v], col = l.color || "muted";
      const [x1, y1] = edgePt(a, b.x, b.y), [x2, y2] = edgePt(b, a.x, a.y);
      if (l.bend) {
        const mx = (x1 + x2) / 2 + l.bend[0], my = (y1 + y2) / 2 + l.bend[1];
        s += `<path d="M${x1},${y1} Q${mx},${my} ${x2},${y2}" fill="none" stroke="${C[col]}" stroke-width="2"${l.dash ? ` stroke-dasharray="${l.dash}"` : ""} marker-end="url(#${A.m(col)})"/>`;
        if (l.label) s += t((x1 + x2) / 4 + mx / 2, (y1 + y2) / 4 + my / 2 - 4, l.label, { anchor: "middle", size: 12, color: C[col], bold: true });
      } else {
        s += line(x1, y1, x2, y2, { color: C[col], sw: 2, dash: l.dash, marker: A.m(col) });
        if (l.label) s += t((x1 + x2) / 2 + (l.dx || 0), (y1 + y2) / 2 - 6 + (l.dy || 0), l.label, { anchor: "middle", size: 12, color: C[col], bold: true });
      }
    });
    Object.values(pos).forEach(n => {
      const col = n.color || C.ink;
      s += rect(n.x - n.w / 2, n.y - n.h / 2, n.w, n.h, { fill: n.fill || "#fff", stroke: col, sw: 2, rx: n.round ? n.h / 2 : 8, dash: n.dash });
      if (n.sub) s += t(n.x, n.y - 3, n.label, { anchor: "middle", bold: true, size: 13.5, color: n.fill && n.fill !== "#fff" && n.light ? "#fff" : C.ink }) + t(n.x, n.y + 14, n.sub, { anchor: "middle", size: 11.5, color: n.light ? "#fff" : C.muted });
      else s += t(n.x, n.y + 5, n.label, { anchor: "middle", bold: true, size: 13.5, color: n.light ? "#fff" : C.ink });
    });
    (o.notes || []).forEach(nt => { s += t(nt.x, nt.y, nt.s, { anchor: nt.anchor || "middle", size: nt.size || 12, color: nt.color || C.muted, bold: nt.bold }); });
    return svg(o.w, o.h, s);
  }

  // 熱度矩陣：值越大顏色越深。
  function heat(o) {
    const n = o.labels.length, cell = o.cell || 70, L = 70, T = o.title ? 70 : 44, max = Math.max(...o.vals.flat());
    const w = L + n * cell + 20, h = T + n * cell + 20;
    let s = o.title ? t(w / 2, 24, o.title, { anchor: "middle", bold: true, size: 14 }) : "";
    o.labels.forEach((lb, i) => { s += t(L + i * cell + cell / 2, T - 10, lb, { anchor: "middle", bold: true }) + t(L - 10, T + i * cell + cell / 2 + 5, lb, { anchor: "end", bold: true }); });
    o.vals.forEach((row, i) => row.forEach((v, j) => {
      const k = max ? v / max : 0;
      s += rect(L + j * cell + 2, T + i * cell + 2, cell - 4, cell - 4, { fill: C.blue, op: .08 + .8 * k, rx: 6 });
      s += t(L + j * cell + cell / 2, T + i * cell + cell / 2 + 6, v, { anchor: "middle", bold: true, size: 16, color: k > .5 ? "#fff" : C.ink });
    }));
    return svg(w, h, s);
  }

  function render(map) {
    document.querySelectorAll("[data-fig]").forEach(el => {
      const f = map[el.dataset.fig];
      if (!f) return;
      const out = f(el);
      if (typeof out === "string") el.innerHTML = out;
    });
  }

  return { C, svg, t, fmt, rect, line, dot, arrows, plot, poly, area, gantt, boxes, heat, render };
})();
