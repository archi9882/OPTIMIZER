// 最佳化器演進課的互動元件：時間軸（點一代跳到那一步，看過才揭曉「？」）與同場比較台。需要 optim.js。
const OPTUI = (() => {
  // 每一代的圖示（24×24）與它回答的問題
  const META = {
    gd: { icon: "M3 4l3 14 3-11 3 9 3-6 3 4 3-2", q: "往哪裡走？", a: "往最陡的下坡走" },
    momentum: { icon: "M3 4c2 9 4 15 6 15 3 0 4-10 7-10 2 0 2 5 5 5", q: "左右震盪怎麼辦？", a: "帶慣性，震盪會抵消" },
    adagrad: { icon: "M4 3c1 11 4 16 17 16", q: "各方向坡度差很多？", a: "每個參數有自己的步長" },
    rmsprop: { icon: "M3 17c2-7 3-10 5-10 3 0 3 9 6 9s3-9 7-5", q: "步長縮到走不動？", a: "只記最近的坡度" },
    adam: { icon: "M3 5c5 1 5 14 11 14 3 0 5-2 7-6", q: "慣性和步長能合用嗎？", a: "合用，再修正開頭" },
    adamw: { icon: "M3 5c5 1 5 14 11 14 3 0 5-2 7-6M17 3v7M14 7l3 3 3-3", q: "權重衰減為什麼失靈？", a: "衰減拆出來，單獨做" },
    muon: { icon: "M12 3a9 9 0 1 0 .01 0M12 3v18M3 12h18", q: "矩陣只往幾個方向學？", a: "轉正，各方向一樣大" },
  };

  // stepOf: { gd: 2, ... } 每一代對應播放器的第幾步（從 0 開始）
  function timeline(root, player, stepOf) {
    root.innerHTML = OPT.ORDER.map(id => {
      const A = OPT.algos[id], M = META[id];
      return `<button type="button" data-id="${id}" style="--c:${A.color}"><span class="ol-q"></span><span class="ol-dot"></span>
        <span class="ol-icon"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${M.icon}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></span>
        <b>${A.name}</b><small>${A.year}</small></button>`;
    }).join("");
    const seen = new Set();
    root.querySelectorAll("button").forEach(b => { b.onclick = () => player.querySelectorAll(".timeline button")[stepOf[b.dataset.id]].click(); });
    return step => {
      root.querySelectorAll("button").forEach(b => {
        const id = b.dataset.id, on = stepOf[id] === step;
        if (stepOf[id] <= step) seen.add(id);
        b.classList.toggle("on", on);
        if (on) b.setAttribute("aria-current", "step"); else b.removeAttribute("aria-current");
        b.querySelector(".ol-q").innerHTML = seen.has(id) ? META[id].a : `<i>？</i>${META[id].q}`;
        // 手機上時間軸可橫向捲動：把目前這一代捲進畫面，但不動整頁
        if (on) root.scrollTo({ left: b.offsetLeft - root.clientWidth / 2 + b.offsetWidth / 2, behavior: "smooth" });
      });
    };
  }

  // 同場比較：scene 放等高線，panel 放控制項。點山谷可換起點。
  function arena(scene, panel) {
    const st = { surf: "valley", on: new Set(["gd", "momentum", "adam", "muon"]), mult: 1, start: null };
    const GOAL = 0.05;
    let cancel = () => {};
    panel.innerHTML = `
      <div class="oa-row" data-r="surf">${Object.entries(OPT.surfaces).map(([k, s]) => `<button type="button" data-k="${k}">${s.name}</button>`).join("")}</div>
      <div class="oa-row" data-r="algo">${OPT.ORDER.map(id => `<button type="button" data-k="${id}" style="--c:${OPT.algos[id].color}">${OPT.algos[id].name}</button>`).join("")}</div>
      <div class="slider"><label><span>學習率（和預設相比）</span><b class="oa-m"></b></label><input type="range" min="-2" max="2" step="0.25" value="0" aria-label="學習率倍數"></div>
      <div class="oa-row"><button type="button" class="oa-play">↻ 再跑一次</button><button type="button" class="oa-reset">起點放回原位</button></div>
      <table class="mini-table"><thead><tr><th>方法</th><th>學習率</th><th>第幾步低於 ${GOAL}</th><th>最後的損失</th></tr></thead><tbody></tbody></table>`;
    const P = () => OPT.contour(st.surf, { x: 10, y: 34, w: 540, h: st.surf === "valley" ? 260 : 400 });
    const go = (instant) => {
      cancel();
      const S = OPT.surfaces[st.surf], steps = S.steps, ids = OPT.ORDER.filter(id => st.on.has(id));
      const paths = ids.map(id => ({ id, pts: OPT.run(id, S, { steps, mult: st.mult, start: st.start || S.start }) }));
      const p = P(), h = p.box.h + 60;
      const draw = k => {
        scene.innerHTML = OPT.svg(560, h, OPT.text(12, 22, `${S.name}　第 ${k} 步`, { bold: true, size: 15 }) + OPT.text(548, 22, "點圖換起點，★ 是最低點", { anchor: "end", size: 13, color: OPT.C.muted }) + p.s + OPT.trails(p, paths, k));
      };
      panel.querySelector("tbody").innerHTML = paths.map(q => {
        const f = q.pts.map(S.f), hit = f.findIndex(v => v < GOAL), last = f[f.length - 1], bad = q.pts.diverged || last > 1e3;
        const lr = OPT.lrOf(q.id, S) * st.mult;
        return `<tr><td style="color:${OPT.algos[q.id].color};font-weight:700">${OPT.algos[q.id].name}</td><td>${+lr.toPrecision(2)}</td><td>${hit < 0 ? "沒達到" : hit}</td><td>${bad ? "發散" : last < 0.001 ? "&lt; 0.001" : last.toFixed(3)}</td></tr>`;
      }).join("");
      panel.querySelector(".oa-m").textContent = `× ${+st.mult.toFixed(2)}`;
      panel.querySelectorAll('[data-r="surf"] button').forEach(b => b.setAttribute("aria-pressed", String(b.dataset.k === st.surf)));
      panel.querySelectorAll('[data-r="algo"] button').forEach(b => b.setAttribute("aria-pressed", String(st.on.has(b.dataset.k))));
      if (instant) draw(steps); else cancel = OPT.animate(steps * 45, t => draw(Math.round(t * steps)));
    };
    panel.querySelector('[data-r="surf"]').onclick = e => { const k = e.target.dataset.k; if (k) { st.surf = k; st.start = null; go(); } };
    panel.querySelector('[data-r="algo"]').onclick = e => { const k = e.target.dataset.k; if (k) { st.on.has(k) ? st.on.delete(k) : st.on.add(k); go(); } };
    panel.querySelector("input").oninput = e => { st.mult = 2 ** +e.target.value; go(true); };
    panel.querySelector(".oa-play").onclick = () => go();
    panel.querySelector(".oa-reset").onclick = () => { st.start = null; go(); };
    scene.onclick = e => {
      const el = scene.querySelector("svg"); if (!el) return;
      const q = new DOMPoint(e.clientX, e.clientY).matrixTransform(el.getScreenCTM().inverse()), S = OPT.surfaces[st.surf], b = P().box;
      const u = (q.x - b.x) / b.w, v = (q.y - b.y) / b.h;
      if (u < 0 || u > 1 || v < 0 || v > 1) return;
      st.start = [S.x[0] + u * (S.x[1] - S.x[0]), S.y[1] - v * (S.y[1] - S.y[0])];
      go();
    };
    scene.style.cursor = "crosshair";
    go();
    return () => { cancel(); scene.onclick = null; scene.style.cursor = ""; };
  }
  return { META, timeline, arena };
})();
