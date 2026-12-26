// 最佳化演算法世界樹：樹狀導覽、節點說明、逐行執行動畫。
// 文字在 world-tree-data.js，每個節點的程式與動畫在 data/world-tree/<id>.json（點到才載入），
// 兩者都由 tools/build_world_tree.py 產生。需要 course.js（進度）與 figs.js（配色與繪圖）。
(() => {
  const LESSON = "world-tree", { trunks, nodes, cases } = WT_DATA;
  const COL = { ...FIG.C, soft: "#f2f0e4", cream: "#f3e7c4", scene: "#fbfaf3", bark: "#8a7355" };
  const col = c => COL[c] || c || "none";
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const $ = id => document.getElementById(id);
  const order = Object.keys(nodes), passed = () => Progress.get(LESSON).exercises;
  const placeOf = id => { for (const t of trunks) for (const [b, ids] of t.branches) if (ids.includes(id)) return { t, b }; };
  let cur = null, activeCase = -1, player = null;

  // ── 樹 ─────────────────────────────────────────────
  // 每根主幹是一欄，葉子長在兩側；寬螢幕三欄並排、樹冠在上，手機改成一根長主幹。
  const LEAF_W = 134, LEAF_H = 32, ROW = 40, HEAD = 34;
  const trunkH = t => t.branches.reduce((h, [, ids]) => h + HEAD + Math.ceil(ids.length / 2) * ROW, 0);

  function leaf(id, x, y, side, color) {
    const n = nodes[id], w = LEAF_W, h = LEAF_H, on = id === cur, dim = activeCase >= 0 && !cases[activeCase].ids.includes(id);
    const a = side < 0 ? [15, 3, 15, 3] : [3, 15, 3, 15], [p, q, r, s] = a, l = x - w / 2, t = y - h / 2;
    const d = `M${l + p},${t}H${l + w - q}Q${l + w},${t} ${l + w},${t + q}V${t + h - r}Q${l + w},${t + h} ${l + w - r},${t + h}H${l + s}Q${l},${t + h} ${l},${t + h - s}V${t + p}Q${l},${t} ${l + p},${t}Z`;
    const name = n.name.replace("半正定規劃 ", "").replace("拉格朗日與 ", "拉格朗日 · ");
    return `<g class="leaf${dim ? " dim" : ""}" data-id="${id}" role="button" tabindex="0" aria-label="${esc(n.name)}${n.full ? "，有動畫" : "，簡介"}"${on ? ' aria-current="true"' : ""}>
      <path d="${d}" fill="${on ? col(color) : n.full ? COL.paper : "#f5f5ed"}" stroke="${n.full || on ? col(color) : COL.muted}" stroke-width="${n.full ? 1.8 : 1.2}"${n.full || on ? "" : ' stroke-dasharray="4 3"'}/>
      ${FIG.t(x, y + 5, (passed()[id] ? "✓ " : "") + esc(name), { anchor: "middle", size: 14, bold: n.full, color: on ? "#fff" : n.full ? COL.ink : COL.muted })}</g>`;
  }

  function trunk(t, cx, bottom) {              // 由下往上長，回傳 [樹枝, 葉子與文字, 頂端 y]
    let y = bottom, wood = "", top = "";
    const bend = k => cx + Math.sin(k / 46) * 5;
    t.branches.forEach(([label, ids]) => {
      top += FIG.rect(cx - label.length * 7 - 9, y - 26, label.length * 14 + 18, 22, { fill: "#f5f5ed", rx: 11 }) + FIG.t(cx, y - 10, label, { anchor: "middle", size: 13.5, bold: true, color: col(t.color) });
      y -= HEAD;
      for (let i = 0; i < ids.length; i += 2) {
        const yy = y - ROW / 2;
        ids.slice(i, i + 2).forEach((id, j) => {
          const s = j ? 1 : -1, lx = cx + s * (LEAF_W / 2 + 18);
          wood += `<path d="M${bend(yy + 14)},${yy + 14}Q${cx + s * 8},${yy + 2} ${cx + s * 20},${yy}" fill="none" stroke="${COL.bark}" stroke-width="3" stroke-linecap="round"/>`;
          top += leaf(id, lx, yy, s, t.color);
        });
        y -= ROW;
      }
    });
    let d = `M${bend(bottom)},${bottom}`;
    for (let k = bottom; k >= y; k -= 8) d += `L${bend(k).toFixed(1)},${k}`;
    return [`<path d="${d}" fill="none" stroke="${COL.bark}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>` + wood, top, y];
  }

  const title = (t, x, y) => FIG.t(x, y, t.name, { anchor: "middle", size: 18, bold: true, color: col(t.color) }) + FIG.t(x, y + 20, t.sub, { anchor: "middle", size: 13, color: COL.muted });
  const root = (x, y) => `<path d="M${x - 11},${y - 34}C${x - 14},${y - 6} ${x - 50},${y + 4} ${x - 110},${y + 12}C${x - 60},${y + 14} ${x - 30},${y + 14} ${x},${y + 14}C${x + 30},${y + 14} ${x + 60},${y + 14} ${x + 110},${y + 12}C${x + 50},${y + 4} ${x + 14},${y - 6} ${x + 11},${y - 34}Z" fill="${COL.bark}"/>`
    + FIG.t(x, y + 40, "根：在限制之內，讓 f(x) 最小", { anchor: "middle", size: 17, bold: true });

  function drawTree() {
    const main = trunks.slice(0, 3), crown = trunks[3], narrow = matchMedia("(max-width: 820px)").matches;
    let wood = "", top = "", w, h;
    if (narrow) {
      w = 340;
      const gap = 74, cx = w / 2;
      h = 90 + trunks.reduce((s, t) => s + trunkH(t) + gap, 0);
      let y = h - 84;
      wood += root(cx, h - 56);
      trunks.forEach(t => {
        const [a, b, yy] = trunk(t, cx, y - 56);
        wood += `<path d="M${cx},${y + 8}V${y - 56}" stroke="${COL.bark}" stroke-width="11"/>` + a;
        top += FIG.rect(cx - 118, y - 50, 236, 50, { fill: "#f5f5ed", rx: 12 }) + title(t, cx, y - 28) + b;
        y = yy - 18;
      });
    } else {
      w = 1024;
      const xs = [166, 512, 858], base = 104 + Math.max(...main.map(trunkH)) + 26, rootY = base + 142;
      h = rootY + 52;
      wood += root(512, rootY);
      main.forEach((t, i) => {
        const [a, b, y] = trunk(t, xs[i], base), end = 98;
        wood += a + `<path d="M512,${rootY - 28}C512,${base + 72} ${xs[i]},${base + 96} ${xs[i]},${base}" fill="none" stroke="${COL.bark}" stroke-width="13" stroke-linecap="round"/>`;
        wood += `<path d="M${xs[i]},${y + 4}C${xs[i]},${y - 14} ${xs[i] + (512 - xs[i]) * .1},${end + 24} ${512 + (xs[i] - 512) * .72},${end}" fill="none" stroke="${COL.bark}" stroke-width="5" stroke-linecap="round"/>`;
        top += FIG.rect(xs[i] - 100, base + 8, 200, 50, { fill: "#f5f5ed", rx: 12 }) + title(t, xs[i], base + 28) + b;
      });
      const ids = crown.branches[0][1], x0 = 512 - (ids.length - 1) * 78;
      wood += `<path d="M150,98C190,20 330,2 512,2S834,20 874,98Q512,120 150,98Z" fill="${COL.purple}" fill-opacity=".09"/>`;
      top += FIG.t(512, 34, crown.name, { anchor: "middle", size: 18, bold: true, color: COL.purple });
      ids.forEach((id, i) => { top += leaf(id, x0 + i * 156, 68, i % 2 ? 1 : -1, crown.color); });
    }
    $("tree").innerHTML = FIG.svg(w, h, wood + top);
  }

  function drawCases() {
    $("cases").innerHTML = cases.map((c, i) => `<button type="button" data-i="${i}" aria-pressed="${i === activeCase}">${c.name}</button>`).join("");
    const c = cases[activeCase];
    $("why").innerHTML = c ? `${c.why} <b>先看：</b>${c.ids.map(id => `<a href="#${id}">${esc(nodes[id].name)}</a>`).join("、")}` : "選一種情況，樹上會亮起適合先試的方法。";
  }

  // ── 畫面圖元（格式見 tools/world_tree/viz.py）─────────────
  function prim(p) {
    const [k, , a, b, c, d, e, f, g, h] = p;
    const st = (s, w) => (s ? ` stroke="${col(s)}" stroke-width="${w}"` : "");
    switch (k) {
      case "c": return `<circle cx="${a}" cy="${b}" r="${c}" fill="${col(d)}"${st(e, 1.5)}/>`;
      case "p": {
        let s = "";
        for (let i = 0; i < a.length; i += 2) s += `${i ? "L" : "M"}${a[i]},${a[i + 1]}`;
        return `<path d="${s}${d ? "Z" : ""}" fill="${col(d)}"${d ? ` fill-opacity="${f}"` : ` opacity="${f}"`}${st(b, c)}${e ? ` stroke-dasharray="${e}"` : ""} stroke-linejoin="round" stroke-linecap="round"/>`;
      }
      case "t": return `<text x="${a}" y="${b}" font-size="${d}" fill="${col(e)}" text-anchor="${f}" font-weight="${g ? 700 : 400}">${esc(c)}</text>`;
      case "r": return `<rect x="${a}" y="${b}" width="${c}" height="${d}" rx="${h}" fill="${col(e)}" fill-opacity="${g}"${st(f, 1.6)}/>`;
      case "a": {
        const L = Math.hypot(c - a, d - b) || 1, ux = (c - a) / L, uy = (d - b) / L, s = Math.min(6 + f * 1.4, L * .7), bx = c - ux * s, by = d - uy * s;
        return `<path d="M${a},${b}L${bx},${by}"${st(e, f)} stroke-linecap="round"/><path d="M${c},${d}L${bx - uy * s * .5},${by + ux * s * .5}L${bx + uy * s * .5},${by - ux * s * .5}Z" fill="${col(e)}"/>`;
      }
      case "e": return `<ellipse cx="${a}" cy="${b}" rx="${c}" ry="${d}" transform="rotate(${e} ${a} ${b})" fill="${col(g)}" fill-opacity=".14"${st(f, 2)}/>`;
    }
    return "";
  }
  // key 相同、形狀相同的圖元，兩格之間平滑移動
  function mix(p, q, u) {
    if (!p || p[0] !== q[0]) return q;
    const n = (x, y) => Math.round((x + (y - x) * u) * 10) / 10;
    if (q[0] === "p") return p[2].length === q[2].length ? [q[0], q[1], q[2].map((v, i) => n(p[2][i], v)), ...q.slice(3)] : q;
    const upto = { c: 4, t: 4, r: 6, a: 6, e: 6 }[q[0]];
    return q.map((v, i) => (i >= 2 && i < upto && typeof v === "number" ? n(p[i], v) : v));
  }

  const TOKEN = /(#.*$)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|\b(def|return|for|while|if|elif|else|in|not|and|or|import|from|as|break|continue|lambda|None|True|False|is)\b|\b(\d+(?:\.\d+)?(?:e-?\d+)?)\b/g;
  const paint = line => {
    let out = "", at = 0;
    line.replace(TOKEN, (m, cm, st, kw, nu, i) => { out += esc(line.slice(at, i)) + `<span class="${cm ? "cm" : st ? "st" : kw ? "kw" : "nu"}">${esc(m)}</span>`; at = i + m.length; return m; });
    return out + esc(line.slice(at)) || " ";
  };

  // ── 執行台 ───────────────────────────────────────────
  function mountPlayer(box, d) {
    box.innerHTML = `<div class="wt-left"><div class="wt-scene"></div><div class="wt-cap" aria-live="polite"></div>
        <div class="wt-ctl"><button data-a="prev" aria-label="上一步">◀</button><button data-a="play" class="primary">▶ 播放</button><button data-a="next" aria-label="下一步">▶</button>
        <input type="range" min="0" max="${d.frames.length - 1}" value="0" aria-label="步驟"><span class="count"></span><button data-a="speed" aria-label="播放速度">1×</button></div>
        <div class="wt-vars"><table></table></div></div>
      <div class="wt-right"><div class="wt-lab">偽代碼</div><ol class="wt-pseudo">${d.pseudo.map(l => `<li style="padding-left:${13 + (l.length - l.trimStart().length) * 5}px">${esc(l.trim())}</li>`).join("")}</ol>
        <div class="wt-code" tabindex="0" aria-label="Python 程式碼"><div class="wt-lab">Python（可在 Colab 執行）</div><pre>${d.code.split("\n").map((l, i) => `<div data-n="${i + 1}">${paint(l)}</div>`).join("")}</pre></div></div>`;
    const q = s => box.querySelector(s), scene = q(".wt-scene"), code = q(".wt-code"), rows = [...box.querySelectorAll(".wt-code pre div")], lis = [...box.querySelectorAll(".wt-pseudo li")];
    const base = d.base.map(prim).join(""), still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let i = -1, timer = null, raf = 0, speed = 1;
    const draw = ps => { scene.innerHTML = FIG.svg(520, 400, base + ps.map(prim).join("")); };

    function show(k) {
      const old = i < 0 ? null : d.frames[i];
      i = Math.max(0, Math.min(d.frames.length - 1, k));
      const f = d.frames[i], now = f.s.map(j => d.prims[j]);
      cancelAnimationFrame(raf);
      if (old && old !== f && !still) {
        const was = {}, t0 = performance.now(), ms = Math.min(320, 500 / speed);
        old.s.forEach(j => { const p = d.prims[j]; if (p[1]) was[p[1]] = p; });
        const tick = t => {
          const u = Math.max(0, Math.min(1, (t - t0) / ms)), e = u * u * (3 - 2 * u);
          draw(u < 1 ? now.map(p => mix(p[1] && was[p[1]], p, e)) : now);
          if (u < 1) raf = requestAnimationFrame(tick);
        };
        raf = requestAnimationFrame(tick);
      } else draw(now);
      q(".wt-cap").textContent = f.c;
      rows.forEach((r, n) => r.classList.toggle("on", n + 1 >= f.l && n + 1 <= f.e));
      lis.forEach((l, n) => l.classList.toggle("on", n + 1 === f.p));
      const r = rows[f.l - 1], y = r.offsetTop;
      if (y < code.scrollTop + 40 || y > code.scrollTop + code.clientHeight - 60) code.scrollTop = y - code.clientHeight / 2;
      q(".wt-vars table").innerHTML = f.v.map(([k2, v], n) => `<tr class="${old && old !== f && old.v[n][1] !== v ? "new" : ""}"><td>${esc(k2)}</td><td>${esc(v)}</td></tr>`).join("");
      q("input").value = i;
      q(".count").textContent = `${i + 1} / ${d.frames.length}`;
      q('[data-a="prev"]').disabled = i === 0;
      q('[data-a="next"]').disabled = i === d.frames.length - 1;
    }
    const stop = () => { clearInterval(timer); timer = null; q('[data-a="play"]').textContent = "▶ 播放"; };
    const start = () => { timer = setInterval(() => { if (i >= d.frames.length - 1) stop(); else show(i + 1); }, 1300 / speed); q('[data-a="play"]').textContent = "❚❚ 暫停"; };
    box.onclick = e => {
      const a = e.target.dataset.a;
      if (a === "prev" || a === "next") { stop(); show(i + (a === "next" ? 1 : -1)); }
      if (a === "play") { if (timer) return stop(); if (i === d.frames.length - 1) show(0); start(); }
      if (a === "speed") { speed = { 1: 2, 2: 4, 4: .5, .5: 1 }[speed]; e.target.textContent = `${speed}×`; if (timer) { clearInterval(timer); start(); } }
    };
    q("input").oninput = e => { stop(); show(+e.target.value); };
    show(0);
    return { stop: () => { stop(); cancelAnimationFrame(raf); } };
  }

  // ── 節點內容 ──────────────────────────────────────────
  const TIERS = [["ug", "大學生", "直覺與白話"], ["grad", "碩士生", "理論與複雜度"], ["phd", "博士生", "極限與研究"], ["pro", "實務", "調參與套件"]];

  function mountQuiz(box, id) {
    const z = nodes[id].quiz;
    box.innerHTML = `<div class="lvl">先想再看</div><h3>${esc(z.q)}</h3><div class="quiz">${z.opts.map((o, i) => `<button type="button" data-i="${i}">${esc(o)}</button>`).join("")}<p class="explain" aria-live="polite"></p></div>`;
    box.onclick = e => {
      const b = e.target.closest("button");
      if (!b) return;
      const ok = +b.dataset.i === z.a;
      b.classList.add(ok ? "right" : "wrong");
      box.querySelector(".explain").textContent = ok ? z.why : "再想想，可以回到上面的動畫看一次。";
      if (!ok) return;
      const ex = { ...passed(), [id]: true }, full = order.filter(k => nodes[k].full), n = full.filter(k => ex[k]).length;
      Progress.set(LESSON, { exercises: ex, step: Math.max(0, n - 1), done: n === full.length });
      drawTree();
    };
  }

  function open(id) {
    const n = nodes[id], { t, b } = placeOf(id), at = order.indexOf(id), box = $("detail");
    if (player) player.stop();
    player = null;
    cur = id;
    const list = xs => `<ul>${xs.map(x => `<li>${esc(x)}</li>`).join("")}</ul>`;
    const colab = n.full ? `<a class="colab-btn" href="https://colab.research.google.com/github/archi9882/optimizer/blob/main/notebooks/world-tree/${id}.ipynb" target="_blank" rel="noopener"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="" width="117" height="20"> 在 Colab 執行與修改</a>` : "";
    const more = n.lesson ? `<a href="${n.lesson}">看完整課程 →</a>` : "";
    box.innerHTML = `<div class="wt-crumb">${t.name} › ${b}</div>
      <div class="wt-title"><h2>${esc(n.name)}</h2><span>${esc(n.en)}，${esc(n.year)}</span></div>
      ${colab || more ? `<div class="wt-links">${colab}${more}</div>` : ""}
      <div class="plain"><span class="tag">一句話</span><p>${esc(n.plain)}</p></div>
      <div class="two-col compare wt-fit"><div class="card good"><h3>適合</h3>${list(n.yes)}</div><div class="card bad"><h3>不適合</h3>${list(n.no)}</div></div>
      ${n.full ? `<div class="wt-run"><p style="padding:16px">載入動畫中…</p></div>
        <div class="tier-tabs wt-tabs" role="tablist">${TIERS.map(([k, a, s], i) => `<button type="button" role="tab" data-k="${k}" data-tier="${k}" aria-selected="${!i}"><b>${a}</b><small>${s}</small></button>`).join("")}</div>
        <div class="card" id="wt-tier" role="tabpanel"></div><div class="card" id="wt-quiz"></div>
        <div class="card"><h3>動手改改看</h3><p style="margin:0 0 6px">先猜結果，再到 Colab 改程式驗證。</p>${list(n.tries)}</div>`
        : `<div class="wt-none"><p>這個節點目前只有簡介，還沒有逐行動畫。原理最接近的是 <a href="#${n.see}">${esc(nodes[n.see].name)}</a>，可以先看它的動畫。</p></div>
        <div class="card"><h3>實務</h3><p style="margin:0">${esc(n.pro)}</p><pre class="wt-lib"><code>${esc(n.lib)}</code></pre></div>`}
      <div class="wt-nav">${[-1, 1].map(s => { const k = order[at + s]; return k ? `<button type="button" data-go="${k}">${s < 0 ? "← " : ""}${esc(nodes[k].name)}${s > 0 ? " →" : ""}</button>` : "<span></span>"; }).join("")}</div>`;
    box.querySelector(".wt-nav").onclick = e => { if (e.target.dataset.go) location.hash = e.target.dataset.go; };
    drawTree();
    if (!n.full) return;
    const tier = k => {
      box.querySelectorAll(".wt-tabs button").forEach(x => x.setAttribute("aria-selected", x.dataset.k === k));
      $("wt-tier").innerHTML = `<p style="margin:0">${esc(n[k])}</p>${k === "pro" ? `<pre class="wt-lib"><code>${esc(n.lib)}</code></pre>` : ""}`;
    };
    box.querySelector(".wt-tabs").onclick = e => { const x = e.target.closest("button"); if (x) tier(x.dataset.k); };
    tier("ug");
    mountQuiz($("wt-quiz"), id);
    const run = box.querySelector(".wt-run");
    fetch(`../data/world-tree/${id}.json`).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(d => { if (cur === id) player = mountPlayer(run, d); })
      .catch(() => { if (cur === id) run.innerHTML = `<p style="padding:16px">動畫載入失敗，請重新整理頁面。程式碼也可以從上方的 Colab 按鈕開啟。</p>`; });
  }

  // ── 導覽 ─────────────────────────────────────────────
  const fromHash = () => { const id = location.hash.slice(1); return nodes[id] ? id : null; };
  const visit = () => { const id = fromHash(); if (!id) return; open(id); $("detail").scrollIntoView(); $("detail").focus({ preventScroll: true }); };
  const pick = id => { if (location.hash.slice(1) === id) visit(); else location.hash = id; };
  $("tree").addEventListener("click", e => { const g = e.target.closest(".leaf"); if (g) pick(g.dataset.id); });
  $("tree").addEventListener("keydown", e => { const g = e.target.closest(".leaf"); if (g && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); pick(g.dataset.id); } });
  $("cases").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; activeCase = activeCase === +b.dataset.i ? -1 : +b.dataset.i; drawCases(); drawTree(); });
  addEventListener("hashchange", visit);
  matchMedia("(max-width: 820px)").addEventListener("change", drawTree);
  drawCases();
  if (fromHash()) visit(); else open("gd");
})();
