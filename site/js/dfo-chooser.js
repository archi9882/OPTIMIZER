// 無梯度方法選擇課的互動流程圖：左邊是圖、右邊是目前這一格的說明與是／否按鈕。需要 figs.js 與 course.js。
// 兩種用法：自由探索（點任何一格都能跳過去）、工廠情境（照題目的條件走，走錯會提示）。
const DFO = (() => {
  const { C } = FIG;

  // 樹狀結構：parent 與 via 說明「從哪一題、答什麼」走到這裡
  const NODES = {
    grad: { q: true, label: ["拿得到梯度嗎？"], kind: "第 1 題", title: "拿得到梯度嗎？", yes: "adam", no: "cost",
      html: `<div class="plain">梯度就是腳下的坡度：告訴你往哪邊走會變好。看得到坡度，當然順著走；看不到，才需要這張圖的其他方法。</div>
        <p><b>答「是」</b>：目標是自己寫的可微分程式，PyTorch 或 JAX 能自動算梯度，例如神經網路。</p>
        <p><b>答「否」</b>：只能丟一組設定進去、拿回一個數字，例如實際試做、跑模擬器、呼叫別人的軟體。</p>` },
    adam: { parent: "grad", via: "yes", label: ["Adam、Muon…"], sub: "梯度法", kind: "建議方法", title: "用梯度法：Adam、Muon",
      html: `<div class="plain">看得到坡度，就順著下坡走，每一步都有方向，不用亂試。</div>
        <p>參數很多（上萬到上億）時，幾乎只有梯度法走得動。</p>
        <p><b>先試</b>：AdamW，學習率調好再考慮 Muon。如果目標平滑、參數不多、沒有雜訊，用 L-BFGS 通常更快。</p>
        <p><a href="optimizers.html">看「最佳化器演進」這一課 →</a></p>` },
    cost: { parent: "grad", via: "no", q: true, label: ["每次評估很貴嗎？"], sub: "只能試幾百次以內", kind: "第 2 題", title: "每次評估很貴嗎？", yes: "dim", no: "smooth",
      html: `<div class="plain">試菜一次要花一整天，你會先想很久再下鍋；一秒能試一道，就直接多試幾道。</div>
        <p>算一下總共能試幾次（T）：<b>可用時間 ÷ 一次要多久</b>。</p>
        <p><b>答「是」</b>：T 只有幾百次以內。例如一次試做 2 小時，日夜不停試一週也只有 84 次。</p>
        <p><b>答「否」</b>：能試幾千次以上。例如一次模擬只要 0.1 秒。</p>` },
    dim: { parent: "cost", via: "yes", q: true, label: ["維度 D < 20？"], sub: "要調的旋鈕數", kind: "第 3 題", title: "要調的旋鈕少於 20 個嗎？", yes: "bo", no: "bocare",
      html: `<div class="plain">在一條走廊找鑰匙很快；在一整棟樓找就難多了。旋鈕每多一個，要找的空間就多一個方向。</div>
        <p><b>維度 D</b> 是同時要調的數字有幾個：溫度、壓力、時間就是 D = 3。</p>
        <p>20 是<b>經驗值</b>，不是定理。15 個或 25 個時，兩邊的建議都值得看。</p>` },
    bo: { parent: "dim", via: "yes", label: ["貝氏", "最佳化"], kind: "建議方法", title: "用貝氏最佳化（BO）",
      html: `<div class="plain">像有經驗的老師傅：每試一次就更新心裡的地圖，下一次挑「可能很好」或「還很不確定」的地方試。</div>
        <p><b>怎麼做</b>：用高斯過程猜出整片地形，並標出每個地方有多不確定，再決定下一次試哪裡。</p>
        <p><b>代價</b>：每一步自己要算一陣子，所以評估夠貴才划算。</p>
        <p><b>有雜訊也能用</b>：模型可以把雜訊一起估進去。</p>
        <p><b>常用套件</b>：BoTorch、Ax。</p>` },
    bocare: { parent: "dim", via: "no", label: ["BO", "小心用"], kind: "建議方法", title: "貝氏最佳化，但要小心使用",
      html: `<div class="plain">空間太大、樣本太少，地圖大半是空白。這時要加一點「地形應該長怎樣」的假設。</div>
        <p>直接套預設值，常常會退化成亂試。依序考慮：</p>
        <ol><li><b>先減少旋鈕</b>：固定影響小的，只留重要的。</li>
        <li><b>放寬平滑假設</b>：維度越高，讓模型相信地形越平緩（Hvarfner 等，2024）。</li>
        <li><b>只看一小圈</b>：TuRBO 在目前最好的點附近搜尋。</li>
        <li><b>假設只有幾個旋鈕重要</b>：SAASBO。</li></ol>
        <p>一定要和<b>亂數搜尋</b>比，贏不了就代表假設不合。</p>` },
    smooth: { parent: "cost", via: "no", q: true, label: ["平滑、沒雜訊嗎？"], kind: "第 3 題", title: "目標平滑，而且沒有雜訊嗎？", yes: "tr", no: "cma",
      html: `<div class="plain">玻璃碗可以從附近幾點猜出碗底在哪；碎石坡就不行，附近幾點會騙你。</div>
        <p><b>兩個小測試</b>：</p>
        <ol><li>同一組設定跑兩次。數字不同，就是<b>有雜訊</b>。</li>
        <li>只動一個旋鈕，一小格一小格掃過去畫成線。出現跳階或鋸齒，就是<b>不平滑</b>。</li></ol>
        <p>兩個都過關才答「是」。</p>` },
    tr: { parent: "smooth", via: "yes", label: ["信賴域法"], sub: "D<5 可用 NM", kind: "建議方法", title: "用模型式信賴域法",
      html: `<div class="plain">在附近試幾點，畫一個碗去貼合地形，走到碗底。但只相信附近一小圈：猜得準就把圈放大，猜錯就縮小。</div>
        <p><b>怎麼用</b>：SciPy 1.14 起內建 COBYQA，也支援限制式：</p>
        <p><code>minimize(f, x0, method="COBYQA")</code></p>
        <p><b>旋鈕少於 5 個</b>：也可以用 Nelder–Mead（圖上的 NM），把 <code>method</code> 換成 <code>"Nelder-Mead"</code>。它簡單好用，維度一高就容易卡住。</p>
        <p><b>注意</b>：只找附近的谷底。怕有好幾個谷，就換幾個起點各跑一次。</p>` },
    cma: { parent: "smooth", via: "no", label: ["CMA-ES"], kind: "建議方法", title: "用 CMA-ES",
      html: `<div class="plain">派一群人散開去找，只看誰的位置比較好，下一輪整群往那邊移動，隊形也順著山谷的方向拉長。</div>
        <p><b>為什麼耐得住雜訊</b>：它只比名次，不相信確切的數字，而且看的是一整群，不是單一點。</p>
        <p><b>怎麼用</b>：<code>pip install cma</code></p>
        <p><code>cma.fmin2(f, x0, sigma0)</code></p>
        <p>sigma0 是一開始散開的範圍，先設成搜尋範圍的 1/4 左右。雜訊很大時，把每一群的人數加大。</p>` },
  };

  // 工廠情境：goal 是該走到的格子，null 表示不該用這張圖；why 是每一題走錯時的提示
  const CASES = [
    { id: "s1", name: "需求預測", goal: "adam", text: "用 PyTorch 訓練神經網路，預測下個月每個料號的需求。模型有 20 萬個參數。",
      why: { grad: "模型是 PyTorch 寫的，它能自動算出每個參數的梯度。" }, done: "PyTorch 直接給你梯度，而且 20 萬個參數用無梯度方法幾乎走不動。" },
    { id: "s2", name: "射出機調機", goal: "bo", text: "調 4 個旋鈕（溫度、壓力、保壓時間、冷卻時間）降低不良率。每試一組要 2 小時，最多試 40 組。",
      why: { grad: "不良率是試做出來的，沒有公式，也就沒有梯度。", cost: "一組 2 小時、總共只有 40 次，每一次都很珍貴。", dim: "只有 4 個旋鈕。" }, done: "40 次很少，所以每一次都要挑最值得試的地方。" },
    { id: "s3", name: "全廠模擬", goal: "bocare", text: "全廠模擬器有 60 個參數（各站的安全庫存與批量）。跑一次要 20 分鐘，時間只夠跑 200 次。",
      why: { grad: "模擬器只吐出結果，沒有給梯度。", cost: "只夠跑 200 次，屬於「幾百次以內」。", dim: "有 60 個參數，超過 20。" }, done: "60 個旋鈕、200 次，地圖大半是空白。先想想能不能只留 10 個重要的。" },
    { id: "s4", name: "爐溫模型校正", goal: "tr", text: "調整爐溫公式的 8 個係數，讓它貼合量測曲線。算一次 0.01 秒，結果平滑，同樣的輸入永遠得到同樣的數字。程式是舊的 Fortran，拿不到梯度。",
      why: { grad: "舊程式只給結果，拿不到梯度。", cost: "一次 0.01 秒，一分鐘就能跑 6,000 次。", smooth: "題目說結果平滑，同樣的輸入也永遠得到同樣的數字。" }, done: "平滑又沒雜訊，用附近幾點貼一個碗就很準。有 8 個係數，所以不選 Nelder–Mead。" },
    { id: "s5", name: "派工規則權重", goal: "cma", text: "派工規則有 12 個權重。用模擬器評分，一次 0.1 秒，但機台會隨機故障，同一組權重每次分數都不同。",
      why: { grad: "派工順序是一格一格跳的，模擬器也沒有給梯度。", cost: "一次 0.1 秒，十分鐘就能跑 6,000 次。", smooth: "同一組權重每次分數不同，這就是雜訊。" }, done: "分數會抖，所以要看一整群的名次，不能相信單一次的數字。" },
    { id: "s6", name: "工單排序", goal: null, text: "20 張工單排在 3 台機器上，要讓總延遲最小。加工時間、交期、先後順序都知道，也都寫得成數學式。",
      why: {}, done: "結構都寫得出來，就交給 solver：CP-SAT 或 MILP。它們能利用限制式，還能告訴你離最佳解多遠。把它當黑盒子亂試，等於丟掉這些資訊。" },
  ];

  // 兩種排版：寬版照原圖往右展開；手機版縮成兩欄，字才不會太小。每格 [中心 x, 中心 y, 寬, 高]
  const WIDE = { w: 580, h: 470, fs: 16, pos: { grad: [145, 50, 190, 52], adam: [430, 50, 190, 56], cost: [145, 170, 190, 60], smooth: [430, 170, 190, 52], dim: [145, 295, 190, 60], tr: [362, 295, 122, 62], cma: [504, 295, 122, 62], bo: [77, 420, 122, 62], bocare: [213, 420, 122, 62] } };
  const NARROW = { w: 350, h: 440, fs: 13.5, pos: { grad: [80, 36, 142, 46], adam: [272, 36, 142, 50], cost: [80, 146, 142, 52], smooth: [272, 146, 142, 46], dim: [80, 266, 142, 52], tr: [224, 266, 82, 56], cma: [310, 266, 74, 56], bo: [44, 386, 80, 56], bocare: [130, 386, 80, 56] } };

  const esc = s => s.replace(/</g, "&lt;");
  const pathTo = id => (id ? [...pathTo(NODES[id].parent), id] : []);

  function drawTree(cur, mode) {
    const L = matchMedia("(max-width: 560px)").matches ? NARROW : WIDE, path = new Set(pathTo(cur)), A = FIG.arrows(["muted", "acc"]);
    let edges = "", labels = "", nodes = "";
    Object.entries(NODES).forEach(([id, n]) => {
      const [x, y, w, h] = L.pos[id], on = path.has(id);
      if (n.parent) {
        const [px, py, pw, ph] = L.pos[n.parent], side = py === y, col = on ? "acc" : "muted";
        const x1 = side ? px + pw / 2 + 3 : px + Math.max(-pw / 3, Math.min(pw / 3, x - px)), y1 = side ? py : py + ph / 2 + 3;
        const x2 = side ? x - w / 2 - 3 : x, y2 = side ? y : y - h / 2 - 3;
        edges += FIG.line(x1, y1, x2, y2, { color: C[col], sw: on ? 3.5 : 1.8, marker: A.m(col) });
        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2, word = n.via === "yes" ? "是" : "否";
        labels += `<circle cx="${mx}" cy="${my}" r="${L.fs * .72}" fill="#fbfaf3"/>` + FIG.t(mx, my + L.fs * .34, word, { anchor: "middle", size: L.fs - 1, bold: on, color: C[col] });
      }
      const fill = id === cur ? (n.q ? C.ink : C.acc) : n.q ? "#fff" : "#f3e7c4", ink = id === cur ? "#fff" : C.ink;
      const rows = n.label.length + (n.sub ? .8 : 0), lh = L.fs * 1.25, top = y - rows * lh / 2 + L.fs * .95;
      const can = mode.canClick(id);
      nodes += `<g class="dfo-node${can ? "" : " off"}" data-id="${id}"${can ? ` role="button" tabindex="0"` : ""} aria-label="${esc(n.label.join(""))}"${id === cur ? ' aria-current="step"' : ""}>
        ${FIG.rect(x - w / 2, y - h / 2, w, h, { fill, stroke: on ? C.acc : n.q ? C.ink : C.gold, sw: on ? 3 : 1.5, rx: n.q ? 10 : 6 })}
        ${n.label.map((s, i) => FIG.t(x, top + i * lh, esc(s), { anchor: "middle", size: L.fs, bold: true, color: ink })).join("")}
        ${n.sub ? FIG.t(x, top + n.label.length * lh - 1, esc(n.sub), { anchor: "middle", size: L.fs * .8, color: id === cur ? "#fff" : C.muted }) : ""}</g>`;
    });
    return FIG.svg(L.w, L.h, A.defs + edges + labels + nodes);
  }

  function mount(root, lessonId) {
    root.innerHTML = `<div class="dfo-cases" role="group" aria-label="選擇模式"></div>
      <div class="dfo-brief" hidden></div>
      <div class="player-body"><div class="scene"></div><div class="panel" aria-live="polite"><div class="kind"></div><h2></h2><div class="text"></div><div class="quiz"></div></div></div>
      <div class="controls"><button type="button" data-act="back">← 上一題</button><button type="button" data-act="reset">↻ 從頭走</button><span class="dfo-trail"></span><button type="button" data-act="next" class="primary">下一個情境 →</button></div>`;
    const $ = s => root.querySelector(s), scene = $(".scene"), quiz = $(".quiz");
    const solved = () => Progress.get(lessonId).exercises;
    let cur = "grad", ci = -1, finished = false;            // ci = -1 是自由探索

    const mode = {
      canClick: id => ci < 0 || (!finished && (pathTo(cur).includes(id) || NODES[id].parent === cur)),
    };

    function solve(c) {
      finished = true;
      const done = { ...solved(), [c.id]: true }, n = CASES.filter(k => done[k.id]).length;
      Progress.set(lessonId, { exercises: done, step: Math.min(n, CASES.length - 1), done: n === CASES.length });
    }

    function render(msg) {
      const n = NODES[cur], c = CASES[ci], ok = solved();
      $(".dfo-cases").innerHTML = [`<button type="button" data-case="-1" aria-pressed="${ci < 0}">自由探索</button>`,
        ...CASES.map((k, i) => `<button type="button" data-case="${i}" aria-pressed="${ci === i}">${ok[k.id] ? "✓ " : ""}情境 ${i + 1}：${k.name}</button>`)].join("");
      $(".dfo-brief").hidden = !c;
      if (c) $(".dfo-brief").innerHTML = `<b>情境 ${ci + 1}</b>　${c.text}`;
      scene.innerHTML = drawTree(c && finished && !c.goal ? null : cur, mode);
      const out = c && finished && !c.goal;
      $(".kind").textContent = out ? "這題不走流程圖" : n.kind;
      $(".panel h2").textContent = out ? "改用 solver：CP-SAT 或 MILP" : n.title;
      $(".panel .text").innerHTML = (c && finished ? `<div class="dfo-ok"><b>✓ 走對了。</b>${c.done}</div>` : "") + (out ? "" : n.html);
      quiz.innerHTML = finished || !n.q ? "" : `<div class="dfo-yn"><button type="button" data-ans="yes">是</button><button type="button" data-ans="no">否</button></div>`
        + (c ? `<button type="button" data-ans="out">這題不該用這張圖</button>` : "") + `<p class="explain">${msg || ""}</p>`;
      $(".dfo-trail").textContent = out ? "" : pathTo(cur).slice(1).map(id => `${NODES[NODES[id].parent].label.join("")}${NODES[id].via === "yes" ? "是" : "否"}`).join("　›　");
      $('[data-act="back"]').disabled = !n.parent || finished;
      $('[data-act="next"]').textContent = ci < 0 ? "用工廠情境練習 →" : ci === CASES.length - 1 ? "回到自由探索" : "下一個情境 →";
    }

    function go(id, msg) {
      cur = id;
      if (ci < 0) history.replaceState(null, "", `#node-${id}`);
      render(msg);
    }

    function answer(a) {
      const c = CASES[ci];
      if (!c) return go(NODES[cur][a]);
      const wrong = text => {
        quiz.querySelector(`[data-ans="${a}"]`).classList.add("wrong");
        quiz.querySelector(".explain").textContent = text;
      };
      if (!c.goal) {
        if (a !== "out") return wrong("先別急著走。再看一次題目：目標和限制都寫得成數學式，這還是只能亂試的黑盒子嗎？");
        solve(c);
        return render();
      }
      if (a === "out") return wrong("這題流程圖可以回答，照題目的條件繼續走。");
      const next = NODES[cur][a];
      if (!pathTo(c.goal).includes(next)) return wrong(`再想想：${c.why[cur]}`);
      if (next === c.goal) solve(c);
      go(next);
    }

    function start(i) { ci = i; finished = false; go("grad"); }

    function pick(id) {
      if (!mode.canClick(id)) return;
      if (ci >= 0 && NODES[id].parent === cur) answer(NODES[id].via); else go(id);
    }

    root.addEventListener("click", e => {
      const b = e.target.closest("button"), g = e.target.closest(".dfo-node");
      if (g) return pick(g.dataset.id);
      if (!b) return;
      if (b.dataset.case) start(+b.dataset.case);
      else if (b.dataset.ans) answer(b.dataset.ans);
      else if (b.dataset.act === "back") go(NODES[cur].parent);
      else if (b.dataset.act === "reset") start(ci);
      else if (b.dataset.act === "next") start(ci === CASES.length - 1 ? -1 : ci + 1);
    });
    scene.addEventListener("keydown", e => {
      const g = e.target.closest(".dfo-node");
      if (!g || (e.key !== "Enter" && e.key !== " ")) return;
      e.preventDefault();
      pick(g.dataset.id);
      const again = scene.querySelector(`[data-id="${cur}"]`);   // 重畫後把焦點放回目前這一格
      if (again) again.focus();
    });
    matchMedia("(max-width: 560px)").addEventListener("change", () => render());

    const h = location.hash.match(/^#node-(\w+)$/);
    if (h && NODES[h[1]]) cur = h[1];
    render();
  }

  return { NODES, CASES, mount };
})();
