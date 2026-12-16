// 加權圖的 Dijkstra 與 SVG 繪圖。邊預設為無向；directed: true 時只能從 u 走到 v，並畫箭頭。
// nodes: [{ id, x, y, name }]，edges: [{ u, v, w, directed, label, color, dash }]
// label 取代邊上顯示的數字（例如 "4/2"、"w"），color 指定邊的顏色，dash: true 畫成虛線（封閉的走道）。
const GR = (() => {
  const W = 560, H = 460, R = 24;
  let uid = 0;
  const C = { ink: "#1d1d1b", muted: "#6b6a63", line: "#c9c5b3", paper: "#fffdf6", acc: "#e4572e", blue: "#2a6f97", green: "#3d8b5f" };

  // 教學版 Dijkstra：每輪線性掃描找暫定距離最小的未確定節點（O(V²)），並記錄每個事件給動畫用。
  function dijkstra(nodes, edges, src) {
    const adj = {};
    nodes.forEach(n => { adj[n.id] = []; });
    edges.forEach((e, i) => {
      adj[e.u].push({ v: e.v, w: e.w, i });
      if (!e.directed) adj[e.v].push({ v: e.u, w: e.w, i });
    });
    const dist = {}, prev = {}, done = new Set(), order = [], trace = [];
    nodes.forEach(n => { dist[n.id] = Infinity; prev[n.id] = null; });
    dist[src] = 0;
    const snap = () => ({ dist: { ...dist }, prev: { ...prev }, done: new Set(done) });
    while (done.size < nodes.length) {
      let u = null;
      nodes.forEach(n => { if (!done.has(n.id) && (u === null || dist[n.id] < dist[u])) u = n.id; });
      if (dist[u] === Infinity) break;
      done.add(u); order.push(u);
      trace.push({ type: "pop", u, ...snap() });
      adj[u].forEach(({ v, w, i }) => {
        if (done.has(v)) return;
        const old = dist[v], cand = dist[u] + w, ok = cand < old;
        if (ok) { dist[v] = cand; prev[v] = u; }
        trace.push({ type: "relax", u, v, edge: i, w, old, cand, ok, ...snap() });
      });
    }
    return { dist, prev, order, trace };
  }

  function pathTo(prev, t) {
    const p = [];
    for (let v = t; v != null; v = prev[v]) p.unshift(v);
    return p;
  }

  const fmt = d => (d === Infinity ? "∞" : String(Math.round(d * 100) / 100));
  const key = (a, b) => (a < b ? `${a}|${b}` : `${b}|${a}`);

  // opts: { dist, label（距離標籤前綴，預設 d）, done:Set, cur, relax:{edge, ok}, path:[ids], tree:prev, title }
  function draw(scene, g, opts = {}) {
    const pos = {};
    g.nodes.forEach(n => { pos[n.id] = n; });
    const pathSet = new Set();
    (opts.path || []).forEach((v, i, a) => { if (i) pathSet.add(key(a[i - 1], v)); });
    const treeSet = new Set();
    if (opts.tree) Object.entries(opts.tree).forEach(([v, u]) => { if (u != null) treeSet.add(key(u, v)); });

    // 箭頭 marker 的 id 每個場景各自一組：同頁有多張圖時，隱藏分頁裡的 defs 不能被別張圖引用。
    if (!scene.dataset.gid) scene.dataset.gid = `g${++uid}`;
    const gid = scene.dataset.gid;
    let s = `<svg viewBox="0 0 ${W} ${H}" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans TC, PingFang TC, sans-serif">
      <defs>${["ink", "acc", "blue", "green"].map(c => `<marker id="${gid}-ar-${c}" viewBox="0 0 10 10" refX="9" refY="5" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="${C[c]}"/></marker>`).join("")}</defs>`;
    if (opts.title) s += `<text x="${W / 2}" y="26" text-anchor="middle" font-size="15" fill="${C.muted}">${opts.title}</text>`;

    g.edges.forEach((e, i) => {
      const a = pos[e.u], b = pos[e.v], k = key(e.u, e.v);
      let col = e.color || C.line, sw = e.color ? 4 : 3, mk = "ink";
      if (treeSet.has(k)) { col = "#9fbfd2"; sw = 4; mk = "blue"; }
      if (pathSet.has(k)) { col = C.acc; sw = 6; mk = "acc"; }
      if (opts.relax && opts.relax.edge === i) { col = opts.relax.ok ? C.green : C.muted; sw = 6; mk = opts.relax.ok ? "green" : "ink"; }
      const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy), ux = dx / len, uy = dy / len;
      const x1 = a.x + ux * R, y1 = a.y + uy * R, x2 = b.x - ux * (R + (e.directed ? 3 : 0)), y2 = b.y - uy * (R + (e.directed ? 3 : 0));
      s += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="${sw}" stroke-linecap="round" ${e.dash ? 'stroke-dasharray="8 7"' : ""} ${e.directed ? `marker-end="url(#${gid}-ar-${mk})"` : ""}/>`;
      const mx = (a.x + b.x) / 2 - uy * 14, my = (a.y + b.y) / 2 + ux * 14, lbl = e.label !== undefined ? String(e.label) : String(e.w);
      const bw = Math.max(30, lbl.length * 8.5 + 12);
      s += `<rect x="${mx - bw / 2}" y="${my - 12}" width="${bw}" height="22" rx="6" fill="${C.paper}" stroke="${col === C.line ? "#e2dfd0" : col}"/>
        <text x="${mx}" y="${my + 4}" text-anchor="middle" font-size="14" font-weight="600" fill="${e.w < 0 ? C.acc : C.ink}">${lbl}</text>`;
    });

    g.nodes.forEach(n => {
      const done = opts.done && opts.done.has(n.id), cur = opts.cur === n.id;
      const d = opts.dist ? opts.dist[n.id] : undefined;
      let fill = "#fff", stroke = C.ink, tc = C.ink;
      if (d !== undefined && d !== Infinity) { stroke = C.blue; }
      if (done) { fill = C.green; stroke = C.green; tc = "#fff"; }
      if (cur) { fill = C.acc; stroke = C.acc; tc = "#fff"; }
      s += `<circle cx="${n.x}" cy="${n.y}" r="${R}" fill="${fill}" stroke="${stroke}" stroke-width="3"/>
        <text x="${n.x}" y="${n.y + 6}" text-anchor="middle" font-size="18" font-weight="700" fill="${tc}">${n.id}</text>`;
      if (n.name) s += `<text x="${n.x}" y="${n.y + (n.below ? -34 : 44)}" text-anchor="middle" font-size="12" fill="${C.muted}">${n.name}</text>`;
      if (d !== undefined) {
        const by = n.y + (n.below ? 44 : -34);
        s += `<rect x="${n.x - 26}" y="${by - 14}" width="52" height="22" rx="11" fill="${d === Infinity ? "#ecebe1" : done ? "#e6f3ea" : "#e4eef4"}"/>
          <text x="${n.x}" y="${by + 2}" text-anchor="middle" font-size="13" font-family="ui-monospace, Menlo, monospace" fill="${C.ink}">${opts.label || "d"}=${fmt(d)}</text>`;
      }
    });
    scene.innerHTML = s + "</svg>";
  }

  return { dijkstra, pathTo, draw, fmt };
})();
